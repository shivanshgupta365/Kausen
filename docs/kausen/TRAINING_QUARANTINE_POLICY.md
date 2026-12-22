# Kausen training quarantine policy

Workspace-wide rule, reaffirmed 11 November 2026. This is the canonical operational policy for all chats and all current or future learning paths under Kausen. It supplements the blueprint; historical reports and command examples cannot waive it.

## Minimum hold

The minimum is **36 hours (129,600 seconds)**. Every source snapshot is timed from its timezone-qualified `capturedAt`. Moving an unchanged snapshot from quarantine to training intake preserves that timestamp; newly captured content starts its own hold. Do not substitute an older `quarantineStartedAt` for a newer capture. Missing, invalid or timezone-free timestamps block training; future timestamps remain waiting. At exactly 36 elapsed hours, the age check passes, subject to every other gate.

For review-derived feedback and task examples, **both the source review and the human adjudication must individually complete 36 hours**. An old review cannot make a new label immediately eligible. Derived datasets inherit all source age and authorization constraints; rebuilding, renaming, resuming, changing model families or manually invoking a trainer cannot bypass them.

This rule covers public/OSS and private repositories, raw-source and task datasets, feedback learning, from-scratch models, adapters and future voice or other specialist training paths. A source's availability or license alone does not satisfy the age or consent checks. New pipelines must implement this policy before use; documentation does not prove that an uninspected external script enforces it.

## Independent gates remain

After the hold, current training consent and rights, exclusions/revocations, claims, source hashes, sanitization and the second privacy scan, provenance/deletion lineage, repository-disjoint splits and path-specific evidence requirements still apply. Task examples additionally need their approved proof and human review. An eligible source is not automatically an eligible dataset or a permitted training run.

Read `.kausen-local/learning/automation.json`, repository policies and any path-specific policy before starting or resuming work. Preserve explicit pauses and scope limits. Do not enable flags, create consent, start a collector, train, upload or publish simply because 36 hours elapsed. This policy grants none of those permissions. The 24-hour capture refresh and legacy training cooldown are unrelated intervals, not a shorter quarantine. The hold is not a retention/deletion deadline.

## Implementation and chat visibility

- Shared duration and fail-closed age predicate: `plugins/kausen-crew/hooks/quarantine_policy.py`.
- Snapshot staging: `hooks/capture_local_context.py`; dataset preparation and advisory feedback: `hooks/local_learning.py`.
- Scratch and completion model authority: `training/train_mind_from_scratch.py`, also called by `train_mind_completion_loop.py` before use and at existing revalidation points.
- Task preparation/loading: `training/mind_task_data.py`, consumed by `train_mind_task_sft.py`.
- Legacy direct MLX helper: `hooks/run_mlx.py` checks current authorization, lineage, source ages and dataset hashes before importing MLX.
- Root and nested `AGENTS.md`, READMEs and the local Kausen work skill carry this rule. The source SessionStart hook includes it even when no snapshots were captured, and emits a read-only reminder when processing is paused.

Existing chats may hold stale context. Re-read root `AGENTS.md` and this file before learning work. Installed plugin copies need the updated source to receive the revised hook/skill; editing this repository does not prove host delivery or update already-running chats. Do not modify historical evidence, original capture times, private datasets or saved authorization to make them conform on paper.

On 11 November 2026, the affected hook files and skill in the local installed `0.3.9+codex.20261019eval` plugin were refreshed after verifying that they matched the original repository versions. Originals and a checksum receipt are under ignored `.kausen-local/maintenance/quarantine-policy-2026-11-11/`. A subprocess fixture verified that the installed paused SessionStart hook emits the rule without writing data. Actual host delivery to a newly opened chat remains to be observed; a future plugin reinstall may replace this local refresh.

## Verification

Run `python3 -m unittest discover -s plugins/kausen-crew/tests -v` for isolated policy and learning regressions. Fixtures may simulate timestamps to test boundaries; never backdate real intake. These tests do not train a model or start collection. Training smoke scripts are separate and are not required to check this policy.
