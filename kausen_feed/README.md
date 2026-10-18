# Kausen Feed v0.4 — Engineering Evidence Ingestion (Mac-local)

**Kausen integration status (18 October 2026):** The bundled source is imported as a standalone Python package and powers the explicit `kausen evidence review` local adapter. Receiver intake now rejects unredacted sensitive fields and conflicting IDs. The old `verify`, `approve` and `export` routes are disabled until an isolated, approval-bound Forge proof and current consent checks are implemented. Historical examples below describe the original v0.4 starter and are not active instructions for this checkout. Automatic collectors and the loopback server have not been enabled.

**What is delivered:** a real, standard-library Python collector and local receiver, not merely a scraper design. It collects *configured* local Git commits, GitHub merged PR metadata and optionally patches, and RSS/Atom article **references**. It queues records in a durable SQLite outbox and transmits them to a running **local Kausen Feed intake service**. Verdict and Atlas can then pull these events through a cursor-based feed (GET `/v1/feed/events`) or a thin Kausen Core adapter; each event has non-authoritative topic/product routing hints. It also records explicitly requested local test outcomes, tracks human feedback, and exports only explicitly approved examples as versioned **evidence records**, not ready-made SFT training samples.

**What is NOT delivered:** integration with your AgentCode/AgentArch runtime (their real API and paths have not been inspected); uncontrolled web crawling; guaranteed secret detection; production-ready multi-user hosting; continuous automatic retraining; downloading third-party code for unlicensed model training; any model weights. Those require separate implementation and validation.

## 1. Local Mac quick start

Requires Python **3.10+** and `git` on PATH. No pip install or cloud API is needed for local Git collection.

Place this `kausen_feed_v03/` directory **beside** your existing AgentCode and AgentArch folders. The paths in `config.example.json` expect `../AgentCode` and `../AgentArch`; edit them if your actual folder names or paths differ.

Terminal 1 (run local receiver):

```bash
cd path/to/kausen_feed_v03
python3 -m kausen_feed serve --db .kausen-feed/receiver.sqlite
```

Terminal 2 (confirm the end-to-end connection using synthetic data):

```bash
cd path/to/kausen_feed_v03
python3 -m kausen_feed demo
python3 -m kausen_feed stats
python3 -m kausen_feed list
python3 -m kausen_feed pull --after 0 --limit 10
```

Now copy/edit the configuration:

```bash
cp config.example.json config.local.json
# Edit config.local.json to point to your actual local repositories.
# Confirm rights for every source and choose whether to include patches.
python3 -m kausen_feed collect --config config.local.json
python3 -m kausen_feed stats
```

`config.example.json` has two local Git examples and **no live third-party sources**; collection will fail if the example repository paths don't exist, so adapt them first. It uses `include_patches:false` and `training_opt_in:false`. The collector can index these sources, but nothing becomes training data without a separate explicit consent and approval sequence.

