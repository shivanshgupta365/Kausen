# Bitling AI and CuraFamily source check

Checked 17 October 2026 after the user highlighted both projects.

## Bitling AI

The existing Kausen quarantine includes 87 filtered files from `/Users/ssg/Desktop/Bitling AI`, including the dataset-preparation, MLX training and evaluation scripts plus `training/bitling_creator_local/README.md`. Those captured files retain their existing hold.

The initial collector omitted Git-ignored run artifacts and JSONL. A separate read-only inspection found `runs/creator-v2/` with datasets, prediction files, evaluation reports and trained adapter files. The inspected dataset report contains **12 examples split 8/2/2**, `releaseEligible: false`; `smoke-evaluation.json` has `thresholdsPassed: false`. The training-status file reports a completed run. The README's separate claim of 128 examples was not established by the inspected on-disk dataset. No source training scripts were executed.

These are multimodal character/VLM assets with images, messages and targets. The current Kausen text-language-modeling trainer does not consume that schema or those adapter weights. The original validation/test files must stay separate from training. The assets are cataloged as references, not silently flattened into engineering-training examples or claimed as proven model quality. No additional raw datasets or weights were copied, and no hold was shortened.

Private inventory: `.kausen-local/verification/bitling-curafamily-asset-inventory.json`. A dedicated multimodal/schema-aware importer and a compatible experiment would be needed to use the additional dataset itself. The reusable engineering scripts are already in Kausen's collected source corpus.

## CuraFamily

Several local CuraFamily code snapshots are already captured. A filename/content search of the `curafamily-audit` checkout found no fine-tuning datasets or scripts. Other captured patch checkouts establish code coverage, not coverage of a separate fine-tuning project. The user was asked for the local folder, branch or provider project holding that work. No remote provider data was accessed.

This was a read-only source/asset inventory plus a Kausen report; no application code changed and no tests or training jobs were run during this check.
