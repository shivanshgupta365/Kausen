# COPY THIS WHOLE PROMPT INTO CODEX (first session)

I am building **KAUSEN — local-first Engineering Intelligence Software**, gradually evolving into an evidence-trained specialist model family called **Kausen Mind**. The current real repositories are **AgentCode** (future Kausen Verdict) and **AgentArch** (future Kausen Atlas), on my Mac. This ZIP is the consolidated product blueprint. It also contains the existing Kausen Feed source. Your job is to build and improve **real software incrementally**, not to generate agent personas or rewrite working products.

Read **every** relevant file from `README_START_HERE.md`, `AGENTS.md`, `docs/`, `crew/`, and `templates/`. The v0.2/v0.5 references are historical context; the current unified blueprint takes precedence on conflicts unless repo evidence proves otherwise.

## Full target scope

1. **Kausen Core:** identity, policy, repository snapshots, incremental code/symbol graph, evidence store, event bus/adapters, local inference routing, evaluation and versioning.
2. **Kausen Feed:** permissioned collection of local Git/selected GitHub metadata and allowed engineering references, sanitization, dedup, queue, local ingestion and reads; strict reference-vs-evidence-vs-training separation.
3. **Kausen Verdict:** independent code review with evidence-backed findings, risk ranking, change contracts, proof requests and human feedback.
4. **Kausen Atlas:** independent living architecture graph, contract edges, what-if impact, migration plans, graph diffs and provenance.
5. **Kausen Forge:** safe test discovery, approved sandbox execution, base/HEAD attribution and replayable proof records.
6. **Kausen Navigator:** bounded acceptance-driven planning and task orchestration; no self-expanding loops.
7. **Kausen Patch:** minimal patch proposals, scratch-worktree validation, Forge proofs and approval-gated apply.
8. **Kausen Sentinel:** secret-safe dependency/CI/security checking and policy evidence.
9. **Kausen Trace:** opt-in read-only runtime telemetry correlation, incident hypotheses and Forge handoff.
10. **Kausen Curator:** rights/consent, verified labels, dedup, quarantine, de-identification, train/eval splits, deletion lineage and model data lineage.
11. **Kausen Crew:** optional coordinated workflows for Plan -> Analyze -> Verify -> Propose -> Reverify -> Human Approve -> Learn from eligible outcomes.
12. **Kausen Mind:** provider-neutral base today; future locally evaluated specialist SLMs, fine-tunes, distillation and eventually a narrowly scoped *from-scratch* model only when prerequisites pass.

Read `docs/03_ZERO_TO_END_BUILD_PLAN.md` for the dependency graph from initial audit to mature reference system and `docs/11_FIRST_30_ENGINEERING_ISSUES.md` for executable backlog. Read **all eight** crew specs before planning their integration.

## First actual work — execute immediately on local source

A. Discover repos and hardware. Record baseline Git status and existing tests before changes. Never reset or overwrite user work.

B. Write concise, evidence-backed current architecture and feature inventory with file links and failures. Compare implementation to all Kausen roles. Mark each capability `implemented`, `partial`, `missing`, or `unknown`.

C. Verify existing Feed tests locally; inspect its actual interfaces and security. Do not enable collectors automatically.

D. Create an incremental plan that preserves **standalone Verdict and Atlas**. Prioritize the **smallest real end-to-end vertical slice**: local diff -> Verdict finding -> Forge test plan and explicit approved proof if an authorized runner is available -> typed evidence -> Feed local receiver -> Curator eligibility status. Build Atlas source-backed graph fixture in parallel or immediately next.

E. Implement **only the first small safe slice** now, with deterministic fixture tests, API contracts and sample CLI/report. Do not pretend remaining roles are finished. At the end report exact changed files, test results, permissions not granted, limitations and next task.

## Cross-cutting requirements

- Mac-local-first, minimal dependencies, privacy and no secrets in logs; identify Apple Silicon vs Intel.
- No automatic code uploads, external provider calls, collection/training consent or daemon setup.
- Require separate explicit user approval for sandbox runs of untrusted repository code, applying patches, pushing/merging/deployment, and model training.
- Add outcomes and provenance from actual tests; do not train on model speculation or public scraped content without rights.
- No pricing, billing, marketing, GTM or fundraising.
- Prefer measurable quality gains over agent count and UI decoration.
- If source is absent or a permission/tool is missing, implement against synthetic fixtures and clearly label adapter work pending. Do not invent real codebase findings.

**Deliver these after the first session:** baseline audit, current/target architecture, top 10 integration gaps, passing fixture slice (if possible), run/test transcript, first three next tasks, and a precise status map for all eight roles.
