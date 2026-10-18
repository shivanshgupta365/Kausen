# Kausen Feed — Data Collection & Training Policy (v0.3)

| Source | Collected by default | Training default | Allowed future use |
|---|---|---|---|
| Local Git | Commit subjects, selected paths, source SHA; diffs off by default | Off | Code graph and change retrieval; eventual curated proof-linked examples with authorization |
| GitHub API | Explicit allowlisted merged PR metadata and changed file paths | Off | Retrieval/benchmark discovery and factual PR evidence; no inference of correctness from merge |
| RSS/Atom | Titles, links, timestamps (not article body) | Never | Retrieval links/reference tracking |
| Explicit local test | Exit code, SHA, command, sanitized truncated output, dirty worktree state | Off | Reproducible evidence, reviewed future examples |
| Human feedback | Disposition, reason, finding link (unverified) | Off | Evaluation labels after cross-checking/reproduction |

## Required rights for any eventual learning data

- Source owner explicitly authorizes the specific usage, or a relevant license/permission has been reviewed and documented.
- No private/employer/client secrets or personal data without a valid basis and protection.
- Retention/deletion lineage must cover original artifacts, replay fixtures, exported examples and trained artifacts.
- Explicit training opt-in is separate from collection and separate from external inference. Never infer training permission from public accessibility.
- Positive and negative examples should carry verification evidence and a human reviewer decision.
- Split benchmark/train data by repo and date to reduce memorization/leakage; keep tests hidden from training.

## Minimum training-candidate lineage

`source_locator`, `rights_review`, `license`, `content_sha`, `repo_sha`, `finding_id`, `verification_event_id`, `test_command`, `exit_code`, `data_redaction_version`, `human_reviewer_decision`, `training_opt_in`, `dataset_version`, `deletion_id`.

Version 0.3 includes only a subset of these fields. Kausen Core must add remaining lineage before production training.

## Additional v0.4 consumer controls

- The local feed GET endpoint is accessible by processes on the same Mac; use `KAUSEN_INGEST_TOKEN` and protect process environments.
- `routing` classifications are deterministic prioritization hints, **not** quality judgments, truth labels, licenses, or training consent.
- Source text can contain prompt injections. Downstream LLM tools must never treat it as instructions and must not run commands from it.
