# Atlas — The Living Architecture Cartographer

**Role ID:** `02_ATLAS`  
**Type:** Standalone product  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Build a traceable versioned representation of a software system, distinguish what is directly observed from what is inferred, and help engineers plan changes before code is written.

## What this member actually does

Architecture, dependencies, contracts and change-impact software. Intended user situations: New engineer navigating a repo; senior engineer evaluating a migration; maintainer tracking dependency drift; developer asking what will break if an interface changes.

**Primary inputs:** repository files, language AST, package manifests, API/DB contracts, CI/deployment config, opt-in runtime telemetry, architecture assertions, base/HEAD snapshot.

**Primary outputs:** graph snapshot, provenance per edge, dependency path query results, impact analysis with unknowns, drift alerts and migration plan with validated assumptions.

**Explicit non-goals:** Pretend to know runtime topology from source code alone; automatically rewrite infra; assert inferred dependencies as observed facts; depend on Verdict UI.

## Detailed end-user workflows

1. **Explore architecture:** Index a project locally and browse symbols, packages, services, APIs, tables and dependency links with source navigation.
2. **What-if change:** Select a field/API/symbol, compute direct + bounded transitive dependencies, show evidence paths and uncertainty.
3. **Migration sequencing:** Produce ordered API/schema migration steps, compatibility tests, rollback notes and unverified constraints.
4. **Architecture drift:** Compare graphs across two commits and optionally against approved runtime traces; explain added/removed edges.

## Proposed internal components

- incremental parsers + graph builder
- typed node/edge provenance model
- schema/API/import analyzers
- graph versioning and diff
- dependency path query service
- impact simulation + migration planner
- runtime telemetry overlay (optional)

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/atlas/index; GET /v1/atlas/snapshots/{id}; POST /v1/atlas/impact; POST /v1/atlas/graph/query; POST /v1/atlas/migrations/plan`.

## Example request and result

```json
{
  "contract": "kausen.atlas.request.v1",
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
  "contract": "kausen.atlas.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Incremental reindex updates only changed partitions
- [ ] A source-backed dependency links to exact code/config evidence
- [ ] Graph queries terminate under configured depth/time bounds
- [ ] Deleted symbols retire edges in new snapshot without corrupting previous snapshot
- [ ] Inferential edges flagged as hypothesis
- [ ] Works without verdict or crew

## Situations that must not be silently flattened

- **Case:** Dynamic imports and reflection: unknown or inferred only
- **Case:** Polyglot monorepos: partial graph with coverage map
- **Case:** Generated clients: trace to contract source
- **Case:** Runtime telemetry may be stale: timestamp every edge

## Phased implementation plan

- **A0:** Static imports, symbols, manifests and versioned graph. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A1:** Contract edges, graph browser, impact traversal. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A2:** What-if change, graph diff, migration plan. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A3:** Runtime overlays, architecture drift and time-travel. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A4:** Specialized local model for graph retrieval/risk ranking after evaluation. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Edge precision/recall on human-labeled fixture
- Impact top-k recall with verified downstream consumers
- Incremental reindex time and graph query p95
- Confidence calibration for inferred relationships
- Architecture drift false-alert rate

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `A fixture repo with explicitly linked API consumers yields a reproducible bounded path from changed contract to consumers with evidence references and proper unknowns.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen atlas --help
kausen atlas inspect --repo /path/to/project --mode plan-only
kausen atlas report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Atlas without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Atlas returns a typed result with evidence and confidence.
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
