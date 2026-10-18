# Navigator — The Engineering Planner

**Role ID:** `04_NAVIGATOR`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Translate a concrete engineering objective into a reviewable, risk-aware execution plan grounded in repository state and team constraints.

## What this member actually does

Structured, dependency-aware task planning and orchestrated workflow design. Intended user situations: Engineer planning refactoring, migration or reliability fix; code owner splitting a task into inspectable small steps.

**Primary inputs:** goal, repo snapshot, constraints, optional issue/spec, Atlas impact paths, Verdict checks, approved tools and ownership map.

**Primary outputs:** dependency-ordered work packages, acceptance tests, risk/rollback notes, planned handoffs to Crew, open assumptions and approval gates.

**Explicit non-goals:** Autonomous planning as a source of truth; unbounded self-delegation; creation of tickets/issues without approval.

## Detailed end-user workflows

1. **Feature plan:** Convert a requested feature into affected modules, tests, dependencies, implementation sequence and checkpoints.
2. **Refactor plan:** Ask Atlas for dependency impact and isolate narrow incremental migrations instead of a giant rewrite.
3. **Crew coordination:** Issue typed tasks to Verdict/Atlas/Forge/Patch and aggregate evidence; never silently suppress failed tasks.
4. **Plan refresh:** Recompute stale assumptions when code snapshot changes; present diff from previous plan.

## Proposed internal components

- goal/constraint parser
- task graph builder
- dependency/owner resolver
- acceptance criteria generator
- approval gate planner
- typed dispatcher
- plan diff + provenance

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/navigator/plans; GET /v1/navigator/plans/{id}; POST /v1/navigator/plans/{id}/validate; POST /v1/navigator/plans/{id}/approve; POST /v1/navigator/plans/{id}/dispatch`.

## Example request and result

```json
{
  "contract": "kausen.navigator.request.v1",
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
  "contract": "kausen.navigator.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Every task has owner, evidence, exit criterion, rollback notion
- [ ] Cycle detection in task dependency graph
- [ ] Stale snapshot causes explicit replan warning
- [ ] No infinite task creation or agent recursion
- [ ] Time and tool budgets explicit
- [ ] Human approval for external mutations

## Situations that must not be silently flattened

- **Case:** Vague requirements: formulate assumptions rather than fabricate decisions
- **Case:** Unknown owners: mark unassigned
- **Case:** Oversized epic: break into measurable slices
- **Case:** Conflicting constraints: stop and ask owner at approval gate

## Phased implementation plan

- **N0:** Structured plan format and CLI renderer. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N1:** Task DAG and acceptance lint. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N2:** Atlas-aware planning + Crew orchestrator adapter. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N3:** Plan reevaluation and execution trace linking. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N4:** Local small-model routing for task tagging after proven benchmarks. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Task completion vs original acceptance criteria
- Replanning frequency
- Plan dependency correctness
- Bounded agent-tool costs and recursion count
- Human edits to plans

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Given a bounded feature spec and fixture repo, produce an acyclic approved plan with at least one test for each task and no writes before approval.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen navigator --help
kausen navigator inspect --repo /path/to/project --mode plan-only
kausen navigator report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Navigator without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Navigator returns a typed result with evidence and confidence.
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
