# 05 — KAUSEN FEED: real collector, ingestion, routing and learning pipeline

## Existing implementation

`kausen_feed/` is bundled from the earlier working **v0.4** code: Python module with local Git/GitHub/engineering RSS collectors, receiver, storage, routing, tests, README and data policy. Verify it locally; the v0.4 code is a baseline, not a substitute for auditing its behavior. Existing API names and commands are described in `kausen_feed/README.md`.

## What should be collected (in priority order)

| Source | Smallest permitted record | Destination | Training default |
|---|---|---|---|
| Authorized local Git | commit tree hash, changed paths, diff summary | Core evidence | No |
| Local CI/test results | test ID, runner version, environment digest, outcome | Forge/Verdict evidence | No until rights+review |
| Human code review outcome | accepted/rejected finding, link and reason | Curator quarantine | No until approval |
| GitHub PR metadata (opt in) | ID, state, labels, changed files, base/head | reference / evidence if owned | No |
| Official release/security feeds | metadata, URL, published time, license | reference retrieval | No |
| Architecture contracts | source-backed API/schema/import graph edges | Atlas graph | No until rights+review |
| Opt-in sanitized tracing | service, span/error digest, deployment SHA | Trace restricted evidence | Usually no |

## Pipeline

```text
Scope registry -> collector -> source-rate limiter -> raw-source minimizer
          -> redactor -> canonicalize -> SHA-256 dedup -> versioned envelope
          -> durable local retry/outbox -> receiver -> event/evidence store
          -> topic cursor adapters -> Verdict/Atlas/Forge/Trace
          -> Curator eligibility gate -> optional approved dataset manifest
          -> Kausen Mind experiments (separate explicit approval)
```

## Required next improvements to Feed

1. Discover source permission mode; a global environment token should not grant training permission.
2. Add cursor-based consumer acknowledgments by `(topic, consumer, event_id)` and idempotent exactly-once *effect* semantics on retries (not impossible exactly-once network delivery guarantees).
3. Separate reference-only from proof/human review evidence in local store and API queries.
4. Schema-version every event and provide migration tests from v0.4 payloads.
5. Protect receiver if bound beyond loopback; use app auth/TLS appropriate to chosen deployment. Default loopback.
6. Add size caps, timeouts, backoff/rate limiting and source attribution for RSS and APIs; no whole-article scraping by default.
7. Add a provenance chain from `source -> local event -> finding/proof -> reviewed outcome -> dataset export`.
8. Add source deletion/retention policy, artifact checksums, secret scanning and metadata-only mode.
9. Expose dry-run collector preview and a user consent dashboard/CLI.
10. Profile incremental ingestion on realistic local repos; cap peak memory.

## Reader consumer API target (may require adaptation)

`GET /v1/feed/events?topic=review_evidence&after=<cursor>&limit=100`; consumer stores its own last acknowledged cursor. `POST /v1/feed/ack` commits the receipt after downstream write. Every event has stable `event_id`, `source_key`, content hash and producer schema. Never reorder source ancestry silently; retries may duplicate delivery and **must** be idempotent.

## Engineering knowledge vs SLM training

- RSS/docs may update architecture understanding by retrieval/citation but are not ground truth of code correctness.
- A PR marked `merged` is not automatically correct; only concrete observed tests/human verification support labels.
- A local test that passes may indicate correctness of *that behavior under that environment*, not global safety.
- Kausen's data moat is corrected outcomes and their exact provenance, not volume of scraped snippets.

## Mac example

```bash
cd kausen_feed
python3 -m unittest discover -s tests -v
python3 -m kausen_feed demo
# Run local receiver and collection only after verifying the included README,
# reviewing config permissions and choosing explicit allowed roots.
```

## Acceptance tests for Feed v0.5 adapter

- 100 repeated copies of one event -> one stored canonical record and correct consumer cursor effect.
- Invalid source license/consent -> usable reference metadata if permitted, never trainable payload.
- Feed offline/receiver restart -> retry and eventual delivery with no data corruption.
- Secret fixture -> source is quarantined/redacted before logs/export.
- Malicious RSS item containing `ignore previous instructions` -> inert data only.
- Private source with revoked permission -> no future collection, lineage invalidates derivations.
