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

## Synthetic provider timeout review

The release audit reported two runs in which the xAI Hindi-negation fixture
exhausted three 15-second requests. The other three xAI fixtures and all four
Sarvam fixtures passed in those runs. These are synthetic statements, not
customer transcripts. They establish a repeatable failure under that audit
budget, not the provider's internal cause or a general language-quality result.

Source inspection found that transcript analysis shared `XAI_MODEL` with other
text workloads, defaulted to an old model alias, and requested JSON only through
the prompt. Current official documentation says retired fast-model aliases
redirect to a newer model and apply different reasoning settings:
[retirement mapping](https://docs.x.ai/developers/migration/may-15-retirement).
The provider also supports an explicit
[JSON response format](https://docs.x.ai/developers/model-capabilities/text/structured-outputs).
Model routing and reasoning latency are therefore hypotheses to measure before
changing configuration; increasing the timeout alone does not establish a fix.

The proposed check compares an explicit analysis-only model/reasoning setting
on the same synthetic fixtures, records sanitized latency, resolved model,
finish reason and token usage, and keeps the existing evidence validator.
Preserve the failed fixture in the audit; never hide a provider timeout behind
a successful basic-cue result. Deterministic tests can prove override isolation,
JSON request shape and timeout reporting, but cannot prove live provider latency
or semantic reliability. No training or production telemetry ingestion occurs.

Follow-up: the release owner reported that bounded probe `39419608506` passed
all eight synthetic vendor/fixture combinations using explicit `grok-4.3`,
reasoning effort `none`, and JSON mode for xAI. Its negation case completed in
2.877 seconds; the other xAI cases took 1.86–2.99 seconds. This small sample
supports the targeted change, not a reliability guarantee. Local application
regressions now check independent analysis-model selection, explicit effort
validation, unchanged Sarvam request fields, evidence-validated Hindi negation,
and visible failure after three 15-second request budgets. They do not make
live provider requests or change training policy.

## Broad versus scoped lint coverage

The release owner reported that the broad `npm run lint` check failed on
existing unescaped JSX apostrophes in marketing `Film.tsx` (lines 17, 18 and 40)
and `HealthRecord.tsx` (line 45). The release CI lint command covers
`src`, `scripts` and `tests`, so a passing scoped run does not prove that the
marketing tree or the whole repository passes lint. Preserve both results and
their exact command scopes in release evidence; do not label broad lint green
or silently reclassify excluded files as checked. The initial review did not
repair these marketing issues. In the follow-up, the release owner escaped the
four apostrophes without changing visible copy and reported broad lint at
zero errors and seven warnings. The earlier scoped result still does not
retroactively establish broad coverage. This is a verification coverage lesson,
not evidence of improved model detection or a reason to change paused training.

## Analysis must not block scheduled dispatch

Review found that awaited post-call analysis ran on the dispatch path. Its
three 15-second provider attempts and retry delays could take 45.75 seconds,
while the bridge's internal request timeout was only 25 seconds. Slow analysis,
retention work or a slow carrier-reconciliation request could therefore delay
unrelated due calls. A bounded timeout on each dependency does not establish a
bounded dispatch loop, and a shorter outer timeout does not cancel work that
the inner service continues executing.

Static Crew review missed this asynchronous dispatch-blocking failure class.
Existing local syntax candidates did not establish the call graph, cumulative
timeout budget, event-lease lifetime or independent scheduling progress. This
remains an explicit detector coverage gap; adding the finding to this document
does not make it an automated check or prove improved detector accuracy.

The release owner reported that Cura change `88f4b6d` separates analysis and
retention tasks and per-attempt carrier reconciliation from dispatch, uses a
55-second internal analysis budget within a 120-second event lease, and drains
the bridge for up to 90 seconds before the application's 30-second stop window.
Stopping checks after claim and final bootstrap prevent newly claimed work
from being placed during shutdown. Non-placement explanations now agree with
the recorded failure reason, while provider acceptance/answer evidence takes
precedence over a generic local failure label.

Reported local verification: 65 engine/runtime tests, 21 UI/release tests,
scoped lint and TypeScript checks passed. Regression evidence must exercise a
pending analysis/reconciliation request while a different due call progresses,
lease/timeout boundaries, and shutdown during awaited claim/bootstrap. Those
checks establish the exercised application behavior, not a guarantee against
all timing failures. CI for PR 90 was still running when this note was written;
no completed CI or deployed-runtime result is inferred here. Training remains
paused and no production transcripts are included.

## Deployed navigation verification

A forecast row used its composite occurrence ID as the Scheduler Manager familyId query parameter. The editor therefore could not select the intended family. Correct links use the explicit familyId; test-series rows without a family link to the manager without an invalid identifier. Source/type checks passed before the live UI check found this; validate rendered link destinations against canonical backend identity fields. This is an engineering finding, not model-training feedback or evidence of improved detector accuracy.
