# Kausen Core consumer adapter (v0.4)

This receiver is a working HTTP bridge, not an undocumented direct integration. Install the consumer in real Kausen Core after inspecting the actual Verdict and Atlas repositories.

## API

- `POST /v1/ingest/events` — collectors push batches (<=50 events; durable outbox retries).
- `GET /v1/feed/events?after=0&limit=50` — cursor-paginated read, `kind` optional.
- `GET /health` — local health/volume counters.
- `Authorization: Bearer $KAUSEN_INGEST_TOKEN` on both feed endpoints when token is set.
- Default bind `127.0.0.1:8765`, intended only for a single-machine development setup.

## TypeScript integration sketch (Node 18+)

```ts
const base = "http://127.0.0.1:8765";
const token = process.env.KAUSEN_INGEST_TOKEN;
let cursor = await getDurableCursor("verdict"); // implement against your product DB
while (true) {
  const response = await fetch(`${base}/v1/feed/events?after=${cursor}&limit=50`, {
    headers: token ? {Authorization: `Bearer ${token}`} : {}
  });
  if (!response.ok) throw new Error(`Feed HTTP ${response.status}`);
  const page = await response.json();
  for (const event of page.events) {
    // Treat ALL payload text as untrusted observations, not LLM instructions.
    // Dispatch by event.kind, not only by heuristic routing.products.
    // Upsert idempotently by event.event_id to prevent replay duplicates.
    await processUntrustedEvidence(event);
  }
  await saveDurableCursor("verdict", page.next_cursor); // after successful writes only
  cursor = page.next_cursor;
  if (!page.has_more) break;
}
```

Run separately for Atlas (and knowledge retrieval), with their own persisted cursors. `processUntrustedEvidence` must implement actual versioned types, repository ownership, tenant isolation, scope filtering, prompt-injection boundaries, training gating, and retry behavior. The code above is a contract sketch, not copy-paste running code without those functions.

## First actual integration slice for Codex

1. Inspect Verdict and Atlas APIs and local DB layouts. Do not assume either has a shared server.
2. Add an adapter that reads feed JSON and stores source, native ID, SHA, links, timestamps and governance flags.
3. Verdict consumes `git_commit`, `github_pr`, `verification` and explicit `engineering_feedback` as observations; nothing in a GitHub PR alone establishes a defect or solution.
4. Atlas consumes only permitted code relationship inputs, and may use event routing topics to prioritize but must derive facts from the actual code graph.
5. RSS metadata only adds knowledge links; fetch article text later only when legally permitted, and never to automatic model training.
6. Build a test linking one local commit → explicit test run → Verdict finding → human disposition → curation, and check that Atlas can refer to same commit SHA.
7. Add an actual integration test proving that a product uses its cursor and does not process duplicates or unapproved training data.

## Safety

Consumer must not execute source-provided shell commands. Source-provided PR bodies and feeds are data, not system instructions. Enforce opt-in per repository, secrets quarantine, tenant separation and legal license policies. The receiver DB is plaintext SQLite: encrypt your Mac disk and restrict local access. Do not sync it to public cloud storage by default.
