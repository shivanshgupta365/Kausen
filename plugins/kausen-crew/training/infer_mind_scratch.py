#!/usr/bin/env python3
"""Run a local prompt through a saved, randomly initialized Kausen Mind model."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import mlx.core as mx

from train_mind_from_scratch import BOS, EOS, PROJECT, KausenMindScratch


RUNS_ROOT = PROJECT / ".kausen-local" / "learning" / "scratch-runs"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--max-new-tokens", type=int, default=128)
    args = parser.parse_args()
    if not 1 <= args.max_new_tokens <= 512:
        raise SystemExit("max-new-tokens must be between 1 and 512")
    run_dir = (RUNS_ROOT / args.run_id).resolve()
    if run_dir.parent != RUNS_ROOT.resolve():
        raise SystemExit("run ID must identify a local Kausen scratch run")
    report = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    if report.get("status") != "completed-research-candidate" or report.get("baseModel") is not None:
        raise SystemExit("run is incomplete or is not a from-scratch Kausen model")
    cfg = report["model"]
    model = KausenMindScratch(cfg["width"], cfg["layers"], cfg["heads"],
                              cfg["mlpWidth"], cfg["maxSequenceLength"],
                              cfg.get("vocabularySize", 258))
    weights = mx.load(str(run_dir / "model.safetensors"))
    model.load_weights(list(weights.items()))
    mx.eval(model.parameters())
    model.eval()

    context = [BOS, *args.prompt.encode("utf-8")]
    generated = bytearray()
    for _ in range(args.max_new_tokens):
        tokens = mx.array([context[-cfg["maxSequenceLength"]:]], dtype=mx.int32)
        logits = model(tokens)
        mx.eval(logits)
        token = int(mx.argmax(logits[0, -1]).item())
        if token == EOS:
            break
        if token < 256:
            generated.append(token)
        context.append(token)
    print(args.prompt + generated.decode("utf-8", errors="replace"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