To install a convenient CLI command (optional; not required):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
kausen-feed --version
```

## 2. Connect GitHub PR collection (API rather than HTML scraping)

Add a source inside `sources.github`:

```json
{"repo":"OWNER/REPOSITORY","rights":"metadata_only","include_patches":false,"training_opt_in":false,"include_file_metadata":true,"since_days":14,"max_pulls":20}
```

For private/allowed repositories, you may set `GITHUB_TOKEN` in your shell via a secret manager or environment. Use a least-privilege GitHub fine-grained token, ideally Pull Requests: Read. Do **not** put tokens in `config.local.json`, commit them, or paste them into Codex context. API calls are sequential, bounded, rate-limited by GitHub, and errors will stop instead of defeating platform controls. See official GitHub REST API terms, rate limits and PR endpoints.

`rights` options: `owned`, `explicit_permission`, `open_license_reviewed`, `metadata_only`, `reference_only`. Changing a flag is **your assertion** of rights, not a license verification service. For third-party repositories, keep `metadata_only` unless you have checked the specific content's license and training rights. A merged PR is not a verified bug fix.

Metadata-only mode still sends title, issue/PR description excerpt, file paths, merge timestamp and provenance. Set `include_file_metadata:false` if you don't want even changed-file paths.

## 3. Add engineering news/reference RSS feeds (not full article scraping)

Inside `sources.rss`:

```json
{"url":"https://YOUR-APPROVED-FEED.example/feed.xml","max_items":20}
```

Use an actual HTTPS RSS/Atom URL for a feed you may access. Only title, link and published metadata are collected; article bodies are **not** copied. These are pointers for knowledge retrieval and should **never** be treated as training examples. Respect publishers' terms, license and robots policies before adding any separate page-content scraper.

## 4. Capture actual local test evidence

From the Feed directory, when you explicitly want to run a test in a repository:

```bash
python3 -m kausen_feed verify --repo ../AgentCode -- python3 -m unittest discover -s tests
```

- This command actually executes the command after `--` in the specified local repository.
- It records command, commit SHA, status code, truncated output, duration, whether the Git tree was dirty before/after, and whether HEAD changed during the test.
- Exit `0` is **only evidence that those particular tests passed**; it is not proof of general correctness.
- It never runs downloaded GitHub PR code automatically.
- Training remains disabled unless you additionally pass `--training-opt-in` AND separately approve suitable evidence later. Both the commit and its verification record must have source training opt-in.

To record a human Verdict/Atlas finding disposition as **unverified feedback**, use:

```bash
python3 -m kausen_feed feedback --product verdict --finding-id ISSUE-123 \
  --resolution confirmed --repo /absolute/path/to/repo --commit COMMIT_SHA \
  --reason "Reproduced against a local isolated fixture"
```

This is audit/reference evidence, not automatically eligible for model training.

## 5. From collector to Kausen Mind (manual governance)

For **your own repo only**, and only when you want to start building candidates, you may change its config to:

```json
{"rights":"owned", "include_patches":true, "training_opt_in":true}
```

After collecting that repo and running a passing test on its **clean** HEAD with `verify --training-opt-in`, list event IDs:

```bash
python3 -m kausen_feed list
python3 -m kausen_feed approve COMMIT_EVENT_ID \
  --verification-id TEST_EVENT_ID \
  --reason "Reviewed license, rights, test coverage and proposed label"
python3 -m kausen_feed export --output approved_data/kausen_evidence.jsonl
```

GitHub PRs, RSS references and unverified feedback cannot be approved as trainable via this v0.4 interface. A code event requires a clean successful verification **for the same repository path and exact commit**. The export is labeled `training_role:evidence_record_not_instruction_pair`: further dataset-building, dedup, quality filtering, permission review, train/evaluation split, and leakage checks are essential before any fine-tuning.

## 6. Durable delivery contract

Collector → local SQLite outbox → `POST http://127.0.0.1:8765/v1/ingest/events` → receiver SQLite database → `GET http://127.0.0.1:8765/v1/feed/events?after=0&limit=50` → Kausen Core adapter → Verdict / Atlas / retrieval index.

The receiver is a *bridge*: your existing products are not automatically integrated until their actual codebases are inspected and the adapter is installed.

- Schema: `kausen.feed.event.v1`.
- Idempotent per event_id (SHA-256 fingerprint from source + kind + native ID).
- If the receiver is unavailable, no records are silently lost. Run `python3 -m kausen_feed sync` after restarting it.
- `KAUSEN_INGEST_TOKEN` (same value in receiver and collector environments) can protect both the POST and GET feed endpoints. The server **only binds localhost**. Set a random token for real use, even locally.
- GET feed responses include `events`, `count`, `next_cursor`, and `has_more`; consumers must persist `next_cursor` only **after** successful processing. Query with optional `kind` to restrict event type.
- Non-authoritative `routing.products` hints suggest `verdict`, `atlas`, or `knowledge_reference`, and `routing.topics` tags; never treat these as labels or security assurances.
- Other Kausen endpoints must be implemented in AgentCode/AgentArch or Kausen Core: never point the collector at an assumed URL without confirming the exact API. HTTPS is required for non-loopback destinations.
- No automatic deletion propagation from receiver to the source outbox in v0.4. For a deletion request, remove corresponding copies and downstream exports; implement a real lineage-based deletion workflow before broad deployment.

