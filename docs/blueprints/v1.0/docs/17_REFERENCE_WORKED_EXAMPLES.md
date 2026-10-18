# 17 — Worked end-to-end examples (illustrative, not executed)

## Example 1 — Regression proof

```text
User: 'Review this PR. It changes retry behavior.'
Verdict: Finding F1 (hypothesis). Changed retry loop may double-charge on timeout. Exact source span linked.
Atlas (optional): PaymentClient -> ChargeEndpoint -> PaymentLedger observed paths, graph version SHA.
Navigator: Proof plan N1; acceptance: reproduced failing test under controlled comparison.
Forge (plan-only): propose test T1, base SHA and HEAD SHA, approved sandbox details.
User: approves exact plan.
Forge (run): base passes, HEAD fails, stable across retries -> confirmed_regression (evidence P1).
Patch: minimal fix diff suggestion D1, unapplied.
User: approves scratch validation.
Forge: changed scratch copy now passes; unrelated checks reported.
Sentinel: dependency/CI risk scan S1, no critical new finding.
User: reviews proposed patch; application requires new approval.
Curator: F1/P1/outcome offered as *candidate* if repository rights and explicit training consent recorded.
```

## Example 2 — Architecture migration

```text
User: 'Can we rename customer_id to account_id?'
Atlas: source-backed consumer paths and unknown reflection consumers; calls out incomplete coverage.
Navigator: phased migration: dual-write/dual-read -> deprecate -> monitor -> remove.
Verdict: contract check on first incremental PR.
Forge: approved backward-compatibility test suite across base/HEAD.
Trace: sanitized usage snapshot only if opted in; no runtime assumption otherwise.
Patch: optional migration diff in disposable worktree.
Curator: source permissions before using accepted migration outcomes to train Mind-Graph.
```

## Example 3 — Incident after deployment

```text
Trace: synthetic imported error samples show increase after release r7; correlation, not causation.
Atlas: identifies route from API handler to service call with source evidence.
Verdict: compares release r6/r7 changed handlers and candidate risks.
Forge: request for isolated deterministic reproducer, with approval gate.
Navigator: incident mitigation task plan and rollback option.
Patch: proposes fix only after enough evidence; no production action.
Curator: after incident resolution, reviewer labels actual root cause, conditional data eligibility.
```

## UI acceptance

For every example show: inputs, repo SHA, module versions, model/proxy routing if any, confidence category, evidence links, missing coverage, approvals, run IDs, and auditable outcomes. Use user-friendly summary and a separate advanced evidence view; never bury blockers behind a green status icon.
