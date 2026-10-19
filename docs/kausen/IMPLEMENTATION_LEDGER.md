# Kausen implementation ledger — 18 October 2026

This ledger separates runnable source from the target in `docs/blueprints/v1.0/`. Historical sections in other documents describe the state when they were written.

Source blueprint: `KAUSEN_COMPLETE_FROM_ZERO_TO_END_ALL_CREW_v1.0.zip` (SHA-256 `935a3914b7a1f78df25d23bc731313eca0473369ebb5d37c53dc425da2de3baa`). The versioned blueprint retains its manifest, 21 current docs, eight crew specs, six templates and legacy reference archives. The Feed source was copied to `kausen_feed/` and changed for this integration; compare it with the original ZIP for its unmodified provenance.

## Baseline and permissions

- Local Git branch `main`, HEAD `fd2237177ef626aa793bf8cb856aaf38ae066734`. The product source and documentation are uncommitted; no reset or remote operation was performed.
- Apple M2, arm64, 8 GiB RAM; Node 22.23.1, Python 3.11.9. Colima is installed but stopped. No approved isolated Forge runner is configured.
- Separate AgentCode/AgentArch directories were not found in the searched project locations. The actual baseline is this Kausen checkout: `src/verdict`, `src/atlas`, `src/core`, and the personal plugin. The ZIP Feed is now imported under `kausen_feed/`.
- Current saved `.kausen-local/learning/automation.json` has `enabled=true`, `destination=local-only`, `trainAutomatically=false`, `scratchTrainingEnabled=true`, `trainingMode=from-scratch-only`, and `automaticPromotion=false`. The older Qwen worker is disabled; scratch training is explicitly invoked and remains a research candidate. Holds, exclusions and claims are checked by the trainer.
- Historical resumed intake counts and training status below are snapshots from earlier stages; they are not current policy. The current filtered dataset and scratch-run measurements are recorded in `MIND_SCRATCH_TRAINING.md`.

## Capability status

| Component | Status | Current evidence | Next gap |
|---|---|---|---|
| Core | Partial | `src/core/git.ts`, `source.ts`, `evidence.ts`: committed snapshots, TS/JS parser, typed evidence and local Feed bridge | broader languages, versioned migrations, evaluated confidence |
| Feed | Partial | `kausen_feed/kausen_feed/`: SQLite, outbox, bounded receiver, cursor reads, one-shot Core adapter | rights registry, stronger DLP, general consumer cursors and deletion lineage |
| Verdict | Partial | `src/verdict/review.ts`: direct removed-export candidate with base/head lines | broader review rules, real false-positive measurement |
| Atlas | Partial | `src/atlas/map.ts`, `impact.ts`: source-backed import map, graph diff and bounded reverse impact with unknown edges | contracts, measured impact accuracy |
| Forge | Partial | `src/forge/plan.ts`, `run.ts`: immutable plan, exact one-use saved approval, bounded local Docker base/head comparison, private proof and Feed receipt; synthetic orchestration fixture passed | real Docker isolation acceptance, test selection and candidate attribution |
| Navigator | Partial | `src/navigator/plan.ts`: bounded five-task DAG with acceptance and approval gates | execution state and outcome tracking |
| Patch | Partial | `src/patch/propose.ts`: unique removed-export modifier proposal, never applied | scratch-worktree validation and gated apply |
| Sentinel | Partial | `src/sentinel/scan.ts`: added-line credential and workflow pattern checks without raw values | dependency/CI evidence and false-positive evaluation |
| Trace | Partial | `src/trace/analyze.ts`: explicit bounded four-field JSONL release/error correlation | opted-in adapters and incident evaluation |
| Curator | Partial | `src/curator/audit.ts`: Feed count/reason audit and pure eligibility gate; Feed curation/receipts remain default denied | verified human labels, lineage, revocation/export policy |
| Crew | Partial | `src/crew/run.ts`: eight-role report, automatic Forge proof only under a scope-matched saved approval, Feed receipts and per-role learning event IDs; plugin gates cautious advisory calibration on held-out labels | verified proof-to-label handoff, engineering-quality evaluation, durable orchestration and proof/apply handoff |
| Mind | Experimental research candidate | local random-init byte model plus BPE code-completion run; 11.53M parameters, 1,000 steps, repository-held-out continuation metrics; no promotion | executable coding tasks, broader frozen evaluations, quality and safety gates |

