# Kausen Agent Instructions

## Mandatory training quarantine — entire workspace

**Every chat, agent, script and training path in this folder must enforce a minimum 36-hour quarantine.** Read `docs/kausen/TRAINING_QUARANTINE_POLICY.md` before collecting, preparing, exporting for training, training, resuming, or changing any learning pipeline. This applies to public and private data, source snapshots, task examples, feedback, scratch models and adapters; a manual command or a new chat is not an exemption.

- Each source snapshot must age 36 hours from its recorded `capturedAt`; review and adjudication events must each age 36 hours. Missing, invalid, timezone-free or future timestamps must not pass the gate.
- Never backdate capture timestamps, shorten the hold, reuse an older snapshot's age for new content, or bypass it for a test, deadline, resume or direct trainer invocation. Synthetic age-boundary tests use isolated temporary fixtures only.
- Expiry means potentially eligible, not approved or automatically trained. Current consent, rights/license, claims, sanitization, provenance/lineage, exclusions and the relevant training authorization must still pass. Preserve pauses and revocations.
- Use `plugins/kausen-crew/hooks/quarantine_policy.py` as the shared duration/check implementation. New training entry points must use the same gate. The 24-hour refresh/cooldown settings are separate and never replace the 36-hour hold.
- Before reporting eligibility, inspect current saved policy and the selected data's timestamps; do not infer readiness from an old chat, a folder name or this document. This rule does not authorize collection or training.

Read `docs/blueprints/v1.0/README_START_HERE.md` and `docs/blueprints/v1.0/AGENTS.md` before making changes. The consolidated v1.0 blueprint takes precedence over historical v0.2/v0.5 plans when they conflict. All specifications describe targets, not proof of implementation. Existing source and current saved policy establish current behavior. Training and automatic capture are currently paused; this project instruction does not reauthorize them.

**Context:** Improve existing AgentCode -> **Kausen Verdict** and AgentArch -> **Kausen Atlas**, both standalone, on the developer's local Mac. **Kausen Crew** is optional orchestration with modular roles; **Kausen Mind** is the programmable mind model under development, hosted by a separate local runtime; shared **Kausen Core** handles indexing, evidence, model routing, data and evaluation. Product development only: **no pricing, marketing or fundraising**.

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
- Treat `Kausen Mind` as a programmable mind model under development; label checkpoint and adapter lineage honestly and never claim a capability or from-scratch weights before they exist.
- Prioritize proof/replay, dataset governance and held-out evaluation before fine-tuning. Training is disabled unless specifically authorized.
- See Sections 19–21 of the master spec for role contracts, datasets, model phases and first small implementation slice.
