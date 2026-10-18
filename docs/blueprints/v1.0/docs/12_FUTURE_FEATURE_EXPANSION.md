# 12 — What else can Kausen become? (prioritized feature opportunities)

These are **future opportunities**, not commitments and not extra Crew members in the current eight-role definition. Add only if user pain and benchmark evidence justify them.

## Enhancements of existing products

**Verdict:** patch-level risk scores calibrated to historical confirmations, differential test selection, language-specific code contracts, PR policy checks, editor annotations, CI review quality analytics, API/schema compatibility guards.

**Atlas:** architecture time travel, design-vs-deployment drift, cross-repo contract tracing, monorepo symbol search, runtime overlay with expiry, migration cost/complexity estimation and risk-aware deprecation schedules.

**Forge:** property-based and mutation test candidate selection, performance regression proofs, contract-test generation, flaky-test diagnosis, deterministic reproducibility bundles and replayed regression archive.

**Navigator:** task dependency critical-path views, scoped multi-repo migration coordination, requirements coverage checker, engineering decision log and plan-before-code simulation.

**Patch:** patch minimization, fix strategy comparison, validated rollback diff, API backward-compatibility preservation and deterministic common-fix templates.

**Sentinel:** SBOM comparison, secret rotation guidance without storing secrets, policy-as-code, license drift, dependency provenance and review of build scripts.

**Trace:** incident correlation time travel, release risk signals, sanitized performance profiling, error signature clustering and opt-in service graph overlays.

**Curator:** human disagreement adjudication, active learning sample selection, quality-driven retention, de-dup cluster UI, training set version comparisons, deletion request propagation and model regression annotation.

## Adjacent capabilities (not part of committed Crew eight)

| Candidate capability | Why consider | Why delay |
|---|---|---|
| **Kausen Bench** | First-class engineering eval/evidence lab | Start as Core evaluations until complex enough |
| **Kausen Relay** | IDE/CLI/GitHub status notification adapter | Transport shouldn't become another agent |
| **Kausen Contract** | Independent API/DB compatibility product | Prove value as Atlas/Verdict feature first |
| **Kausen Optimizer** | Performance/energy experiment planner | Needs stable Trace + Forge + resource controls |
| **Kausen Recall** | Search accepted historical engineering decisions | Could stay Curator + Core retrieval |
| **Kausen Guardrails** | Cross-product policy configuration interface | Policy is foundational Core, not another brain |

## Selection criterion before adding a new product

A new product must have: (1) an independent buyer/user job; (2) differentiated workflow; (3) external measurable outcome; (4) safe standalone execution; and (5) compatibility with Core without requiring all of Crew. Otherwise implement it as a feature/module.

## Long-term defensibility

Versioned engineering evidence, deeply integrated deterministic analyses, local-first privacy guarantees, replayable proof records, graph history, reviewer corrections and evaluated specialist models. Do not make proprietary training data quantity the only moat; trust, workflow and verifiability matter more.
