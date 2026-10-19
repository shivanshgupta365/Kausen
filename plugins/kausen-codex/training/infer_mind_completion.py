#!/usr/bin/env python3
"""Locally generate a code continuation from a Kausen Mind BPE candidate."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import mlx.core as mx
from tokenizers import Tokenizer

from train_mind_completion_loop import BOS, COMPLETION, PREFIX, TASK, generate
from train_mind_from_scratch import KausenMindScratch, RUNS_ROOT


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--prefix", required=True, help="Code prefix to continue")
    parser.add_argument("--max-new-tokens", type=int, default=64)
    args = parser.parse_args()
    if not 1 <= args.max_new_tokens <= 256:
        raise SystemExit("max-new-tokens must be between 1 and 256")
    run_dir = (RUNS_ROOT / args.run_id).resolve()
    if run_dir.parent != RUNS_ROOT.resolve():
        raise SystemExit("run ID must identify a local Kausen scratch run")
    report = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    if (report.get("status") != "completed-research-candidate"
            or report.get("baseModel") is not None
            or report.get("datasetId") is None
            or not str(report.get("objective", "")).startswith("masked causal code completion")):
        raise SystemExit("run is incomplete or is not a from-scratch code-completion candidate")
    tokenizer_path = run_dir / "tokenizer.json"
    if hashlib.sha256(tokenizer_path.read_bytes()).hexdigest() != report["model"]["tokenizerSha256"]:
        raise SystemExit("tokenizer digest does not match the run report")
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    cfg = report["model"]
    model = KausenMindScratch(cfg["width"], cfg["layers"], cfg["heads"],
                              cfg["mlpWidth"], cfg["maxSequenceLength"], cfg["vocabularySize"])
    weights_path = run_dir / "best.safetensors"
    if hashlib.sha256(weights_path.read_bytes()).hexdigest() != report["weightsSha256"]:
        raise SystemExit("checkpoint digest does not match the run report")
    model.load_weights(list(mx.load(str(weights_path)).items()))
    mx.eval(model.parameters())
    model.eval()
    prompt = [tokenizer.token_to_id(BOS), tokenizer.token_to_id(TASK),
              tokenizer.token_to_id(PREFIX), *tokenizer.encode(args.prefix, add_special_tokens=False).ids,
              tokenizer.token_to_id(COMPLETION)]
    output_ids = generate(model, prompt, tokenizer, args.max_new_tokens)
    print(args.prefix + tokenizer.decode(output_ids, skip_special_tokens=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
