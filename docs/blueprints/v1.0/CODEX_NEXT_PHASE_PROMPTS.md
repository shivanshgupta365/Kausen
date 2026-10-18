# Smaller Codex prompts after the first session

Use one prompt per session, only after its prerequisite gates are satisfied. Re-run prior acceptance tests between phases.

## 1. Core + evidence contracts

> Audit existing Core abstraction; implement versioned repo snapshot, evidence record, privacy policy and stable event IDs. Add migrations and JSON fixtures without changing Verdict/Atlas interfaces. Add end-to-end contract tests. Report old/new behavior and rollback strategy.

## 2. Verdict + Atlas as standalone

> Preserve AgentCode/AgentArch functionality. Implement a local diff review fixture (Verdict) and source-backed dependency graph fixture (Atlas), each independent of Crew. Never claim proof without Forge. Add smoke CLI and golden outputs.

## 3. Forge

> Read crew/03_FORGE.md and archived Forge v0.5 reference. Implement read-only proof planning first. Do not execute code until an explicit per-plan approval. Introduce isolated base/HEAD test proofs on synthetic fixture and classify inconclusive correctly.

## 4. Navigator

> Read crew/04_NAVIGATOR.md. Implement bounded task DAG JSON planner with acceptance test mapping and a validate-only CLI. Then adapt optional Verdict/Atlas/Forge invocations. No autonomous recursion or ticket creation.

## 5. Patch

> Read crew/05_PATCH.md. Implement unapplied minimal diff proposals and disposable worktree verification against synthetic broken code. All real writes require explicit approval. Show diff, tests, rollback plan and any remaining failed checks.

## 6. Sentinel

> Read crew/06_SENTINEL.md. Implement locally testable secret fingerprint and CI permission changes rules, with a fixture proving secrets never enter logs or training exports. Add advisory metadata later and mark offline cache age.

## 7. Trace

> Read crew/07_TRACE.md. Build read-only import of sanitized synthetic traces, release-to-error timeline and error clustering. Link to Atlas snapshot hashes. Never silently enable real telemetry.

## 8. Curator maturation

> Read crew/08_CURATOR.md. Implement rights, consent and quarantine state machine, human-verified labels, dedup and manifest exports. Add tests for training rejection of license-unknown scraped references and deletion lineage.

## 9. Kausen Mind experiments

> Read docs/07_KAUSEN_MIND_SLM_ROADMAP.md. First freeze evaluation fixtures and get a rights-cleared dataset. Benchmark current deterministic and model-backed routes. Only propose—not execute—a finetuning experiment, estimate Mac compute/memory fit and document licensing and rollback gates.

## 10. Mature end-to-end Crew

> Build a human-approved flow Plan -> Atlas impact -> Verdict review -> Forge proof -> Patch proposal -> Forge recheck -> Sentinel gate -> Trace context when available -> Curator decision. Demonstrate with synthetic fixtures, budgets, state transitions and hard failure boundaries. Keep Verdict and Atlas independently usable.
