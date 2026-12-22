# Kausen Mind research results ledger

Aggregate metrics from completed local, randomly initialized BPE code-completion runs.
This ledger contains no source text, repository names, prompts, generated text, or weights.

Validation selects a checkpoint; held-out test is evaluated after selection.
Different dataset cohorts are not a fixed benchmark, so their scores do not establish progress across cohorts.
Code-completion scores do not establish executable coding ability or readiness for Crew or Sonar.

| Run | Dataset cohort | Code records (train/valid/test) | Steps | Initial validation NLL/byte | Best validation NLL/byte | Validation top-1 | Held-out test NLL/byte | Test top-1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 3006/493/597 | 1000 | 3.238 | 2.459 | 6.23% | 2.504 | 7.55% |
| 2 | 2 | 3063/650/383 | 1000 | 3.290 | 2.486 | 6.38% | 2.474 | 7.41% |

## Memorization diagnostics

| Run | Exact train/test record matches | Test target 32-byte overlap with train | Generated 32-byte overlap with train | Exact 24-token generations |
|---|---:|---:|---:|---:|
| 1 | 0 | 1.31% | 0.00% | 0/16 |
| 2 | 0 | 1.34% | 0.00% | 0/16 |

Overlap checks use sampled windows and generations; they are not a privacy or rights guarantee.
All listed runs remain research candidates. No promotion or product integration is implied.
