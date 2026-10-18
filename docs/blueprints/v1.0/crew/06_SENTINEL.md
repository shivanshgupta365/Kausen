# Sentinel — The Security & Supply-Chain Guardian

**Role ID:** `06_SENTINEL`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Detect actionable security exposures and unsafe engineering supply-chain changes without overwhelming the user with speculative alerts.

## What this member actually does

Threat-aware code, dependencies, secrets and build integrity. Intended user situations: Maintainer checking new dependency and workflow changes; security reviewer triaging proposed PRs; developer detecting leaked credentials before a commit.

**Primary inputs:** diff, dependency manifests, lockfiles, SBOM where available, CI configuration, repository policy, permitted vulnerability metadata, evidence.

**Primary outputs:** deduplicated findings with exploitability context, policy checks, minimal remediation options, CI/supply-chain risk summary, emergency containment guidance.

**Explicit non-goals:** Active exploitation or attack automation; downloading or executing untrusted payloads; collecting or publishing raw secrets; bypassing security gates.

## Detailed end-user workflows

1. **Dependency intake:** Compare lockfile diffs, identify new packages and risky install scripts; use source metadata with timestamp.
2. **Secret exposure prevention:** Run secret-pattern detection locally, store fingerprints only and guide rotation when exposure is confirmed.
3. **CI integrity review:** Detect changes to permission scopes, unsafe shell interpolation, publishing steps and unpinned workflows.
4. **Security verification:** Ask Forge for benign local tests or policy checks, not exploit proofs against unauthorized targets.

## Proposed internal components

- dependency diff scanner
- SBOM and advisory adapter
- secret fingerprint scanner
- CI/workflow policy rules
- SAST adapter
- finding prioritizer with human disposition
- advisory-cache freshness monitor

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/sentinel/scan; GET /v1/sentinel/scans/{id}; POST /v1/sentinel/findings/{id}/disposition; GET /v1/sentinel/policies`.

## Example request and result

```json
{
  "contract": "kausen.sentinel.request.v1",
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
  "contract": "kausen.sentinel.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Secrets never persisted in plaintext artifacts
- [ ] Offline mode reports advisory data freshness
- [ ] Flag ci permission escalations in test fixtures
- [ ] Severity separate from exploitability likelihood
- [ ] No active scanning of external hosts without authorization
- [ ] Disposition preserved for future repeat suppression

## Situations that must not be silently flattened

- **Case:** CVE match without exploitability context: avoid urgent overstatement
- **Case:** Vendored deps and transitive trees may be incomplete
- **Case:** Private advisories inaccessible offline: label missing coverage
- **Case:** Secret-like fixtures: avoid leaking values in logs

## Phased implementation plan

- **S0:** Local secrets + CI changes rule pack. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S1:** Dependency/SBOM ingestion and license policy. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S2:** Time-stamped advisory metadata and risk prioritization. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S3:** Verdict/Forge integration and policy tuning. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S4:** Cross-repo security architecture constraints via Atlas. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Confirmed security issue precision
- Stale advisory warnings
- Secret leakage in stored artifacts (target zero)
- Critical-policy fixture recall
- Analyst triage time

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `A fixture secret and workflow privilege escalation are detected without any plaintext secret appearing in JSON exports, logs or training records.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen sentinel --help
kausen sentinel inspect --repo /path/to/project --mode plan-only
kausen sentinel report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Sentinel without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Sentinel returns a typed result with evidence and confidence.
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
