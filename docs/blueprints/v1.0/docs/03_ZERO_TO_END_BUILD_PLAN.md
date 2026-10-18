# 03 — COMPLETE ZERO-TO-END BUILD PLAN

This is the dependency-driven route from existing AgentCode/AgentArch to a mature, evidence-trained Kausen engineering system. "End" means a **defined mature capability target**, not an impossible promise that software ever stops evolving. **Phases are gated by measurable acceptance, not calendar dates.** Do not implement the whole document in one Codex run.

## Dependency graph

```text
Audit real Mac + existing repos (P0)
   |
Core contracts/snapshots/policy/evidence + Feed smoke test (P1)
   |   | +--> Verdict reliable diff review (P2A) --> Forge read-only plans (P3)
   |                                          --> isolated proofs -> Patch (P6)
   +----> Atlas source-backed graph (P2B) ----> Navigator planning (P5)
   |                                          --> Atlas impact + Crew
   +----> Curator rights/quarantine MINIMUM (P1C) --> mature Curator (P8)
   +----> Sentinel static checks (P7A)
   +----> Trace synthetic import (P7B)
   |
Full Crew approval-gated workflow (P9)
   |
Frozen evaluations + eligible curated data (M0-M1)
   |
Specialist open-weight fine-tunes (M2) -> distillation (M3)
   |
From-scratch narrow SLM research, only if gated (M4)
   |
Mature local-first system + continuing measurable improvements (P10)
```

## P0 — Preserve, inventory and baseline

**Entry:** Existing AgentCode and AgentArch source accessible. **Tasks:** record git status, languages, test/build commands, dependencies, clients/providers, architecture and Mac specs; run existing tests; flag security risks; map features against eight specs; create current vs target diagrams. **Deliverables:** BASELINE_AUDIT, current graph, baseline quality numbers, safe first patch plan. **Exit:** no untracked work destroyed; five fixture tests identified; team knows what is already implemented. **Do not:** rename repos, change remotes or introduce framework rewrites.

## P1 — Shared contracts and first trusted event pipeline

Implement minimal Core policy/evidence/repo snapshot interfaces. Verify existing `kausen_feed` tests; add `Feed -> Core` consumer adapter and versioned event schema without changing Feed blindly. Design `reference/evidence/trainable` partitions. Curator implements **eligibility/quarantine-only skeleton**, not training. **Exit:** one local commit event persists once, can be consumed idempotently, carries rights/consent and never enters training by default.

## P2A — Verdict standalone foundation

Expose diff inspection, stable findings and exact file spans, with deterministic analysis. Preserve existing product functionality. **Exit:** a fixture PR can be reviewed with traceable evidence; missing model/Atlas does not break it; no duplicate findings on reruns.

## P2B — Atlas standalone foundation

Implement import/call/config edges with source provenance, versioned graph and bounded paths. **Exit:** fixture dependency impact map links every observed edge to actual source; inferred edges marked; works without Verdict.

## P3 — Forge proof engine

Start read-only test plans, then plan hash and explicit execution approval, disposable runner with no network, resource limits, base/HEAD comparison, immutable proof records. **Exit:** seeded regression, pre-existing failure, inconclusive runner and flaky tests correctly classified. Never run arbitrary project scripts on host merely because Forge generated a plan.

## P4 — Product integration with evidence UI

Verdict offers 'Request proof'; Atlas offers 'Validate contract path'; Forge emits evidence. Add local UI/CLI with status/provenance links. **Exit:** proof trace is browsable end to end and a failed proof cannot become confirmed by narration.

## P5 — Navigator planner and bounded Crew dispatcher

Build typed task DAG, acceptance criteria and scope-aware orchestration. **Exit:** feature change plan produces work packages with reproducible evidence and stops at approvals; retries idempotent; no unbounded agent loops.

## P6 — Patch controlled fixes

Implement unapplied diff generation, scratch-worktree patch validation, targeted Forge recheck and approval-gated write to actual branch. **Exit:** original worktree remains unchanged during proposals; successful regression fixture becomes green in isolated validation; all failed tests reported.

## P7A — Sentinel risk pack

Ship local CI/workflow and secret fingerprint rules, dependency license inventory; optionally advisory metadata with freshness. **Exit:** seeded risky workflow and secret patterns found without plaintext secret export, low-noise fixture benchmark.

## P7B — Trace diagnostics

Import synthetic, sanitized traces/errors, release/time correlation and Atlas dependency overlay; optional read-only observability connectors only after opt-in. **Exit:** a synthetic new-release incident yields justified hypotheses; correlation labeled, no production mutations.

## P8 — Curator maturation

Implement manual verified labels, source rights, consent revocation, data lineage, redaction, dedup and frozen train/dev/test splits; model candidate/export tooling remains opt-in. **Exit:** bad/license-unknown/unverified reference content is rejected or quarantined; an authorized example can be exported after approvals; revoked example invalidates descendants.

## P9 — Complete Crew workflow and mature products

User request -> Navigator -> Atlas impact -> Verdict finding -> Forge proof -> Patch proposal -> Forge recheck -> Sentinel policy -> optional Trace runtime context -> human decision -> Curator eligibility. **Exit:** run full synthetic workflow with interrupt/retry/stale snapshot tests; independent product tests still pass; Mac resource budgets recorded; human approval gates visible.

## M0–M4 — Kausen Mind model evolution

M0 deterministic+retrieval baseline and frozen eval corpus; M1 structured prompts and model-agnostic inference, M2 narrow open-weight finetune on rights-cleared eligible data, M3 distilled Mac-friendly specialist, M4 from-scratch narrow SLM research with tokenizer/weights initialized from zero. These are **research gates**, not dependencies for P0–P9. Details in `07_KAUSEN_MIND_SLM_ROADMAP.md`.

## P10 — Mature reference release + continuing improvement

- Installable local CLI and optional app UI, versioned storage migrations, upgrade/recovery tests.
- Observable reliability: crash recovery, cancellation, performance budgets, error classification and signed/checksummed artifacts.
- All eight roles have documented independent demos or feature modules, security boundary and benchmark coverage.
- End-to-end approved Crew run demonstrated using synthetic and authorized real repos.
- Model router benchmarks specialists against deterministic/external baselines with fallback on regression.
- Collect verified, approved improvement feedback and ship incremental releases continuously.

## Release gates that prevent false completion

**Gate A — engineering:** tests on real source plus synthetic golden fixtures passing. **Gate B — safety:** no secret spills, no off-policy tool execution and no unconsented data transfer. **Gate C — correctness:** unsupported hypotheses visibly labeled. **Gate D — usability:** CLI/GUI task completed by a real engineer. **Gate E — performance:** latency/peak-memory within documented Mac profile budget. **Gate F — model:** frozen holdout improvement and rollback plan before routing to specialist weights.

## What to build immediately vs later

- **Now:** P0 -> P1 -> minimal P2A/P2B; then first Forge plan-only slice; Curator provenance fields from day one.
- **Next:** isolate and verify proofs, Navigator plan DAG, Patch proposals and basic Sentinel rules.
- **After evidence quality:** Trace integrations and full Curator exports.
- **After data quality:** specialist model experiments.
- **Far future (conditional):** tokenizer + scratch-model pretraining; not a blocker and not a default Mac-background task.
