# Ranked backlog

**18 October 2026:** The current top ten gaps and the first three executable tasks are in [IMPLEMENTATION_LEDGER.md](IMPLEMENTATION_LEDGER.md). The rows below include historical planning states; the local evidence bridge, imported Feed receiver, default-denied Curator receipt, and fixture-only Forge plan are now implemented. Automatic learning is paused.

| Rank | Work | Done when |
|---|---|---|
| P0 | Baseline and project rules | Bundle, observed capability matrix, current/target architecture, and this backlog are present |
| P0 | Offline Git snapshots and source refs | Commit refs resolve safely; supported files and exact lines come from those commits |
| P0 | Atlas direct module map | Static imports and exports are represented with line evidence; unresolved imports are explicit |
| P0 | Verdict removed-export candidate | A removed direct export still imported at head is reported as a candidate; benign and empty diffs yield no finding |
| P1 (implemented, unverified) | Opt-in local multi-repo context index | Explicitly registered roots produce local working-tree TS/JS graph snapshots with provenance and removal; no source text or network transfer |
| P1 (partial, unverified) | Context retrieval | Current path/export/import search returns source lines across registered roots; richer semantic retrieval and user-facing context assembly remain |
| P1 | Runtime trace intake | Runtime/log intake is separately consented, redacted, and classified with source-of-truth and retention metadata |
| P1 (partial) | Feedback and evaluation event store | Atlas/Verdict run summaries and adjudications are locally recorded with consent, provenance, quarantine, inspect and delete; export and retention expiry remain |
| P1 (partial) | Autonomous flywheel foundation | CLI per-repository policy, schema-versioned events, provenance, quarantine and deletion are implemented; plugin integration and automated rights verification remain |
| P1 | Dataset and evaluation pipeline | Eligible adjudicated examples create reproducible manifests with deduplication and repository/time-separated holdouts; baseline metrics are frozen |
| P2 | Local Kausen Mind training adapter | A licensed local base model and trainer pass hardware preflight; jobs are bounded, resumable, local-only, and evaluated against frozen baselines |
| P2 | Autonomous candidate promotion | Threshold-triggered candidates promote only after all regression/privacy/rights gates pass and can be rolled back; no auto-push/merge/deploy |
| P1 | Working-tree and path-alias support | Dirty and tsconfig-based cases preserve correct revision identity and resolution evidence |
| P1 | Targeted proof runner | Approved commands execute in isolation with timeout and base/head attribution |
| P1 | Real repository evaluation | User-selected codebase yields a documented false-positive and missed-edge review |
| P2 | Incremental graph, impact and contracts | Measured indexing gain and a checked dependency path on fixtures |
| Later | Crew and specialist models | Only after standalone products, consented data governance, and evaluation establish a need; no automatic training |

The first delivery completes the P0 rows. Priorities after that depend on observed behavior, not the master spec alone.

## Local-learning follow-up — 17 October 2026

The local dataset/QLoRA candidate/feedback slice is delivered; see LOCAL_LEARNING_DELIVERY.md. Next ranked work: (1) frozen engineering benchmark and authentic outcome labels; (2) near-duplicate/time holdouts and explicit retention expiry; (3) evaluated local adapter inference with rollback; (4) bounded LLM reinforcement-learning experiments only after validated rewards. Hourly Codex scheduling is enabled; standalone LaunchAgent is unloaded due to Desktop access denial.
