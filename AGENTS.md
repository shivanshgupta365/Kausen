# Kausen Codex Agent Instructions

Read `docs/blueprints/v1.0/README_START_HERE.md` and `docs/blueprints/v1.0/AGENTS.md` before making changes. The consolidated v1.0 blueprint takes precedence over historical v0.2/v0.5 plans when they conflict. All specifications describe targets, not proof of implementation. Existing source and current saved policy establish current behavior. Training and automatic capture are currently paused; this project instruction does not reauthorize them.

**Context:** Improve existing AgentCode -> **Kausen Verdict** and AgentArch -> **Kausen Atlas**, both standalone, on the developer's local Mac. **Kausen Crew** is optional orchestration with modular roles; **Kausen Mind** is a gated specialist SLM development path; shared **Kausen Core** handles indexing, evidence, model routing, data and evaluation. Product development only: **no pricing, marketing or fundraising**.

## First run

1. Inspect actual repos, commands, manifests, licenses, models, existing behavior, test status and Mac hardware.
2. Do not rename Git remotes, force a monorepo migration, destroy work or blindly overwrite files.
3. Produce `docs/kausen/BASELINE_AUDIT.md`, `ARCHITECTURE_CURRENT.md`, `ARCHITECTURE_TARGET.md` and a ranked backlog grounded in actual files.
4. Run existing tests; record pre-existing failures before edits.
5. Implement one small end-to-end improvement and test it.

## Nonnegotiables

- Each product works independently, offline in deterministic mode.
- Model claims are hypotheses until backed by actual verified evidence.
- Local and private by default. External model calls and training collection are independently opt-in.
- No secret leakage or automatic training on unauthorized private code.
- No unattended destructive shell commands, auto-push, auto-merge or deployment.
- Preserve existing architecture when it works; incremental refactors with passing tests.
- Trainable data requires provenance, license/consent, sanitization, validation and clear retention/deletion lineage.
- Kausen Mind should acquire useful, evaluated specialist behaviors gradually; repo-specific knowledge stays in retrieval, not blindly in weights. A from-scratch Kausen SLM is a later research stage. First establish deterministic tools, evaluated inference, curated data and specialist model experiments.

## After each change

Report objective, inspected paths, changes, actual test commands/results, evidence, risks and next smallest task. Never describe unimplemented functionality as delivered.

## Crew / model development boundaries

- Start only with existing Verdict and Atlas plus minimal Forge (test reproduction). Navigator/Conductor, Sentinel, Patch, Trace and Curator remain modular optional roles; no agent explosion.
- Treat `Kausen Mind` as proposed model family; label adapter lineage honestly and never claim from-scratch weights before they exist.
- Prioritize proof/replay, dataset governance and held-out evaluation before fine-tuning. Training is disabled unless specifically authorized.
- See Sections 19–21 of the master spec for role contracts, datasets, model phases and first small implementation slice.
