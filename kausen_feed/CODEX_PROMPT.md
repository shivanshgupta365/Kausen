# Paste this into Codex — Kausen v0.3 Feed + Intelligence Core

Read **all** of the supplied `KAUSEN` v0.2 documents and the entire `kausen_feed_v03/` starter, especially `README.md`, `docs/KAUSEN_FEED_CODEX_HANDOFF.md` and `docs/DATA_POLICY.md`.

We are building **Kausen Engineering Intelligence Software locally on my Mac**. AgentCode should evolve into standalone **Kausen Verdict**, AgentArch into standalone **Kausen Atlas**. Kausen Crew should be modular (Forge first). Kausen Mind is a long-term model-development effort, eventually including specialist SLMs and optional from-scratch research, but **do not start model training now**.

**Immediate tasks:**

1. Locate my actual existing AgentCode and AgentArch projects. Audit architecture, interfaces, tests and present functionality before changing either. Do not assume the existing architecture resembles the target spec.
2. Run the seven Kausen Feed starter tests (`python3 -m unittest discover -s tests -v`) and verify the local intake handshake (receiver, demo event, stats). Treat this code as a starting implementation, not a claim of production readiness.
3. Configure data sources *only* for repositories I have authorized. Start with my own local repositories, with no code patches or training collection unless I explicitly enable them. Use GitHub's documented API for other allowed PR metadata, plus permissioned RSS reference feeds. Never collect private, licensed or client data outside its authorization.
4. Design and implement an actual **Kausen Core ingestion adapter** fitting what exists in the inspected repositories, using `kausen.feed.event.v1` with provenance, rights, secret redaction and isolated storage. Do not fabricate a Kausen API; if necessary keep the working loopback receiver and add the adapter with tests.
5. Connect one collected commit and one executed local test result to Verdict finding evidence. Link a basic Atlas graph/impact observation at the same commit SHA. Show proof records with clear distinction between observed results, hypotheses and human labels.
6. Log review feedback (`confirmed`, `rejected`, `fixed`, `unresolved`), reproduced failures, rejected hypotheses, validated patches and architecture impact evaluations as **separate evidence**. Do not equate merged PRs, green CI or AI output with correctness.
7. Add a benchmark folder and measure evidence precision, reproduced bug rate, false positives, graph edge quality, impact predictions and local test latency. Use repo/time-separated holdout sets and report actual before/after deltas.
8. Keep the learning pipeline **quarantined by default**. Only human-reviewed, rights-cleared, verified outcomes can become dataset candidates. Do not send private source to third-party model endpoints, collect training samples, train a model, or upload data without explicit permission.
9. Preserve all existing working functionality. Implement only the smallest useful integration slice, run real tests, document observed results and explicitly state remaining gaps. No pricing, marketing, fundraising, forced repository renames, auto-push, auto-merge, deployment or destructive commands.

**Long-term:** Kausen should become an independent Engineering Intelligence System, improving through rigorous evidence and eventually using its own evaluated Kausen Mind SLMs. Current codebase knowledge should remain in retrieval/graphs; model weights should encode generalizable engineering skills, not memorize proprietary repositories.

At the end produce `docs/kausen/FEED_INTEGRATION_AUDIT.md`, a current→target architecture diagram, real test transcript, evidence schema/versioning plan, a ranked backlog, and a report of each file changed.
