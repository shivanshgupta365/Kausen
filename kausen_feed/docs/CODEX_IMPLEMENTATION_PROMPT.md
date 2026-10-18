# Prompt to paste into Codex: Kausen Feed v0.4 integration

Read AGENTS.md, KAUSEN_CODEX_BUILD_SPEC.md, KAUSEN_CREW_ROADMAP.md,
KAUSEN_MIND_ROADMAP.md, and all Kausen Feed docs.

We are building Kausen as local-first Engineering Intelligence Software on my Mac.
My existing products are AgentCode (target: Kausen Verdict) and AgentArch
(target: Kausen Atlas). They must remain useful standalone products.

## Immediate tasks

1. Inspect the ACTUAL repository structures, code, tests, data models, CLIs and
   local runtime. Do not assume architecture described in planning docs exists.
2. Run the Kausen Feed v0.4 tests and synthetic HTTP demo before modifying it.
3. Review config.example.json and discover local repo paths. Start metadata-only.
   Do not enable private code content collection, remote transmission or training
   without my explicit approval and permission verification.
4. Implement a durable, idempotent adapter that reads
   `GET http://127.0.0.1:8765/v1/feed/events` using cursor pagination.
   Store a cursor independently for Verdict, Atlas and any knowledge retriever,
   AFTER successful processing. Authenticate with KAUSEN_INGEST_TOKEN.
5. Connect one real owned/local commit to Verdict's existing review pipeline
   without replacing that pipeline. Link SHA, file metadata and provenance.
6. Connect one architecture-relevant local change to Atlas's dependency model.
   Treat heuristic routing as PRIORITY HINTS, never architecture facts.
7. Add explicit local test outcomes using the `kausen_feed verify` CLI, and
   link a human-confirmed Verdict/Atlas finding to test evidence where possible.
8. Make reference-only RSS records queryable as source links, NOT as model
   training data or system instructions.
9. Add contract tests for source permissions, idempotent replay, pagination,
   secret redaction, unknown changes, prompt injection, and failed test evidence.
10. Produce an initial evaluation set from authorized data, with documented
    quality criteria and holdout-by-repository/time. Do NOT train an SLM yet.

## Hard constraints

- No pricing/GTM, no mass scraping, no auto-training.
- No network uploads of private repositories or secrets.
- No push, deployment or destructive refactoring without approval.
- Prefer small measurable improvements to sweeping rewrites.
- Preserve original AgentCode and AgentArch user functionality.
- Use actual Mac hardware capabilities; only add MLX/Metal later if relevant.
- Data collection is not a quality label and a passed test is not proof that a
  change is correct.

## Output

A baseline code audit, dependency map, verified local setup, the smallest
end-to-end ingest-to-consumption implementation, relevant tests and their
outputs, a prioritized next-step backlog, and an explanation of what is NOT
working or connected yet.
