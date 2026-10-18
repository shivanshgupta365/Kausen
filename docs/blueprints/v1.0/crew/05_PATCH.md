# Patch — The Controlled Fix Engineer

**Role ID:** `05_PATCH`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Produce the smallest justified code edit addressing a verified issue, then rerun relevant proofs without mutating the user worktree unexpectedly.

## What this member actually does

Minimal corrections with tests, review and rollback. Intended user situations: Engineer asking for a safe local fix; reviewer evaluating a suggested PR correction.

**Primary inputs:** verified or unverified finding, repo snapshot, constraints, relevant code spans, Forge proof, Atlas impact, edit permission.

**Primary outputs:** unapplied patch proposal, explanation, expected test changes, applied-to-scratch-worktree result only after permission, updated Forge evidence.

**Explicit non-goals:** Automatic merges, branch pushes, irreversible refactors, secret modifications, hiding failing tests or broad formatting unrelated to the issue.

## Detailed end-user workflows

1. **Propose:** Generate minimal unified diff in an isolated working copy; show assumptions and affected APIs.
2. **Validate:** Run static checks and Forge proofs after explicit execution consent.
3. **Apply on approval:** Apply only to nominated target/worktree after showing diff and obtaining write scope.
4. **Rollback:** Produce reverse diff and exact provenance, without wiping unrelated user changes.

## Proposed internal components

- patch proposal generator
- scope/ownership validator
- diff minimizer
- symbol and contract checker
- scratch-worktree adapter
- Forge validation client
- human approval and audit bridge

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/patch/proposals; GET /v1/patch/proposals/{id}; POST /v1/patch/proposals/{id}/validate; POST /v1/patch/proposals/{id}/apply; POST /v1/patch/proposals/{id}/rollback-plan`.

## Example request and result

```json
{
  "contract": "kausen.patch.request.v1",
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
  "contract": "kausen.patch.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] No writes outside approved paths
- [ ] Baseline worktree state unchanged by propose/validate
- [ ] Patch applies cleanly to specified content hash
- [ ] Redaction of secrets in diff artifacts
- [ ] Tests unchanged unless specifically justified
- [ ] Change size vs outcome documented

## Situations that must not be silently flattened

- **Case:** Merge conflicts: stop and rebase plan
- **Case:** Generated files: change source-of-truth generator instead
- **Case:** Unknown runtime semantics: show caveat and request targeted test
- **Case:** Failed validation: never mark fixed

## Phased implementation plan

- **P0:** Read-only diff proposals. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P1:** Apply in disposable worktrees. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P2:** Forge verification before/after. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P3:** Approval-gated application to real worktree. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P4:** Small-model patch ranking; never remove deterministic gates. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Accepted patch ratio
- Regression rate after application
- Median lines changed per confirmed issue
- Proof pass rate after patch
- Rollback success on fixture

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Propose on seeded defect does not change original worktree; approved scratch worktree edit fixes seeded test; no commit/push/merge without user action.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen patch --help
kausen patch inspect --repo /path/to/project --mode plan-only
kausen patch report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Patch without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Patch returns a typed result with evidence and confidence.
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
