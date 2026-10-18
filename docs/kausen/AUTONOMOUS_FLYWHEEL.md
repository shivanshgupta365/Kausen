# Kausen autonomous learning flywheel

**Status:** Local collection and a governed metadata event ledger are implemented; dataset curation and model training are not.
**Operating mode:** Local Mac, Codex-operated, no external service by default.

## What “Codex only” can mean

Codex can be the sole operator: its local plugin hooks collect eligible workspace context, and Codex can orchestrate curation, data checks, training jobs, evaluation, and candidate software changes. Codex cannot modify or fine-tune its own hosted model weights. Kausen Mind therefore needs a separately licensed local model and local training runtime. That runtime is controlled by Codex and runs on this Mac; it is not the Codex model itself.

The Mac profile recorded in `BASELINE_AUDIT.md` has 8 GiB RAM. That supports collection, deterministic analysis, evaluation orchestration, and potentially small quantized-model experiments, but it is a severe constraint for training. The system must measure actual memory/time before enabling training and may need to use retrieval and rule/prompt improvements instead of weight updates.

## Data flow

```text
Codex workspace hooks
  -> local context snapshots + minimal activity events
  -> provenance and rights gate
  -> sanitized candidate queue (uncertain items quarantined)
  -> adjudicated examples with reproducible outcomes
  -> versioned train/validation/holdout datasets
  -> local Kausen Mind training job
  -> frozen benchmark + regression replay
  -> candidate model or software change
  -> automatic promotion only when every configured gate passes
  -> rollback pointer and deletion lineage
```

The local dataset and model registry live under the user data directory, outside Git. Nothing is uploaded or committed automatically.

## Automatic collection scope

- On Codex session start, snapshot eligible files in the active workspace. After supported Codex tool calls and at session end, refresh changed files and append minimal activity metadata.
- With the explicit Mac discovery policy enabled, inventory Git repositories under the user's home directory once per day. This reads repository metadata only (root path, current revision, and presence/name of a root license file). New roots default to training-denied; a separate Mac-wide user consent attestation may be recorded, but it does not verify repository ownership or licensing.
- With the separate source-collection opt-in enabled, collect supported text/code files from discovered Git repositories into a local quarantine (up to 5,000 files and 64 MiB per repository, 512 MiB per run). Each snapshot records provenance and starts with `rightsStatus: unverified` and `trainingEligibility: quarantined`. It refreshes at most daily, stays outside the repository, and is deleted by the repository-level deletion command. Quarantined code is never read by a trainer.
- Keep each captured repository quarantined for a 36-hour claim window. A local macOS LaunchAgent checks every five minutes. It stages expired, unclaimed manifests and bounded source snapshots in `~/.kausen/plugin-data/training-intake/`, then removes the duplicate quarantine copy only after the intake write succeeds. A claim sidecar can block this transition; there is no public notification channel. Intake is not a training dataset: consent, reviewed license/rights, validated sanitization, and a working training pipeline are still required before training.
- A workspace must be open in Codex for its hooks to run. This is not a Mac-wide file watcher and does not collect unopened folders or arbitrary app activity.
- Do not store raw prompts, full tool output, shell command text, credentials, or secrets in the training event stream. If later learning needs a task description or review result, capture only a structured, redacted, explicitly allowed field.
- Keep local context retrieval separate from training consent. Capturing a file for local analysis does not make it training data.
- Capture is best effort. A filter miss is possible; local snapshots require inspection, retention limits, deletion controls, and never flow directly into a trainer.

## Eligibility and quarantine rules

Each repository has independent settings for local analysis, event retention, and local model training. Defaults for new roots are: local analysis enabled only through the installed workspace hook; event retention limited to sanitized metadata; training disabled until the user sets a per-repository training policy. This is a one-time policy choice, not a recurring prompt.

An example may enter a training dataset only when all checks pass:

1. Repository origin and commit provenance are recorded.
2. The repository owner or user has authorized local training for that repository. A Mac-wide attestation records the user's consent to local collection/training but does not verify ownership of third-party or collaborator-owned code.
3. A license/policy check permits the intended use. Unknown or incompatible rights are quarantined.
4. Secret and personal-data scans pass; uncertain scans are quarantined for review.
5. The example has an outcome label from an explicit adjudication or reproducible deterministic verification. Model-generated text alone is not a ground-truth label.
6. Near duplicates are removed and examples are split by repository and time so the holdout does not leak into training.
7. Provenance points to every source event and artifact, with deletion lineage.

