# Kausen v0.4 — Codex Implementation Handoff

## Scope

**Kausen Feed** is a new local-first collector/receiver bridge in this directory. **Kausen Verdict** (formerly AgentCode) and **Kausen Atlas** (formerly AgentArch) must remain standalone. **Kausen Core** should own a shared versioned evidence contract. **Kausen Mind** will consume only curated, rights-cleared, high-quality examples after human review and empirical model evaluation. No pricing, monetization, fundraising or marketing work.

## Mission for Codex

1. Read the supplied v0.2 `AGENTS.md`, master build spec and both Crew/Mind roadmaps. Treat them as *targets*, not proof the codebases already do what they describe.
2. Locate and audit the **actual** AgentCode and AgentArch directories: language/runtime, tests, CLI, current data models, integrations and performance, privacy boundaries, local Mac hardware.
3. Read and run this v0.4 Kausen Feed code. Document its current end-to-end behavior and test baseline; do not rewrite it just for style.
4. Plan how an intake adapter can map `kausen.feed.event.v1` into an existing or minimally introduced **Kausen Core** evidence store. If no Core exists, treat Feed's loopback SQLite receiver as a bridge and add an interface, rather than claiming the products are connected.
5. Introduce typed evidence/provenance schemas and a stable change/test/finding graph: repository→commit→diff→test run→finding→human feedback→fix→verified result. Store backlinks and raw evidence separate from approved candidate examples.
6. Use Verdict to generate high-quality review hypotheses, attempt deterministic test reproduction via Forge, log pass/fail/abstain with line-level provenance, and collect explicit human true/false-positive corrections.
7. Use Atlas to extract call/import/config/schema relationships, timestamp graph snapshots, propose blast radius and evaluate against later observed actual changes. Store unverified graph predictions separately from confirmed edges.
8. Start with a **small documented golden set** of 20-50 permitted engineering cases, with positives, negatives, and abstentions. Version fixtures; reserve a holdout subset by **repository/time**, not random nearly-identical patches.
9. Set up metrics: reviewed PR finding precision, true reproduced-regression rate, human minutes saved, architecture impact recall, false positives, sandbox cost/latency, local Mac performance. Track baselines and deltas with each release; reject regressions.
10. Make ingestion/learning entirely opt-in. Keep employer/client/private repo data isolated, no external data transfer without explicit consent, no training of public third-party code without reviewing license/rights. Do not treat repo popularity, merge status or CI passing as a gold label.
11. Eventually route cheap specialist tasks to small, appropriately licensed local models (MLX if supported on actual hardware). Fine-tune only after sufficient curated data; scratch SLM research is later and must be distinguished from fine-tuning.
12. Implement the smallest tested improvement to the real codebases and write exact commands/test outputs, without unattended pushing, deployment or destructive operations.

## Suggested first end-to-end integration slice

- Kausen Core `POST /v1/ingest/events` (loopback only initially), matching the Feed contract; or adapt Feed to real existing endpoints using an adapter.
- Link one local commit event to one actual `verify` test result and one Verdict code-review finding.
- Use Atlas to add one code relationship at the exact commit SHA; record extraction method and confidence.
- Human-review the outcome, record an evidence-backed correction, and confirm that an unapproved/unlicensed event **cannot** be exported for training.
- Add one regression test showing duplicate collection does not create duplicate learning events.

## Additional engineering tasks, in recommended order

1. Stronger secret scanning and quarantine/denylist before ingestion (e.g., integrate a reviewed, opt-in, locally installed secret scanner); handle malformed diffs and partial diffs.
2. Cursor-based incremental sync, GitHub ETag, rate-limit reset honoring, pagination and webhooks with explicit permission.
3. Support GitHub reviews, CI check runs, merge base, revert commits, release and incident records as **evidence signals**, never default ground truth.
4. Source-specific policy records and provable licenses with expiry, opt-out/deletion, tombstones and end-to-end lineage audit.
5. Real multi-source evaluation fixtures, scoring, confidence calibration and replay support.
6. Local embeddings with retrieval only for content allowed for that purpose. Never promote retrieval content to training automatically.
7. Measurement dashboards and periodic human-in-the-loop dataset QA.
8. Robust local job management using launchd if needed; encrypted data at rest, quotas, failure retries, rate limits and provenance checks.
9. Hardened per-repo isolation and OS sandboxing for test reproduction; do not execute remote PR code automatically.
10. Versioned specialist experiments with separate model lineage, tokenizer status, licensing, evaluation and rollback.

## Kausen Feed limitations to acknowledge

- The current receiver stores evidence and serves a local API; it does **not** wire itself into undocumented AgentCode/AgentArch internals.
- Its secret filtering is a basic safety layer, not complete DLP.
- It does not automatically produce instruction-tuning pairs, enforce cloud-service enterprise governance, or train an SLM.
- Its RSS collector ingests only public metadata, no article bodies.
- GitHub REST PRs are retrieved through the documented API rather than login-bypassing HTML scrapers. Comply with current GitHub terms and rate limits.

## Definition of success for this session

Code actually runs locally, default-private, tests pass, one source ingests, end-to-end receiver acknowledgement verified, no training without explicit permissions, Verdict and Atlas integration plan based on inspected code, and the next small tested task is proposed. Report factual completion only.

## Added in v0.4

- Read-only cursor-based `GET /v1/feed/events` so Verdict/Atlas can consume evidence. Integrate using `docs/KAUSEN_CORE_ADAPTER.md`.
- Deterministic, non-authoritative routing hints (`routing.products`/`routing.topics`).
- CLI `pull` and sample public RSS reference feeds.
- Verification now records git cleanliness before/after and HEAD changes; linked verification also requires separate source opt-in.
- Test the real Kausen runtime before claiming end-to-end integration with existing products.
