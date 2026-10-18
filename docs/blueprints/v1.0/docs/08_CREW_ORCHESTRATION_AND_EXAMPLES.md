# 08 — Crew operating model, detailed user journeys and handoffs

## Why Crew exists

Crew is an **optional human-supervised workflow**, not another standalone PR reviewer and not a swarm with unbounded control. It composes independent modules only when there is a concrete user job with verifiable acceptance criteria.

## Example 1 — Detect a payment retry regression

1. User selects local diff and asks Verdict to review it.
2. Verdict parses changed symbols, deterministic checks and requests Atlas paths if available; outputs suspected duplicate-payment risk with file/line evidence.
3. Navigator may propose proof and fix tasks with acceptance test; no code is executed yet.
4. Forge generates exact test plan for base and HEAD and asks for per-plan approval.
5. Approved sandbox runs produce `confirmed_regression` only if comparative evidence supports it.
6. Patch proposes a minimal idempotency-key edit in a scratch copy; shows diff.
7. Forge reruns exact targeted test; new result stored and linked.
8. Sentinel checks new dependency/CI/security exposure if relevant.
9. User accepts/rejects the patch and remains in control of actual worktree/merge.
10. Curator checks source rights, human decision and proof artifacts; only eligible data can become training candidate.

## Example 2 — Plan a schema migration *before* code changes

1. User asks Atlas what depends on a field and opens versioned graph.
2. Atlas identifies observed consumers and inferred possible consumers, with source links and missing coverage.
3. Navigator proposes a staged migration: introduce new field, dual-read, deprecate old, monitor, remove old and rollback.
4. Verdict checks each incremental PR for schema contract violations.
5. Forge, with approval, runs compatibility tests on both branches.
6. Trace may overlay sanitized runtime usage of old field, if telemetry was opted in.
7. Curator receives reviewed outcomes for future ranking, never raw proprietary schemas by default.

## Example 3 — Diagnose runtime incident

1. User imports scrubbed traces and deployment SHA into Trace.
2. Trace correlates a new error with release window while explicitly labeling sampling gaps.
3. Atlas offers source-backed impacted dependency paths; Verdict highlights risky changes in the release diff.
4. Forge proposes an isolated reproducer of the observed error; Patch remains unapplied until validated.
5. Navigator maintains bounded tasks, owner approvals and rollback plan.
6. Curator records validated root-cause label only after human outcome confirmation.

## Example 4 — Sentinel catches a supply-chain risk

1. A PR changes CI workflow permissions and adds a new dependency.
2. Sentinel runs local static policy rules and emits a redacted finding.
3. Verdict includes the result with an evidence link, not a second duplicate comment.
4. Navigator proposes scoped remediation; Patch suggests minimal workflow permission change; Forge runs policy fixture if safe.
5. Security evidence stays restricted; Curator denies raw secret material.

## Operational coordination rules

- Shared pinned snapshot or explicit staleness warning.
- Only one approval broker; modules cannot escalate privileges by talking to each other.
- A typed finding includes `evidence_refs`, `certainty_class`, `coverage` and `policy_version`.
- Deterministic first: use language model only when justified by measured benefit.
- User can opt out of any module; missing modules yield degraded-but-honest results.
- Crew max steps, max retries, max tokens, max runtime and max subprocess count are configurable; default low budgets.
- Existing apps can remain separate repos; use adapters and gradual integration.

## UI concept

- **Workspace:** repository selector, branch diff, graph version and privacy mode.
- **Review:** Verdict comments with evidence and 'request proof' action.
- **Architecture:** Atlas graph map, path evidence, what-if preview and migration sequence.
- **Proof lab:** Forge plan/approval status, base vs HEAD test record, replay controls.
- **Work plan:** Navigator task DAG, gates, changed file list and owner decisions.
- **Fixes:** Patch previews and scratch validation; apply only with approval.
- **Risk:** Sentinel finding triage, advisory freshness and secret-free notices.
- **Runtime:** Trace incident timelines with data-source sampling coverage.
- **Learning:** Curator source rights, human labels, dataset candidate queue and revocations.
- **Model lab:** Kausen Mind route comparisons, frozen eval metrics, model registry and rollback.

## Non-functional crew requirements

Crash recovery and cancellation, scoped authorization, event ids, per-run costs, local offline mode, accurate source citations, and ability to export a redacted audit report. Agent count and fancy multi-agent visualizations are not success metrics.
