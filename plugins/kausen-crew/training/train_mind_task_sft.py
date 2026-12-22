#!/usr/bin/env python3
"""Train a from-scratch Kausen Mind task model from reviewed local examples.

The trainer accepts only a prepared kausen.mind.task-dataset.v1 dataset. It
fits its tokenizer on train examples, masks loss to the answer, checkpoints
weights and AdamW state, and rechecks local rights/evidence before each save.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import tempfile
import time
from datetime import datetime, timezone

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np
from mlx.utils import tree_flatten, tree_unflatten
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

from mind_task_data import (LOCAL, TASK_DATASETS, canonical, digest_bytes,
                            eligible_example, current_policies, load_events,
                            repo_split, validate_current_permissions)
from train_mind_from_scratch import KausenMindScratch, parameter_count

RUNS_ROOT = LOCAL / "learning" / "mind-task-runs"
UNK, BOS, EOS = "<|unk|>", "<|bos|>", "<|eos|>"
TASK, ANSWER = "<|task_finding_review|>", "<|answer|>"
SPECIAL = [UNK, BOS, EOS, TASK, ANSWER]
WIDTH, LAYERS, HEADS, MLP_WIDTH = 384, 6, 6, 1536
RUN_ID = re.compile(r"^mind-sft-[a-z0-9][a-z0-9-]{0,80}$")


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8") as stream:
        os.chmod(temp, 0o600)
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)
    os.chmod(path, 0o600)


def load_task_dataset(dataset_id: str) -> tuple[dict, dict[str, list[dict]], list[dict]]:
    require_local_task_training_policy()
    if not re.fullmatch(r"[0-9a-f]{64}", dataset_id):
        raise ValueError("dataset-id must be a lowercase SHA-256 digest")
    folder = TASK_DATASETS / dataset_id
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("task dataset directory is missing or unsafe")
    manifest = read_json(folder / "manifest.json")
    if (manifest.get("schema") != "kausen.mind.task-dataset.v1"
            or manifest.get("datasetId") != dataset_id
            or manifest.get("destination") != "local-only"
            or manifest.get("networkUpload") is not False
            or manifest.get("splitPolicy") != "sha256-repository-bucket-v1"):
        raise ValueError("task dataset manifest is invalid")
    manifest_body = {key: value for key, value in manifest.items() if key != "datasetId"}
    if digest_bytes(canonical(manifest_body).encode()) != dataset_id:
        raise ValueError("task dataset manifest digest mismatch")
    splits = {}
    for split in ("train", "valid", "test"):
        split_path = folder / f"{split}.jsonl"
        if split_path.is_symlink() or not split_path.is_file():
            raise ValueError(f"{split} task split is missing or unsafe")
        data = split_path.read_bytes()
        if digest_bytes(data) != manifest.get("fileSha256", {}).get(split):
            raise ValueError(f"{split} task split digest mismatch")
        splits[split] = [json.loads(line) for line in data.decode("utf-8").splitlines() if line]
    lineage_path = folder / "lineage.jsonl"
    if lineage_path.is_symlink() or not lineage_path.is_file():
        raise ValueError("task dataset lineage is missing or unsafe")
    lineage_bytes = lineage_path.read_bytes()
    if digest_bytes(lineage_bytes) != manifest.get("lineageSha256"):
        raise ValueError("task dataset lineage digest mismatch")
    lineage = [json.loads(line) for line in lineage_bytes.decode("utf-8").splitlines() if line]
    if len(lineage) != manifest.get("recordCount"):
        raise ValueError("task dataset lineage count mismatch")
    by_id = {row.get("exampleId"): row for row in lineage}
    if len(by_id) != len(lineage):
        raise ValueError("duplicate task lineage IDs")
    policies, excluded = current_policies()
    events = load_events()
    seen_repos: dict[str, str] = {}
    seen_examples = set()
    for split, records in splits.items():
        if len(records) != manifest.get("counts", {}).get(split):
            raise ValueError(f"{split} task record count mismatch")
        for record in records:
            item = by_id.get(record.get("exampleId"))
            if not item or item.get("repoId") != record.get("repoId"):
                raise ValueError("task record has no matching provenance")
            prior = seen_repos.setdefault(record["repoId"], split)
            if prior != split:
                raise ValueError("repository leakage across task dataset splits")
            if repo_split(record["repoId"]) != split:
                raise ValueError("task record is not in its deterministic repository split")
            if record["exampleId"] in seen_examples:
                raise ValueError("duplicate task examples across splits")
            seen_examples.add(record["exampleId"])
            raw = {"schema": "kausen.mind.task-example.v1", "repoId": item["repoId"],
                   "policyVersion": item["policyVersion"], "baseSha": item["baseSha"],
                   "headSha": item["headSha"], "taskType": record["taskType"],
                   "prompt": record["prompt"], "sourceRefs": item["sourceRefs"],
                   "proofId": item["proofId"], "adjudicationEventId": item["adjudicationEventId"]}
            checked, checked_lineage = eligible_example(raw, policies, excluded, events,
                                                         datetime.now(timezone.utc).timestamp())
            if checked != record or checked_lineage != item:
                raise ValueError("task example, evidence, or current permission changed")
            if digest_bytes(record["prompt"].encode()) != item.get("promptSha256"):
                raise ValueError("task prompt digest mismatch")
            if digest_bytes(record["target"].encode()) != item.get("targetSha256"):
                raise ValueError("task target digest mismatch")
    actual_repo_counts = {split: len({row["repoId"] for row in records})
                          for split, records in splits.items()}
    if (seen_examples != set(by_id) or len(seen_examples) != manifest.get("recordCount")
            or actual_repo_counts != manifest.get("repositoryGroupCounts")):
        raise ValueError("task dataset counts or repository split manifest mismatch")
    return manifest, splits, lineage


def fit_tokenizer(records: list[dict], path: Path, vocab_size: int) -> Tokenizer:
    tokenizer = Tokenizer(models.BPE(unk_token=UNK))
    tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tokenizer.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size, min_frequency=2, special_tokens=SPECIAL,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False,
    )
    tokenizer.train_from_iterator(
        (value for row in records for value in (row["prompt"], row["target"])), trainer
    )
    tokenizer.save(str(path))
    os.chmod(path, 0o600)
    return tokenizer


def encode_record(row: dict, tokenizer: Tokenizer, seq_len: int) -> dict:
    prompt = [tokenizer.token_to_id(BOS), tokenizer.token_to_id(TASK),
              *tokenizer.encode(row["prompt"], add_special_tokens=False).ids,
              tokenizer.token_to_id(ANSWER)]
    target = [*tokenizer.encode(row["target"], add_special_tokens=False).ids,
              tokenizer.token_to_id(EOS)]
    if len(target) > seq_len // 2:
        raise ValueError("task answer exceeds half the model context; curate shorter examples")
    prompt = prompt[-(seq_len - len(target)):]
    if len(prompt) < 3:
        raise ValueError("task prompt leaves no answer context")
    return {"ids": prompt + target, "targetStart": len(prompt) - 1,
            "targetLength": len(target), "exampleId": row["exampleId"]}


def batch(records: list[dict], rng: np.random.Generator, batch_size: int,
          seq_len: int, pad: int):
    x = np.full((batch_size, seq_len), pad, dtype=np.int32)
    y = np.full_like(x, pad)
    mask = np.zeros((batch_size, seq_len), dtype=np.float32)
    for row_index in range(batch_size):
        selected = records[int(rng.integers(0, len(records)))]
        seq = selected["ids"]
        n = min(seq_len, len(seq) - 1)
        x[row_index, :n] = seq[:n]
        y[row_index, :n] = seq[1:n + 1]
        first = selected["targetStart"]
        mask[row_index, first:n] = 1.0
    return mx.array(x), mx.array(y), mx.array(mask)


def sft_loss(model, x, y, mask):
    logits = model(x)
    losses = nn.losses.cross_entropy(
        logits.reshape(-1, model.vocab_size), y.reshape(-1), reduction="none"
    ).reshape(y.shape)
    return mx.sum(losses * mask) / mx.maximum(mx.sum(mask), 1.0)


def evaluate(model, records: list[dict], batch_size: int, seq_len: int) -> dict:
    model.eval()
    total_loss = total_correct = total_tokens = 0.0
    pad = records[0]["ids"][-1]
    for start in range(0, len(records), batch_size):
        chunk = records[start:start + batch_size]
        x = np.full((len(chunk), seq_len), pad, dtype=np.int32)
        y = np.full_like(x, pad)
        mask = np.zeros((len(chunk), seq_len), dtype=np.float32)
        for index, record in enumerate(chunk):
            seq = record["ids"]
            n = min(seq_len, len(seq) - 1)
            x[index, :n] = seq[:n]
            y[index, :n] = seq[1:n + 1]
            mask[index, record["targetStart"]:n] = 1.0
        xa, ya, ma = mx.array(x), mx.array(y), mx.array(mask)
        logits = model(xa)
        losses = nn.losses.cross_entropy(
            logits.reshape(-1, model.vocab_size), ya.reshape(-1), reduction="none"
        ).reshape(ya.shape)
        loss = mx.sum(losses * ma)
        correct = mx.sum(mx.logical_and(mx.argmax(logits, axis=-1) == ya, ma > 0))
        mx.eval(loss, correct)
        total_loss += float(loss.item())
        total_correct += float(correct.item())
        total_tokens += float(ma.sum())
    model.train()
    return {"records": len(records), "answerTokens": int(total_tokens),
            "nllPerAnswerToken": total_loss / max(1, total_tokens),
            "top1AnswerTokenAccuracy": total_correct / max(1, total_tokens)}


def save_tree(path: Path, tree: dict) -> list[str]:
    flat = tree_flatten(tree)
    names = [f"tensor_{index:05d}" for index in range(len(flat))]
    values = {name: value for name, (_, value) in zip(names, flat)}
    temp = path.with_suffix(path.suffix + ".tmp")
    mx.save_safetensors(str(temp), values)
    os.chmod(temp, 0o600)
    os.replace(temp, path)
    return [key for key, _ in flat]


def load_tree(path: Path, keys: list[str]):
    values = mx.load(str(path))
    if set(values) != {f"tensor_{index:05d}" for index in range(len(keys))}:
        raise ValueError("optimizer checkpoint tensor set mismatch")
    return tree_unflatten([(key, values[f"tensor_{index:05d}"])
                           for index, key in enumerate(keys)])


def replace_leaves(current, saved):
    if isinstance(current, dict) and isinstance(saved, dict):
        if current.keys() != saved.keys():
            raise ValueError("optimizer state structure changed")
        for key in current:
            current[key] = replace_leaves(current[key], saved[key])
        return current
    if isinstance(current, list) and isinstance(saved, list):
        if len(current) != len(saved):
            raise ValueError("optimizer state list changed")
        return [replace_leaves(a, b) for a, b in zip(current, saved)]
    return saved


def save_checkpoint(run_dir: Path, step: int, model, optimizer, rng,
                    best_metric: float, stale_evals: int) -> tuple[str, dict]:
    checkpoints = run_dir / "checkpoints"
    checkpoints.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder = f"step-{step:08d}-{time.time_ns()}"
    final = checkpoints / folder
    temp = Path(tempfile.mkdtemp(prefix=".checkpoint-", dir=checkpoints))
    os.chmod(temp, 0o700)
    try:
        weights_path = temp / "model.safetensors"
        mx.save_safetensors(str(weights_path), dict(tree_flatten(model.parameters())))
        os.chmod(weights_path, 0o600)
        state_path = temp / "optimizer.safetensors"
        keys = save_tree(state_path, optimizer.state)
        state = {"globalStep": step, "optimizerKeys": keys,
                 "rngState": rng.bit_generator.state,
                 "bestValidationNll": best_metric, "staleEvaluations": stale_evals,
                 "weightsSha256": digest_bytes(weights_path.read_bytes()),
                 "optimizerSha256": digest_bytes(state_path.read_bytes())}
        atomic_json(temp / "state.json", state)
        os.replace(temp, final)
        return folder, state
    finally:
        if temp.exists():
            shutil.rmtree(temp)


def learning_rate_schedule(total_steps: int, base: float):
    warmup = max(1, int(total_steps * 0.05))
    def schedule(step):
        step_f = step.astype(mx.float32)
        warm = mx.minimum((step_f + 1.0) / warmup, 1.0)
        progress = mx.clip((step_f - warmup) / max(1, total_steps - warmup), 0.0, 1.0)
        cosine = 0.5 * (1.0 + mx.cos(math.pi * progress))
        return mx.where(step_f < warmup, base * warm, base * (0.1 + 0.9 * cosine))
    return schedule


def check_policy(lineage: list[dict]) -> None:
    # Full proof/event/hash validation runs at dataset load. This cheap repeated
    # check stops promptly when consent, rights, task policy, or exclusions change.
    validate_current_permissions(lineage)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--resume-run-id")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--eval-interval", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--vocab-size", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--patience", type=int, default=4)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if (not 100 <= args.steps <= 10_000 or not 25 <= args.eval_interval <= 500
            or args.batch_size not in (1, 2) or not 512 <= args.vocab_size <= 2048
            or not 2 <= args.patience <= 12):
        raise SystemExit("bounded limits: steps 100..10000; eval interval 25..500; batch 1/2; vocab 512..2048; patience 2..12")
    manifest, raw, lineage = load_task_dataset(args.dataset_id)
    random.seed(args.seed)
    np.random.seed(args.seed)
    mx.random.seed(args.seed)
    mx.set_memory_limit(2 * 1024**3)
    mx.set_cache_limit(512 * 1024**2)
    sequence_length = 256
    run_id = args.resume_run_id or f"mind-sft-{args.dataset_id[:12]}-s{args.seed}-{int(time.time())}"
    if not RUN_ID.fullmatch(run_id):
        raise SystemExit("run-id has invalid characters")
    run_dir = RUNS_ROOT / run_id
    resuming = args.resume_run_id is not None
    if resuming:
        if run_dir.is_symlink() or not run_dir.is_dir():
            raise SystemExit("resume run does not exist or is unsafe")
        report = read_json(run_dir / "run.json")
        if (report.get("schema") != "kausen.mind.task-sft-run.v1"
                or report.get("datasetId") != args.dataset_id
                or report.get("initialization") != "random weights; no pretrained model or tokenizer"
                or report.get("model", {}).get("sequenceLength") != sequence_length
                or report.get("model", {}).get("vocabularySizeRequested") != args.vocab_size
                or report.get("training", {}).get("batchSize") != args.batch_size
                or report.get("training", {}).get("seed") != args.seed
                or report.get("training", {}).get("maxSteps") != args.steps
                or report.get("training", {}).get("evalInterval") != args.eval_interval
                or report.get("training", {}).get("patience") != args.patience):
            raise SystemExit("resume run does not match dataset and from-scratch model configuration")
        if report.get("status") not in ("running", "interrupted"):
            raise SystemExit("only an incomplete task-training run can be resumed")
    else:
        run_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
        report = {"schema": "kausen.mind.task-sft-run.v1", "runId": run_id,
                  "status": "running", "createdAt": now(), "completedAt": None,
                  "initialization": "random weights; no pretrained model or tokenizer",
                  "baseModel": None, "externalTokenizer": None, "datasetId": args.dataset_id,
                  "datasetSplitPolicy": manifest["splitPolicy"], "networkUpload": False,
                  "taskType": "verified finding review", "lineageRows": len(lineage),
                  "model": {"architecture": "decoder-only causal Transformer",
                            "width": WIDTH, "layers": LAYERS, "heads": HEADS,
                            "mlpWidth": MLP_WIDTH, "sequenceLength": sequence_length,
                            "vocabularySizeRequested": args.vocab_size},
                  "objective": "supervised task-to-answer generation; answer-token loss only",
                  "training": {"batchSize": args.batch_size, "seed": args.seed,
                               "maxSteps": args.steps, "evalInterval": args.eval_interval,
                               "patience": args.patience,
                               "learningRate": 0.0002, "schedule": "5% warmup then cosine to 10% floor",
                               "optimizer": "AdamW with resumable moment state",
                               "automaticPromotion": False},
                  "validationHistory": [], "engineeringQualityVerified": False,
                  "releaseStatus": "research-only; frozen benchmark required"}
    tokenizer_path = run_dir / "tokenizer.json"
    if not resuming:
        tokenizer = fit_tokenizer(raw["train"], tokenizer_path, args.vocab_size)
        report["model"].update({"vocabularySize": tokenizer.get_vocab_size(with_added_tokens=True),
                                "tokenizerSha256": digest_bytes(tokenizer_path.read_bytes())})
    else:
        from tokenizers import Tokenizer
        if digest_bytes(tokenizer_path.read_bytes()) != report["model"].get("tokenizerSha256"):
            raise SystemExit("task tokenizer digest mismatch")
        tokenizer = Tokenizer.from_file(str(tokenizer_path))
    encoded = {split: [encode_record(row, tokenizer, sequence_length) for row in records]
               for split, records in raw.items()}
    if min(len(encoded[name]) for name in encoded) < 8:
        raise SystemExit("task SFT requires at least 8 examples in each prepared split")
    model = KausenMindScratch(WIDTH, LAYERS, HEADS, MLP_WIDTH, sequence_length,
                              tokenizer.get_vocab_size(with_added_tokens=True))
    mx.eval(model.parameters())
    params = parameter_count(model)
    if not 10_000_000 <= params <= 30_000_000:
        raise SystemExit("from-scratch task model is outside the 10M..30M target")
    report["model"]["parameterCount"] = params
    optimizer = optim.AdamW(learning_rate=learning_rate_schedule(args.steps, 2e-4), weight_decay=0.1)
    optimizer.init(model.trainable_parameters())
    pad = tokenizer.token_to_id(EOS)
    grad_fn = nn.value_and_grad(model, sft_loss)
    rng = np.random.default_rng(args.seed)
    start_step = 0
    best_metric = float("inf")
    stale = 0
    if resuming:
        progress = read_json(run_dir / "progress.json")
        checkpoint_name = progress.get("checkpoint")
        if not isinstance(checkpoint_name, str) or not re.fullmatch(r"step-[0-9]{8}-[0-9]+", checkpoint_name):
            raise SystemExit("latest checkpoint reference is invalid")
        checkpoint = run_dir / "checkpoints" / checkpoint_name
        if checkpoint.is_symlink() or not checkpoint.is_dir() or checkpoint.resolve().parent != (run_dir / "checkpoints").resolve():
            raise SystemExit("latest checkpoint directory is unsafe")
        state = read_json(checkpoint / "state.json")
        if (state.get("weightsSha256") != digest_bytes((checkpoint / "model.safetensors").read_bytes())
                or state.get("optimizerSha256") != digest_bytes((checkpoint / "optimizer.safetensors").read_bytes())
                or state.get("globalStep") != progress.get("globalStep")):
            raise SystemExit("latest checkpoint digest mismatch")
        model.load_weights(list(mx.load(str(checkpoint / "model.safetensors")).items()))
        saved_optimizer = load_tree(checkpoint / "optimizer.safetensors", state["optimizerKeys"])
        replace_leaves(optimizer.state, saved_optimizer)
        rng.bit_generator.state = state["rngState"]
        start_step = state["globalStep"]
        best_metric, stale = state["bestValidationNll"], state["staleEvaluations"]
        if args.steps < start_step:
            raise SystemExit("requested total steps is behind the saved checkpoint")
    report["status"] = "running"
    report["resumedAt"] = now() if resuming else None
    report["validationHistory"] = report.get("validationHistory", [])
    atomic_json(run_dir / "run.json", report)

    def checkpoint(step: int):
        check_policy(lineage)
        folder, state = save_checkpoint(run_dir, step, model, optimizer, rng, best_metric, stale)
        atomic_json(run_dir / "progress.json", {"checkpoint": folder,
                    "globalStep": step, "datasetId": args.dataset_id,
                    "weightsSha256": state["weightsSha256"], "optimizerSha256": state["optimizerSha256"]})
        report["latestCheckpointStep"] = step
        atomic_json(run_dir / "run.json", report)

    best_weights_path = run_dir / "best.safetensors"
    best_token_accuracy = 0.0
    started = time.monotonic()
    try:
        if not resuming:
            check_policy(lineage)
            initial = evaluate(model, encoded["valid"], args.batch_size, sequence_length)
            best_metric = initial["nllPerAnswerToken"]
            best_token_accuracy = initial["top1AnswerTokenAccuracy"]
            mx.save_safetensors(str(best_weights_path), dict(tree_flatten(model.parameters())))
            os.chmod(best_weights_path, 0o600)
            report["initialValidation"] = initial
            report["bestValidation"] = initial
            report["bestWeightsSha256"] = digest_bytes(best_weights_path.read_bytes())
            report["bestCheckpointStep"] = 0
            atomic_json(run_dir / "run.json", report)
            checkpoint(0)
        for step in range(start_step + 1, args.steps + 1):
            if step == 1 or step % 25 == 1:
                check_policy(lineage)
            x, y, mask = batch(encoded["train"], rng, args.batch_size, sequence_length, pad)
            loss, gradients = grad_fn(model, x, y, mask)
            optimizer.update(model, gradients)
            mx.eval(loss, model.parameters(), optimizer.state)
            if step % args.eval_interval == 0 or step == args.steps:
                check_policy(lineage)
                val = evaluate(model, encoded["valid"], args.batch_size, sequence_length)
                improved = val["nllPerAnswerToken"] < best_metric - 0.002
                report["validationHistory"].append({"step": step, **val})
                if improved:
                    best_metric = val["nllPerAnswerToken"]
                    best_token_accuracy = val["top1AnswerTokenAccuracy"]
                    stale = 0
                    temp_best = best_weights_path.with_suffix(".safetensors.tmp")
                    mx.save_safetensors(str(temp_best), dict(tree_flatten(model.parameters())))
                    os.chmod(temp_best, 0o600)
                    os.replace(temp_best, best_weights_path)
                    report["bestWeightsSha256"] = digest_bytes(best_weights_path.read_bytes())
                    report["bestValidation"] = val
                    report["bestCheckpointStep"] = step
                else:
                    stale += 1
                report["status"] = "running"
                report["staleValidationRounds"] = stale
                atomic_json(run_dir / "run.json", report)
                print(json.dumps({"event": "validation", "step": step,
                                  "nllPerAnswerToken": val["nllPerAnswerToken"],
                                  "top1AnswerTokenAccuracy": val["top1AnswerTokenAccuracy"],
                                  "bestStep": report.get("bestCheckpointStep")}, sort_keys=True), flush=True)
                checkpoint(step)
                if stale >= args.patience:
                    report["earlyStopReason"] = "validation answer-token NLL stalled"
                    break
        check_policy(lineage)
        if not best_weights_path.is_file():
            raise RuntimeError("no validation-selected checkpoint was produced")
        model.load_weights(list(mx.load(str(best_weights_path)).items()))
        test = evaluate(model, encoded["test"], args.batch_size, sequence_length)
        report.update({"status": "completed-research-candidate", "completedAt": now(),
                       "bestValidation": report.get("bestValidation"),
                       "testAnswerLoss": test, "elapsedSeconds": round(time.monotonic() - started, 2),
                       "engineeringQualityVerified": False, "releaseStatus": "research-only; benchmark gate pending"})
        atomic_json(run_dir / "run.json", report)
        print(json.dumps({"event": "complete", "runId": run_id,
                          "datasetId": args.dataset_id, "bestStep": report.get("bestCheckpointStep"),
                          "testAnswerLoss": test, "releaseStatus": report["releaseStatus"]}, sort_keys=True), flush=True)
    except KeyboardInterrupt:
        report["status"] = "interrupted"
        report["interruptedAt"] = now()
        atomic_json(run_dir / "run.json", report)
        raise
    except BaseException as error:
        report["status"] = "interrupted" if (run_dir / "progress.json").exists() else "failed"
        report["failureType"] = type(error).__name__
        report["failure"] = str(error)[:240]
        report["failedAt"] = now()
        atomic_json(run_dir / "run.json", report)
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
