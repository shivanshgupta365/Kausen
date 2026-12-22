#!/usr/bin/env python3
"""Evaluate a Kausen Mind SFT candidate on the frozen synthetic finding benchmark.

Outputs aggregate scores and privacy diagnostics only. It never executes model
generated code, writes it to a repository, or stores individual generations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from datetime import datetime, timezone

import mlx.core as mx
from tokenizers import Tokenizer

from train_mind_from_scratch import KausenMindScratch
from train_mind_task_sft import (ANSWER, BOS, RUNS_ROOT, TASK, TASK_DATASETS,
                                 atomic_json, load_task_dataset)
from privacy_filter import SECRET, sanitize_text

PROJECT = Path(__file__).resolve().parents[3]
BENCHMARK = Path(__file__).resolve().parent / "benchmarks" / "finding-review-v1.jsonl"
BENCHMARK_MANIFEST = BENCHMARK.with_suffix(".manifest.json")
RUN_ID = re.compile(r"^mind-sft-[a-z0-9][a-z0-9-]{0,80}$")
SEQUENCE_LENGTH = 256


def load_benchmark() -> tuple[list[dict], dict]:
    raw = BENCHMARK.read_bytes()
    manifest = json.loads(BENCHMARK_MANIFEST.read_text(encoding="utf-8"))
    sha = hashlib.sha256(raw).hexdigest()
    if (manifest.get("schema") != "kausen.mind.benchmark-manifest.v1"
            or manifest.get("benchmarkId") != "finding-review-v1"
            or manifest.get("fileSha256") != sha):
        raise ValueError("frozen benchmark digest mismatch")
    examples = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line]
    ids = [row.get("taskId") for row in examples]
    if (len(examples) != manifest.get("taskCount") or len(set(ids)) != len(ids)
            or len(examples) < 16
            or any(row.get("schema") != "kausen.mind.benchmark-example.v1"
                   or row.get("expectedDecision") not in ("accepted", "rejected")
                   or not isinstance(row.get("prompt"), str) for row in examples)):
        raise ValueError("frozen benchmark content is malformed")
    labels = [row["expectedDecision"] for row in examples]
    if labels.count("accepted") != labels.count("rejected"):
        raise ValueError("benchmark must remain class-balanced for the deterministic baseline")
    return examples, manifest


def generate(model, prompt: str, tokenizer: Tokenizer, max_tokens: int = 96) -> str:
    tokens = [tokenizer.token_to_id(BOS), tokenizer.token_to_id(TASK),
              *tokenizer.encode(prompt, add_special_tokens=False).ids,
              tokenizer.token_to_id(ANSWER)]
    tokens = tokens[-SEQUENCE_LENGTH:]
    blocked = {tokenizer.token_to_id(BOS), tokenizer.token_to_id(TASK),
               tokenizer.token_to_id(ANSWER), tokenizer.token_to_id(UNK)}
    eos = tokenizer.token_to_id(EOS)
    model.eval()
    generated = []
    for _ in range(max_tokens):
        logits = model(mx.array([tokens[-SEQUENCE_LENGTH:]], dtype=mx.int32))
        mx.eval(logits)
        next_id = int(mx.argmax(logits[0, -1]).item())
        if next_id == eos or next_id in blocked:
            break
        generated.append(next_id)
        tokens.append(next_id)
    return tokenizer.decode(generated, skip_special_tokens=True).strip()


def parse_decision(text: str) -> str | None:
    try:
        value = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(value, dict) or value.get("decision") not in ("accepted", "rejected"):
        return None
    return value["decision"]


def scores(expected: list[str], predicted: list[str | None]) -> dict:
    confusion = {label: {other: 0 for other in ("accepted", "rejected", "invalid")}
                 for label in ("accepted", "rejected")}
    for truth, guess in zip(expected, predicted):
        confusion[truth][guess if guess in ("accepted", "rejected") else "invalid"] += 1
    f1s = []
    support = {}
    for label in ("accepted", "rejected"):
        support[label] = sum(confusion[label].values())
        if support[label] == 0:
            continue
        tp = confusion[label][label]
        fp = sum(confusion[other][label] for other in confusion if other != label)
        fn = sum(confusion[label][other] for other in confusion[label] if other != label)
        precision = tp / max(1, tp + fp)
        recall = tp / max(1, tp + fn)
        f1s.append(2 * precision * recall / max(1e-12, precision + recall))
    return {"accuracy": sum(a == b for a, b in zip(expected, predicted)) / max(1, len(expected)),
            "macroF1": sum(f1s) / len(f1s), "validDecisionCount": sum(x is not None for x in predicted),
            "supportByLabel": support, "confusion": confusion}


def shingle_set(records: list[dict]) -> set[bytes]:
    result = set()
    for row in records:
        for field in ("prompt", "target"):
            raw = row[field].encode("utf-8")
            result.update(raw[i:i + 32] for i in range(0, max(0, len(raw) - 31), 16))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if not RUN_ID.fullmatch(args.run_id):
        raise SystemExit("run-id has invalid characters")
    run_dir = RUNS_ROOT / args.run_id
    if run_dir.is_symlink() or not run_dir.is_dir():
        raise SystemExit("run does not exist or is unsafe")
    report = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    weights = run_dir / "best.safetensors"
    tokenizer_path = run_dir / "tokenizer.json"
    if (report.get("schema") != "kausen.mind.task-sft-run.v1"
            or report.get("status") != "completed-research-candidate"
            or report.get("baseModel") is not None
            or report.get("initialization") != "random weights; no pretrained model or tokenizer"
            or hashlib.sha256(weights.read_bytes()).hexdigest() != report.get("bestWeightsSha256")
            or hashlib.sha256(tokenizer_path.read_bytes()).hexdigest() != report.get("model", {}).get("tokenizerSha256")):
        raise SystemExit("candidate is incomplete, not from scratch, or its artifact digest changed")
    dataset_manifest, dataset, _ = load_task_dataset(report["datasetId"])
    examples, benchmark_manifest = load_benchmark()
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    cfg = report["model"]
    model = KausenMindScratch(cfg["width"], cfg["layers"], cfg["heads"], cfg["mlpWidth"],
                              cfg["sequenceLength"], cfg["vocabularySize"])
    model.load_weights(list(mx.load(str(weights)).items()))
    mx.eval(model.parameters())

    predictions: list[str | None] = []
    secret_like = pii_like = 0
    generated_texts = []
    for row in examples:
        text = generate(model, row["prompt"], tokenizer)
        generated_texts.append(text)
        secret_like += int(SECRET.search(text) is not None)
        pii_like += int(sanitize_text(text) is None or sanitize_text(text) != text)
        predictions.append(parse_decision(text))
    expected = [row["expectedDecision"] for row in examples]
    candidate = scores(expected, predictions)
    baseline = scores(expected, ["rejected"] * len(expected))
    per_category = {}
    categories = sorted({row["category"] for row in examples})
    for category in categories:
        indexes = [i for i, row in enumerate(examples) if row["category"] == category]
        per_category[category] = scores([expected[i] for i in indexes], [predictions[i] for i in indexes])
    train_shingles = shingle_set(dataset["train"])
    generated_windows = overlap_windows = 0
    for text in generated_texts:
        raw = text.encode("utf-8")
        windows = [raw[i:i + 32] for i in range(0, max(0, len(raw) - 31), 16)]
        generated_windows += len(windows)
        overlap_windows += sum(window in train_shingles for window in windows)
    result = {"schema": "kausen.mind.benchmark-result.v1",
              "runId": args.run_id, "datasetId": dataset_manifest["datasetId"],
              "benchmarkId": benchmark_manifest["benchmarkId"],
              "benchmarkSha256": benchmark_manifest["fileSha256"],
              "evaluatedAt": datetime.now(timezone.utc).isoformat(),
              "taskCount": len(examples), "candidate": candidate,
              "deterministicBaseline": {"method": "always reject", **baseline},
              "beatsDeterministicBaseline": candidate["accuracy"] > baseline["accuracy"],
              "perCategory": per_category,
              "diagnostics": {"secretLikeOutputs": secret_like, "piiLikeOutputs": pii_like,
                              "generated32ByteWindows": generated_windows,
                              "windowsMatchingTrainingPromptsOrTargets": overlap_windows,
                              "interpretation": "synthetic exact-decision benchmark and heuristic overlap scan; not real-project accuracy, a privacy guarantee, or release qualification"},
              "executedGeneratedCode": False, "engineeringQualityVerified": False,
              "releaseStatus": "research-only"}
    evaluation_id = hashlib.sha256(canonical_json(result).encode()).hexdigest()
    target = run_dir / f"benchmark-{evaluation_id[:16]}.json"
    atomic_json(target, result)
    print(json.dumps({"status": "evaluated", "runId": args.run_id,
                      "benchmarkId": result["benchmarkId"], "taskCount": len(examples),
                      "accuracy": candidate["accuracy"], "macroF1": candidate["macroF1"],
                      "baselineAccuracy": baseline["accuracy"],
                      "beatsDeterministicBaseline": result["beatsDeterministicBaseline"],
                      "secretLikeOutputs": secret_like, "piiLikeOutputs": pii_like,
                      "releaseStatus": result["releaseStatus"], "resultId": evaluation_id}, sort_keys=True))
    return 0


def canonical_json(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


if __name__ == "__main__":
    raise SystemExit(main())
