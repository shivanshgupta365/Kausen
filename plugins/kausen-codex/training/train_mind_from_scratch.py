#!/usr/bin/env python3
"""Train a tiny Kausen Mind decoder model from random initialization using local MLX.

This is a byte-level research prototype. It never downloads or loads pretrained
weights, tokenizers, or external data. All run artifacts stay under
.kausen-local/learning/scratch-runs/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
import time
from datetime import datetime, timezone

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np
from mlx.utils import tree_flatten


PROJECT = Path(__file__).resolve().parents[3]
LOCAL = PROJECT / ".kausen-local"
DATA_ROOT = LOCAL / "learning" / "datasets"
RUNS_ROOT = LOCAL / "learning" / "scratch-runs"
BOS, EOS, VOCAB_SIZE = 256, 257, 258


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path, default=None) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if default is not None:
            return default
        raise


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8") as stream:
        os.chmod(temp, 0o600)
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def valid_training_authority(dataset_id: str, lineage: list[dict]) -> tuple[bool, str]:
    config = read_json(LOCAL / "learning" / "automation.json")
    if config.get("enabled") is not True or config.get("scratchTrainingEnabled") is not True:
        return False, "local scratch-training policy is disabled"
    status = read_json(LOCAL / "learning" / "automation-status.json")
    if status.get("dataset", {}).get("datasetId") != dataset_id:
        return False, "dataset is no longer the current curated dataset"
    policies_doc = read_json(LOCAL / "learning" / "policies.json")
    excluded_doc = read_json(LOCAL / "learning" / "exclusions.json", {})
    excluded = set(excluded_doc.get("repoIds", []))
    policies = {p.get("repoId"): p for p in policies_doc.get("policies", [])
                if p.get("repoId") not in excluded}
    intake = LOCAL / "plugin-data" / "training-intake"
    validated_snapshots: set[str] = set()
    for row in lineage:
        policy = policies.get(row.get("repoId"))
        if not policy or policy.get("trainingConsent") is not True or not policy.get("rightsBasis"):
            return False, "a source repository lacks current training authorization"
        if (policy.get("rightsBasisType") != "owner-attested" and not policy.get("licenseId")):
            return False, "a source repository lacks a recorded rights basis"
        if policy.get("policyVersion") != row.get("policyVersion"):
            return False, "source policy changed after dataset creation"
        source = intake / str(row.get("sourceSnapshot", ""))
        if not source.is_file() or source.is_symlink():
            return False, "a source snapshot is missing"
        if source.name not in validated_snapshots:
            snapshot = read_json(source)
            if snapshot.get("repoId") != row.get("repoId") or snapshot.get("claimStatus") != "unclaimed":
                return False, "a source snapshot identity or claim status changed"
            captured_at = snapshot.get("capturedAt")
            try:
                captured_epoch = datetime.fromisoformat(captured_at.replace("Z", "+00:00")).timestamp()
            except (AttributeError, TypeError, ValueError):
                return False, "a source snapshot has no valid capture time"
            if time.time() < captured_epoch + 36 * 3600:
                return False, "a source snapshot has not completed its 36-hour hold"
            validated_snapshots.add(source.name)
        claim = source.with_name(source.stem + ".claim.json")
        if claim.exists():
            return False, "a source snapshot has a claim"
    return True, "authorized local dataset and lineage validated"


def load_split(dataset_dir: Path, split: str, seq_len: int) -> tuple[np.ndarray, np.ndarray, int]:
    token_stream: list[int] = []
    for line in (dataset_dir / f"{split}.jsonl").read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        record = json.loads(line)
        text = record.get("text")
        if not isinstance(text, str):
            raise ValueError(f"invalid text record in {split} split")
        token_stream.append(BOS)
        token_stream.extend(text.encode("utf-8"))
        token_stream.append(EOS)
    # Fixed-length windows keep batching simple. Splits are already separated by
    # repository in the curated dataset, so no repository crosses these arrays.
    stride = seq_len
    count = max(0, (len(token_stream) - seq_len - 1) // stride + 1)
    if count == 0:
        return np.empty((0, seq_len), dtype=np.uint16), np.empty((0, seq_len), dtype=np.uint16), len(token_stream)
    usable = (count - 1) * stride + seq_len + 1
    values = np.asarray(token_stream[:usable], dtype=np.uint16)
    x = np.stack([values[i:i + seq_len] for i in range(0, count * stride, stride)])
    y = np.stack([values[i + 1:i + seq_len + 1] for i in range(0, count * stride, stride)])
    return x, y, len(token_stream)


class CausalAttention(nn.Module):
    def __init__(self, width: int, heads: int):
        super().__init__()
        self.width = width
        self.heads = heads
        self.head_width = width // heads
        self.qkv = nn.Linear(width, 3 * width)
        self.output = nn.Linear(width, width)

    def __call__(self, x):
        batch, length, _ = x.shape
        qkv = self.qkv(x).reshape(batch, length, 3, self.heads, self.head_width)
        qkv = qkv.transpose(0, 3, 2, 1, 4)
        q, k, v = qkv[:, :, 0], qkv[:, :, 1], qkv[:, :, 2]
        y = mx.fast.scaled_dot_product_attention(q, k, v,
                                                scale=self.head_width ** -0.5,
                                                mask="causal")
        return self.output(y.transpose(0, 2, 1, 3).reshape(batch, length, self.width))


class Block(nn.Module):
    def __init__(self, width: int, heads: int, expansion: int):
        super().__init__()
        self.norm1 = nn.LayerNorm(width)
        self.attention = CausalAttention(width, heads)
        self.norm2 = nn.LayerNorm(width)
        self.up = nn.Linear(width, expansion)
        self.down = nn.Linear(expansion, width)
        self.gelu = nn.GELU()

    def __call__(self, x):
        x = x + self.attention(self.norm1(x))
        return x + self.down(self.gelu(self.up(self.norm2(x))))


class KausenMindScratch(nn.Module):
    def __init__(self, width: int = 384, layers: int = 6, heads: int = 6,
                 expansion: int = 1536, max_sequence: int = 256,
                 vocab_size: int = VOCAB_SIZE):
        super().__init__()
        self.max_sequence = max_sequence
        self.vocab_size = vocab_size
        self.token_embedding = nn.Embedding(vocab_size, width)
        self.position_embedding = nn.Embedding(max_sequence, width)
        self.layers = [Block(width, heads, expansion) for _ in range(layers)]
        self.final_norm = nn.LayerNorm(width)
        self.lm_head = nn.Linear(width, vocab_size)

    def __call__(self, tokens):
        positions = mx.arange(tokens.shape[1])
        x = self.token_embedding(tokens) + self.position_embedding(positions)[None, :, :]
        for layer in self.layers:
            x = layer(x)
        return self.lm_head(self.final_norm(x))


def parameter_count(model: nn.Module) -> int:
    return sum(int(np.prod(value.shape)) for _, value in tree_flatten(model.parameters()))


def loss_fn(model: nn.Module, x, y):
    logits = model(x)
    vocab_size = getattr(model, "vocab_size", VOCAB_SIZE)
    return mx.mean(nn.losses.cross_entropy(logits.reshape(-1, vocab_size), y.reshape(-1)))


def evaluate(model: nn.Module, xs: np.ndarray, ys: np.ndarray, max_batches: int | None = None,
             batch_size: int = 2) -> float:
    if len(xs) == 0:
        raise ValueError("evaluation split has no full sequences")
    total_loss = 0.0
    total_windows = 0
    limit = len(xs) if max_batches is None else min(len(xs), max_batches * batch_size)
    for start in range(0, limit, batch_size):
        xb, yb = mx.array(xs[start:start + batch_size].astype(np.int32)), mx.array(ys[start:start + batch_size].astype(np.int32))
        batch_loss = loss_fn(model, xb, yb)
        mx.eval(batch_loss)
        windows = len(xb)
        total_loss += float(batch_loss.item()) * windows
        total_windows += windows
    return total_loss / total_windows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", required=True, help="Exact current Curator dataset digest")
    parser.add_argument("--steps", type=int, default=1200)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--sequence-length", type=int, default=256)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--resume-run-id", help="Continue a completed Kausen random-init run from this local checkpoint")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if len(args.dataset_id) != 64 or any(c not in "0123456789abcdef" for c in args.dataset_id):
        raise SystemExit("dataset-id must be a lowercase SHA-256 digest")
    if not 1 <= args.steps <= 5000 or args.batch_size not in (1, 2, 4) or args.sequence_length not in (128, 256):
        raise SystemExit("bounded run limits: steps 1..5000, batch size 1/2/4, sequence length 128/256")

    dataset_dir = DATA_ROOT / args.dataset_id
    manifest = read_json(dataset_dir / "manifest.json")
    if manifest.get("datasetId") != args.dataset_id or manifest.get("ready") is not True:
        raise SystemExit("dataset manifest is not ready or digest does not match")
    if manifest.get("modelQualityClaim") is not None or manifest.get("networkUpload") is not False:
        raise SystemExit("dataset manifest violates local training policy")
    if manifest.get("splitPolicy") != "stable-repository-hash; exact-content-deduplication":
        raise SystemExit("unsupported or untrusted dataset split policy")
    lineage = [json.loads(line) for line in (dataset_dir / "lineage.jsonl").read_text(encoding="utf-8").splitlines() if line]
    ok, reason = valid_training_authority(args.dataset_id, lineage)
    if not ok:
        raise SystemExit(reason)
    for split in ("train", "valid", "test"):
        expected = manifest.get("fileSha256", {}).get(split)
        actual = hashlib.sha256((dataset_dir / f"{split}.jsonl").read_bytes()).hexdigest()
        if not expected or actual != expected:
            raise SystemExit(f"{split} split digest mismatch")

    train_x, train_y, train_tokens = load_split(dataset_dir, "train", args.sequence_length)
    valid_x, valid_y, valid_tokens = load_split(dataset_dir, "valid", args.sequence_length)
    test_x, test_y, test_tokens = load_split(dataset_dir, "test", args.sequence_length)
    if min(len(train_x), len(valid_x), len(test_x)) == 0:
        raise SystemExit("train, validation and test splits must each contain a full sequence")

    random.seed(args.seed)
    np.random.seed(args.seed)
    mx.random.seed(args.seed)
    mx.set_memory_limit(2 * 1024**3)
    mx.set_cache_limit(512 * 1024**2)
    width, layers, heads, expansion = 384, 6, 6, 1536
    model = KausenMindScratch(width, layers, heads, expansion, args.sequence_length, VOCAB_SIZE)
    parent_report = None
    if args.resume_run_id:
        parent_dir = (RUNS_ROOT / args.resume_run_id).resolve()
        if parent_dir.parent != RUNS_ROOT.resolve():
            raise SystemExit("resume-run-id must identify a local Kausen scratch run")
        parent_report = read_json(parent_dir / "run.json")
        parent_cfg = parent_report.get("model", {})
        if (parent_report.get("status") != "completed-research-candidate"
                or parent_report.get("baseModel") is not None
                or parent_report.get("datasetId") != args.dataset_id
                or (parent_cfg.get("width"), parent_cfg.get("layers"), parent_cfg.get("heads"),
                    parent_cfg.get("mlpWidth"), parent_cfg.get("maxSequenceLength"))
                   != (width, layers, heads, expansion, args.sequence_length)):
            raise SystemExit("resume checkpoint is not a compatible scratch model for this dataset")
        model.load_weights(list(mx.load(str(parent_dir / "model.safetensors")).items()))
    previous_steps = (parent_report.get("training", {}).get("cumulativeSteps",
                      parent_report.get("training", {}).get("steps", 0)) if parent_report else 0)
    model.train()
    mx.eval(model.parameters())
    params = parameter_count(model)
    if not 10_000_000 <= params <= 30_000_000:
        raise SystemExit(f"model parameter count {params} is outside requested 10M-30M target")

    # Verify source inputs still match their curated manifest immediately before
    # creating any trained weights.
    ok, reason = valid_training_authority(args.dataset_id, lineage)
    if not ok:
        raise SystemExit(reason)

    run_id = f"mind-byte-gpt10m-{args.dataset_id[:12]}-s{args.seed}-{int(time.time())}"
    run_dir = RUNS_ROOT / run_id
    run_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
    report_path = run_dir / "run.json"
    report = {
        "schemaVersion": 1,
        "runId": run_id,
        "status": "running",
        "createdAt": utc_now(),
        "project": "Kausen Mind scratch research prototype",
        "initialization": (f"continued from random-init Kausen run {parent_report['runId']}"
                           if parent_report else "random weights; no pretrained model or tokenizer"),
        "model": {"architecture": "decoder-only causal Transformer", "parameterCount": params,
                  "width": width, "layers": layers, "heads": heads, "mlpWidth": expansion,
                  "vocabulary": "UTF-8 byte IDs plus BOS/EOS", "vocabularySize": model.vocab_size,
                  "maxSequenceLength": args.sequence_length, "seed": args.seed},
        "objective": "next-byte prediction on sanitized repository text",
        "datasetId": args.dataset_id,
        "datasetSplitPolicy": manifest["splitPolicy"],
        "datasetCounts": manifest["counts"],
        "sourceLineageRows": len(lineage),
        "tokenizedByteCounts": {"train": train_tokens, "valid": valid_tokens, "test": test_tokens},
        "trainWindows": len(train_x), "validWindows": len(valid_x), "testWindows": len(test_x),
        "training": {"steps": args.steps, "batchSize": args.batch_size,
                     "sequenceLength": args.sequence_length, "optimizer": "AdamW",
                     "learningRate": 3e-4, "networkUpload": False,
                     "cumulativeSteps": previous_steps + args.steps,
                     "samplingSeed": args.seed + previous_steps},
        "parentRunId": parent_report.get("runId") if parent_report else None,
        "rootRunId": (parent_report.get("rootRunId") or parent_report["runId"]
                      if parent_report else run_id),
        "baseModel": None,
        "externalTokenizer": None,
        "engineeringQualityVerified": False,
        "releaseStatus": "research-only",
        "history": [],
    }
    write_json(report_path, report)

    optimizer = optim.AdamW(learning_rate=3e-4, weight_decay=0.1)
    grad_fn = nn.value_and_grad(model, loss_fn)
    rng = np.random.default_rng(args.seed + previous_steps)
    started = time.monotonic()
    report["initialValidationLoss"] = evaluate(model, valid_x, valid_y, max_batches=64, batch_size=args.batch_size)
    write_json(report_path, report)
    try:
        for step in range(1, args.steps + 1):
            if step % 50 == 1:
                ok, reason = valid_training_authority(args.dataset_id, lineage)
                if not ok:
                    raise PermissionError(reason)
            indices = rng.integers(0, len(train_x), size=args.batch_size)
            xb = mx.array(train_x[indices].astype(np.int32))
            yb = mx.array(train_y[indices].astype(np.int32))
            loss, grads = grad_fn(model, xb, yb)
            optimizer.update(model, grads)
            mx.eval(loss, model.parameters(), optimizer.state)
            if step == 1 or step % 100 == 0 or step == args.steps:
                current_loss = float(loss.item())
                validation_loss = evaluate(model, valid_x, valid_y, max_batches=64, batch_size=args.batch_size)
                report["history"].append({"step": step, "trainLoss": current_loss,
                                          "validationLoss": validation_loss,
                                          "elapsedSeconds": round(time.monotonic() - started, 2)})
                report["status"] = "training"
                write_json(report_path, report)
                print(json.dumps({"step": step, "steps": args.steps,
                                  "trainLoss": round(current_loss, 5),
                                  "validationLoss": round(validation_loss, 5)}, sort_keys=True), flush=True)

        ok, reason = valid_training_authority(args.dataset_id, lineage)
        if not ok:
            raise PermissionError(reason)
        report["finalTestLoss"] = evaluate(model, test_x, test_y, max_batches=None, batch_size=8)
        report["testEvaluationWindows"] = len(test_x)
        report["testEvaluationCoverage"] = "entire test split"
        report["status"] = "completed-research-candidate"
        report["completedAt"] = utc_now()
        report["elapsedSeconds"] = round(time.monotonic() - started, 2)
        weights_path = run_dir / "model.safetensors"
        mx.save_safetensors(str(weights_path), dict(tree_flatten(model.parameters())))
        os.chmod(weights_path, 0o600)
        report["weightsSha256"] = hashlib.sha256(weights_path.read_bytes()).hexdigest()
        report["weightBytes"] = weights_path.stat().st_size
        report["testPerplexity"] = math.exp(min(report["finalTestLoss"], 50))
        write_json(report_path, report)
        print(json.dumps({"status": report["status"], "runId": run_id,
                          "parameterCount": params, "testLoss": round(report["finalTestLoss"], 5),
                          "weightsSha256": report["weightsSha256"], "artifactDirectory": str(run_dir)}, sort_keys=True), flush=True)
    except BaseException as error:
        report["status"] = "failed"
        report["errorType"] = type(error).__name__
        report["error"] = str(error)[:300]
        report["failedAt"] = utc_now()
        write_json(report_path, report)
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
