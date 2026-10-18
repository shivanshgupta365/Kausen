# Trace — The Runtime Diagnostics Investigator

**Role ID:** `07_TRACE`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Connect production-like runtime evidence to code revisions and architectural dependencies, identify supported root-cause hypotheses, and propose verifiable local reproduction plans.

## What this member actually does

Read-only incident correlation across traces, logs, errors and releases. Intended user situations: Developer debugging failed requests; on-call engineer correlating new errors with release changes; maintainer investigating intermittent regressions.

**Primary inputs:** opt-in sampled telemetry/events, deployment versions, traces/spans, sanitised logs, error signatures, graph snapshot, incident time window.

**Primary outputs:** timeline, correlated traces and changed symbols, ranked hypotheses with evidence, queries to reproduce, safe test/rollback recommendations.

**Explicit non-goals:** Always-on data hoovering; direct production execution or rollback; assuming correlation means causation; collecting PII/raw headers/secrets by default.

## Detailed end-user workflows

1. **Incident triage:** Select incident time window; summarize changed error rate and affected paths; cite event samples.
2. **Release correlation:** Link release SHA to new error signatures and Atlas affected dependencies; distinguish correlation from confirmed cause.
3. **Reproduction handoff:** Send minimized synthetic fixture to Forge for isolated local reproduction.
4. **Root cause validation:** Accept human outcome label and compare hypotheses against verified resolution.

## Proposed internal components

- OpenTelemetry-compatible read adapter (optional)
- log/error normalizer and redactor
- release timeline assembler
- trace-to-symbol linker
- hypothesis ranker
- incident evidence notebook
- Forge and Atlas handoff

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/trace/import; POST /v1/trace/incidents/analyze; GET /v1/trace/incidents/{id}; POST /v1/trace/incidents/{id}/forge-plan`.

## Example request and result

```json
{
  "contract": "kausen.trace.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.trace.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] No raw personally identifiable telemetry in training candidates
- [ ] Time windows and sampling bias displayed
- [ ] Unavailable deployment metadata flagged explicitly
- [ ] Results reproducible from stored sanitized fixture
- [ ] Read-only credentials by default
- [ ] No live instrumentation without approval

## Situations that must not be silently flattened

- **Case:** Clock skew: normalize timestamps and report uncertainty
- **Case:** Sampling gaps: avoid prevalence claims
- **Case:** Version mismatch: avoid assigning cause
- **Case:** Logs with prompts/secrets: quarantine and redact

## Phased implementation plan

- **T0:** Import sanitized JSONL telemetry fixture. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T1:** Trace/error grouping and version timeline. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T2:** Atlas dependency overlay. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T3:** Forge reproduction request + incident evidence export. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T4:** Optional read-only observability connectors and specialist reranking. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Time to evidence-backed hypothesis
- Hypothesis top-k validated root cause
- Pii leak rate (target zero)
- Trace correlation precision
- Replay fixture coverage

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Fixture with two releases and one new error signature produces a timeline and correctly states correlation, with no production writes or raw PII export.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen trace --help
kausen trace inspect --repo /path/to/project --mode plan-only
kausen trace report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Trace without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Trace returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.