## Owned Crew evaluation — 19 October 2026

`src/eval/crew.ts` adds `kausen eval crew --format text|json`. It generates a temporary owned Git history with a removed export, a benign edit, one direct and one unknown import, a fake credential, a workflow permission expansion, a test declaration and explicit four-field telemetry. The CLI evaluates all eight role contracts plus Crew coordination: 20/20 checks passed in the development fixture. It removes the temporary repository and evidence store afterward. The result is `owned_synthetic_fixture`, `trainingEligible=false`, and `modelQualityClaim=null`; it is a regression scorecard, not real-project precision or a reward label.

The installed plugin hashes the compiled Kausen CLI modules and runs this scorecard once per binary digest when the saved automatic analysis policy is enabled. It caches the result privately, warns Codex when a check fails and does not change role heuristics, execute the fixture test, train a model or promote an adapter. The next quality milestone is a separately sourced, rights-cleared, frozen multi-repository benchmark with genuine reviewer outcomes and a time holdout.

## Automatic Crew analysis update — 19 October 2026

The installed plugin's trusted SessionStart and SessionEnd hooks can now analyze the opened, consented Git repository's latest committed change against its first parent. The new `autoCrewAnalysis` switch is independently checked alongside active processing, current repository policy, exclusions, claims and source-collection consent. Each base/head/policy version is cached under `.kausen-local/plugin-data/crew-auto/`; rerunning a session reuses the counts-only result. It records all available roles through the existing Crew/Feed contracts. Trace remains inactive without explicit telemetry. `--analysis-only on` prevents Forge from reading or consuming any saved execution approval, and no Patch is applied. The new summary has no source text or raw secret value. This improves automatic coverage and the flow of observable events, but it is not an independently verified correctness label or model reinforcement learning.

Verification after this slice: `npm test` passed 13 TypeScript tests; `npm run typecheck` passed; `python3 -m unittest discover -s plugins/kausen-codex/tests -q` passed 21 plugin tests. An owned temporary Git fixture completed the real CLI automatic-analysis path and cache reuse. The fixtures cover no-execution despite a saved Forge approval, summary shape and secret exclusion, disabled policy, caching, claims, and revocation. The installed SessionStart hook was replayed in this Kausen project; its sole committed HEAD has no parent, so the automatic comparison correctly skipped. Real Codex hook delivery in another opened project and a real isolated Docker proof remain unverified. No code was pushed.

## First integrated workflow

`kausen evidence review --repo PATH --base REF --head REF --format text|json` calls the existing Verdict and Atlas functions. It produces a source observation, Atlas relationship observation, one hypothesis per Verdict candidate, and one Forge test plan per candidate. All records carry exact commits, source references, producer and content digest. The Python one-shot bridge uses Feed's validated intake and one SQLite transaction; it returns stable receipts and `quarantined / training_disabled_no_verified_outcome`. The command makes no network request and executes no target-repository code.

The imported Feed starter was hardened at the intake boundary: strict envelope IDs, bounded nesting and size, redaction rejection, conflict rejection, generic HTTP errors, Core evidence digest validation, transactional receipts and curation. Legacy `verify`, `approve`, and `export` are closed because their previous host execution and self-asserted passing evidence did not meet the new approval/proof gate. Other manual Feed collectors remain available but are not enabled by this workflow.

### Fixture report, not a real-repository defect

The owned temporary Git fixture removes `legacy` from `src/lib.ts` while `src/main.ts` still imports it. Verdict emits one candidate with base/head lines; Atlas records the direct and unknown import relationships; Forge reports `needs_approval` because a committed test file exists. Feed stores four records and returns four training-denied receipts. Replaying the same range returns four duplicates and the same receipts. A benign range produces no candidate or Forge plan. The `classifyFixtureRuns` helper labels supplied synthetic pass/fail pairs with `evidenceOrigin=synthetic_fixture`; it does not assert that any repository test ran.

