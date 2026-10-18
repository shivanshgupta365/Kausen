# Evidence review example

This is the owned temporary Git fixture from `tests/cli.test.ts`. The commit IDs and local fixture path vary per run. It is an analysis candidate, not an executed proof.

```sh
npm run kausen -- evidence review --repo /path/to/owned-fixture --base BASE_SHA --head HEAD_SHA --format text
```

```text
Kausen evidence BASE_SHA..HEAD_SHA: 1 Verdict candidates, 5 Atlas relationships
- Removed export legacy still has a named importer [candidate; Forge needs_approval]
  src/lib.ts:1@BASE_SHA
  src/main.ts:1@HEAD_SHA
Feed: 4 stored, 0 replayed; 4 receipts; training denied
```

`--format json` returns `schema: kausen.evidence.review.v1`, `findings`, `forgePlans`, `atlas`, and `feed.receipts`. Each receipt has a stable `receiptId` and curation state `quarantined` with reason `training_disabled_no_verified_outcome`. A second identical run reports `inserted: 0`, `duplicates: 4`, and the same four receipts. The exact Atlas relationship count can change when the owned fixture changes; tests assert the SHA, references and unknown-edge handling rather than this illustrative count.

The Core evidence body follows [evidence_event_v1.schema.json](evidence_event_v1.schema.json). `contentDigest` is SHA-256 of UTF-8 canonical JSON of the body without `evidenceId` and `contentDigest`: recursively sorted object keys, compact separators and Unicode retained. `evidenceId` is `ke_` plus the first 32 digest characters. Feed wraps this body in `kausen.feed.event.v1` and computes its own source identity. Sanitation rejects a changed body so the digest cannot silently refer to pre-redaction content.
