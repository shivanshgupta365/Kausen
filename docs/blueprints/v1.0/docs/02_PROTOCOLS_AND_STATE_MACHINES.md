# 02 — Typed protocols, statuses and approval state machines

## Shared envelopes (design target)

An inter-module request contains: `schema`, `request_id`, `workspace_id`, `repo_id`, `repo_snapshot_sha`, `actor_id`, `operation`, `inputs`, `policy`, `budget`, `created_at`, `idempotency_key`, `upstream_evidence_ids`.

A result contains: `schema`, `run_id`, `request_id`, `producer`, `status`, `started_at`, `finished_at`, `repo_snapshot_sha`, `result`, `evidence_refs`, `coverage`, `provenance`, `warnings`, `audit_ref`.

Contract versions start `kausen.<member>.request.v1` / `kausen.<member>.result.v1` and increment on breaking changes. See `templates/` for examples. Never infer `confirmed` from a language model's answer.

## Evidence kinds and validation rules

| Kind | Creation rule | Use in UI | Trainability |
|---|---|---|---|
| source_observation | Exact file/range and tree hash | Observed code relationship | Only with rights + verification |
| static_diagnostic | Tool result, version, severity and reproducible command | Observed diagnostic | Requires labels/rights |
| inferred_hypothesis | Model/rule output with confidence calibration | Suspected issue/impact | Not a correct label |
| sandbox_proof | Approved run manifest, exact base/HEAD and result | Validated bug status | Candidate after human+rights |
| human_disposition | Identity, time, source, review reason | Accepted/rejected/disputed | Candidate with lineage |
| runtime_observation | Sanitized opt-in logs/traces with sampling metadata | Correlated runtime context | Restricted, generally eval/reference |
| reference_document | URL, license metadata, retrieved_at, digest | Retrieval/citations only | Training disallowed by default |

## Generic job lifecycle

```text
requested -> admitted -> planning -> waiting_approval -> executing
                                  |                    |
                                  v                    v
                              cancelled            succeeded / partial /
                                                   failed / inconclusive
```

`stale_snapshot` is terminal for that specific run but may cause a new plan; never mutate the original record.

## Approval model

A plan includes the target repo and SHA, exact target paths, proposed argv commands, execution runner mode, permitted network hosts (normally none), resource budgets and side effects. Approval binds cryptographically or by strong digest to **that exact plan**; changes invalidate approval. Read-only inspection, execution, patch application, remote network and dataset export are distinct capability scopes. A confirmation for one action does not approve future repetitions.

## Forge attribution states

- `confirmed_regression`: comparator test passes on base and fails on HEAD under comparable conditions, with repeatability and matching expectation.
- `pre_existing_failure`: fails base and HEAD comparably.
- `not_reproduced`: passes both; absence of evidence is not proof of safety.
- `resolved_on_head`: fails base, passes HEAD for the same selected test.
- `flaky_or_environmental`: unstable or materially different environment; not confirmed.
- `inconclusive`: cannot run, timeout, invalid fixture, missing runner or insufficient comparability.

## Curator eligibility states

```text
received -> classified -> quarantined  (missing rights/consent, secrets, uncertain source)
                    |-> evidence_pending
                    |-> human_review_pending
                    |-> eligible (all gates passed)
                    |-> rejected
eligible -> dataset_exported -> revoked (invalidate descendants)
```

Review and dataset export are separate capabilities. A reference URL is not consent. `revoked` triggers lineage invalidation, re-export and model review, not a false promise that trained weights can selectively forget a contribution; retraining or exclusion may be needed.

## Crew orchestration finite DAG

- Navigator proposes tasks and dependency DAG with max actions, max tokens, max wall time and allowed tools.
- Dispatcher validates each task against policy/snapshot and tool contract.
- Results stored with immutable IDs and forwarded only to named consumers.
- A `failed`, `inconclusive`, `needs_approval` or `stale_snapshot` step cannot be silently overwritten as success by summarizer.
- No agent can create new unlimited tasks; a proposed new task must fit the existing budget and pass scope validation.
- All cancel/timeout paths write audit events.

## Example proof handoff

```json
{
  "schema": "kausen.forge.request.v1",
  "request_id": "proof-review-123",
  "workspace_id": "local",
  "repo_id": "payments-demo",
  "repo_snapshot_sha": "<real SHA at runtime>",
  "operation": "prove_finding",
  "inputs": {"finding_id": "finding-123", "base_ref": "base", "head_ref": "head"},
  "policy": {"mode": "plan_only", "network": "deny", "write_scope": "none"},
  "budget": {"max_wall_seconds": 120, "max_test_runs": 2},
  "idempotency_key": "sha256(approved-canonical-request)"
}
```

## Replayability and deterministic identity

Hash the canonicalized request + repo tree hash + policy version + tool version + fixed config into an idempotency key. Each new execution gets a new `run_id` that points to the immutable approved plan. Do not log raw auth headers or reveal secret-bearing test environment values. All files uploaded/exported have a content digest, provenance and retention class.
