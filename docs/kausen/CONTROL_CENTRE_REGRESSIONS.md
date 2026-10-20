# Control Centre lifecycle regression lessons — 2026-10-20

These sanitized cases were reproduced by source inspection in the explicitly
selected CuraFamily repository. This document contains no caller identity,
telephone number, health record, transcript, provider token or private runtime
log. They are engineering review lessons, not training samples or user-adjudicated
rewards. Automatic collection/training stays paused.

| Case | Observed failure shape | Review candidate | Required proof beyond syntax |
| --- | --- | --- | --- |
| Ambiguous outcomes | Only missed status is classified; raw failed bypasses placement evidence | `ambiguous_call_outcome` | Provider accepted/ringing/answered/end timestamps and rejected vs unknown fixtures; zero duration proves nothing |
| Stale live browser session | Token mint immediately logs in-progress; active-status queue never expires | `session_live_before_connection`, `stale_live_filter` | Connected callback, 15s heartbeat, >=90s stale boundary, disconnect/reconnect and old history |
| Missing admin admission | Legacy admin function writes callTimes directly | `schedule_write_without_admission` | Every onboarding/family/admin/test route invokes shared admission |
| Concurrent saves | Capacity reads before separate schedule mutation | `schedule_admission_race` | Two concurrent transactions, same carrier; exactly one admitted; verify actual database lock |
| Default activation | Empty callTimes normalizes to literal default times | `default_schedule_activation` | Explicit pause and unconfirmed onboarding preferences remain non-dispatchable after reload |
| Premature reminders | markAppointmentsReminded executes before token mint | broadened `state_before_delivery` | Failed mint / disconnected client cannot mark delivery; relevant playback evidence only |

`tests/lifecycle.test.ts` contains positive and negative owned fixtures for these
shapes. Safe fixtures use evidence classification, freshness checks, shared
admission and empty defaults. Passing them proves only those fixture contracts.
The classifier recognizes narrow names and local syntax; a renamed helper or
cross-file implementation can bypass it. A helper name can also conceal an
unsafe implementation. Candidates retain source references and limitations;
none becomes a verified finding automatically.

Coverage gaps remain explicit in Verdict output: cross-file state transitions,
provider-event ordering, cancellation, unknown placement, DST/date math, real
SQL isolation, runtime deployments, privacy consent, and upstream filtering
require integration evidence. No model-assisted review, model training,
production telemetry ingestion, external upload or quality claim was added.

## Additional review findings caught during this implementation

- An OAuth token refresh performed an unconditional credential UPDATE after a
  remote await. Disconnect or reauthorization during that await could be
  overwritten. The fix uses a compare-and-swap on the exact encrypted credential
  and verifies that same credential/account snapshot before publishing imports.
  Disposable PostgreSQL tests cover disconnect during refresh and reconnect
  during report fetch. Verdict does not yet prove this cross-await race.
- A browser visibility handler reset its page identity. Tab focus therefore
  invented a new page view and recounted impressions. A VM browser fixture now
  checks focus, route changes and consent withdrawal. Verdict has no DOM or
  IntersectionObserver semantic analysis.
- A schedule idempotency replay returned an old result and then copied old
  request values back into memory after a newer DB revision. Re-reading the
  canonical schedule prevents the memory/database divergence. Cross-request
  idempotency history is beyond local syntax inspection.
- Pausing a due-but-unclaimed test canceled its phone attempt while leaving its
  occurrence queued. Repair must cancel the matching unplaced occurrence while
  retaining active/uncertain-call reservations. This requires paired-store
  state-transition fixtures; a file-level candidate cannot establish it.
- A scheduling transaction held a database connection and advisory lock, then
  checked access using another pooled connection. Concurrent saves could occupy
  the remaining pool connections waiting for that lock, starving its holder.
  Access checks now use the existing transaction. A bounded-pool fixture with
  billing enabled is still required to prove this failure path; local syntax
  and billing-disabled concurrency fixtures do not establish coverage.
- Analytics authorization and account selection kept the connection status
  `connection_required` until the first import, while the UI disabled import
  under that status. The first manual import was therefore unreachable despite
  valid authorization. Import eligibility must use explicit authorization,
  account selection and provider readiness, independently of import success.
  Review requires the actual callback-to-first-import UI/API sequence.
- A claim query acquired an advisory lock inside the same SQL statement that
  read carrier reservations. Its statement snapshot could predate a schedule
  writer's commit even after waiting for that lock, admitting a conflicting
  call. The repair acquires the transaction lock in a separate statement before
  the READ COMMITTED claim query and samples the clock after the wait. A real
  two-connection fixture must hold the writer open, begin the waiting claim,
  commit the new reservation, and verify the claim sees it. Merely finding a
  lock call in source does not prove freshness or serialization. The application
  now includes that PostgreSQL fixture, observing the wait through `pg_locks`;
  Kausen's local syntax checks do not reproduce that runtime proof.
- Dispatch checked the deadline before an awaited bootstrap/revalidation, then
  could call the provider after that slow step exhausted the placement window.
  The repair rechecks immediately after the final awaited validation and at
  the carrier boundary. Clock-controlled tests must advance time during the
  bootstrap and assert zero provider placement calls for expired attempts.
  A deadline check earlier in the function is insufficient evidence.

These notes are sanitized engineering feedback only. No claim is made that
recording them trains a model or improves measured real-project accuracy.

## Deployed navigation verification

A forecast row used its composite occurrence ID as the Scheduler Manager familyId query parameter. The editor therefore could not select the intended family. Correct links use the explicit familyId; test-series rows without a family link to the manager without an invalid identifier. Source/type checks passed before the live UI check found this; validate rendered link destinations against canonical backend identity fields. This is an engineering finding, not model-training feedback or evidence of improved detector accuracy.
