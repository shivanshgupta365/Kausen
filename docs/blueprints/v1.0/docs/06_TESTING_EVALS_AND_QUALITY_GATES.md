# 06 — Tests, model evaluations and evidence-backed quality gates

## Fundamental rule

Every change must improve or preserve measurable qualities. Do not confuse more generated comments, more agents, more scraped data, or longer chain-of-thought with software quality. Use locked-down deterministic baselines, replayable fixtures and human-labeled evidence.

## Test pyramid

1. **Unit tests:** parsers, contracts, permissions, redactors, graph edge builder, diff mapper, dedup, and state transitions.
2. **Contract tests:** each role's typed request/result, backward-compatible schema parsing and rejection of unknown unsafe fields.
3. **Integration tests:** Feed -> Core; Verdict -> Forge; Atlas -> Navigator; Patch -> Forge; Curator export gate.
4. **Safety tests:** path traversal, secret spill, shell injection, no-consent network, stale plan digest, unapproved write, revoked rights.
5. **End-to-end golden repos:** synthetic local Git fixture with intentionally introduced / pre-existing bugs, imports, schema migration and mock runtime events.
6. **Performance tests:** Apple Silicon vs Intel Mac profiles, no GPU assumed, index time, memory, cold/warm latency and cancellation.
7. **Model comparisons:** frozen holdout, confidence calibration, per-language slicing, worst-case regressions and route rollback.

## Minimum corpus

| Suite | Example | Expected |
|---|---|---|
| Verdict | PR introduces retry duplicate operation | review candidate with exact diff location; no proof claim |
| Atlas | API consumer accesses renamed field | observed graph edge and bounded impact path |
| Forge | test passes base but fails head | confirmed regression only after approved comparable runs |
| Navigator | plan has cyclic dependencies | invalid plan and cycle path |
| Patch | proposed change cannot apply to current SHA | stale snapshot; no worktree mutation |
| Sentinel | fake secret and CI privilege expansion | fingerprint/report, no plaintext exposure |
| Trace | new error starts after release | correlated with version, not labeled definite root cause |
| Curator | scraped reference lacks training permission | rejected or quarantined training candidate |
| Feed | duplicated event delivered twice | one idempotent downstream effect |
| Crew | Forge returns inconclusive | summary not falsely marked safe/confirmed |

## Suggested scorecard per member

- **Verdict:** actionable precision and false-positive rate, proof-conversion coverage, comment duplication rate.
- **Atlas:** graph edge precision/recall by edge type, impact top-k recall, unknown coverage, incremental indexing latency.
- **Forge:** correct attribution rate across confirmed/preexisting/inconclusive/flaky, replay success, sandbox-policy incidents.
- **Navigator:** plan DAG validity, acceptance coverage, bounded tool actions, human plan edits.
- **Patch:** minimality, user acceptance, proof pass improvement, worktree preservation and rollback reliability.
- **Sentinel:** confirmed security finding precision, critical policy coverage and secret exposure count.
- **Trace:** verified RCA ranking, correlation accuracy, PII leak count and sampling caveats.
- **Curator:** label agreement, provenance completeness, eligible/rejected distribution, leakage and revocation accuracy.
- **Kausen Mind:** task-specific held-out benefit, memory/latency/energy, safety regressions, route fallback performance.

## Model evaluation protocol

1. Define a narrow task such as 'rank review findings' or 'classify graph relationship', not 'does engineering'.
2. Assemble sources with rights. Group near duplicates and related repository histories; split by repo/project and later time slices.
3. Freeze a hidden evaluation set before training, including adversarial examples and negative cases.
4. Compare deterministic baseline, current provider or local model, and proposed specialist on identical inputs.
5. Log model IDs, tokenizer, quantization, prompts, graph snapshot, tool versions and run seeds where applicable.
6. Require relevant quality gain (with uncertainty intervals when possible) and no severe safety/privacy regressions; do not deploy based only on one attractive demo.
7. Register the model with rollback to previous version and monitor holdout drift after adoption.

## Acceptance standard for a feature

- Works on at least one realistic synthetic fixture and negative case.
- Does not fail silently: partial, unknown, stale or blocked explicitly communicated.
- Outputs link to immutable evidence and snapshot versions.
- Mac local mode obeys network/CPU/resource controls.
- No unexpected writes, external calls, private data exports or training actions.
- Prior baseline reproduced before/after and outcome documented.
- Example command and troubleshooting note updated.

## Reporting template for Codex

```text
Scope and intent:
Files changed:
Baseline tests:
Tests after:
New acceptance fixtures:
Performance delta:
Security/privacy check:
Known coverage gaps:
External operations performed (if any):
Permissions still needed:
Exact next small task:
```