## Top ten integration gaps

1. Reconcile the active background capture/training worker with Core and Feed evidence policy; keep separate datasets and original holds.
2. Extend and version the shared evidence contract across all producers.
3. Replace basic redaction with reviewed secret and path isolation before broader intake.
4. Add general consumer cursors, replay and deletion lineage beyond Core receipts.
5. Calibrate Verdict candidates against human outcomes and real reproductions.
6. Implement an isolated Forge runner with approval bound to exact snapshot and command.
7. Require verified outcomes, current consent and revocation before any Curator eligibility.
8. Measure Atlas graph differences and impact prediction quality beyond owned fixtures.
9. Extend the bounded Navigator and Patch proposals with proof-bound lifecycle state.
10. Extend Sentinel/Trace evidence and Mind engineering evaluations beyond pattern and loss checks.

## Next three tasks

1. Build the approval-bound isolated Forge runner and compare base/head under the same environment.
2. Measure Atlas graph and impact quality on a held-out licensed fixture corpus.
3. Add proof-bound Navigator state and scratch-worktree Patch validation.

## Limits

Verdict supports a narrow TS/JS direct-import case; aliases, re-export chains, non-JS languages and runtime behavior remain unknown. Atlas relationships are parser observations. Forge test discovery uses committed TS/JS test paths and does not validate scripts or run them. Feed's filters are best effort, and its imported collectors are a local development bridge. The new Core evidence contract stores metadata and source references, not raw source content. A later Kausen Mind scratch research run and its limitations are recorded in [MIND_SCRATCH_TRAINING.md](MIND_SCRATCH_TRAINING.md).

## Kausen Mind random-init training — 19 October 2026

Added a separate local MLX path in `plugins/kausen-codex/training/` that initializes every model weight randomly and uses a reversible UTF-8 byte vocabulary. It imports no pretrained model or tokenizer and performs no network requests. The current saved policy disables the older automatic Qwen QLoRA trainer while leaving bounded local collection enabled.

The completed research checkpoint has 10,944,258 parameters (6 decoder blocks, width 384, six attention heads, MLP width 1,536), 6,200 cumulative steps, batch size 2 and 256-byte context. It uses the current sanitized repository-disjoint dataset (2,081 train, 209 validation and 683 test records; 12,748 train windows). Full-split initial/final validation loss was 5.779/2.529; full test loss was 2.750 over 4,373 windows. These byte-level losses are not a coding benchmark. A local generation smoke showed repetitive output, so the checkpoint remains `research-only` and is not promoted or deployed. The 43.8 MB safetensors file and run logs stay under ignored `.kausen-local/learning/scratch-runs/`.

## Kausen Mind code-completion improvement loop — 19 October 2026

`plugins/kausen-codex/training/train_mind_completion_loop.py` adds a bounded local loop: it learns byte-level BPE from code files in the training repositories only, trains masked suffix completion from random weights, selects checkpoints using validation, and stops after a non-improving round. The run used 1,528 training, 172 validation and 390 repository-held-out test code records, a 1,024-token vocabulary, 11,533,312 parameters and 1,000 steps. Validation NLL improved from 3.194 to 2.223 nats per target byte; held-out continuation NLL was 2.305 and top-1 accuracy 9.69%. It exactly generated 0/16 sampled 24-token continuations, so coding quality is still poor and unverified.

The local overlap diagnostic found zero exact train/test records, 1.15% sampled held-out target 32-byte windows matching training text, and zero sampled generated 32-byte windows matching training text across 16 generations. This limited heuristic does not prove absence of memorization. The 46.1 MB best checkpoint and learned tokenizer remain under ignored `.kausen-local/learning/scratch-runs/`; training data and weights were not uploaded. No adapter or model was promoted.