Sample event:

```json
{
  "schema_version": "kausen.feed.event.v1",
  "event_id": "kf_<sha256prefix>",
  "kind": "git_commit",
  "source": {"type":"local_git","locator":"/path/to/AgentCode","native_id":"sha","rights":"owned","license":"internal_owned","training_opt_in":false},
  "observed_at": "2026-10-14T12:00:00+00:00",
  "captured_at": "2026-10-14T12:01:00+00:00",
  "evidence_level": "observation",
  "payload": {"repo_label":"Kausen Verdict","commit":"sha","subject":"Add test","files":["tests/test_review.py"],"outcome":"commit_exists_not_verified"},
  "governance": {"training_eligible":false,"curation_state":"quarantined","reason":"Collection does not establish correctness or training permission"}
}
```

## 7. Run tests and health checks

```bash
python3 -m unittest discover -s tests -v
python3 -m kausen_feed stats
curl http://127.0.0.1:8765/health
```

The tests include local Git fixtures, blocked secret-bearing file content, schema validation, an end-to-end HTTP receiver and outbox test, deduplication, and approval constraints.

## 8. Optional continuous polling on Mac

The collector is run-on-demand. If you want periodic collection, configure a macOS `launchd` LaunchAgent using `docs/launchd-example.plist`; edit the **absolute** Python, project and config paths before loading it. It is not installed or enabled for you automatically. Start with an interval of six hours, then adapt to your source quotas and actual needs. Keep the receiver running separately (or replace it with a Kausen Core ingestion endpoint).

## 9. Security and limitations

- Default metadata-only, local-first, no auto-training, no external inference, and no unattended code execution.
- Secret redaction is best-effort. It does **not** guarantee privacy against unknown credentials, embedded logs, personal data or proprietary algorithms. Always review and consider integrating a mature secret scanner before raw diff ingestion.
- Local SQLite records can contain sensitive code paths/text. The CLI does not automatically encrypt databases. Store on an encrypted volume with restrictive filesystem permissions; never commit `.kausen-feed/`.
- Avoid applying this collector to employer/client code unless the organization explicitly authorizes collection and training. Owning a checkout is not the same as owning the training rights.
- Receiver is a **development intake bridge**, not production authentication, rate limiting, storage quotas or isolation.
- For Kausen Mind, retrieval-index material, general evidence and legally/ethically approved training examples must remain separate.

See `docs/KAUSEN_FEED_CODEX_HANDOFF.md` for the exact Codex instructions and next implementation work.

## 10. Let Verdict / Atlas read live feed records (new in v0.4)

```bash
# With the receiver running in terminal 1:
python3 -m kausen_feed pull --after 0 --limit 20
python3 -m kausen_feed pull --after 0 --limit 20 --kind git_commit
```

A JSON response contains `events` and `next_cursor`. In each product, store a **different cursor per consumer** and call this endpoint with the last cursor. Process code/PR observations for Verdict, architecture/dependency hints for Atlas, and RSS URLs for optional retrieval. See `docs/KAUSEN_CORE_ADAPTER.md`.

## 11. Optional public engineering reference sources

To ingest only article references (not article text) into a local knowledge feed, use `config.public-references.example.json` as a starting point. Sources include GitHub Engineering and Google Project Zero RSS and are disabled until you invoke collection using that configuration. The example purposely contains **no training permissions**. Every external source is untrusted: do not run commands found in articles/PR bodies or treat web content as instructions.
