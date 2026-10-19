# Kausen Mind scratch training

## Latest bounded improvement cycle

The newest experiment adds code-only filtering, a byte-level BPE tokenizer learned from the training repositories, and an explicit code-completion format. The model was initialized from random weights. Tokenizer fitting and model training used only the training split; validation selected checkpoints and the repository-held-out test split was evaluated at the end.

| Measure | Result |
|---|---:|
| Parameters | 11,533,312 |
| BPE vocabulary | 1,024 (learned locally from train split) |
| Code records | 1,528 train / 172 validation / 390 test |
| Training | 1,000 steps in two bounded rounds; AdamW restarted between rounds |
| Initial code-completion validation NLL | 3.194 nats per target byte |
| Best validation NLL | 2.223 nats per target byte; top-1 token accuracy 10.48% |
| Held-out code-completion test NLL | 2.305 nats per target byte; top-1 token accuracy 9.69% |
| Sampled exact 24-token generated continuations | 0 / 16 |
| Exact train/test record overlap | 0 |
| Sampled generated 32-byte windows matching train | 0% |

This is a repository-held-out **code continuation** benchmark, not executable coding-task accuracy. The 0/16 exact generations show that this model still does not reliably complete code. The 32-byte overlap scan is a small heuristic sample, not a formal privacy or memorization guarantee. Its 1,024-token vocabulary and task format were chosen as a first research configuration, not proven optimal. This result is not directly comparable to the earlier byte-model loss because that run used all text records and a different objective. The local checkpoint run ID is `mind-bpe-code-completion-4f3ae70c4adb-s42-1792389388`; its weights and tokenizer remain excluded from Git.

Run the bounded improvement cycle locally against the current curated dataset:

```bash
./.kausen-local/runtime/venv/bin/python plugins/kausen-codex/training/train_mind_completion_loop.py --dataset-id DATASET_SHA256 --rounds 2 --steps-per-round 500 --vocab-size 1024 --batch-size 2 --seed 42
```

The loop allows at most three rounds, selects checkpoints on validation NLL, and stops if a round fails to improve by 0.002 nats per byte. Current local policy keeps automatic training and promotion off; this command is explicitly invoked. The tokenizer, run report, and weights are saved under the ignored local `.kausen-local/learning/scratch-runs/` directory.

Generate from this BPE candidate locally (the generated text may be poor):

```bash
./.kausen-local/runtime/venv/bin/python plugins/kausen-codex/training/infer_mind_completion.py --run-id RUN_ID --prefix 'def add(a, b):' --max-new-tokens 64
```

## Historical initial byte-level prototype

Kausen trained a randomly initialized decoder-only Transformer locally with MLX. This run used no Qwen weights, pretrained checkpoint, pretrained tokenizer, hosted model, or network access. Its tokenizer is a direct UTF-8 byte mapping (256 byte values plus BOS and EOS).

| Measure | Result |
|---|---:|
| Parameters | 10,944,258 |
| Architecture | 6 blocks, width 384, 6 heads, MLP width 1,536 |
| Context | 256 byte tokens |
| Training | 6,200 cumulative steps, batch 2, AdamW, learning rate 0.0003 |
| Curated records | 2,081 train / 209 validation / 683 test |
| Byte windows | 12,748 train / 1,024 validation / 4,373 test |
| Full validation loss | 5.779 initial / 2.529 final |
| Full test loss | 2.750 over 4,373 windows |
| Checkpoint | 43,784,161 bytes; SHA-256 `ca4cb7e9b170e8f8d95107a49c7f125250f8ecda0c5c23a687398b08f703e0bd` |

The score is next-byte prediction loss, not coding accuracy. The dataset is small for a 10.9M model, the training budget is about one sampled pass through its windows, and the first generated code continuation was repetitive. The second run continued the random-init weights but restarted AdamW state. The model is a research candidate, not suitable for release, and has not been promoted.

## Local commands

Train from random initialization using a current Curator dataset digest:

```bash
./.kausen-local/runtime/venv/bin/python \
  plugins/kausen-codex/training/train_mind_from_scratch.py \
  --dataset-id DATASET_SHA256 --steps 1200 --batch-size 2 --sequence-length 256 --seed 42
```

Continue a completed scratch checkpoint only when it belongs to the same dataset and architecture:

```bash
./.kausen-local/runtime/venv/bin/python \
  plugins/kausen-codex/training/train_mind_from_scratch.py \
  --dataset-id DATASET_SHA256 --resume-run-id RUN_ID --steps 5000 --batch-size 2 --sequence-length 256 --seed 42
```

Generate locally from a saved candidate:

```bash
./.kausen-local/runtime/venv/bin/python \
  plugins/kausen-codex/training/infer_mind_scratch.py \
  --run-id RUN_ID --prompt 'def add(a, b):' --max-new-tokens 128
```

The trainer verifies the current dataset digest, split hashes, repository policy versions, consent, exclusions, and claim sidecars before and during training. Artifacts are written beneath `.kausen-local/learning/scratch-runs/`, which is excluded from Git. `automation.json` keeps local collection enabled, sets `trainAutomatically` to false to prevent the older Qwen QLoRA worker from launching, and sets `scratchTrainingEnabled` to true. Scratch training itself is explicitly invoked; collection does not silently start another model run.

## Next quality gates

Before considering a release, improve the tokenizer and instruction/target format, train over multiple complete epochs with checkpoints, add code-generation and completion benchmarks split by repository, compare against simple deterministic baselines, and inspect memorization and generated output. Held-out text loss alone is not a launch criterion.
