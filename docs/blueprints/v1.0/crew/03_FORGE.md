# Forge — The Proof Engineer

**Role ID:** `03_FORGE`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Convert suspicious change hypotheses into safe, replayable proofs with strict execution consent and before-versus-after comparison.

## What this member actually does

Safe reproduction, regression attribution and replayable evidence. Intended user situations: Developer verifying a risky review comment; CI owner testing an API change; engineer reproducing a bug reported in a PR.

**Primary inputs:** finding/impact hypothesis, code snapshot refs, eligible test commands, approved execution policy, optional runtime fixtures.

**Primary outputs:** proof plan, environment manifest, run logs and digests, classification, reproduction manifest, optional proposed test patch (never auto-merged).

**Explicit non-goals:** Executing arbitrary network-sourced scripts; auto-running untrusted repository commands by default; promising a failed test proves causality.

## Detailed end-user workflows

1. **Plan without executing:** Generate allowlisted candidate test runs with predicted files, timeout, environment requirements and digest.
2. **Regression comparison:** With scope-specific approval, run tests in isolated base and HEAD sandboxes; classify change-caused vs pre-existing with deterministic rules.
3. **Generate minimal reproducer:** Suggest a candidate test, show diff, rerun under the same controlled conditions after approval.
4. **Replay evidence:** Restore exact refs and environment manifest and rerun a saved proof with a new immutable run ID.

## Proposed internal components

- proof request validator
- sandbox/permission broker
- test selector
- base/HEAD runner
- result classifier
- artifact redactor + hasher
- proof replay index

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/forge/plans; GET /v1/forge/plans/{id}; POST /v1/forge/plans/{id}/approve; POST /v1/forge/runs; GET /v1/forge/runs/{id}`.

## Example request and result

```json
{
  "contract": "kausen.forge.request.v1",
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
  "contract": "kausen.forge.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Execution disabled until explicit approval
- [ ] Base and head environment conditions comparable
- [ ] Network disabled by default in sandbox
- [ ] Commands passed as argv not shell interpolation
- [ ] Resource limits and timeouts enforced
- [ ] Uncertain/no runner available reported inconclusive
- [ ] No training eligibility unless human verified + rights allow

## Situations that must not be silently flattened

- **Case:** Flaky tests require reruns and variance reporting
- **Case:** Dependency installation may require network: request explicit scope or defer
- **Case:** Missing isolation environment: do not run untrusted commands on host
- **Case:** Test passes both refs: do not claim confirmation

## Phased implementation plan

- **F0:** Read-only proof plans; approval and runner architecture. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F1:** Allowlisted local test runner with logs/digests. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F2:** Base/HEAD comparative proof and replay. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F3:** Verdict and Atlas adapters + Feed events. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F4:** Guided reproduction synthesis with strong policy gates. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Confirmed reproduction rate on labeled seeded regressions
- Incorrect regression attribution rate
- Proof reproducibility across reruns
- Median time/cpu per proof
- Sandbox policy violation count (target zero)

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Seeded new regression fails on HEAD and passes base; seeded pre-existing failure fails both; no runner is invoked without an explicit scope-matched approval token.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen forge --help
kausen forge inspect --repo /path/to/project --mode plan-only
kausen forge report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Forge without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Forge returns a typed result with evidence and confidence.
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
