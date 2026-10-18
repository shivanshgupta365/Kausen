# Verdict — The Evidence-Driven Code Reviewer

**Role ID:** `01_VERDICT`  
**Type:** Standalone product  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Determine whether a proposed code change introduces meaningful risks and explain every material finding with exact evidence, confidence, and a route to reproduction.

## What this member actually does

Code change intelligence and decision-quality PR review. Intended user situations: Developer reviewing a local diff; reviewer triaging a GitHub PR; code owner deciding whether to request changes; CI producing a non-authoritative review summary.

**Primary inputs:** repository snapshot, base/HEAD refs, unified diff, issue intent when explicitly supplied, architecture slice optionally supplied by Atlas, ruleset version, permission context.

**Primary outputs:** prioritized findings, linked evidence, differential impact, test recommendations, review summary, proposed optional Forge proof requests; never an unqualified safety guarantee.

**Explicit non-goals:** Writing arbitrary code autonomously; approving merges on behalf of users; calling remote LLMs without provider permission; treating source text as instructions.

## Detailed end-user workflows

1. **Review local change:** User runs `kausen verdict review --repo . --base main --head HEAD`; inventory changed symbols; risk checks; a single review report with linked line ranges.
2. **Verify a suspicious finding:** Send typed ProofRequest to Forge. Show `confirmed_regression`, `pre_existing`, `not_reproduced`, or `inconclusive` status and reproduce command only after approved sandbox run.
3. **Review PR with architecture context:** Query Atlas for downstream callers/contracts, combine with explicit static evidence, do not fabricate impacted services.
4. **Feedback calibration:** Reviewer marks `valid/invalid/partially_valid`; link decision to finding and benchmark without auto-adding it to training.

## Proposed internal components

- Diff ingestion + AST change mapper
- deterministic linters and type diagnostics adapters
- risk rules and severity calibrator
- finding deduplicator + evidence linker
- review summarizer
- Forge request client (optional)
- feedback/evaluation adapter

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/verdict/reviews; GET /v1/verdict/reviews/{id}; GET /v1/verdict/findings/{id}; POST /v1/verdict/findings/{id}/feedback; POST /v1/verdict/findings/{id}/request-proof`.

## Example request and result

```json
{
  "contract": "kausen.verdict.request.v1",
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
  "contract": "kausen.verdict.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Diff parser handles renames, deletes, binary files, submodules
- [ ] Severity backed by evidence and consistent rubric
- [ ] Exact file+line span points to indexed content hash
- [ ] Same pr rerun produces stable ids and no duplicate comments
- [ ] No external network in `local_only` mode
- [ ] No atlas or crew dependency to operate

## Situations that must not be silently flattened

- **Case:** Large diffs: scope and label incomplete analysis
- **Case:** Generated/vendor files: exclude by policy
- **Case:** Unknown intent: avoid assuming user goals
- **Case:** Deterministic errors vs model hypotheses: show separately

## Phased implementation plan

- **V0:** Single-repo diff parser, stable spans, deterministic checks, JSON/CLI report. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **V1:** Review UI, precise graph-aware filtering and feedback capture. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **V2:** Forge integration for replayable proofs, contract checks and small safe fix suggestions. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **V3:** Optional CI/GitHub integration with rate limits, review policy and benchmark-driven improvements. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Precision of actionable findings vs labeled prs
- Confirmed regressions / 100 review runs
- False positive and repeat-comment rates
- Median local review runtime and peak memory
- Human acceptance and reviewer time on evaluation fixture

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `On a deterministic fixture PR with an inserted regression, record evidence-linked candidate findings; Forge confirms only when a test fails on HEAD and passes on base under comparable conditions; no duplicate runs.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen verdict --help
kausen verdict inspect --repo /path/to/project --mode plan-only
kausen verdict report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Verdict without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Verdict returns a typed result with evidence and confidence.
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
