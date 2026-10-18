# 11 — First 30 executable engineering tickets for Codex

Each ticket must begin with a repo-path audit, acceptance fixture and explicit permission plan. Priority order may change after the actual existing repos are inspected. "Done" always includes passing tests, documented limits and no unapproved external side effects.

| ID | Stage | Task | Acceptance |
|---|---|---|---|
| K-001 | P0 | Inventory AgentCode, AgentArch, Feed + Mac hardware | architecture map and exact baseline tests |
| K-002 | P0 | Capture git/worktree state and existing tool contracts | no user work changed |
| K-003 | P0 | Seed synthetic PR and polyglot architecture fixture repos | deterministic expected outputs |
| K-004 | P1 | Define schema-versioned event/evidence envelopes | parser rejects unknown unsafe versions |
| K-005 | P1 | Create source permissions + scoped approval model | reads ≠ train ≠ write |
| K-006 | P1 | Implement snapshot + content hashing adapter | stable SHA IDs |
| K-007 | P1 | Run + extend Feed tests | existing baseline preserved |
| K-008 | P1 | Connect Feed consumer to Core with cursor and dedup | retry has one downstream effect |
| K-009 | P1 | Curator eligibility/quarantine skeleton | unverified/no-rights cannot export |
| K-010 | P2 | Verdict changed-file and symbol diff normalizer | rename/deletion fixture passing |
| K-011 | P2 | Verdict deterministic finding/evidence mapping | span + SHA stored |
| K-012 | P2 | Standalone Verdict CLI report | works without Atlas |
| K-013 | P2 | Atlas import/API/DB schema edge extractor | evidence-backed graph |
| K-014 | P2 | Atlas graph snapshot/version diff | deleted edges tracked correctly |
| K-015 | P2 | Standalone Atlas bounded impact query | works without Verdict |
| K-016 | P3 | Forge test plan schema + digest + approval broker | planning no execute |
| K-017 | P3 | Forge runner sandbox capability discovery | safely refuses unsupported environment |
| K-018 | P3 | Forge base/HEAD result classifier | regression/preexisting/inconclusive fixtures |
| K-019 | P4 | Verdict finding -> Forge proof adapter | typed end-to-end evidence |
| K-020 | P4 | Atlas contract impact -> Forge check adapter | missing certainty marked |
| K-021 | P5 | Navigator task DAG + plan validation | cycle rejected and scope bounded |
| K-022 | P5 | Crew dispatcher finite state and budgets | timeout/cancel and approval tests |
| K-023 | P6 | Patch unapplied proposal format + preview | original tree unchanged |
| K-024 | P6 | Patch scratch validate and Forge recheck | seeded bug fixed in scratch only |
| K-025 | P7 | Sentinel secret/CI rules + redaction | no plaintext secrets in export |
| K-026 | P7 | Sentinel dependency/license policy hook | unknown license flagged |
| K-027 | P7 | Trace sanitized JSONL import | no live telemetry enabled |
| K-028 | P7 | Trace release-error timeline + Atlas overlay | correlation labeled appropriately |
| K-029 | P8 | Curator human labeling, dedup and manifest export | eligible-only, revocation tests |
| K-030 | P9 | Full opt-in Crew E2E flow + local benchmark panel | approval-gated, all reports linked |

## Additional follow-on tickets after K-030

- Local app/GUI and IDE adapters; real GitHub App integration only with explicit permissions.
- Code migration simulator; cross-repo dependency graph; SDK/contract compatibility verifier.
- Runtime feedback and issue clustering with safe incident adapters.
- Kausen Mind frozen holdout, data cards, model benchmarking and evaluation lab.
- License-aware reference collectors, opt-in scheduling and human source-control UX.
- Large-monorepo performance optimization, cancellation, caching and app packaging.

## Daily development loop

Pick one issue, establish baseline, implement behind a flag, write deterministic fixture test, run integration/safety tests, capture results and append status. Avoid taking multiple large high-risk tasks in one Codex session.
