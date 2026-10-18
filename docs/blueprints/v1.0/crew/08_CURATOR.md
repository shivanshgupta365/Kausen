# Curator — The Engineering Learning Data Steward

**Role ID:** `08_CURATOR`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Convert eligible human-reviewed engineering experiences into high-quality versioned evaluation and training sets, while keeping unapproved or unverifiable material out of model learning.

## What this member actually does

Rights-aware, evidence-labeled datasets and model evaluation curation. Intended user situations: Kausen developer checking learning data quality; model engineer assembling evaluation and training sets; repo owner reviewing consent/export/delete controls.

**Primary inputs:** Feed records, Verdict findings, Atlas graph edges, Forge proofs, Navigator plans, Patch outcomes, Sentinel security events, Trace hypotheses, source permissions.

**Primary outputs:** provenance-complete candidate records, de-identified labels, eligibility decisions, leakage-safe splits, versioned dataset manifests, audit and deletion lineage.

**Explicit non-goals:** Automatic training on scraped content; labeling model output correct without ground truth; copying proprietary code into public datasets; irreversible retention.

## Detailed end-user workflows

1. **Eligibility review:** Verify source license/authorization, permission scope, human verification, reproducibility and sensitive-data scan.
2. **Label engineering outcome:** Map finding to test result and human acceptance; explicit unknown and disagreement labels.
3. **Build dataset:** Deduplicate, redact, cluster by repository/time, assign train/dev/test partitions and write manifest.
4. **Right to delete:** Locate every derived dataset and record from provenance graph, invalidate/delete affected artifacts and trigger rebuild.
5. **Model comparison:** Provide held-out metrics for candidate Kausen Mind weights; gate deployment on task-specific regression tests.

## Proposed internal components

- rights and consent registry
- provenance lineage graph
- evidence verifier
- PII/secret/license filters
- labeling and dispute UI
- dataset dedup/split/export engine
- deletion and retention scheduler
- evaluation harness adapter

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/curator/candidates; GET /v1/curator/candidates/{id}; POST /v1/curator/candidates/{id}/decision; POST /v1/curator/datasets/build; POST /v1/curator/revoke`.

## Example request and result

```json
{
  "contract": "kausen.curator.request.v1",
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
  "contract": "kausen.curator.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Unknown license or consent -> retrieval only or quarantine, never training
- [ ] Eval/test leakage controls prevent related code from appearing in train
- [ ] Unverified model hypotheses not accepted as labels
- [ ] Revocation impacts derived datasets
- [ ] Export manifests contain hashes, policy versions, reviewer ids
- [ ] Redacted payloads not reversible via included metadata

## Situations that must not be silently flattened

- **Case:** Public webpage license not equal model-training permission
- **Case:** PR from multiple contributors: verify rights at relevant granularity
- **Case:** License updates: re-evaluate eligibility
- **Case:** Dataset poisoned by malicious source text: isolate as data only

## Phased implementation plan

- **C0:** Consent/provenance schema and quarantine states. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C1:** Human labeling and verification evidence links. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C2:** PII/secret scans + dedup and export. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C3:** Leakage-safe dataset splits, deletion lineage and audit. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C4:** Training harness integration after separate explicit authorization. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Eligible examples vs quarantined count by reason
- Human label agreement
- Replayable evidence proportion
- Training/eval leakage rate (target zero)
- Revocation fulfillment time
- Model gains against frozen holdout

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Public unlicensed scraped sample cannot enter training export; authorized labeled and verified sample can; revoked sample is removed from subsequent manifests and invalidates derived sets.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen curator --help
kausen curator inspect --repo /path/to/project --mode plan-only
kausen curator report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Curator without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Curator returns a typed result with evidence and confidence.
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
