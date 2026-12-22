#!/usr/bin/env python3
"""Run a bounded, local-only Kausen Mind BPE code-completion experiment.

The tokenizer is learned only from the current authorized training split. The
model starts from random weights. Validation selects checkpoints; the
repository-held-out test split is evaluated once at the end. No source text is
written to the report or sent over the network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import time
from datetime import datetime, timezone

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np
from mlx.utils import tree_flatten
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

from train_mind_from_scratch import (
    KausenMindScratch, LOCAL, RUNS_ROOT, parameter_count, read_json,
    valid_training_authority, write_json,
)


PROJECT = Path(__file__).resolve().parents[3]
DATA_ROOT = LOCAL / "learning" / "datasets"
CODE_EXTENSIONS = {
    ".c", ".cc", ".cpp", ".cs", ".go", ".h", ".hpp", ".java", ".js",
    ".jsx", ".kt", ".mjs", ".php", ".py", ".pyi", ".rb", ".rs", ".sh",
    ".sql", ".swift", ".ts", ".tsx",
}
UNK, BOS, EOS = "<|unk|>", "<|bos|>", "<|eos|>"
TASK, PREFIX, COMPLETION = "<|task_code_completion|>", "<|prefix|>", "<|completion|>"
SPECIAL = [UNK, BOS, EOS, TASK, PREFIX, COMPLETION]
SEQUENCE_LENGTH = 256
WIDTH, LAYERS, HEADS, MLP_WIDTH = 384, 6, 6, 1536


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def dataset_records(dataset_id: str) -> tuple[dict, dict[str, list[tuple[str, list[int]]]], list[dict]]:
    dataset = DATA_ROOT / dataset_id
    manifest = read_json(dataset / "manifest.json")
    if (manifest.get("datasetId") != dataset_id or manifest.get("ready") is not True
            or manifest.get("networkUpload") is not False
            or manifest.get("splitPolicy") != "stable-repository-hash; exact-content-deduplication"):
        raise SystemExit("current dataset manifest is not ready for local research training")
    for split in ("train", "valid", "test"):
        actual = hashlib.sha256((dataset / f"{split}.jsonl").read_bytes()).hexdigest()
        if actual != manifest.get("fileSha256", {}).get(split):
            raise SystemExit(f"{split} split digest mismatch")
    lineage = [json.loads(line) for line in (dataset / "lineage.jsonl").read_text().splitlines() if line]
    ok, reason = valid_training_authority(dataset_id, lineage)
    if not ok:
        raise SystemExit(reason)
    paths = {row["rowId"]: row.get("path", "") for row in lineage}
    records: dict[str, list[tuple[str, list[int]]]] = {}
    for split in ("train", "valid", "test"):
        values = []
        for line in (dataset / f"{split}.jsonl").read_text(encoding="utf-8").splitlines():
            if not line:
                continue
            text = json.loads(line).get("text")
            if not isinstance(text, str):
                continue
            row_id = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if Path(paths.get(row_id, "unknown")).suffix.lower() in CODE_EXTENSIONS:
                values.append((row_id, text))
        records[split] = values
    if min(len(records[split]) for split in records) < 8:
        raise SystemExit("code-only train/validation/test splits need at least 8 records each")
    return manifest, records, lineage


def build_tokenizer(train_texts: list[str], path: Path, vocab_size: int) -> Tokenizer:
    # ByteLevel guarantees complete UTF-8 byte coverage; BPE merges are learned
    # exclusively from the authorized code training split.
    tokenizer = Tokenizer(models.BPE(unk_token=UNK))
    tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tokenizer.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size, min_frequency=2, special_tokens=SPECIAL,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False,
    )
    tokenizer.train_from_iterator(train_texts, trainer=trainer)
    tokenizer.save(str(path))
    os.chmod(path, 0o600)
    return tokenizer


def encode_records(rows: list[tuple[str, str]], tokenizer: Tokenizer) -> list[tuple[str, list[int], str]]:
    result = []
    for row_id, text in rows:
        ids = tokenizer.encode(text, add_special_tokens=False).ids
        if len(ids) >= 8:
            result.append((row_id, ids, text))
    return result


def completion_example(ids: list[int], tokenizer: Tokenizer, rng: random.Random,
                       seq_len: int, fixed: bool = False):
    if len(ids) < 8:
        return None
    cut_high = min(96, max(8, len(ids) // 2))
    cut_low = min(8, cut_high)
    cut = min(cut_high, max(1, len(ids) // 2)) if fixed else rng.randint(cut_low, cut_high)
    cut = min(cut, len(ids) - 1)
    prompt = [tokenizer.token_to_id(BOS), tokenizer.token_to_id(TASK),
              tokenizer.token_to_id(PREFIX), *ids[:cut], tokenizer.token_to_id(COMPLETION)]
    capacity = seq_len - len(prompt) - 1
    target = ids[cut:cut + min(96, max(1, capacity))]
    if not target or capacity < 1:
        return None
    target_bytes = len(tokenizer.decode(target, skip_special_tokens=True).encode("utf-8"))
    return {"prompt": prompt, "target": target, "targetBytes": target_bytes, "cut": cut}


def batch_examples(codes, tokenizer: Tokenizer, rng: random.Random, batch: int):
    xs = np.full((batch, SEQUENCE_LENGTH), tokenizer.token_to_id(EOS), dtype=np.int32)
    ys = np.full_like(xs, tokenizer.token_to_id(EOS))
    masks = np.zeros((batch, SEQUENCE_LENGTH), dtype=np.float32)
    for row in range(batch):
        _, ids, _ = codes[rng.randrange(len(codes))]
        example = completion_example(ids, tokenizer, rng, SEQUENCE_LENGTH)
        if example is None:
            continue
        seq = example["prompt"] + example["target"]
        x, y = seq[:-1], seq[1:]
        n = min(len(x), SEQUENCE_LENGTH)
        xs[row, :n], ys[row, :n] = x[:n], y[:n]
        first_target = len(example["prompt"]) - 1
        masks[row, first_target:n] = 1.0
    return mx.array(xs), mx.array(ys), mx.array(masks)


def completion_loss(model, x, y, mask):
    logits = model(x)
    losses = nn.losses.cross_entropy(
        logits.reshape(-1, model.vocab_size), y.reshape(-1), reduction="none"
    ).reshape(y.shape)
    return mx.sum(losses * mask) / mx.maximum(mx.sum(mask), 1.0)


def benchmark_examples(codes, tokenizer: Tokenizer):
    result = []
    rng = random.Random(491)
    for row_id, ids, text in codes:
        ex = completion_example(ids, tokenizer, rng, SEQUENCE_LENGTH, fixed=True)
        if ex:
            ex.update({"rowId": row_id, "prefixText": tokenizer.decode(ids[:ex["cut"]]),
                       "targetText": tokenizer.decode(ex["target"]), "sourceText": text})
            result.append(ex)
    return result


def evaluate(model, examples, tokenizer: Tokenizer, batch_size: int = 4):
    total_nll = total_tokens = total_bytes = correct = 0.0
    model.eval()
    for start in range(0, len(examples), batch_size):
        subset = examples[start:start + batch_size]
        xs = np.full((len(subset), SEQUENCE_LENGTH), tokenizer.token_to_id(EOS), dtype=np.int32)
        ys = np.full_like(xs, tokenizer.token_to_id(EOS))
        masks = np.zeros((len(subset), SEQUENCE_LENGTH), dtype=np.float32)
        byte_counts = []
        for row, ex in enumerate(subset):
            seq = ex["prompt"] + ex["target"]
            x, y = seq[:-1], seq[1:]
            n = min(len(x), SEQUENCE_LENGTH)
            xs[row, :n], ys[row, :n] = x[:n], y[:n]
            masks[row, len(ex["prompt"]) - 1:n] = 1.0
            byte_counts.append(ex["targetBytes"])
        x, y, mask = mx.array(xs), mx.array(ys), mx.array(masks)
        logits = model(x)
        losses = nn.losses.cross_entropy(
            logits.reshape(-1, model.vocab_size), y.reshape(-1), reduction="none"
        ).reshape(y.shape)
        nll = mx.sum(losses * mask)
        top = mx.sum(mx.logical_and(mx.argmax(logits, axis=-1) == y, mask > 0))
        mx.eval(nll, top)
        tokens = float(mask.sum())
        total_nll += float(nll.item())
        correct += float(top.item())
        total_tokens += tokens
        total_bytes += sum(byte_counts)
    model.train()
    return {"records": len(examples), "targetTokens": int(total_tokens),
            "targetBytes": int(total_bytes), "nllPerToken": total_nll / max(1, total_tokens),
            "nllPerByte": total_nll / max(1, total_bytes),
            "top1TokenAccuracy": correct / max(1, total_tokens)}


def generate(model, prompt: list[int], tokenizer: Tokenizer, max_tokens: int) -> list[int]:
    ids = list(prompt)
    blocked = {tokenizer.token_to_id(x) for x in (BOS, TASK, PREFIX, COMPLETION, UNK)}
    eos = tokenizer.token_to_id(EOS)
    model.eval()
    for _ in range(max_tokens):
        x = mx.array([ids[-SEQUENCE_LENGTH:]], dtype=mx.int32)
        logits = model(x)
        mx.eval(logits)
        token = int(mx.argmax(logits[0, -1]).item())
        if token == eos or token in blocked:
            break
        ids.append(token)
    model.train()
    return ids[len(prompt):]


def save_weights(model, path: Path):
    mx.save_safetensors(str(path), dict(tree_flatten(model.parameters())))
    os.chmod(path, 0o600)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def train_overlap_metrics(train_codes, test_codes, tokenizer, model, examples, generation_cases):
    # Sampled 32-byte shingles are a cheap copying diagnostic, not proof of
    # training-set membership or copyright infringement.
    train_shingles = set()
    train_hashes = set()
    for row_id, _, text in train_codes:
        encoded = text.encode("utf-8")
        train_hashes.add(hashlib.sha256(encoded).hexdigest())
        train_shingles.update(encoded[i:i + 32] for i in range(0, max(0, len(encoded) - 31), 16))
    test_hashes = [hashlib.sha256(text.encode("utf-8")).hexdigest() for _, _, text in test_codes]
    target_windows = generated_windows = target_total = generated_total = 0
    for ex in examples:
        b = ex["targetText"].encode("utf-8")
        windows = [b[i:i + 32] for i in range(0, max(0, len(b) - 31), 16)]
        target_total += len(windows)
        target_windows += sum(w in train_shingles for w in windows)
    matches = exact = cases = 0
    selected = sorted(generation_cases, key=lambda x: x["rowId"])[:16]
    for ex in selected:
        generated = generate(model, ex["prompt"], tokenizer, 24)
        text = tokenizer.decode(generated, skip_special_tokens=True).encode("utf-8")
        expected_ids = ex["target"][:24]
        exact += int(len(generated) == len(expected_ids) and generated == expected_ids)
        windows = [text[i:i + 32] for i in range(0, max(0, len(text) - 31), 16)]
        generated_total += len(windows)
        matches += sum(w in train_shingles for w in windows)
        cases += 1
    return {
        "trainTestExactRecordMatches": len(set(test_hashes) & train_hashes),
        "testTarget32ByteWindowOverlapRate": target_windows / max(1, target_total),
        "generated32ByteWindowTrainOverlapRate": matches / max(1, generated_total),
        "generatedCases": cases,
        "generatedExact24TokenMatchRate": exact / max(1, cases),
        "interpretation": "heuristic overlap diagnostics; not a formal memorization or rights test",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--steps-per-round", type=int, default=500)
    parser.add_argument("--vocab-size", type=int, default=1024)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if (len(args.dataset_id) != 64 or any(c not in "0123456789abcdef" for c in args.dataset_id)
            or not 1 <= args.rounds <= 3 or not 100 <= args.steps_per_round <= 1200
            or not 512 <= args.vocab_size <= 2048 or args.batch_size not in (1, 2)):
        raise SystemExit("bounded limits: rounds 1..3; steps/round 100..1200; vocab 512..2048; batch 1/2")
    config = read_json(LOCAL / "learning" / "automation.json")
    if config.get("enabled") is not True or config.get("scratchTrainingEnabled") is not True:
        raise SystemExit("current local policy does not authorize scratch training")
    if config.get("trainingMode") != "from-scratch-only":
        raise SystemExit("scratch loop requires trainingMode=from-scratch-only")

    manifest, raw, lineage = dataset_records(args.dataset_id)
    rng = random.Random(args.seed)
    run_id = f"mind-bpe-code-completion-{args.dataset_id[:12]}-s{args.seed}-{int(time.time())}"
    run_dir = RUNS_ROOT / run_id
    run_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
    tokenizer = build_tokenizer([text for _, text in raw["train"]], run_dir / "tokenizer.json", args.vocab_size)
    tokenizer_id = hashlib.sha256((run_dir / "tokenizer.json").read_bytes()).hexdigest()
    codes = {split: encode_records(raw[split], tokenizer) for split in raw}
    validation = benchmark_examples(codes["valid"], tokenizer)
    test = benchmark_examples(codes["test"], tokenizer)
    if min(len(codes["train"]), len(validation), len(test)) < 8:
        raise SystemExit("not enough code completion examples after tokenization")
    ok, reason = valid_training_authority(args.dataset_id, lineage)
    if not ok:
        raise SystemExit(reason)

    random.seed(args.seed)
    np.random.seed(args.seed)
    mx.random.seed(args.seed)
    mx.set_memory_limit(2 * 1024**3)
    mx.set_cache_limit(512 * 1024**2)
    vocab = tokenizer.get_vocab_size(with_added_tokens=True)
    model = KausenMindScratch(WIDTH, LAYERS, HEADS, MLP_WIDTH, SEQUENCE_LENGTH, vocab)
    mx.eval(model.parameters())
    params = parameter_count(model)
    if not 10_000_000 <= params <= 30_000_000:
        raise SystemExit(f"model has {params} parameters; expected 10M..30M")
    train_texts = [text for _, text in raw["train"]]
    report = {
        "schemaVersion": 1, "runId": run_id, "status": "running", "createdAt": now(),
        "project": "Kausen Mind from-scratch BPE code-completion experiment",
        "initialization": "random weights; BPE tokenizer learned from training split only",
        "baseModel": None, "externalTokenizer": None, "datasetId": args.dataset_id,
        "datasetSplitPolicy": manifest["splitPolicy"], "networkUpload": False,
        "sourceLineageRows": len(lineage), "rightsAndHoldChecks": "validated before run and every 50 steps",
        "codeRecords": {split: len(codes[split]) for split in codes},
        "model": {"architecture": "decoder-only causal Transformer", "parameterCount": params,
                  "width": WIDTH, "layers": LAYERS, "heads": HEADS, "mlpWidth": MLP_WIDTH,
                  "vocabulary": "locally learned byte-level BPE plus task markers",
                  "vocabularySize": vocab, "tokenizerSha256": tokenizer_id,
                  "maxSequenceLength": SEQUENCE_LENGTH},
        "objective": "masked causal code completion; loss only on suffix tokens",
        "training": {"roundsMaximum": args.rounds, "stepsPerRound": args.steps_per_round,
                     "batchSize": args.batch_size, "learningRate": 2e-4,
                     "optimizer": "AdamW; optimizer state resets each round",
                     "automaticPromotion": False},
        "validation": [], "engineeringQualityVerified": False,
        "releaseStatus": "research-only; completion benchmark is not executable correctness",
    }
    write_json(run_dir / "run.json", report)
    best_path = run_dir / "best.safetensors"
    best_sha = save_weights(model, best_path)
    best_val = evaluate(model, validation, tokenizer)
    report["initialValidation"] = best_val
    report["bestWeightsSha256"] = best_sha
    write_json(run_dir / "run.json", report)
    print(json.dumps({"event": "baseline", "validation": best_val}, sort_keys=True), flush=True)

    for round_index in range(1, args.rounds + 1):
        model.train()
        optimizer = optim.AdamW(learning_rate=2e-4, weight_decay=0.1)
        grad_fn = nn.value_and_grad(model, completion_loss)
        round_rng = random.Random(args.seed + round_index * 100003)
        start_loss = best_val["nllPerByte"]
        for step in range(1, args.steps_per_round + 1):
            if step % 50 == 1:
                ok, reason = valid_training_authority(args.dataset_id, lineage)
                if not ok:
                    raise SystemExit(reason)
            x, y, mask = batch_examples(codes["train"], tokenizer, round_rng, args.batch_size)
            loss, grads = grad_fn(model, x, y, mask)
            optimizer.update(model, grads)
            mx.eval(loss, model.parameters(), optimizer.state)
            if step % 100 == 0 or step == args.steps_per_round:
                val = evaluate(model, validation, tokenizer)
                report["validation"].append({"round": round_index, "step": step, **val})
                if val["nllPerByte"] < best_val["nllPerByte"]:
                    best_val = val
                    best_sha = save_weights(model, best_path)
                    report["bestWeightsSha256"] = best_sha
                    report["bestValidation"] = best_val
                report["status"] = "training"
                write_json(run_dir / "run.json", report)
                print(json.dumps({"event": "validation", "round": round_index,
                                  "step": step, "validation": val}, sort_keys=True), flush=True)
        if best_val["nllPerByte"] >= start_loss - 0.002:
            report["earlyStopReason"] = "validation did not improve by the minimum 0.002 nats per byte"
            break
        model.load_weights(list(mx.load(str(best_path)).items()))

    model.load_weights(list(mx.load(str(best_path)).items()))
    ok, reason = valid_training_authority(args.dataset_id, lineage)
    if not ok:
        raise SystemExit(reason)
    test_result = evaluate(model, test, tokenizer)
    # Memorization diagnostics use training code only and emit aggregate counts.
    generation = [ex for ex in test if len(ex["target"]) >= 24]
    diagnostics = train_overlap_metrics(codes["train"], codes["test"], tokenizer,
                                        model, test, generation)
    report.update({"status": "completed-research-candidate", "completedAt": now(),
                   "bestValidation": best_val, "heldoutCodeCompletion": test_result,
                   "memorizationDiagnostics": diagnostics,
                   "tokenizerTrainingRecords": len(train_texts),
                   "totalSteps": sum(x["step"] for x in report["validation"] if x["step"] == args.steps_per_round),
                   "weightsSha256": best_sha,
                   "weightBytes": best_path.stat().st_size,
                   "engineeringQualityVerified": False, "releaseStatus": "research-only"})
    write_json(run_dir / "run.json", report)
    print(json.dumps({"event": "complete", "runId": run_id, "parameterCount": params,
                      "vocabularySize": vocab, "test": test_result,
                      "memorization": diagnostics, "runDirectory": str(run_dir)}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
