# Local learning delivery — 17 October 2026

Historical record: the canonical plugin was renamed to `plugins/kausen-crew/` on 11 November 2026. Paths and version IDs below describe the original delivery. See [the rename record](PLUGIN_RENAME_2026-11-11.md) for current paths.

## Objective and scope

Implement the user's explicitly authorized local collection/training workflow and keep its implementation and private state inside the existing Kausen project. Inspected the root instructions/build spec, TypeScript learning ledger and tests, personal plugin, capture hooks, current policies/snapshots, runtime, model metadata and scheduler registration. Working branch: `main`; HEAD: `fd2237177ef626aa793bf8cb856aaf38ae066734`. These are local working-tree changes; they have not been committed, pushed or remotely deployed. Historical CuraFamily reports are unchanged.

## Delivered

- Canonical plugin: `plugins/kausen-codex/`. Private state: `.kausen-local/`, Git-ignored and restricted locally. The former plugin path and `~/.kausen` are compatibility symlinks into this project. Codex installation cache, automation registration and macOS registration remain in their standard application/OS locations.
- The user's ownership statement is recorded as an attestation on all 60 repository policies. It permits local training without a fabricated license ID. The software does not independently verify ownership. New discovered roots inherit the explicit Mac policy unless excluded or governed by an explicit repository policy.
- Common credential paths/content are excluded; common email/phone values are redacted. Capture and dataset export share the filter. Existing manifests received another filtering pass without resetting their hold. Active workspace context and source training snapshots have distinct lifecycles.
- Pending snapshots retain the original 36-hour deadline. Expired unclaimed snapshots are durably written to local intake before their quarantine duplicate is removed. Original project files are untouched. Local claims, malformed claims, current consent, hashes and the second privacy scan gate dataset use.
- Versioned JSONL datasets include source/policy/filter lineage, exact deduplication and stable repository-disjoint train/validation/test splits. Minimum sizes: 32/8/8; maximum 4,096 examples, 128 per repository, four 2,048-character chunks per file.
- MLX-LM 0.32.2 and MLX 0.32.4 installed in `.kausen-local/runtime/venv`; locked dependencies in `plugins/kausen-codex/requirements-local.lock`. Base: [mlx-community/Qwen2.5-Coder-0.5B-Instruct-4bit](https://huggingface.co/mlx-community/Qwen2.5-Coder-0.5B-Instruct-4bit), revision `6b16732e5af5cd9bd600186ad59fa618867ef7a4`, recorded Apache-2.0 license. [MLX LoRA documentation](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md) informed the runner.
- Actual offline QLoRA candidate training plus base/candidate held-out loss evaluation. Default bounds: 30 iterations, batch 1, sequence length 256, four adapted layers, 3 GiB device memory, 3 GiB minimum free disk, 15 minutes per phase, one run per dataset/config signature and a 24-hour cooldown. Training is enabled. No data-upload path or automatic adapter promotion was added.
- Explicit accepted/rejected adjudications with evidence references update advisory sample-mean bandit values. Tool success alone is not a reward. The plugin now aggregates these values across repositories and can suggest which of Atlas or Verdict to inspect first in another folder, only when each action has at least five eligible outcomes spanning at least three repositories and their means differ. Local advice takes precedence; revoked policy removes that repository from a recomputed aggregate. This is bandit-style workflow adaptation, not LLM reinforcement learning. Evidence references are recorded assertions until independently replayed.
- Repository deletion persists an exclusion and removes the root's captured data/events. It conservatively invalidates aggregate datasets and model runs. Current consent/claims are checked throughout jobs; revocation stops/discards affected candidates.

## Automatic execution and OS constraint

The installed plugin's SessionStart script was replayed successfully from its installed cache. This verifies hook code, not delivery by Codex in a future live session. Updated hooks/skills are picked up in a new Codex task; host trust may be requested.

The standalone LaunchAgent failed with `Operation not permitted` when opening the Desktop project script. It was unloaded, and no macOS privacy settings were bypassed. The replacement **Kausen local learning** Codex heartbeat (`kausen-local-learning`) is active hourly in this existing Kausen task. It runs the existing local cycle, respects disabled processing, and stays quiet until meaningful progress or failure. Its first future scheduled execution is not yet observed. Trusted hooks can also trigger local processing. Codex availability and machine sleep can delay execution. The LaunchAgent template is retained but is not the active scheduler.

## Actual state at delivery

- 60 owner-attested repository policies; 60 pending snapshots.
- 13,453 captured filtered file records; 95,097,197 bytes of retained text content (not original pre-filter size).
- Original deadlines: 18 October 2026, 21:52:32–21:52:42 UTC, or **19 October, approximately 03:22 IST**. Training can occur on a subsequent available processing cycle, subject to split sizes, consent, claims and resources.
- Latest real cycle: staged 0, cleaned 0, waiting 60, errors 0. Dataset split counts 0/0/0, trainer waiting for eligible data. **No actual collected source corpus has been trained yet.**
- Feedback outcomes trained: 0; waiting for evidence-backed feedback.
- Private state approximately 0.96 GiB; free disk approximately 10.43 GiB after setup.

## Commands and evidence

| Actual command/action | Result |
|---|---|
| `npm run typecheck` | Passed |
| `npm test` | Build passed; 9 tests passed |
| `python3 -m unittest discover -s plugins/kausen-codex/tests -v` | 13 tests passed |
| `python3 plugins/kausen-codex/tests/smoke_training.py` | Real MLX run on isolated generated fixtures: 40 train / 12 validation / 12 test examples, 2 training iterations, evaluated candidate |
| Synthetic fixture base/candidate test loss | 3.598 → 3.306; improvement on this tiny fixture only |
| `python3 -m py_compile plugins/kausen-codex/hooks/*.py` | Passed |
| Plugin and skill validators | Passed |
| `plutil -lint plugins/kausen-codex/launchd/com.kausen.quarantine-expiry.plist` | Passed; OS launch access still denied as described above |
| Installed SessionStart replay | Passed; context response returned |
| `python3 plugins/kausen-codex/hooks/capture_local_context.py --expire-quarantine-only` | Passed; real snapshots preserved under hold, no training started early |
| `git diff --check` | Passed |
| `git check-ignore .kausen-local/learning/policies.json` | Private state excluded |

Private reproducible evidence: `.kausen-local/verification/pipeline-smoke-v2/learning/model-runs/`, `.kausen-local/verification/delivery-status.json`, and `.kausen-local/learning/automation-status.json`. The adapter from the final fixture has SHA-256 `303aafb46db9fcc2850bdcabca395dc83a0f1d55ea718ee0c67c1f17649efbeb`. The initial fixture exclusion test exposed a `/var` versus `/private/var` canonical-path mismatch in its test setup; canonicalizing the fixture root resolved it, and all tests then passed.

## Limits and next smallest task

Filtering is heuristic, not proof that every sensitive string is removed. Collection supports bounded text/code and structured metadata, not every Mac file type, media, browser databases, prompts, raw commands or tool output. Near-duplicate fork leakage and temporal holdout are not implemented. Dataset and candidate histories can accumulate; only quarantine-duplicate cleanup and explicit deletion/revocation cleanup are automatic, not general retention expiry. Interrupted failed jobs are recorded, not resumed automatically.

Source-language-modeling loss is not evidence of better code review. Codex weights are unchanged. LLM RL/GRPO, autonomous software patching and candidate promotion remain unimplemented. The next smallest engineering task is a frozen finding-validity benchmark with real adjudicated outcomes, comparing the local base and candidate before any integration or promotion. Until that exists, every adapter remains an inactive experiment.

## Cross-project Crew feedback update — 18 October 2026

The installed Kausen Crew plugin version `0.3.1+codex.20261018learning` now recomputes cross-project Atlas/Verdict action means from current, held, consented adjudications. The next workspace's `SessionStart` hook may emit workflow ordering advice only when both actions have at least five outcomes from at least three repositories and one action's observed mean exceeds the other. Workspace-specific advice takes precedence. Current consent and repository claims are rechecked on each recomputation, so revocation removes prior influence. No raw source, user message or command output enters the feedback value. An evidence reference remains a user assertion until an independent replay system verifies it.

Verification: `python3 -m unittest discover -s plugins/kausen-codex/tests -v` passed 15 tests, including a synthetic cross-repository fixture and revocation case; `npm test` passed 12, `npm run typecheck` passed, and the Feed suite passed 12 from `kausen_feed/`. These fixtures establish policy behavior, not a measured gain in real engineering quality. The current live feedback policy has zero adjudicated outcomes and no active cross-project recommendation. Next: capture real accepted/rejected outcomes with replayable proof, then evaluate whether advice improves a held-out workflow benchmark before making it authoritative.

## Eight-member feedback bridge — 18 October 2026

`crew run` now returns a `learningEvents` ID for each role that actually ran: Verdict, Atlas, Forge, Navigator, Patch, Sentinel, Curator, and optional Trace. The ledger stores only run ID, immutable commit IDs, fixed role status and bounded counts; it does not copy goals, source, trace contents or secrets. A Crew analysis is an observation, not a positive reward. The local feedback worker accepts separately adjudicated outcomes for all eight actions after current consent, claim and 36-hour checks. It reports per-role accepted-outcome means. Only Atlas and Verdict retain the existing limited workflow-order comparison; the other six are never ranked against safety rules. Five outcomes across three repositories are needed before role feedback appears in plugin context. No policy gate or model weight changes from these means.

Fixture verification: `npm test` passed 12, `npm run build` and `npm run typecheck` passed, `python3 -m unittest discover -s plugins/kausen-codex/tests -v` passed 16, and the Feed suite passed 12. The new fixture covers all eight event IDs, source/secret exclusion, separate outcomes, repository diversity and revocation. Live feedback still has zero adjudicated outcomes, and the worker reports `waiting-for-eligible-train-valid-test-data`; no real self-improvement is measured. Next: collect genuine per-role outcome labels with replayable evidence and evaluate each heuristic against a frozen held-out task set before changing role behavior.

## Automatic advisory evaluation gate — 18 October 2026

The local worker now evaluates each Crew role's accepted-outcome calibration on a deterministic repository-disjoint holdout. A candidate needs at least 12 training outcomes from three repositories, six holdout outcomes from two other repositories, and a Brier score at least 0.02 better than a fixed 0.5 baseline. Synthetic `test://` references never enter this gate. A passing candidate activates only a cautious advisory in subsequent Codex sessions when its predicted acceptance is below 0.5; no role rule, consent gate, model weight or adapter changes. SessionStart recomputes feedback against current policy, exclusions, claims and the 36-hour hold before displaying advice, so stale revoked feedback is not reused. This is feedback prediction on human labels, not a measured increase in engineering correctness. The current live outcome count remains zero, so no advisory was activated at delivery.

Verification for plugin `0.3.4+codex.20261018feedback`: `python3 -m unittest discover -s plugins/kausen-codex/tests -v` passed 18, `npm test` passed 12, `npm run typecheck` passed, `python3 -m unittest discover -s tests -v` in `kausen_feed/` passed 12, and `git diff --check` passed. Synthetic fixtures cover held-out activation, insufficient evidence, revocation and malformed ledger records. No model training was started for this change; the live feedback policy still has zero outcomes and no promoted advisory.

## Forge proof and training-label correction — 18 October 2026

The new bounded Forge runner and its synthetic-only verification are described in [FORGE_APPROVAL_RUNNER.md](FORGE_APPROVAL_RUNNER.md). A scope-matched, saved, one-use approval can trigger a local isolated base/head JavaScript test comparison from Crew. The proof is stored privately and ingested into Feed with training denied. The local learning ledger now keeps even human-adjudicated events quarantined for model training: an evidence reference is an assertion until Kausen validates a proof-to-label link. Existing human feedback may still update advisory calibration after consent and hold checks, but it cannot make a model-training item eligible by itself. The actual Mac Docker daemon was unavailable because Colima was stopped, so only the owned synthetic orchestration fixture ran.

## Random-init Kausen Mind prototype — 19 October 2026

The subsequent from-scratch run is documented in [MIND_SCRATCH_TRAINING.md](MIND_SCRATCH_TRAINING.md). This updates the earlier delivery's then-current statement that no source corpus had trained: one Qwen QLoRA candidate was recorded, then a separate 10.94M-parameter random-init byte-level model was trained locally. The saved policy now disables further automatic Qwen adapter training and enables the dedicated scratch path. The scratch model is research-only; its generated code remains repetitive and no engineering-quality gain has been measured.
