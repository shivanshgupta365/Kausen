# Start here — Kausen local Mac build

Open Codex in the parent directory of your existing **AgentCode** and **AgentArch** projects, or place these files at the shared repository root.

1. Attach/reference **`KAUSEN_CODEX_BUILD_SPEC.md`** (the full technical brief).
2. Place **`AGENTS.md`** in the directory where Codex runs, so working rules are automatically easy to find.
3. Paste this starting prompt:

```
Read AGENTS.md and KAUSEN_CODEX_BUILD_SPEC.md. First inspect AgentCode and AgentArch as they really exist on this Mac. Preserve functional code and history. Produce the baseline audit, current/target architecture docs, test report, and a concrete prioritized task list. Then implement only the smallest safe, testable product improvement toward standalone Kausen Verdict and Kausen Atlas. Do not work on pricing, marketing, billing or fundraising. No outbound code uploads, training-data opt-in, major repo migration, or destructive operation without my approval. Report files changed and real test results.
```

**Important:** Do not paste private `.env` files into Codex; grant repository access only as appropriate. Training on repository content is OFF until expressly enabled, with data eligibility checks. Local model inference is optional; an SLM from scratch is a long-term gated research goal, not part of the first build session.

## Updated model ambition

Long term, evolve toward **Kausen Mind**, a family of small specialist models for engineering review, architecture impact, proof and patch ranking. First make the two existing products reliable; collect eligible *evidence-backed* experiences under explicit opt-in, then fine-tune licensed open-weight models and benchmark. Treat a model trained wholly from scratch as a gated research track. Keep Crew members as modular capabilities rather than separate LLM processes until necessary.