Quarantined items are inspectable and deletable, but are never sent to training. Revoking a repository's training permission prevents future eligibility and removes its examples from future datasets; deleting derived model artifacts requires retraining from a clean dataset and is recorded as such.

## Training and promotion policy

- Training starts automatically only after a configured minimum batch of newly eligible examples, a bounded resource budget, and an idle/local-power condition are met. A user can pause or disable this policy globally or per repository.
- Each job uses a pinned trainer, base-model identifier, dataset manifest, hyperparameters, seed, and environment fingerprint. Inputs, logs, outputs, and resource usage remain local.
- A candidate is promoted only if it passes frozen holdout metrics, repository-disjoint evaluation, regression replay, privacy/license checks, and a configured non-regression threshold against the current version.
- Failed candidates are archived with the reason and never become active. The previous model and software configuration remain available for rollback.
- Automatic software self-improvement follows the same candidate pattern: Codex proposes a patch in an isolated worktree, runs the permitted local checks, compares against the benchmark, and can promote only to a local candidate branch. It never auto-pushes, merges, deploys, or runs destructive commands.
- Training should initially target narrow behaviors (finding validity, ranking, test selection), not generic code generation. Repo-specific facts stay in retrieval and are not baked into weights.

## Required components before calling the flywheel implemented

1. Versioned event schema and consent/policy registry.
2. Local event store with inspect, export, retention, and deletion operations.
3. Provenance, license, secret/PII screening, quarantine, and adjudication queue.
4. Deterministic dataset builder with deduplication and repository/time splits.
5. A local trainer adapter with hardware/resource preflight and resumable jobs.
6. Frozen evaluation suite and candidate registry with promotion/rollback.
7. Codex orchestration that schedules bounded work and reports failures without disrupting a Codex task.

## Current implementation boundary — 17 October 2026

The local plugin and CLI share `.kausen-local/learning/`. Owner-attested local consent, bounded source capture, the 36-hour hold, claim checks, second-pass filtering, versioned repository-disjoint datasets, MLX QLoRA candidates, baseline/candidate loss evaluation and evidence-backed advisory bandit updates are implemented. Canonical code and private data live inside the Kausen project. An hourly Codex heartbeat and trusted plugin hooks trigger processing. The LaunchAgent was unloaded after macOS denied access to the Desktop project.

Actual user snapshots remain under their original hold; a complete two-step training/evaluation run has been demonstrated on owned synthetic fixtures. No evidence-backed real feedback or engineering-quality improvement is claimed. The trainer learns source-language-modeling adapters as an explicitly authorized local experiment; repository facts should still be retrieved for engineering work. Codex-hosted weights are unchanged. Full LLM reinforcement learning, time-separated near-duplicate holdouts, frozen engineering benchmark promotion, autonomous software patches, idle/power scheduling, and resumable interrupted runs remain unimplemented. Detailed evidence and limits: [LOCAL_LEARNING_DELIVERY.md](LOCAL_LEARNING_DELIVERY.md).

## Verification milestones

- **M0 — Collection audit:** inspect captured files/events; prove local-only storage, exclusions, size bounds, and delete behavior.
- **M1 — Governed events:** CLI and plugin event schema, per-repository default-deny policy, provenance, quarantine, consent revocation and repository-level deletion are implemented. Export, retention expiry and automated rights verification remain.
- **M2 — Dataset/evaluation:** deterministic dataset manifests and repository-disjoint holdout; evaluation baseline before any training.
- **M3 — Local training experiment:** only if hardware preflight and a compatible licensed base model succeed; compare against M2 baseline.
- **M4 — Autonomous candidate loop:** threshold-triggered training and isolated software/model candidates with automatic gate evaluation and rollback.

The 36-hour window is a local hold period. Eligibility uses the separately recorded ownership or license authorization, current consent, claims, validation and minimum split sizes. The worker can now train eligible local candidates after this hold; absence of a claim alone does not grant authorization.

Each milestone must report commands, actual results, resource use, and unsupported cases. Passing one milestone does not imply later milestones are complete.
