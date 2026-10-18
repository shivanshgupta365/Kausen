# KAUSEN — Complete From-Zero-to-Mature-System Blueprint v1.0

**Release:** 2026-10-18  
**For:** Codex on a local Mac  
**Scope:** All eight named Crew roles + shared Kausen Core, Feed, Crew coordinator and Kausen Mind model roadmap.  
**Excludes:** Pricing, marketing, GTM, fundraising.

## This is ONE COMPLETE package

The archive includes detailed product/engineering instructions, detailed files for **all 8 Crew roles**, the existing **Kausen Feed v0.4 runnable source and tests**, earlier Kausen v0.2/v0.5 references, and a copy-paste master Codex prompt. It is a **build specification + inherited Feed code**, **not a completed software suite**. Codex must inspect your actual AgentCode and AgentArch codebases before implementation.

## Read in this order

1. `AGENTS.md` — safety and coding instructions; place at the Codex workspace root.
2. `CODEX_MASTER_PROMPT.md` — exact first prompt to paste into Codex.
3. `docs/00_NORTH_STAR_AND_SCOPE.md` — final system design and what success means.
4. `docs/01_ARCHITECTURE_AND_BOUNDARIES.md` — boundaries and implementation architecture.
5. `docs/03_ZERO_TO_END_BUILD_PLAN.md` — complete phases, dependencies and criteria.
6. `docs/02_PROTOCOLS_AND_STATE_MACHINES.md` — shared contracts.
7. `crew/01_VERDICT.md` through `crew/08_CURATOR.md` — all roles in detail.
8. `docs/05_FEED_SCRAPER_AND_LEARNING_PIPELINE.md` and `docs/07_KAUSEN_MIND_SLM_ROADMAP.md`.
9. `docs/06_TESTING_EVALS_AND_QUALITY_GATES.md` and `docs/11_FIRST_30_ENGINEERING_ISSUES.md`.

## First build, not first fantasy

**First vertical slice:** local Git change -> Verdict candidate -> Forge approved deterministic proof -> evidence record in Feed -> Curator eligibility classification (NOT training) -> human-readable local report. In parallel, Atlas builds an evidence-linked graph for one fixture repo. Then add Navigator and Patch; follow with Sentinel and Trace. Curator's minimal consent/provenance infrastructure begins early, while its full dataset release workflow comes later.

## How to use with your actual Mac code

```bash
# Example: do not change existing repository names or remotes
mkdir -p ~/dev/kausen-workspace
cd ~/dev/kausen-workspace
# Extract this ZIP here, OR copy AGENTS.md + docs to the parent of your existing repos.
# Ensure Codex can see the REAL AgentCode and AgentArch code or add paths explicitly.
# Do not copy over existing files with the same names without comparing them.

# Existing Kausen Feed smoke tests from the extracted package:
cd kausen_feed
python3 -m unittest discover -s tests -v
```

Open Codex at your workspace root, paste `CODEX_MASTER_PROMPT.md`, and ask Codex to **audit the existing repos, preserve all working functionality and implement only one small tested slice first**. No automatic Git pushes, external code uploads, model training or sandbox execution approvals.

## Glossary

- **Verdict:** standalone code-review and change verification product (current AgentCode).
- **Atlas:** standalone architecture intelligence product (current AgentArch).
- **Forge:** proof and reproducible test capability.
- **Navigator:** scoped planning and orchestration capability.
- **Patch:** safe minimal fix proposer and validator.
- **Sentinel:** security/supply-chain risk capability.
- **Trace:** runtime and incident correlation capability.
- **Curator:** rights-aware verified engineering data and dataset steward.
- **Kausen Core:** common identity, snapshot, graph, evidence, model routing and policy infrastructure.
- **Kausen Feed:** authorized collectors + dedup + local ingestion; not the same thing as a labeled training dataset.
- **Kausen Crew:** optional composition of the roles; not a mandatory dependency for standalone Verdict or Atlas.
- **Kausen Mind:** eventual owned family of specialist SLMs and supporting eval/training/evidence assets.

## Honest status

As packaged, the Feed collector/receiver implementation originates from the earlier **v0.4** source. The eight Crew specifications describe **target functionality** rather than eight fully built binaries. The original codebases were not supplied in this conversation and cannot be audited here. No from-scratch SLM is included. Every command marked proposed is a future interface to implement or adapt.
