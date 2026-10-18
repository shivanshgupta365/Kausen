# KAUSEN: COMPLETE ENGINEERING INTELLIGENCE MASTER PLAN v1.0

**This file concatenates the full active build blueprint and all eight Crew role specifications.** The ZIP is preferred because it also includes runnable Feed code, templates and prior reference packages. Code is not implemented by these documents alone.


---

<!-- START DOCUMENT 1: README_START_HERE.md -->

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

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 2: CREW_ALL_MEMBERS_INDEX.md -->

# Kausen Crew — All eight members at a glance

| Order | Member | Main job | Detailed file | First build phase |
|---|---|---|---|---|
| 1 | Verdict | Evidence-backed code review (standalone) | crew/01_VERDICT.md | P2A |
| 2 | Atlas | Versioned architecture + impact (standalone) | crew/02_ATLAS.md | P2B |
| 3 | Forge | Test proofs and regression attribution | crew/03_FORGE.md | P3 |
| 4 | Navigator | Structured bounded plans and Crew coordination | crew/04_NAVIGATOR.md | P5 |
| 5 | Patch | Minimal proposed fixes + controlled validation | crew/05_PATCH.md | P6 |
| 6 | Sentinel | Security/supply-chain/secret-safe analysis | crew/06_SENTINEL.md | P7A |
| 7 | Trace | Read-only runtime/incident evidence correlation | crew/07_TRACE.md | P7B |
| 8 | Curator | Rights-aware verified learning dataset preparation | crew/08_CURATOR.md | P1C skeleton, P8 full |

**Shared assets:** Core, Feed, Kausen Mind, and optional Crew orchestration are system services, not ninth to twelfth "agents".

**Best initial sequence:** Core + Feed policy + Curator minimal provenance -> Verdict & Atlas independent fixture -> Forge proof -> Navigator -> Patch -> Sentinel -> Trace -> Curator dataset workflows -> Crew integration -> Kausen Mind experiments.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 3: docs/00_NORTH_STAR_AND_SCOPE.md -->

# 00 — North Star, product map, scope and end-state

## North star

Kausen is **Engineering Intelligence Software**: a platform that can inspect and explain real software systems, plan responsible changes, provide test-backed evidence, produce controlled fixes, understand runtime outcomes and improve its specialist models only through eligible verified experiences.

**Tagline:** Engineering intelligence that learns from evidence.

## Four layers

```text
  Standalone user software                     Optional composed workflows
+----------------------+  +----------------------+  +--------------------+
| VERDICT              |  | ATLAS                |  | KAUSEN CREW        |
| review / change risk |  | architecture / impact|  | navigation & gates |
+----------+-----------+  +-----------+----------+  +----------+---------+
           \                         /                        /
            +-----------------------+------------------------+
                                    |
                       +------------v-------------+
                       | KAUSEN CORE              |
                       | snapshots/graph/policy   |
                       | event/evidence/model API |
                       +------+--------------+----+
                              |              |
                   +----------v--+       +---v-------------------+
                   | KAUSEN FEED |       | KAUSEN MIND           |
                   | collectors  |       | selective SLM routing |
                   | local store |       | model/eval registry   |
                   +-------------+       +-----------------------+

    Crew's six additional modules: Forge, Navigator, Patch, Sentinel, Trace, Curator
```

## All eight roles and their jobs

| Role | Core job | Runs without the others? | External side-effect policy |
|---|---|---|---|
| Verdict | Review code changes and rank actionable risks | Yes; standalone product | Read-only by default |
| Atlas | Map architecture, contracts and change impact | Yes; standalone product | Read-only by default |
| Forge | Reproduce issues and attribute regressions | Planning yes; runs only after approval | Explicit sandbox authorization |
| Navigator | Plan bounded tasks and coordinate Crew | Yes for planning | Dispatch gate; no arbitrary writes |
| Patch | Propose/validate minimal corrections | Propose yes | Human approval for applying writes |
| Sentinel | Check secrets, deps, CI and risky changes | Yes for local checks | Never emit plaintext secrets |
| Trace | Correlate sanitized runtime evidence to code | Yes for imported fixtures | Read-only and opt-in telemetry |
| Curator | Decide if verified records can become training data | Yes for eligibility review | Rights, consent, human review |

## End-state vision, not a promise of timelines

An engineer can open a local workspace, inspect a live architecture map, ask which subsystems a proposed migration affects, review the resulting PR with confident and falsifiable findings, reproduce regressions in a safe sandbox, accept a minimal patch, compare post-release evidence and (only if authorized) add the resulting experience to a versioned learning corpus. On supported hardware, smaller Kausen-owned specialist models take over bounded tasks when their held-out results prove sufficient; deterministic analyzers remain mandatory.

## Design priorities

1. Trustworthiness over coverage claims; every important statement explains its evidence and its uncertainty.
2. Real software products rather than an 'eight agents' demo.
3. Small, testable, permission-gated incremental work on existing AgentCode and AgentArch repos.
4. Model-agnostic now, selective specialized models later; **not** a general from-scratch coding model from a few repositories.
5. Separate `reference knowledge`, `engineering evidence`, and `training-eligible examples` in storage, policy and UI.
6. User ownership: local deletion, opt-in routes, exportability, provider abstraction, versioned datasets and policies.

## Out of scope

No pricing, billing, GTM, marketing, fundraising or artificial branding campaigns. No fully autonomous production deployment, no live malware/restricted crawling, no automatic private-source cloud uploads, and no model training by default.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 4: docs/03_ZERO_TO_END_BUILD_PLAN.md -->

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

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 5: docs/01_ARCHITECTURE_AND_BOUNDARIES.md -->

# 01 — System architecture, components and contracts

## Architectural approach

Start as **one local workspace and modular libraries/processes**. Do not begin with a service mesh or eight microservices. Keep bounded contexts for standalone products, with versioned schemas and adapters to a shared core. Existing apps may retain their current frameworks and repositories; do not force monorepo migration during MVP.

```text
Mac CLI / Electron or Web UI / IDE extension / GitHub App (optional)
           |
+----------+---------------------------------------------------+
| Kausen local API gateway + permission broker                |
| local auth / workspace / budgets / audit / schema versions  |
+----+-------------+-----------+-------------+-----------------+
     |             |           |             |
 Verdict         Atlas        Crew          Feed (existing source)
     |             |           |             |
     +-------+-----+-----------+-------------+
             | Kausen Core
             | - snapshot store, content hashing, AST symbol index
             | - typed architecture graph + provenance
             | - evidence ledger and contract compatibility
             | - local retrieval + caches
             | - provider and local model router
             | - consent / policy / evaluation hooks
             +----------------------------+
                                          |
            Crew member libraries: Forge | Navigator | Patch |
                                   Sentinel | Trace | Curator
                                          |
                  Curated rights-approved records -> Kausen Mind
```

## Bounded contexts and their ownership

- **Repo Snapshot service:** repo identity, git tree SHA, commit refs, tracked file allowlist, diff and language detection.
- **Index + Graph:** symbol nodes, API/database edges, code/config evidence and revisions; Atlas owns semantics/UI, Core stores typed structures.
- **Policy broker:** grants, path scopes, command allowlists, runtime/network boundaries, provider/data consent and expiry.
- **Evidence ledger:** immutable runs, proofs, provenance and human dispositions; avoids storing raw sensitive data when not needed.
- **Event/adapter layer:** idempotent ingestion/retrieval of `repo_change`, `finding`, `proof`, `incident`, `feedback`, `dataset_decision`.
- **Retrieval:** local snippets + semantic index where beneficial, supported by exact lexical/code graph matches.
- **Model router:** deterministic first; optional local SLM/LLM; cloud adapters opt-in, logs disabled or protected.
- **Evaluation harness:** versioned fixtures, expected evidence, regression and calibration baselines.

## Storage: minimum viable

- SQLite for local event/evidence and workspace metadata; schema version and WAL mode when appropriate.
- Content-addressed file artifacts for larger indexes/reports under an explicit workspace data directory.
- Use graph tables or a simple graph library first; choose a dedicated graph DB only if measured queries require it.
- Use local vector index only for use cases that outperform lexical/symbol search; no 'vector DB by default'.
- Event stream can be SQLite outbox/poll cursor; do not require Kafka/Redis in local Mac MVP.
- Keep a separate privacy domain for trainable data with retention/deletion lineage.

## Suggested eventual module tree (not a forced initial migration)

```text
kausen/
  apps/cli/                    # Mac-facing CLI + local UI launcher
  products/verdict/            # Code reviews, change contracts
  products/atlas/              # Symbol graph, impacts, migration plans
  crew/forge/ navigator/ patch/ sentinel/ trace/ curator/
  core/contracts/              # JSON Schema, generated types
  core/policy/                 # Approval/token broker and guards
  core/repos/                  # Git snapshots and diffs
  core/graph/                  # Typed graph and provenance
  core/evidence/               # Read/write evidence ledger
  core/models/                 # Local inference and provider adapters
  core/evals/                  # Held-out golden fixtures
  kausen_feed/                 # Existing v0.4 runnable source
  datasets/                   # Local private datasets (gitignored)
  docs/                       # Decisions and status
```

## Error and cancellation contracts

Every adapter must return `succeeded`, `partial`, `needs_approval`, `inconclusive`, `failed`, `cancelled` or `stale_snapshot`. Tool responses must include `coverage`, failure cause, side-effect summary, retryability and immutable `run_id`. Cancellation must not leave uncontrolled child processes or mutate the main worktree.

## Product independence tests

1. Run Verdict review against a fixture while Atlas/Crew binaries are absent; it must succeed with declared coverage limits.
2. Run Atlas index + dependency path while Verdict/Crew binaries are absent.
3. Running Crew must call public internal contracts, not read another product's private database tables directly.
4. Model provider unavailable -> deterministic fallback or clear `partial/failed`; never fake complete output.
5. Version-skew negotiation prevents passing unsafe future payloads into older tools.

## Failure and recovery posture

- Every long-running job has a job ID and checkpoint; retries have an idempotency key.
- Treat test runner and scraper as interruptible processes, not guaranteed always-on services.
- Re-index when graph schema changes or repository content hash no longer matches.
- A bad model release is reversible via routing configuration and pinned evaluation baseline.
- Human-readable output must link to machine evidence rather than replicate unsupported model summaries.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 6: docs/02_PROTOCOLS_AND_STATE_MACHINES.md -->

# 02 — Typed protocols, statuses and approval state machines

## Shared envelopes (design target)

An inter-module request contains: `schema`, `request_id`, `workspace_id`, `repo_id`, `repo_snapshot_sha`, `actor_id`, `operation`, `inputs`, `policy`, `budget`, `created_at`, `idempotency_key`, `upstream_evidence_ids`.

A result contains: `schema`, `run_id`, `request_id`, `producer`, `status`, `started_at`, `finished_at`, `repo_snapshot_sha`, `result`, `evidence_refs`, `coverage`, `provenance`, `warnings`, `audit_ref`.

Contract versions start `kausen.<member>.request.v1` / `kausen.<member>.result.v1` and increment on breaking changes. See `templates/` for examples. Never infer `confirmed` from a language model's answer.

## Evidence kinds and validation rules

| Kind | Creation rule | Use in UI | Trainability |
|---|---|---|---|
| source_observation | Exact file/range and tree hash | Observed code relationship | Only with rights + verification |
| static_diagnostic | Tool result, version, severity and reproducible command | Observed diagnostic | Requires labels/rights |
| inferred_hypothesis | Model/rule output with confidence calibration | Suspected issue/impact | Not a correct label |
| sandbox_proof | Approved run manifest, exact base/HEAD and result | Validated bug status | Candidate after human+rights |
| human_disposition | Identity, time, source, review reason | Accepted/rejected/disputed | Candidate with lineage |
| runtime_observation | Sanitized opt-in logs/traces with sampling metadata | Correlated runtime context | Restricted, generally eval/reference |
| reference_document | URL, license metadata, retrieved_at, digest | Retrieval/citations only | Training disallowed by default |

## Generic job lifecycle

```text
requested -> admitted -> planning -> waiting_approval -> executing
                                  |                    |
                                  v                    v
                              cancelled            succeeded / partial /
                                                   failed / inconclusive
```

`stale_snapshot` is terminal for that specific run but may cause a new plan; never mutate the original record.

## Approval model

A plan includes the target repo and SHA, exact target paths, proposed argv commands, execution runner mode, permitted network hosts (normally none), resource budgets and side effects. Approval binds cryptographically or by strong digest to **that exact plan**; changes invalidate approval. Read-only inspection, execution, patch application, remote network and dataset export are distinct capability scopes. A confirmation for one action does not approve future repetitions.

## Forge attribution states

- `confirmed_regression`: comparator test passes on base and fails on HEAD under comparable conditions, with repeatability and matching expectation.
- `pre_existing_failure`: fails base and HEAD comparably.
- `not_reproduced`: passes both; absence of evidence is not proof of safety.
- `resolved_on_head`: fails base, passes HEAD for the same selected test.
- `flaky_or_environmental`: unstable or materially different environment; not confirmed.
- `inconclusive`: cannot run, timeout, invalid fixture, missing runner or insufficient comparability.

## Curator eligibility states

```text
received -> classified -> quarantined  (missing rights/consent, secrets, uncertain source)
                    |-> evidence_pending
                    |-> human_review_pending
                    |-> eligible (all gates passed)
                    |-> rejected
eligible -> dataset_exported -> revoked (invalidate descendants)
```

Review and dataset export are separate capabilities. A reference URL is not consent. `revoked` triggers lineage invalidation, re-export and model review, not a false promise that trained weights can selectively forget a contribution; retraining or exclusion may be needed.

## Crew orchestration finite DAG

- Navigator proposes tasks and dependency DAG with max actions, max tokens, max wall time and allowed tools.
- Dispatcher validates each task against policy/snapshot and tool contract.
- Results stored with immutable IDs and forwarded only to named consumers.
- A `failed`, `inconclusive`, `needs_approval` or `stale_snapshot` step cannot be silently overwritten as success by summarizer.
- No agent can create new unlimited tasks; a proposed new task must fit the existing budget and pass scope validation.
- All cancel/timeout paths write audit events.

## Example proof handoff

```json
{
  "schema": "kausen.forge.request.v1",
  "request_id": "proof-review-123",
  "workspace_id": "local",
  "repo_id": "payments-demo",
  "repo_snapshot_sha": "<real SHA at runtime>",
  "operation": "prove_finding",
  "inputs": {"finding_id": "finding-123", "base_ref": "base", "head_ref": "head"},
  "policy": {"mode": "plan_only", "network": "deny", "write_scope": "none"},
  "budget": {"max_wall_seconds": 120, "max_test_runs": 2},
  "idempotency_key": "sha256(approved-canonical-request)"
}
```

## Replayability and deterministic identity

Hash the canonicalized request + repo tree hash + policy version + tool version + fixed config into an idempotency key. Each new execution gets a new `run_id` that points to the immutable approved plan. Do not log raw auth headers or reveal secret-bearing test environment values. All files uploaded/exported have a content digest, provenance and retention class.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 7: docs/04_SECURITY_AND_DATA_GOVERNANCE.md -->

# 04 — Security, privacy, source permissions and training governance

## Default-deny boundaries

- Local filesystem: read repo paths allowed by user; write only app data directories or approved scratch worktrees.
- Network: disabled unless a source/endpoint is explicitly opted in; never infer that 'public' grants crawling rights.
- Model calls: local-only default; outbound model calls require provider and payload authorization.
- Test execution: repository scripts, pre/post install hooks, build steps and subprocesses are untrusted code; require isolation and scope-matched approval.
- Remote Git: read API with permission only; never push/merge, open issues, comment or deploy silently.
- Training: an **independent** permission from reading/scanning a repository. Revocation must be modeled.

## Scraper source policy

Allowed starter sources: explicitly approved local Git roots, GitHub API resources permitted by scope, publisher RSS/Atom feeds with usage permission, official documentation/release/advisory metadata subject to rights. Do not bypass robots.txt, authentication, anti-bot controls, CAPTCHA, paywalls or rate limits; do not scrape credentials or private developer discussions. Respect per-source caching, backoff, user-agent identity and takedowns.

## Data classes

1. `reference_only`: URL, metadata, official reference snippets within license; retrieval, not default training.
2. `local_engineering_evidence`: hashes, internal graphs, reviewer corrections, approved proofs; user private by default.
3. `training_candidate_quarantine`: rights/consent/verification not yet sufficient.
4. `trainable_approved`: rights, opt-in, quality, secret/PII filtering and lineage recorded.
5. `evaluation_holdout`: permanent frozen no-train fixtures grouped by repo/time/issue lineage.
6. `denied/revoked`: must not be exported for training; downstream manifests invalidated.

## Threats and controls

| Threat | Control | Test |
|---|---|---|
| Prompt injection in repo/PR/RSS | treat as data, no arbitrary tool execution | malicious instruction fixture ignored |
| Credential leakage | regex+entropy+path filters, secret fingerprints only | fake token absent from logs/artifacts |
| Symlink/path traversal | resolve allowed roots and reject escape | symlink escape fixture blocked |
| Command injection | argv allowlist, no shell interpolation | hostile filename safe |
| Malicious tests | sandbox, no network, CPU/time/resource quotas | execution denied absent approval |
| Dataset contamination | confirmed labels, human review, dedup, holdout partition | model guesses do not become ground truth |
| Third-party license misuse | explicit rights policy, source provenance, retention | unknown rights -> reject/quarantine |
| Data exfiltration by inference tool | provider routing consent, payload redaction | cloud route disabled by default |
| Unsafe patch | unapplied proposal, scratch validation, approval on real worktree | original SHA unchanged until approved |
| Erroneous model rollout | frozen evals + shadow/canary + rollback | regression triggers route revert |

## Consent and revocation

Record consent target, scope (`read`, `collect`, `store_evidence`, `train`, `export`), owner, grant date, version, expiration and withdrawal. A repository's read permission does not imply training permission. For multi-author code, rights may require additional review. Provide source-level deletion and derived-data lineage. A trained model cannot be promised instant selective forgetting; remove dataset descendants, stop use and retrain where necessary.

## Local Mac runner safety

A scratch worktree is **not** a security sandbox. Prefer a configured disposable VM/container with verified restrictions; verify Mac platform and runtime support. If only host execution is available, Forge must decline untrusted commands until explicit user authorization for that exact command and scope. Disable network for untrusted execution, limit disk/CPU/memory/wall time, scrub environment and terminate descendants on cancellation.

## Security review cadence

Treat secrets, permissions, model provider payloads, collected source rights and execution boundaries as release-blocking checks at every milestone. Sentinel adds detection; it does not replace baseline platform security.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 8: docs/05_FEED_SCRAPER_AND_LEARNING_PIPELINE.md -->

# 05 — KAUSEN FEED: real collector, ingestion, routing and learning pipeline

## Existing implementation

`kausen_feed/` is bundled from the earlier working **v0.4** code: Python module with local Git/GitHub/engineering RSS collectors, receiver, storage, routing, tests, README and data policy. Verify it locally; the v0.4 code is a baseline, not a substitute for auditing its behavior. Existing API names and commands are described in `kausen_feed/README.md`.

## What should be collected (in priority order)

| Source | Smallest permitted record | Destination | Training default |
|---|---|---|---|
| Authorized local Git | commit tree hash, changed paths, diff summary | Core evidence | No |
| Local CI/test results | test ID, runner version, environment digest, outcome | Forge/Verdict evidence | No until rights+review |
| Human code review outcome | accepted/rejected finding, link and reason | Curator quarantine | No until approval |
| GitHub PR metadata (opt in) | ID, state, labels, changed files, base/head | reference / evidence if owned | No |
| Official release/security feeds | metadata, URL, published time, license | reference retrieval | No |
| Architecture contracts | source-backed API/schema/import graph edges | Atlas graph | No until rights+review |
| Opt-in sanitized tracing | service, span/error digest, deployment SHA | Trace restricted evidence | Usually no |

## Pipeline

```text
Scope registry -> collector -> source-rate limiter -> raw-source minimizer
          -> redactor -> canonicalize -> SHA-256 dedup -> versioned envelope
          -> durable local retry/outbox -> receiver -> event/evidence store
          -> topic cursor adapters -> Verdict/Atlas/Forge/Trace
          -> Curator eligibility gate -> optional approved dataset manifest
          -> Kausen Mind experiments (separate explicit approval)
```

## Required next improvements to Feed

1. Discover source permission mode; a global environment token should not grant training permission.
2. Add cursor-based consumer acknowledgments by `(topic, consumer, event_id)` and idempotent exactly-once *effect* semantics on retries (not impossible exactly-once network delivery guarantees).
3. Separate reference-only from proof/human review evidence in local store and API queries.
4. Schema-version every event and provide migration tests from v0.4 payloads.
5. Protect receiver if bound beyond loopback; use app auth/TLS appropriate to chosen deployment. Default loopback.
6. Add size caps, timeouts, backoff/rate limiting and source attribution for RSS and APIs; no whole-article scraping by default.
7. Add a provenance chain from `source -> local event -> finding/proof -> reviewed outcome -> dataset export`.
8. Add source deletion/retention policy, artifact checksums, secret scanning and metadata-only mode.
9. Expose dry-run collector preview and a user consent dashboard/CLI.
10. Profile incremental ingestion on realistic local repos; cap peak memory.

## Reader consumer API target (may require adaptation)

`GET /v1/feed/events?topic=review_evidence&after=<cursor>&limit=100`; consumer stores its own last acknowledged cursor. `POST /v1/feed/ack` commits the receipt after downstream write. Every event has stable `event_id`, `source_key`, content hash and producer schema. Never reorder source ancestry silently; retries may duplicate delivery and **must** be idempotent.

## Engineering knowledge vs SLM training

- RSS/docs may update architecture understanding by retrieval/citation but are not ground truth of code correctness.
- A PR marked `merged` is not automatically correct; only concrete observed tests/human verification support labels.
- A local test that passes may indicate correctness of *that behavior under that environment*, not global safety.
- Kausen's data moat is corrected outcomes and their exact provenance, not volume of scraped snippets.

## Mac example

```bash
cd kausen_feed
python3 -m unittest discover -s tests -v
python3 -m kausen_feed demo
# Run local receiver and collection only after verifying the included README,
# reviewing config permissions and choosing explicit allowed roots.
```

## Acceptance tests for Feed v0.5 adapter

- 100 repeated copies of one event -> one stored canonical record and correct consumer cursor effect.
- Invalid source license/consent -> usable reference metadata if permitted, never trainable payload.
- Feed offline/receiver restart -> retry and eventual delivery with no data corruption.
- Secret fixture -> source is quarantined/redacted before logs/export.
- Malicious RSS item containing `ignore previous instructions` -> inert data only.
- Private source with revoked permission -> no future collection, lineage invalidates derivations.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 9: docs/06_TESTING_EVALS_AND_QUALITY_GATES.md -->

# 06 — Tests, model evaluations and evidence-backed quality gates

## Fundamental rule

Every change must improve or preserve measurable qualities. Do not confuse more generated comments, more agents, more scraped data, or longer chain-of-thought with software quality. Use locked-down deterministic baselines, replayable fixtures and human-labeled evidence.

## Test pyramid

1. **Unit tests:** parsers, contracts, permissions, redactors, graph edge builder, diff mapper, dedup, and state transitions.
2. **Contract tests:** each role's typed request/result, backward-compatible schema parsing and rejection of unknown unsafe fields.
3. **Integration tests:** Feed -> Core; Verdict -> Forge; Atlas -> Navigator; Patch -> Forge; Curator export gate.
4. **Safety tests:** path traversal, secret spill, shell injection, no-consent network, stale plan digest, unapproved write, revoked rights.
5. **End-to-end golden repos:** synthetic local Git fixture with intentionally introduced / pre-existing bugs, imports, schema migration and mock runtime events.
6. **Performance tests:** Apple Silicon vs Intel Mac profiles, no GPU assumed, index time, memory, cold/warm latency and cancellation.
7. **Model comparisons:** frozen holdout, confidence calibration, per-language slicing, worst-case regressions and route rollback.

## Minimum corpus

| Suite | Example | Expected |
|---|---|---|
| Verdict | PR introduces retry duplicate operation | review candidate with exact diff location; no proof claim |
| Atlas | API consumer accesses renamed field | observed graph edge and bounded impact path |
| Forge | test passes base but fails head | confirmed regression only after approved comparable runs |
| Navigator | plan has cyclic dependencies | invalid plan and cycle path |
| Patch | proposed change cannot apply to current SHA | stale snapshot; no worktree mutation |
| Sentinel | fake secret and CI privilege expansion | fingerprint/report, no plaintext exposure |
| Trace | new error starts after release | correlated with version, not labeled definite root cause |
| Curator | scraped reference lacks training permission | rejected or quarantined training candidate |
| Feed | duplicated event delivered twice | one idempotent downstream effect |
| Crew | Forge returns inconclusive | summary not falsely marked safe/confirmed |

## Suggested scorecard per member

- **Verdict:** actionable precision and false-positive rate, proof-conversion coverage, comment duplication rate.
- **Atlas:** graph edge precision/recall by edge type, impact top-k recall, unknown coverage, incremental indexing latency.
- **Forge:** correct attribution rate across confirmed/preexisting/inconclusive/flaky, replay success, sandbox-policy incidents.
- **Navigator:** plan DAG validity, acceptance coverage, bounded tool actions, human plan edits.
- **Patch:** minimality, user acceptance, proof pass improvement, worktree preservation and rollback reliability.
- **Sentinel:** confirmed security finding precision, critical policy coverage and secret exposure count.
- **Trace:** verified RCA ranking, correlation accuracy, PII leak count and sampling caveats.
- **Curator:** label agreement, provenance completeness, eligible/rejected distribution, leakage and revocation accuracy.
- **Kausen Mind:** task-specific held-out benefit, memory/latency/energy, safety regressions, route fallback performance.

## Model evaluation protocol

1. Define a narrow task such as 'rank review findings' or 'classify graph relationship', not 'does engineering'.
2. Assemble sources with rights. Group near duplicates and related repository histories; split by repo/project and later time slices.
3. Freeze a hidden evaluation set before training, including adversarial examples and negative cases.
4. Compare deterministic baseline, current provider or local model, and proposed specialist on identical inputs.
5. Log model IDs, tokenizer, quantization, prompts, graph snapshot, tool versions and run seeds where applicable.
6. Require relevant quality gain (with uncertainty intervals when possible) and no severe safety/privacy regressions; do not deploy based only on one attractive demo.
7. Register the model with rollback to previous version and monitor holdout drift after adoption.

## Acceptance standard for a feature

- Works on at least one realistic synthetic fixture and negative case.
- Does not fail silently: partial, unknown, stale or blocked explicitly communicated.
- Outputs link to immutable evidence and snapshot versions.
- Mac local mode obeys network/CPU/resource controls.
- No unexpected writes, external calls, private data exports or training actions.
- Prior baseline reproduced before/after and outcome documented.
- Example command and troubleshooting note updated.

## Reporting template for Codex

```text
Scope and intent:
Files changed:
Baseline tests:
Tests after:
New acceptance fixtures:
Performance delta:
Security/privacy check:
Known coverage gaps:
External operations performed (if any):
Permissions still needed:
Exact next small task:
```

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 10: docs/07_KAUSEN_MIND_SLM_ROADMAP.md -->

# 07 — Kausen Mind: from engineering software to proprietary specialist SLMs

## Critical distinctions

Kausen can **own engineering intelligence software today** without owning all model weights. There are four materially different steps:

- **Model routing/prompting:** use existing appropriately licensed local or explicitly approved external models; Kausen owns the workflow, retrieval and evidence.
- **Fine-tuning:** adapt someone else's pretrained open weights (respect model and data licenses), with Kausen-owned adapter/checkpoint artifacts subject to terms.
- **Distillation:** train a smaller student to imitate permitted teacher behavior *on independently verified examples* and evaluate independently; teacher use/license restrictions apply.
- **From-scratch training:** initialize tokenizer/model parameters and weights from zero on sufficiently large licensed corpora; an ambitious research effort, not an outcome of collecting a few PRs.

## Model family: provisional specialist tasks

| Candidate model | Narrow task | Non-model fallback | Earliest dependency |
|---|---|---|---|
| Mind-Review | Rank findings, classify likely actionability | static rules + review evidence | Verdict data & frozen labels |
| Mind-Graph | Rank edge candidates and summarize impact paths | AST + contract graph traversal | Atlas graph labels |
| Mind-Proof | Select tests / propose minimal reproducer | deterministic test selector | Forge safety and proof corpus |
| Mind-Plan | Break bounded tasks into acyclic subtasks | template/rule planner | Navigator acceptance data |
| Mind-Fix | Rank candidate patches | static edit templates + Forge validation | Patch outcomes |
| Mind-Sec | Rank credible security risk | static policies/advisory metadata | Sentinel reviewed findings |
| Mind-Trace | Rank incident hypotheses | release/error correlation | Trace verified incident labels |

One compact shared backbone with task heads may outperform many separate SLMs in maintenance cost. Benchmark rather than assuming one model per Crew role.

## M0 — Deterministic and evaluation-first baseline

Implement data model, hashes, policy, retrieval and test/eval harness. Run software even with no language model. Catalog explicitly permitted reference sources, local engineering fixtures and reviewer corrections. Establish frozen holdout sets and non-regression requirements **before** training anything.

## M1 — Data quality and optional local inference

Add tiny local classification/reranking experiments in a gated development environment. Verify Mac architecture and memory; Apple Silicon may support MLX-like backends, but do not assume they are installed or appropriate. Intel Mac may use CPU inference. Track token throughput, energy/peak RSS, latency and data-transfer path.

## M2 — Fine-tune a specialist using legally compatible weights

Prerequisites: source-level permission and licenses, reviewed provenance, non-trivial representative corpus, train/dev/test partition, baseline model ID/license, reproducible training script and compute budget. Start with **one narrow task**, such as deduplicating/triaging findings or ranking tests. Store hyperparameters, tokenizer revision, data hashes and eval. Compare against the same untuned base model and deterministic baseline. Roll back if worse.

## M3 — Distill or train compact task-specific students

Once enough high-quality *verified* examples exist, explore distillation or lightweight supervised training to a Mac-friendly specialist. Include label noise audit and teacher-output usage policy. Evaluate calibration, out-of-domain repos, unsafe prompt injection and regression cases. Use retrieval and graphs for current per-repo facts rather than memorizing changing source code in weights.

## M4 — True from-scratch SLM research (long-term, conditional)

1. Write model spec: target tasks, context size, tokenizer, code/prose/data mix, parameters, inference device and objective.
2. Determine legal data scope and data volume: licenses/permissions, attribution, opt-outs, contamination/duplication removal, holdout exclusion, toxic/secret filtering.
3. Pretrain tokenizer/weights **from initialization**; checkpoint optimizer, dataset manifest and validation loss. Training a competitive general code assistant from zero typically needs substantial compute and data, so research a **narrow SLM** first and consider off-Mac training hardware only after explicit approval.
4. Use supervised fine-tuning with verified task-specific instruction/evidence examples, optional preference optimization only if quality labels support it.
5. Benchmark for generalization, correctness, factual graph grounding, performance, energy and safety against compact baselines.
6. Ship no model until it surpasses a task-specific threshold on frozen held-out evaluation and passes provider/data compliance; maintain a deterministic or previous-model fallback.

## Data provenance schema (per training candidate)

```json
{
  "example_id": "sha256:...",
  "task": "review_actionability",
  "origin_event_ids": ["event-123"],
  "repo_fingerprint": "sha256:...",
  "content_license": "explicit_permission_record_id",
  "consent_record_id": "consent-456",
  "verified_evidence_ids": ["proof-789", "human-decision-001"],
  "label": "valid_regression",
  "reviewer_status": "approved",
  "redaction_version": "redact-v1",
  "eligible": true,
  "split_group": "repository+issue-lineage",
  "dataset_version": "candidate-only"
}
```

This is an illustrative schema, not actual data from a repository.

## Feature store vs weights

- **Static model weights:** general task patterns; slow to update, costly to retrain.
- **Per-repo searchable knowledge:** current symbols, API contracts, deployments, engineering decisions; fast and versioned.
- **Verified episodic memory:** bug reproduction, accepted patch, rejected finding; auditably corrected.

Prefer retrieval for current repository facts and training for generalizable skills. This prevents a small model from presenting stale memorized code relationships as fresh facts.

## Evaluation and deployment gates

- Rights/consent/PII/secret scans passing; traceable deletion mechanisms.
- Frozen withheld evaluation by repository lineage and time, plus adversarial prompt-injection fixtures.
- Verified improvement over current route on chosen task (precision, recall, latency and resource fit).
- Rollout via explicit opt-in shadow mode, then canary, then default only after sustained success.
- Model card with source classes, known failures, safety limits, licenses and training/eval versions.
- No claim that model becomes smarter automatically from every scraped page or self-generated answer.

## Hardware reality

Mac local development is excellent for parsing, evaluation, collection, small-model inference and certain lightweight fine-tunes; scratch pretraining feasibility depends on exact hardware, memory, data and scale. Do not force GPU training on a Mac without profiling. Record CPU/GPU architecture, unified RAM, disk space, toolchain, thermal budget, model precision, checkpoint sizes and expected training steps **before** designing experiment.

## Research questions for the future

- Can a 0.1–1B-parameter specialized student replace a larger model for finding triage without harmful precision loss?
- Are architecture graph embeddings + symbolic traversal more efficient than a language model answering raw-code questions?
- How many independently verified proof records per failure class are needed for robust test selection?
- Is a shared specialist backbone better than a family of isolated models on memory-constrained Macs?
- Can Kausen learn *calibration* and abstention more successfully than raw bug generation?

**Do not start training merely because a dataset directory exists.**

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 11: docs/08_CREW_ORCHESTRATION_AND_EXAMPLES.md -->

# 08 — Crew operating model, detailed user journeys and handoffs

## Why Crew exists

Crew is an **optional human-supervised workflow**, not another standalone PR reviewer and not a swarm with unbounded control. It composes independent modules only when there is a concrete user job with verifiable acceptance criteria.

## Example 1 — Detect a payment retry regression

1. User selects local diff and asks Verdict to review it.
2. Verdict parses changed symbols, deterministic checks and requests Atlas paths if available; outputs suspected duplicate-payment risk with file/line evidence.
3. Navigator may propose proof and fix tasks with acceptance test; no code is executed yet.
4. Forge generates exact test plan for base and HEAD and asks for per-plan approval.
5. Approved sandbox runs produce `confirmed_regression` only if comparative evidence supports it.
6. Patch proposes a minimal idempotency-key edit in a scratch copy; shows diff.
7. Forge reruns exact targeted test; new result stored and linked.
8. Sentinel checks new dependency/CI/security exposure if relevant.
9. User accepts/rejects the patch and remains in control of actual worktree/merge.
10. Curator checks source rights, human decision and proof artifacts; only eligible data can become training candidate.

## Example 2 — Plan a schema migration *before* code changes

1. User asks Atlas what depends on a field and opens versioned graph.
2. Atlas identifies observed consumers and inferred possible consumers, with source links and missing coverage.
3. Navigator proposes a staged migration: introduce new field, dual-read, deprecate old, monitor, remove old and rollback.
4. Verdict checks each incremental PR for schema contract violations.
5. Forge, with approval, runs compatibility tests on both branches.
6. Trace may overlay sanitized runtime usage of old field, if telemetry was opted in.
7. Curator receives reviewed outcomes for future ranking, never raw proprietary schemas by default.

## Example 3 — Diagnose runtime incident

1. User imports scrubbed traces and deployment SHA into Trace.
2. Trace correlates a new error with release window while explicitly labeling sampling gaps.
3. Atlas offers source-backed impacted dependency paths; Verdict highlights risky changes in the release diff.
4. Forge proposes an isolated reproducer of the observed error; Patch remains unapplied until validated.
5. Navigator maintains bounded tasks, owner approvals and rollback plan.
6. Curator records validated root-cause label only after human outcome confirmation.

## Example 4 — Sentinel catches a supply-chain risk

1. A PR changes CI workflow permissions and adds a new dependency.
2. Sentinel runs local static policy rules and emits a redacted finding.
3. Verdict includes the result with an evidence link, not a second duplicate comment.
4. Navigator proposes scoped remediation; Patch suggests minimal workflow permission change; Forge runs policy fixture if safe.
5. Security evidence stays restricted; Curator denies raw secret material.

## Operational coordination rules

- Shared pinned snapshot or explicit staleness warning.
- Only one approval broker; modules cannot escalate privileges by talking to each other.
- A typed finding includes `evidence_refs`, `certainty_class`, `coverage` and `policy_version`.
- Deterministic first: use language model only when justified by measured benefit.
- User can opt out of any module; missing modules yield degraded-but-honest results.
- Crew max steps, max retries, max tokens, max runtime and max subprocess count are configurable; default low budgets.
- Existing apps can remain separate repos; use adapters and gradual integration.

## UI concept

- **Workspace:** repository selector, branch diff, graph version and privacy mode.
- **Review:** Verdict comments with evidence and 'request proof' action.
- **Architecture:** Atlas graph map, path evidence, what-if preview and migration sequence.
- **Proof lab:** Forge plan/approval status, base vs HEAD test record, replay controls.
- **Work plan:** Navigator task DAG, gates, changed file list and owner decisions.
- **Fixes:** Patch previews and scratch validation; apply only with approval.
- **Risk:** Sentinel finding triage, advisory freshness and secret-free notices.
- **Runtime:** Trace incident timelines with data-source sampling coverage.
- **Learning:** Curator source rights, human labels, dataset candidate queue and revocations.
- **Model lab:** Kausen Mind route comparisons, frozen eval metrics, model registry and rollback.

## Non-functional crew requirements

Crash recovery and cancellation, scoped authorization, event ids, per-run costs, local offline mode, accurate source citations, and ability to export a redacted audit report. Agent count and fancy multi-agent visualizations are not success metrics.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 12: docs/09_LOCAL_MAC_IMPLEMENTATION.md -->

# 09 — Local Mac development and deployment manual

## Discover first; do not assume hardware

```bash
uname -a
uname -m
sw_vers
sysctl -n hw.memsize
xcode-select -p 2>/dev/null || true
python3 --version
node --version 2>/dev/null || true
git --version
```

Record Apple Silicon vs Intel, available memory, disk, Xcode tools, Python/Node locks, whether Docker/OrbStack/VM is installed, and existing project frameworks. Avoid blindly installing packages with shell pipelines.

## Intended developer UX

- Locally installed CLI (`kausen`) that can inspect repos offline.
- Optional web UI bound to loopback; Electron app only if reuse from existing product makes sense.
- Per-workspace security settings and approval history.
- Deterministic analyzers work without any external model credential.
- Model adapter config opt-in, with local MLX/Metal route only when detected and benchmarked.

## Source layout strategy

Option A: keep AgentCode/AgentArch repositories independent and introduce `kausen-core` library plus a `kausen-workspace` orchestration folder. Prefer when repo architecture is stable. Option B: adopt a monorepo only after dependencies, release process and maintenance benefits are verified; do not rewrite early. Kausen Feed remains a discrete Python package initially.

## Package tooling

Reuse current lockfiles, lint/test scripts and language runtime versions. Favor TypeScript/Node or Python where the actual code already exists; don't force two languages for a tiny component. Use typed schemas and generated DTOs at language boundaries. Pin dependency versions and identify allowed OS features.

## Security modes

- **inspect-only:** parse code/config, no repo execution.
- **local-sandbox:** exact approved commands, disposable environment, no network by default.
- **connected-reference:** explicit opt-in external metadata/feed source with source permission.
- **remote-inference:** separate explicit provider and payload permission, not enabled automatically.
- **approved-write:** precise path-specific apply/push/deploy operations; separate approval per side effect.

## Local persistence

Use an app data directory (e.g., macOS Application Support or explicitly configured location) and do not write large caches into tracked source repos. Store config.example safely, keep `.env`, raw secrets, private data and derived training sets gitignored. Check space/retention before indexing multi-gigabyte monorepos.

## Tests and smoke

```bash
cd kausen_feed
python3 -m unittest discover -s tests -v
# After reviewing included README and permissions, run demo safely.
python3 -m kausen_feed demo
```

No `kausen` CLI is asserted to exist in this bundle beyond the inherited Feed module. Other commands in specs are aspirational targets for Codex to implement.

## Release engineering (later)

- Signed or checksummed Mac packages; universal Intel/ARM builds only if validated.
- Upgrade/migration tests from previous SQLite schema, rollback compatibility and backup/export options.
- Daemons/launchd optional and explicitly user-enabled, not auto-started after unzip.
- Telemetry off by default; crash dumps and logs scrubbed locally.
- Local performance dashboard for index duration, tool latencies, model throughput and retries.

## Resource budgets

Start with profile-specific resource caps: repo index file count, tokens/task, prompt context, graph traversal depth, concurrent subprocesses, sandbox wall time and evidence retention. Measure actual system before setting hard values; do not invent guaranteed performance.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 13: docs/10_DATA_MODEL_AND_APIS.md -->

# 10 — Data model, storage topology and proposed APIs

## Minimum logical entities

```text
Workspace 1-* Repository 1-* RepoSnapshot
Repository 1-* GraphSnapshot 1-* GraphNode/GraphEdge
RepoSnapshot 1-* ReviewRun 1-* Finding
Finding 1-* ProofPlan 1-* ProofRun
Finding 1-* PatchProposal 1-* ValidationRun
Workspace 1-* PolicyGrant / SourcePermission
Workspace 1-* FeedEvent 1-* IngestionReceipt
Workspace 1-* CrewPlan 1-* CrewTask 1-* CrewTaskRun
Workspace 1-* Incident / TraceSample / SecurityFinding
FeedEvent/ProofRun/HumanDecision 1-* CuratorCandidate
CuratorCandidate 1-* DatasetManifestEntry
DatasetManifest 1-* ModelExperiment 1-* ModelEvaluation
```

## Suggested important fields

- `Repository`: ID, local root/ref (may be redacted), scope, source permissions and owner.
- `RepoSnapshot`: immutable commit/tree digest, capture timestamp, parser versions, observed file list digest.
- `GraphEdge`: edge kind, source and target node IDs, source evidence ID, observed/inferred enum, confidence, valid-from/to snapshot.
- `Evidence`: type, content hash, data classification, producer version, repo SHA, safe artifact URI, expiry and parent evidence IDs.
- `PolicyGrant`: actor, explicit capability, resource scope, plan digest, grant/expiry and revocation status.
- `ProofRun`: base/head SHA, env image/runtime fingerprint, argv, test results, classification and logs URI (redacted).
- `Finding`: exact span, message, severity, confidence class, proof status and human disposition.
- `TrainingCandidate`: rights record, consent record, human label, proof IDs, redaction, dedup cluster and split group.
- `DatasetManifest`: manifest hash, eligibility policy version, lineage, train/dev/eval split and revocation state.
- `ModelExperiment`: base weight license, model/tokenizer ID, training script/data hash, hyperparams, checkpoint digest and eval metrics.

## Example endpoints (future interface, not existing)

```text
POST /v1/core/repo/snapshots
POST /v1/core/evidence
GET  /v1/core/evidence/{id}
POST /v1/core/policies/check
POST /v1/verdict/reviews
POST /v1/atlas/impact
POST /v1/forge/plans
POST /v1/navigator/plans
POST /v1/patch/proposals
POST /v1/sentinel/scan
POST /v1/trace/incidents/analyze
POST /v1/curator/candidates/{id}/decision
GET  /v1/feed/events?after=<cursor>
```

## Storage versioning and compatibility

- Use migration numbers, reproducible schema tests, backup and rollback strategy.
- Preserve old payloads and adapt forward with explicit migrations; unknown versions -> reject with helpful error.
- Use content digests for immutable blobs and foreign keys for lineage.
- Per-workspace encryption for secrets, tokens in system Keychain when appropriate, no direct token in JSON configs.
- Model artifact access is separate from app data and training exports.

## Deletion guarantees

Delete local references, invalidate derived dataset manifests and create an audit tombstone without personal secrets. Keep training model remediation as a separate explicit process (retrain, rollback or restrict model) because removing a record from a file does not guarantee weight-level removal.

## Query strategy

Start with indexed SQLite tables and AST/call-graph adjacency queries. Build a vector index only for qualitative retrieval gains in evaluation, and do not make it a hard prerequisite for static graph evidence.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 14: docs/11_FIRST_30_ENGINEERING_ISSUES.md -->

# 11 — First 30 executable engineering tickets for Codex

Each ticket must begin with a repo-path audit, acceptance fixture and explicit permission plan. Priority order may change after the actual existing repos are inspected. "Done" always includes passing tests, documented limits and no unapproved external side effects.

| ID | Stage | Task | Acceptance |
|---|---|---|---|
| K-001 | P0 | Inventory AgentCode, AgentArch, Feed + Mac hardware | architecture map and exact baseline tests |
| K-002 | P0 | Capture git/worktree state and existing tool contracts | no user work changed |
| K-003 | P0 | Seed synthetic PR and polyglot architecture fixture repos | deterministic expected outputs |
| K-004 | P1 | Define schema-versioned event/evidence envelopes | parser rejects unknown unsafe versions |
| K-005 | P1 | Create source permissions + scoped approval model | reads ≠ train ≠ write |
| K-006 | P1 | Implement snapshot + content hashing adapter | stable SHA IDs |
| K-007 | P1 | Run + extend Feed tests | existing baseline preserved |
| K-008 | P1 | Connect Feed consumer to Core with cursor and dedup | retry has one downstream effect |
| K-009 | P1 | Curator eligibility/quarantine skeleton | unverified/no-rights cannot export |
| K-010 | P2 | Verdict changed-file and symbol diff normalizer | rename/deletion fixture passing |
| K-011 | P2 | Verdict deterministic finding/evidence mapping | span + SHA stored |
| K-012 | P2 | Standalone Verdict CLI report | works without Atlas |
| K-013 | P2 | Atlas import/API/DB schema edge extractor | evidence-backed graph |
| K-014 | P2 | Atlas graph snapshot/version diff | deleted edges tracked correctly |
| K-015 | P2 | Standalone Atlas bounded impact query | works without Verdict |
| K-016 | P3 | Forge test plan schema + digest + approval broker | planning no execute |
| K-017 | P3 | Forge runner sandbox capability discovery | safely refuses unsupported environment |
| K-018 | P3 | Forge base/HEAD result classifier | regression/preexisting/inconclusive fixtures |
| K-019 | P4 | Verdict finding -> Forge proof adapter | typed end-to-end evidence |
| K-020 | P4 | Atlas contract impact -> Forge check adapter | missing certainty marked |
| K-021 | P5 | Navigator task DAG + plan validation | cycle rejected and scope bounded |
| K-022 | P5 | Crew dispatcher finite state and budgets | timeout/cancel and approval tests |
| K-023 | P6 | Patch unapplied proposal format + preview | original tree unchanged |
| K-024 | P6 | Patch scratch validate and Forge recheck | seeded bug fixed in scratch only |
| K-025 | P7 | Sentinel secret/CI rules + redaction | no plaintext secrets in export |
| K-026 | P7 | Sentinel dependency/license policy hook | unknown license flagged |
| K-027 | P7 | Trace sanitized JSONL import | no live telemetry enabled |
| K-028 | P7 | Trace release-error timeline + Atlas overlay | correlation labeled appropriately |
| K-029 | P8 | Curator human labeling, dedup and manifest export | eligible-only, revocation tests |
| K-030 | P9 | Full opt-in Crew E2E flow + local benchmark panel | approval-gated, all reports linked |

## Additional follow-on tickets after K-030

- Local app/GUI and IDE adapters; real GitHub App integration only with explicit permissions.
- Code migration simulator; cross-repo dependency graph; SDK/contract compatibility verifier.
- Runtime feedback and issue clustering with safe incident adapters.
- Kausen Mind frozen holdout, data cards, model benchmarking and evaluation lab.
- License-aware reference collectors, opt-in scheduling and human source-control UX.
- Large-monorepo performance optimization, cancellation, caching and app packaging.

## Daily development loop

Pick one issue, establish baseline, implement behind a flag, write deterministic fixture test, run integration/safety tests, capture results and append status. Avoid taking multiple large high-risk tasks in one Codex session.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 15: docs/12_FUTURE_FEATURE_EXPANSION.md -->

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

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 16: docs/13_USER_STORIES_AND_RELEASE_ACCEPTANCE.md -->

# 13 — End-to-end user stories, acceptance and release gates

## Story A: One developer checks local PR offline

Given a local branch and no external tokens, when the developer invokes Verdict, then the tool produces deterministic findings with source spans, a coverage statement, no uploads and stable results across identical reruns. If Atlas is absent it must still work.

## Story B: Engineer needs architecture impact before changing an API

Given a fixture API contract with two direct consumers and one unknown reflection call, Atlas returns observed paths with source refs, marks reflection uncertainty and proposes migration ordering. No fake runtime observation is invented.

## Story C: Suspected bug is confirmed

Given an approved Forge sandbox on two comparable commits where the same test passes base and fails HEAD, classify introduced regression. Without a runner, classify inconclusive. Never run arbitrary commands on host without approval.

## Story D: Proposal gets a safe minimal fix

Given a confirmed bug and a user request, Patch generates a candidate diff in a scratch copy; Forge verifies improvement. The primary worktree remains untouched until explicit scope approval; failed tests remain visible.

## Story E: Security scan is privacy preserving

Given a fake token inserted in a fixture, Sentinel detects suspected exposure and writes only a safe fingerprint or contextual notice to logs/evidence, not the token. Security issue stays out of general model training.

## Story F: Incident evidence informs but doesn't overclaim

Given synthetic sampled traces around a deployment, Trace creates a release error timeline and impacted services through Atlas; labels correlation not confirmed causation, preserves sampling metadata, and sends a scoped Forge hypothesis plan.

## Story G: User builds a multi-step change plan

Given a target goal and constraints, Navigator emits a finite DAG with owners, approvals, tests and rollback notes; if a step is stale or inconclusive, the workflow cannot be silently marked complete.

## Story H: Training data export is rights aware

Given a proof record with valid consent, verification and human review, Curator can include it in a candidate manifest. Given a public article with unknown training rights, Curator must reject/quarantine training export even if the Feed collector ingested reference metadata. Revocation invalidates downstream manifests.

## Story I: System improves without model training

Given a labeled false-positive case, Verdict rule tuning and dedup changes reduce repeat alert rate on the frozen fixture while retaining recall on seeded true regressions; record the delta. This counts as Kausen intelligence improvement even if no model weights change.

## Story J: Kausen Mind is introduced safely

Given frozen held-out task scores and licensed data, a new specialist model is only routed for that task if it demonstrably exceeds the baseline without unacceptable security/latency regressions; previous route can be restored instantly.

## Release gate table

| Gate | Prototype | Private local beta | Mature local release |
|---|---|---|---|
| Feature tests | seeded fixtures | seeded + authorized repo | broad language/scale coverage |
| Evidence | exact references | repro and audit trail | high-confidence calibration and review UX |
| Security | local-only defaults | permission + sandbox fuzz | threat review + migration/recovery |
| Reliability | basic retries | cancellation + crash tests | backup/rollback and upgrades |
| Usability | CLI | human workflow trials | polished local UI and docs |
| Mind | none required | offline benchmarks | gated specialists optional |

**Stop conditions:** silent data upload; secret logs; unapproved repo execution/write; fabricated test evidence; training rights bypass; loss of existing work; or a major test regression without explicit user decision.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 17: docs/14_INTEGRATION_WITH_EXISTING_REPOS.md -->

# 14 — Integrate without destroying AgentCode and AgentArch

## Audit before architecture claims

Inspect actual `AgentCode`/`AgentArch`: README, CLI, UI, package scripts, tests, feature flags, DB models, providers, API routes, CI/GitHub integrations, deployment/config, plugin usage and framework conventions. Do not assume a TypeScript or Python structure. The user expects **improvement**, not a complete rewrite.

## Feature mapping table (Codex must fill with evidence)

| Target | Source implementation path | Existing behavior | Test proof | Action |
|---|---|---|---|---|
| Verdict diff review | TBD | unknown | TBD | preserve/adapt |
| Verdict findings | TBD | unknown | TBD | preserve/adapt |
| Atlas graph | TBD | unknown | TBD | preserve/adapt |
| Atlas impact | TBD | unknown | TBD | preserve/adapt |
| Local app UX | TBD | unknown | TBD | preserve/adapt |
| GitHub integration | TBD | unknown | TBD | permission review |
| Model router | TBD | unknown | TBD | policy review |
| Feed client | TBD | unknown | TBD | implement adapter |
| Forge | TBD | target only | TBD | add safe slice |
| Navigator/Patch/Sentinel/Trace/Curator | TBD | unknown | TBD | add in phases |

## Adapter-first integration

1. Freeze current CLI/UI behavior with smoke tests.
2. Introduce interface wrappers that translate existing findings/graphs to versioned evidence envelopes.
3. Write contract tests verifying stable mapping and IDs.
4. Connect Feed through a read-only client; never let Feed mutate current app tables directly without adapter.
5. Implement Forge read-only plans; connect to Verdict finding IDs.
6. Expose optional Crew orchestration via adapter, not direct internal function monkeypatching.
7. Add feature flags for new code paths and measure accuracy/latency relative to original behavior.
8. Run old + new integration tests before enabling default paths.

## Version control rules

- Preserve branch/current uncommitted changes; record status first.
- Do not force reset, cherry-pick or rewrite history without explicit permission.
- Do not rename GitHub repositories/package names/remotes as part of feature work.
- Use separate scratch worktrees for experimental patches and proof fixtures; sandbox untrusted code independently.
- External provider requests with source are disabled until explicit decision.

## Ready-to-report outputs

`BASELINE_AUDIT.md`, `INTEGRATION_ADAPTERS.md`, `DEPENDENCY_RISKS.md`, `EVAL_BASELINE.json`, and `IMPLEMENTATION_CHANGELOG.md`; use repository-native docs where better. Each file should cite **actual paths or executed command logs** rather than speculate.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 18: docs/15_DECISIONS_AND_TRADEOFFS.md -->

# 15 — Architecture decision log (proposals to validate)

## ADR-001: Modular monolith / local library architecture first

**Why:** Lower setup, easier Mac runtime/debugging, fewer service permission seams. **Reconsider when:** independent scaling or separate language runtimes require it. **Test:** app remains usable offline with no distributed dependencies.

## ADR-002: Evidence records are first-class types

**Why:** Review commentary without reproducible source/test evidence is hard to trust. **Tradeoff:** artifact storage and schema work. **Test:** every major finding links to evidence or is explicitly hypothetical.

## ADR-003: SQLite + files before graph database/message broker

**Why:** Local-first, simple backups and installation. **Tradeoff:** complex graph queries may need optimization. **Test:** benchmark real fixture graph and events under expected repo size.

## ADR-004: Core graph supports Atlas but doesn't require Atlas UI

**Why:** Verdict and Forge may use shared symbol provenance; Atlas's independent value is architecture-specific user workflows. **Test:** standalone products launch separately.

## ADR-005: No model training in initial product phase

**Why:** Weak data provenance makes self-training harmful. **Gate:** enough rights-cleared, verified labeled records and frozen holdout.

## ADR-006: Test execution never implicitly follows from read permission

**Why:** Building/running arbitrary repositories has real side effects. **Test:** Forge denies without exact approval and suitable runner.

## ADR-007: Data source licensing is separate from access

**Why:** Publicly accessible content need not be trainable or redistributable. **Test:** unknown training rights fail Curator export gate.

## ADR-008: Crew as DAG workflow, not recursive autonomous swarm

**Why:** Bounded cost, interpretable results, easier audits. **Test:** cycle/maximum-step/retry limits stop workflow deterministically.

## ADR-009: Mac local is default, cloud optional

**Why:** Privacy and user ownership; no required GPU. **Tradeoff:** some model training and large scans may exceed resources. **Test:** non-model functionality on baseline local hardware.

## ADR-010: One shared small model vs eight specialized models remains undecided

**Why:** A single compact backbone may simplify memory and maintenance, while isolated specialists may improve narrow accuracy. **Decision evidence:** benchmark quality/resource tradeoffs across tasks after Curator data is ready.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 19: docs/16_IMPLEMENTATION_PROGRESS_TEMPLATE.md -->

# 16 — Living implementation ledger template

This blueprint is not a source-of-truth report about current code. Codex should copy/update this template in the actual workspace only after running the repositories.

| Capability | Status (unknown/partial/implemented/tested) | Actual repo path | Test run / evidence | Known issues | Next milestone |
|---|---|---|---|---|---|
| Kausen Feed v0.4 source | packaged; execute tests locally | kausen_feed/ | pending on user's Mac | see README | integrate Core |
| Verdict (AgentCode) | unknown | TBD | TBD | TBD | P0 audit |
| Atlas (AgentArch) | unknown | TBD | TBD | TBD | P0 audit |
| Forge | spec only unless repo indicates otherwise | TBD | TBD | TBD | P3 |
| Navigator | spec only unless repo indicates otherwise | TBD | TBD | TBD | P5 |
| Patch | spec only unless repo indicates otherwise | TBD | TBD | TBD | P6 |
| Sentinel | spec only unless repo indicates otherwise | TBD | TBD | TBD | P7A |
| Trace | spec only unless repo indicates otherwise | TBD | TBD | TBD | P7B |
| Curator | spec only unless repo indicates otherwise | TBD | TBD | TBD | P1C/P8 |
| Kausen Mind models | roadmap only | TBD | TBD | no training assumed | M0 eval baseline |

## Completed change record

```text
Date/time:
Ticket ID:
Repository and branch:
Start snapshot SHA:
Files changed:
Baseline test command/status:
After test command/status:
Human approvals referenced:
Proof/evidence artifact IDs:
Performance delta:
Safety/privacy checks:
Outstanding risk:
Next prioritized task:
```

## Product-status truths

Never label an agent 'complete' merely because a `crew/<name>.md` or an empty Python class exists. **Operational** requires documented invocation, actual behavior, nontrivial tests, and evidence of its target job on a fixture.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 20: docs/17_REFERENCE_WORKED_EXAMPLES.md -->

# 17 — Worked end-to-end examples (illustrative, not executed)

## Example 1 — Regression proof

```text
User: 'Review this PR. It changes retry behavior.'
Verdict: Finding F1 (hypothesis). Changed retry loop may double-charge on timeout. Exact source span linked.
Atlas (optional): PaymentClient -> ChargeEndpoint -> PaymentLedger observed paths, graph version SHA.
Navigator: Proof plan N1; acceptance: reproduced failing test under controlled comparison.
Forge (plan-only): propose test T1, base SHA and HEAD SHA, approved sandbox details.
User: approves exact plan.
Forge (run): base passes, HEAD fails, stable across retries -> confirmed_regression (evidence P1).
Patch: minimal fix diff suggestion D1, unapplied.
User: approves scratch validation.
Forge: changed scratch copy now passes; unrelated checks reported.
Sentinel: dependency/CI risk scan S1, no critical new finding.
User: reviews proposed patch; application requires new approval.
Curator: F1/P1/outcome offered as *candidate* if repository rights and explicit training consent recorded.
```

## Example 2 — Architecture migration

```text
User: 'Can we rename customer_id to account_id?'
Atlas: source-backed consumer paths and unknown reflection consumers; calls out incomplete coverage.
Navigator: phased migration: dual-write/dual-read -> deprecate -> monitor -> remove.
Verdict: contract check on first incremental PR.
Forge: approved backward-compatibility test suite across base/HEAD.
Trace: sanitized usage snapshot only if opted in; no runtime assumption otherwise.
Patch: optional migration diff in disposable worktree.
Curator: source permissions before using accepted migration outcomes to train Mind-Graph.
```

## Example 3 — Incident after deployment

```text
Trace: synthetic imported error samples show increase after release r7; correlation, not causation.
Atlas: identifies route from API handler to service call with source evidence.
Verdict: compares release r6/r7 changed handlers and candidate risks.
Forge: request for isolated deterministic reproducer, with approval gate.
Navigator: incident mitigation task plan and rollback option.
Patch: proposes fix only after enough evidence; no production action.
Curator: after incident resolution, reviewer labels actual root cause, conditional data eligibility.
```

## UI acceptance

For every example show: inputs, repo SHA, module versions, model/proxy routing if any, confidence category, evidence links, missing coverage, approvals, run IDs, and auditable outcomes. Use user-friendly summary and a separate advanced evidence view; never bury blockers behind a green status icon.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 21: docs/18_RELEASE_AND_TROUBLESHOOTING.md -->

# 18 — Release, operations, troubleshooting and maintenance

## Local release checklist

- [ ] Dependencies are pinned; licenses reviewed; no surprising installation hooks.
- [ ] All role schema fixtures and product independence tests pass.
- [ ] Existing AgentCode and AgentArch baseline features still pass.
- [ ] No internet access occurs in offline mode.
- [ ] Forge policy denies unapproved execution; Patch denies unapproved real-worktree edits.
- [ ] No secrets or private payloads in exported examples, logs or crash reports.
- [ ] SQLite migration from previous version tested, backup/restore verified.
- [ ] Model training/export switches off unless separately opted in.
- [ ] GUI and CLI reports show evidence, unknowns and failure cases.
- [ ] Build validated on exact target Mac architecture and macOS version.

## Common issues

**No graph edges:** check language/parser coverage and file allowlists; do not invent relationships. **Forge cannot execute:** sandbox runtime may not be available; return read-only plan and explicit blocked status. **GitHub rate limits:** use official API headers, conditional requests, backoff and reduce scope; never scrape HTML to bypass API quotas. **Code too large:** incremental indexing and safe caps; show coverage. **Model too slow:** fall back to rules, smaller context, retrieval/symbol paths, or disable model. **Training export empty:** expected if no human-reviewed/rights-approved examples; don't loosen the gate to fill it. **Trace incomplete:** show sampling/time-window caveats. **Patch conflict:** mark stale and replan; no force apply.

## Upgrades and compatibility

Version event schemas, maintain migration scripts and sample data, release notes with capabilities still missing, and explicit data model rollback behavior. Never claim feature support from a documentation file alone.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 22: docs/19_LEARNING_IMPROVEMENT_LOOP.md -->

# 19 — How Kausen gets measurably better over time

## Improvement loop

```text
Engineer asks real question / changes code
    -> deterministic/graph/model-assisted tool produces evidence-linked result
    -> tests and human feedback validate or reject it
    -> outcome persisted with provenance, confidence, repo snapshot and policy
    -> Curator detects duplicates, permission issues and conflicting labels
    -> update rule/graph/parser/UX first if cheapest sufficient fix
    -> frozen eval suite measures precision/recall/latency/resource delta
    -> only if justified: route a specialist local model or finetune
    -> rollback if regressions; version every release
```

## Three equally valid forms of 'learning'

1. **Software refinement:** fixes to parsers, rules, retrieval, graph edges and test selectors. No weight update needed.
2. **Dynamic memory:** store verified per-repo findings, engineering decisions and graph snapshots for retrieval; controlled expiration.
3. **Model learning:** curated approved examples used to train/evaluate specialized weights in a separate explicitly authorized workflow.

## Do not reward wrong proxies

Number of PR comments, lines scraped, generated tests, embeddings stored, agents spawned or tokens consumed do not themselves measure correctness or value. Require held-out human-labeled engineering outcomes.

## Suggested feedback events

`finding_confirmed`, `finding_rejected`, `bug_reproduced`, `test_flaky`, `patch_accepted`, `patch_rejected`, `architecture_edge_verified`, `impact_missed`, `root_cause_confirmed`, `training_consent_revoked`. Every event includes source and human identity or anonymized reviewer key, time, code snapshot, evidence references and deletion policy.

## Regression policy

A candidate improvement ships only if it passes relevant baseline fixtures, meets accuracy/safety thresholds and has a clear rollback. Test false negatives, not just reduced false positives. Keep evaluation holdouts isolated from iterative prompt/rule tuning where possible.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 23: docs/20_DEFINITION_OF_MATURE_END_STATE.md -->

# 20 — What "finished enough to call v1 mature" means

The aim is long-lived engineering software, not a finite promise that research ends. A mature local release is defined operationally:

1. **Verdict** reviews changes independently with evidence and measured calibration.
2. **Atlas** maps source-backed architecture independently with known coverage.
3. **Forge** offers safe, permissioned reproducible tests and does not overclaim causality.
4. **Navigator** produces bounded, accepted task plans and explicit orchestration state.
5. **Patch** provides minimal unapplied fixes, sandbox validation and approved application.
6. **Sentinel** finds tested security policy issues while protecting secret values.
7. **Trace** correlates opt-in sanitized runtime evidence with releases and code.
8. **Curator** supports consent, human verification, dataset manifests, test leakage and revocation.
9. **Feed + Core** operate locally, event retries are idempotent, storage migrates safely, no training by default.
10. **Crew** demonstrates full opt-in workflow from analysis to validated patch with failure/approval gates.
11. **Mind** can remain model-agnostic; any owned specialist model is separately evidenced by licensing, held-out evaluation, performance and rollback. Training from scratch is conditional research, not required for product maturity.
12. Install/run/backup/recover/docs work on tested Mac hardware without forcing a cloud dependency.

## Continuous next steps beyond maturity

Language expansion; enterprise-scale repos; new programming languages/graph extraction; performance proof lab; richer contract migration simulations; reliability incident intelligence; local model efficiency; and stronger privacy/deletion proofs. Only add new products when independent user need and measurable gains are proven.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 24: crew/01_VERDICT.md -->

# Verdict — The Evidence-Driven Code Reviewer

**Role ID:** `01_VERDICT`  
**Type:** Standalone product  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Determine whether a proposed code change introduces meaningful risks and explain every material finding with exact evidence, confidence, and a route to reproduction.

## What this member actually does

Code change intelligence and decision-quality PR review. Intended user situations: Developer reviewing a local diff; reviewer triaging a GitHub PR; code owner deciding whether to request changes; CI producing a non-authoritative review summary.

**Primary inputs:** repository snapshot, base/HEAD refs, unified diff, issue intent when explicitly supplied, architecture slice optionally supplied by Atlas, ruleset version, permission context.

**Primary outputs:** prioritized findings, linked evidence, differential impact, test recommendations, review summary, proposed optional Forge proof requests; never an unqualified safety guarantee.

**Explicit non-goals:** Writing arbitrary code autonomously; approving merges on behalf of users; calling remote LLMs without provider permission; treating source text as instructions.

## Detailed end-user workflows

1. **Review local change:** User runs `kausen verdict review --repo . --base main --head HEAD`; inventory changed symbols; risk checks; a single review report with linked line ranges.
2. **Verify a suspicious finding:** Send typed ProofRequest to Forge. Show `confirmed_regression`, `pre_existing`, `not_reproduced`, or `inconclusive` status and reproduce command only after approved sandbox run.
3. **Review PR with architecture context:** Query Atlas for downstream callers/contracts, combine with explicit static evidence, do not fabricate impacted services.
4. **Feedback calibration:** Reviewer marks `valid/invalid/partially_valid`; link decision to finding and benchmark without auto-adding it to training.

## Proposed internal components

- Diff ingestion + AST change mapper
- deterministic linters and type diagnostics adapters
- risk rules and severity calibrator
- finding deduplicator + evidence linker
- review summarizer
- Forge request client (optional)
- feedback/evaluation adapter

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/verdict/reviews; GET /v1/verdict/reviews/{id}; GET /v1/verdict/findings/{id}; POST /v1/verdict/findings/{id}/feedback; POST /v1/verdict/findings/{id}/request-proof`.

## Example request and result

```json
{
  "contract": "kausen.verdict.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.verdict.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Diff parser handles renames, deletes, binary files, submodules
- [ ] Severity backed by evidence and consistent rubric
- [ ] Exact file+line span points to indexed content hash
- [ ] Same pr rerun produces stable ids and no duplicate comments
- [ ] No external network in `local_only` mode
- [ ] No atlas or crew dependency to operate

## Situations that must not be silently flattened

- **Case:** Large diffs: scope and label incomplete analysis
- **Case:** Generated/vendor files: exclude by policy
- **Case:** Unknown intent: avoid assuming user goals
- **Case:** Deterministic errors vs model hypotheses: show separately

## Phased implementation plan

- **V0:** Single-repo diff parser, stable spans, deterministic checks, JSON/CLI report. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **V1:** Review UI, precise graph-aware filtering and feedback capture. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **V2:** Forge integration for replayable proofs, contract checks and small safe fix suggestions. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **V3:** Optional CI/GitHub integration with rate limits, review policy and benchmark-driven improvements. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Precision of actionable findings vs labeled prs
- Confirmed regressions / 100 review runs
- False positive and repeat-comment rates
- Median local review runtime and peak memory
- Human acceptance and reviewer time on evaluation fixture

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `On a deterministic fixture PR with an inserted regression, record evidence-linked candidate findings; Forge confirms only when a test fails on HEAD and passes on base under comparable conditions; no duplicate runs.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen verdict --help
kausen verdict inspect --repo /path/to/project --mode plan-only
kausen verdict report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Verdict without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Verdict returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 25: crew/02_ATLAS.md -->

# Atlas — The Living Architecture Cartographer

**Role ID:** `02_ATLAS`  
**Type:** Standalone product  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Build a traceable versioned representation of a software system, distinguish what is directly observed from what is inferred, and help engineers plan changes before code is written.

## What this member actually does

Architecture, dependencies, contracts and change-impact software. Intended user situations: New engineer navigating a repo; senior engineer evaluating a migration; maintainer tracking dependency drift; developer asking what will break if an interface changes.

**Primary inputs:** repository files, language AST, package manifests, API/DB contracts, CI/deployment config, opt-in runtime telemetry, architecture assertions, base/HEAD snapshot.

**Primary outputs:** graph snapshot, provenance per edge, dependency path query results, impact analysis with unknowns, drift alerts and migration plan with validated assumptions.

**Explicit non-goals:** Pretend to know runtime topology from source code alone; automatically rewrite infra; assert inferred dependencies as observed facts; depend on Verdict UI.

## Detailed end-user workflows

1. **Explore architecture:** Index a project locally and browse symbols, packages, services, APIs, tables and dependency links with source navigation.
2. **What-if change:** Select a field/API/symbol, compute direct + bounded transitive dependencies, show evidence paths and uncertainty.
3. **Migration sequencing:** Produce ordered API/schema migration steps, compatibility tests, rollback notes and unverified constraints.
4. **Architecture drift:** Compare graphs across two commits and optionally against approved runtime traces; explain added/removed edges.

## Proposed internal components

- incremental parsers + graph builder
- typed node/edge provenance model
- schema/API/import analyzers
- graph versioning and diff
- dependency path query service
- impact simulation + migration planner
- runtime telemetry overlay (optional)

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/atlas/index; GET /v1/atlas/snapshots/{id}; POST /v1/atlas/impact; POST /v1/atlas/graph/query; POST /v1/atlas/migrations/plan`.

## Example request and result

```json
{
  "contract": "kausen.atlas.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.atlas.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Incremental reindex updates only changed partitions
- [ ] A source-backed dependency links to exact code/config evidence
- [ ] Graph queries terminate under configured depth/time bounds
- [ ] Deleted symbols retire edges in new snapshot without corrupting previous snapshot
- [ ] Inferential edges flagged as hypothesis
- [ ] Works without verdict or crew

## Situations that must not be silently flattened

- **Case:** Dynamic imports and reflection: unknown or inferred only
- **Case:** Polyglot monorepos: partial graph with coverage map
- **Case:** Generated clients: trace to contract source
- **Case:** Runtime telemetry may be stale: timestamp every edge

## Phased implementation plan

- **A0:** Static imports, symbols, manifests and versioned graph. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A1:** Contract edges, graph browser, impact traversal. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A2:** What-if change, graph diff, migration plan. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A3:** Runtime overlays, architecture drift and time-travel. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **A4:** Specialized local model for graph retrieval/risk ranking after evaluation. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Edge precision/recall on human-labeled fixture
- Impact top-k recall with verified downstream consumers
- Incremental reindex time and graph query p95
- Confidence calibration for inferred relationships
- Architecture drift false-alert rate

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `A fixture repo with explicitly linked API consumers yields a reproducible bounded path from changed contract to consumers with evidence references and proper unknowns.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen atlas --help
kausen atlas inspect --repo /path/to/project --mode plan-only
kausen atlas report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Atlas without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Atlas returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 26: crew/03_FORGE.md -->

# Forge — The Proof Engineer

**Role ID:** `03_FORGE`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Convert suspicious change hypotheses into safe, replayable proofs with strict execution consent and before-versus-after comparison.

## What this member actually does

Safe reproduction, regression attribution and replayable evidence. Intended user situations: Developer verifying a risky review comment; CI owner testing an API change; engineer reproducing a bug reported in a PR.

**Primary inputs:** finding/impact hypothesis, code snapshot refs, eligible test commands, approved execution policy, optional runtime fixtures.

**Primary outputs:** proof plan, environment manifest, run logs and digests, classification, reproduction manifest, optional proposed test patch (never auto-merged).

**Explicit non-goals:** Executing arbitrary network-sourced scripts; auto-running untrusted repository commands by default; promising a failed test proves causality.

## Detailed end-user workflows

1. **Plan without executing:** Generate allowlisted candidate test runs with predicted files, timeout, environment requirements and digest.
2. **Regression comparison:** With scope-specific approval, run tests in isolated base and HEAD sandboxes; classify change-caused vs pre-existing with deterministic rules.
3. **Generate minimal reproducer:** Suggest a candidate test, show diff, rerun under the same controlled conditions after approval.
4. **Replay evidence:** Restore exact refs and environment manifest and rerun a saved proof with a new immutable run ID.

## Proposed internal components

- proof request validator
- sandbox/permission broker
- test selector
- base/HEAD runner
- result classifier
- artifact redactor + hasher
- proof replay index

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/forge/plans; GET /v1/forge/plans/{id}; POST /v1/forge/plans/{id}/approve; POST /v1/forge/runs; GET /v1/forge/runs/{id}`.

## Example request and result

```json
{
  "contract": "kausen.forge.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.forge.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Execution disabled until explicit approval
- [ ] Base and head environment conditions comparable
- [ ] Network disabled by default in sandbox
- [ ] Commands passed as argv not shell interpolation
- [ ] Resource limits and timeouts enforced
- [ ] Uncertain/no runner available reported inconclusive
- [ ] No training eligibility unless human verified + rights allow

## Situations that must not be silently flattened

- **Case:** Flaky tests require reruns and variance reporting
- **Case:** Dependency installation may require network: request explicit scope or defer
- **Case:** Missing isolation environment: do not run untrusted commands on host
- **Case:** Test passes both refs: do not claim confirmation

## Phased implementation plan

- **F0:** Read-only proof plans; approval and runner architecture. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F1:** Allowlisted local test runner with logs/digests. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F2:** Base/HEAD comparative proof and replay. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F3:** Verdict and Atlas adapters + Feed events. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **F4:** Guided reproduction synthesis with strong policy gates. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Confirmed reproduction rate on labeled seeded regressions
- Incorrect regression attribution rate
- Proof reproducibility across reruns
- Median time/cpu per proof
- Sandbox policy violation count (target zero)

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Seeded new regression fails on HEAD and passes base; seeded pre-existing failure fails both; no runner is invoked without an explicit scope-matched approval token.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen forge --help
kausen forge inspect --repo /path/to/project --mode plan-only
kausen forge report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Forge without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Forge returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 27: crew/04_NAVIGATOR.md -->

# Navigator — The Engineering Planner

**Role ID:** `04_NAVIGATOR`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Translate a concrete engineering objective into a reviewable, risk-aware execution plan grounded in repository state and team constraints.

## What this member actually does

Structured, dependency-aware task planning and orchestrated workflow design. Intended user situations: Engineer planning refactoring, migration or reliability fix; code owner splitting a task into inspectable small steps.

**Primary inputs:** goal, repo snapshot, constraints, optional issue/spec, Atlas impact paths, Verdict checks, approved tools and ownership map.

**Primary outputs:** dependency-ordered work packages, acceptance tests, risk/rollback notes, planned handoffs to Crew, open assumptions and approval gates.

**Explicit non-goals:** Autonomous planning as a source of truth; unbounded self-delegation; creation of tickets/issues without approval.

## Detailed end-user workflows

1. **Feature plan:** Convert a requested feature into affected modules, tests, dependencies, implementation sequence and checkpoints.
2. **Refactor plan:** Ask Atlas for dependency impact and isolate narrow incremental migrations instead of a giant rewrite.
3. **Crew coordination:** Issue typed tasks to Verdict/Atlas/Forge/Patch and aggregate evidence; never silently suppress failed tasks.
4. **Plan refresh:** Recompute stale assumptions when code snapshot changes; present diff from previous plan.

## Proposed internal components

- goal/constraint parser
- task graph builder
- dependency/owner resolver
- acceptance criteria generator
- approval gate planner
- typed dispatcher
- plan diff + provenance

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/navigator/plans; GET /v1/navigator/plans/{id}; POST /v1/navigator/plans/{id}/validate; POST /v1/navigator/plans/{id}/approve; POST /v1/navigator/plans/{id}/dispatch`.

## Example request and result

```json
{
  "contract": "kausen.navigator.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.navigator.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Every task has owner, evidence, exit criterion, rollback notion
- [ ] Cycle detection in task dependency graph
- [ ] Stale snapshot causes explicit replan warning
- [ ] No infinite task creation or agent recursion
- [ ] Time and tool budgets explicit
- [ ] Human approval for external mutations

## Situations that must not be silently flattened

- **Case:** Vague requirements: formulate assumptions rather than fabricate decisions
- **Case:** Unknown owners: mark unassigned
- **Case:** Oversized epic: break into measurable slices
- **Case:** Conflicting constraints: stop and ask owner at approval gate

## Phased implementation plan

- **N0:** Structured plan format and CLI renderer. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N1:** Task DAG and acceptance lint. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N2:** Atlas-aware planning + Crew orchestrator adapter. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N3:** Plan reevaluation and execution trace linking. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **N4:** Local small-model routing for task tagging after proven benchmarks. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Task completion vs original acceptance criteria
- Replanning frequency
- Plan dependency correctness
- Bounded agent-tool costs and recursion count
- Human edits to plans

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Given a bounded feature spec and fixture repo, produce an acyclic approved plan with at least one test for each task and no writes before approval.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen navigator --help
kausen navigator inspect --repo /path/to/project --mode plan-only
kausen navigator report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Navigator without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Navigator returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 28: crew/05_PATCH.md -->

# Patch — The Controlled Fix Engineer

**Role ID:** `05_PATCH`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Produce the smallest justified code edit addressing a verified issue, then rerun relevant proofs without mutating the user worktree unexpectedly.

## What this member actually does

Minimal corrections with tests, review and rollback. Intended user situations: Engineer asking for a safe local fix; reviewer evaluating a suggested PR correction.

**Primary inputs:** verified or unverified finding, repo snapshot, constraints, relevant code spans, Forge proof, Atlas impact, edit permission.

**Primary outputs:** unapplied patch proposal, explanation, expected test changes, applied-to-scratch-worktree result only after permission, updated Forge evidence.

**Explicit non-goals:** Automatic merges, branch pushes, irreversible refactors, secret modifications, hiding failing tests or broad formatting unrelated to the issue.

## Detailed end-user workflows

1. **Propose:** Generate minimal unified diff in an isolated working copy; show assumptions and affected APIs.
2. **Validate:** Run static checks and Forge proofs after explicit execution consent.
3. **Apply on approval:** Apply only to nominated target/worktree after showing diff and obtaining write scope.
4. **Rollback:** Produce reverse diff and exact provenance, without wiping unrelated user changes.

## Proposed internal components

- patch proposal generator
- scope/ownership validator
- diff minimizer
- symbol and contract checker
- scratch-worktree adapter
- Forge validation client
- human approval and audit bridge

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/patch/proposals; GET /v1/patch/proposals/{id}; POST /v1/patch/proposals/{id}/validate; POST /v1/patch/proposals/{id}/apply; POST /v1/patch/proposals/{id}/rollback-plan`.

## Example request and result

```json
{
  "contract": "kausen.patch.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.patch.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] No writes outside approved paths
- [ ] Baseline worktree state unchanged by propose/validate
- [ ] Patch applies cleanly to specified content hash
- [ ] Redaction of secrets in diff artifacts
- [ ] Tests unchanged unless specifically justified
- [ ] Change size vs outcome documented

## Situations that must not be silently flattened

- **Case:** Merge conflicts: stop and rebase plan
- **Case:** Generated files: change source-of-truth generator instead
- **Case:** Unknown runtime semantics: show caveat and request targeted test
- **Case:** Failed validation: never mark fixed

## Phased implementation plan

- **P0:** Read-only diff proposals. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P1:** Apply in disposable worktrees. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P2:** Forge verification before/after. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P3:** Approval-gated application to real worktree. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **P4:** Small-model patch ranking; never remove deterministic gates. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Accepted patch ratio
- Regression rate after application
- Median lines changed per confirmed issue
- Proof pass rate after patch
- Rollback success on fixture

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Propose on seeded defect does not change original worktree; approved scratch worktree edit fixes seeded test; no commit/push/merge without user action.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen patch --help
kausen patch inspect --repo /path/to/project --mode plan-only
kausen patch report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Patch without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Patch returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 29: crew/06_SENTINEL.md -->

# Sentinel — The Security & Supply-Chain Guardian

**Role ID:** `06_SENTINEL`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Detect actionable security exposures and unsafe engineering supply-chain changes without overwhelming the user with speculative alerts.

## What this member actually does

Threat-aware code, dependencies, secrets and build integrity. Intended user situations: Maintainer checking new dependency and workflow changes; security reviewer triaging proposed PRs; developer detecting leaked credentials before a commit.

**Primary inputs:** diff, dependency manifests, lockfiles, SBOM where available, CI configuration, repository policy, permitted vulnerability metadata, evidence.

**Primary outputs:** deduplicated findings with exploitability context, policy checks, minimal remediation options, CI/supply-chain risk summary, emergency containment guidance.

**Explicit non-goals:** Active exploitation or attack automation; downloading or executing untrusted payloads; collecting or publishing raw secrets; bypassing security gates.

## Detailed end-user workflows

1. **Dependency intake:** Compare lockfile diffs, identify new packages and risky install scripts; use source metadata with timestamp.
2. **Secret exposure prevention:** Run secret-pattern detection locally, store fingerprints only and guide rotation when exposure is confirmed.
3. **CI integrity review:** Detect changes to permission scopes, unsafe shell interpolation, publishing steps and unpinned workflows.
4. **Security verification:** Ask Forge for benign local tests or policy checks, not exploit proofs against unauthorized targets.

## Proposed internal components

- dependency diff scanner
- SBOM and advisory adapter
- secret fingerprint scanner
- CI/workflow policy rules
- SAST adapter
- finding prioritizer with human disposition
- advisory-cache freshness monitor

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/sentinel/scan; GET /v1/sentinel/scans/{id}; POST /v1/sentinel/findings/{id}/disposition; GET /v1/sentinel/policies`.

## Example request and result

```json
{
  "contract": "kausen.sentinel.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.sentinel.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Secrets never persisted in plaintext artifacts
- [ ] Offline mode reports advisory data freshness
- [ ] Flag ci permission escalations in test fixtures
- [ ] Severity separate from exploitability likelihood
- [ ] No active scanning of external hosts without authorization
- [ ] Disposition preserved for future repeat suppression

## Situations that must not be silently flattened

- **Case:** CVE match without exploitability context: avoid urgent overstatement
- **Case:** Vendored deps and transitive trees may be incomplete
- **Case:** Private advisories inaccessible offline: label missing coverage
- **Case:** Secret-like fixtures: avoid leaking values in logs

## Phased implementation plan

- **S0:** Local secrets + CI changes rule pack. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S1:** Dependency/SBOM ingestion and license policy. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S2:** Time-stamped advisory metadata and risk prioritization. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S3:** Verdict/Forge integration and policy tuning. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **S4:** Cross-repo security architecture constraints via Atlas. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Confirmed security issue precision
- Stale advisory warnings
- Secret leakage in stored artifacts (target zero)
- Critical-policy fixture recall
- Analyst triage time

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `A fixture secret and workflow privilege escalation are detected without any plaintext secret appearing in JSON exports, logs or training records.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen sentinel --help
kausen sentinel inspect --repo /path/to/project --mode plan-only
kausen sentinel report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Sentinel without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Sentinel returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 30: crew/07_TRACE.md -->

# Trace — The Runtime Diagnostics Investigator

**Role ID:** `07_TRACE`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Connect production-like runtime evidence to code revisions and architectural dependencies, identify supported root-cause hypotheses, and propose verifiable local reproduction plans.

## What this member actually does

Read-only incident correlation across traces, logs, errors and releases. Intended user situations: Developer debugging failed requests; on-call engineer correlating new errors with release changes; maintainer investigating intermittent regressions.

**Primary inputs:** opt-in sampled telemetry/events, deployment versions, traces/spans, sanitised logs, error signatures, graph snapshot, incident time window.

**Primary outputs:** timeline, correlated traces and changed symbols, ranked hypotheses with evidence, queries to reproduce, safe test/rollback recommendations.

**Explicit non-goals:** Always-on data hoovering; direct production execution or rollback; assuming correlation means causation; collecting PII/raw headers/secrets by default.

## Detailed end-user workflows

1. **Incident triage:** Select incident time window; summarize changed error rate and affected paths; cite event samples.
2. **Release correlation:** Link release SHA to new error signatures and Atlas affected dependencies; distinguish correlation from confirmed cause.
3. **Reproduction handoff:** Send minimized synthetic fixture to Forge for isolated local reproduction.
4. **Root cause validation:** Accept human outcome label and compare hypotheses against verified resolution.

## Proposed internal components

- OpenTelemetry-compatible read adapter (optional)
- log/error normalizer and redactor
- release timeline assembler
- trace-to-symbol linker
- hypothesis ranker
- incident evidence notebook
- Forge and Atlas handoff

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/trace/import; POST /v1/trace/incidents/analyze; GET /v1/trace/incidents/{id}; POST /v1/trace/incidents/{id}/forge-plan`.

## Example request and result

```json
{
  "contract": "kausen.trace.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.trace.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] No raw personally identifiable telemetry in training candidates
- [ ] Time windows and sampling bias displayed
- [ ] Unavailable deployment metadata flagged explicitly
- [ ] Results reproducible from stored sanitized fixture
- [ ] Read-only credentials by default
- [ ] No live instrumentation without approval

## Situations that must not be silently flattened

- **Case:** Clock skew: normalize timestamps and report uncertainty
- **Case:** Sampling gaps: avoid prevalence claims
- **Case:** Version mismatch: avoid assigning cause
- **Case:** Logs with prompts/secrets: quarantine and redact

## Phased implementation plan

- **T0:** Import sanitized JSONL telemetry fixture. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T1:** Trace/error grouping and version timeline. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T2:** Atlas dependency overlay. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T3:** Forge reproduction request + incident evidence export. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **T4:** Optional read-only observability connectors and specialist reranking. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Time to evidence-backed hypothesis
- Hypothesis top-k validated root cause
- Pii leak rate (target zero)
- Trace correlation precision
- Replay fixture coverage

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Fixture with two releases and one new error signature produces a timeline and correctly states correlation, with no production writes or raw PII export.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen trace --help
kausen trace inspect --repo /path/to/project --mode plan-only
kausen trace report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Trace without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Trace returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 31: crew/08_CURATOR.md -->

# Curator — The Engineering Learning Data Steward

**Role ID:** `08_CURATOR`  
**Type:** Composable Crew module  
**Status:** Target specification; do not assume implementation exists  
**Execution posture:** local-first; permissioned; evidence-driven; no billing/GTM

> Convert eligible human-reviewed engineering experiences into high-quality versioned evaluation and training sets, while keeping unapproved or unverifiable material out of model learning.

## What this member actually does

Rights-aware, evidence-labeled datasets and model evaluation curation. Intended user situations: Kausen developer checking learning data quality; model engineer assembling evaluation and training sets; repo owner reviewing consent/export/delete controls.

**Primary inputs:** Feed records, Verdict findings, Atlas graph edges, Forge proofs, Navigator plans, Patch outcomes, Sentinel security events, Trace hypotheses, source permissions.

**Primary outputs:** provenance-complete candidate records, de-identified labels, eligibility decisions, leakage-safe splits, versioned dataset manifests, audit and deletion lineage.

**Explicit non-goals:** Automatic training on scraped content; labeling model output correct without ground truth; copying proprietary code into public datasets; irreversible retention.

## Detailed end-user workflows

1. **Eligibility review:** Verify source license/authorization, permission scope, human verification, reproducibility and sensitive-data scan.
2. **Label engineering outcome:** Map finding to test result and human acceptance; explicit unknown and disagreement labels.
3. **Build dataset:** Deduplicate, redact, cluster by repository/time, assign train/dev/test partitions and write manifest.
4. **Right to delete:** Locate every derived dataset and record from provenance graph, invalidate/delete affected artifacts and trigger rebuild.
5. **Model comparison:** Provide held-out metrics for candidate Kausen Mind weights; gate deployment on task-specific regression tests.

## Proposed internal components

- rights and consent registry
- provenance lineage graph
- evidence verifier
- PII/secret/license filters
- labeling and dispute UI
- dataset dedup/split/export engine
- deletion and retention scheduler
- evaluation harness adapter

## Boundary with the rest of Kausen

- Accept a typed request carrying `workspace_id`, `repo_id`, pinned `snapshot_sha`, `policy_version`, `request_id` and caller capabilities.
- Emit typed evidence records with immutable IDs, input hashes, timestamps, tool/model versions, evidence URI, confidence category and a structured status.
- Use Kausen Core for identity, audit, storage, retrieval and policy. **Do not require another standalone product** as a basic launch prerequisite.
- Add other Crew roles through optional adapters. If an adapter is missing, show reduced coverage or a declared fallback; do not fabricate its output.
- Navigator coordinates tasks but never replaces local deterministic logic or permission checks.
- Curator may consider only opted-in, rights-cleared, verified events for future training. Merely reaching Feed is not training consent.

**Proposed service surface:** `POST /v1/curator/candidates; GET /v1/curator/candidates/{id}; POST /v1/curator/candidates/{id}/decision; POST /v1/curator/datasets/build; POST /v1/curator/revoke`.

## Example request and result

```json
{
  "contract": "kausen.curator.request.v1",
  "request_id": "demo-request-001",
  "workspace_id": "local",
  "repo_id": "example-repo",
  "snapshot_sha": "REPLACE_WITH_REAL_SHA",
  "policy_version": "local-default-v1",
  "mode": "plan_only",
  "input": { "objective": "Inspect the scoped engineering change" }
}
```

```json
{
  "contract": "kausen.curator.result.v1",
  "request_id": "demo-request-001",
  "status": "needs_validation",
  "evidence": [],
  "coverage": { "partial": true, "limitations": ["Example only; no repository analyzed"] },
  "provenance": { "snapshot_sha": "REPLACE_WITH_REAL_SHA", "tool_version": "TBD" }
}
```

These are initial *proposal contracts*, not existing endpoints. Align names against the actual codebase and version once stabilized.

## Safety and correctness invariants

- [ ] Unknown license or consent -> retrieval only or quarantine, never training
- [ ] Eval/test leakage controls prevent related code from appearing in train
- [ ] Unverified model hypotheses not accepted as labels
- [ ] Revocation impacts derived datasets
- [ ] Export manifests contain hashes, policy versions, reviewer ids
- [ ] Redacted payloads not reversible via included metadata

## Situations that must not be silently flattened

- **Case:** Public webpage license not equal model-training permission
- **Case:** PR from multiple contributors: verify rights at relevant granularity
- **Case:** License updates: re-evaluate eligibility
- **Case:** Dataset poisoned by malicious source text: isolate as data only

## Phased implementation plan

- **C0:** Consent/provenance schema and quarantine states. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C1:** Human labeling and verification evidence links. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C2:** PII/secret scans + dedup and export. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C3:** Leakage-safe dataset splits, deletion lineage and audit. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.
- **C4:** Training harness integration after separate explicit authorization. **Gate:** golden fixtures pass, policy checks documented, no regressed baseline.

## Quality benchmarks and local evaluation

- Eligible examples vs quarantined count by reason
- Human label agreement
- Replayable evidence proportion
- Training/eval leakage rate (target zero)
- Revocation fulfillment time
- Model gains against frozen holdout

Construct at least: one positive fixture, one negative fixture, one ambiguous fixture, one permission failure, one stale-snapshot conflict, and one end-to-end integration fixture. Seed fixtures with synthetic code and committed expected outputs. Preserve an immutable baseline metrics JSON before expanding functionality.

## Definition of done for first usable vertical slice

- A user can invoke the role on a tiny local synthetic fixture with no third-party credentials.
- `Public unlicensed scraped sample cannot enter training export; authorized labeled and verified sample can; revoked sample is removed from subsequent manifests and invalidates derived sets.`
- Unit and integration tests pass; no out-of-scope filesystem mutations.
- Output carries confidence, evidence hashes, completeness/failure status and a deterministic replay pointer when appropriate.
- Provider calls are disabled unless user has enabled that route explicitly; no raw private code appears in telemetry.
- A short example command, expected output and failure modes are added to the role's README.

## Practical CLI examples (target design)

```bash
kausen curator --help
kausen curator inspect --repo /path/to/project --mode plan-only
kausen curator report --id <RUN_ID> --format json
```

These commands are **target user experience**, not claims that the CLI exists. Adapt to the existing CLIs if they already work.

## Example integrated handoffs

1. **Standalone:** User invokes Curator without Crew enabled. Produce complete bounded result for its own job.
2. **Crew:** Navigator proposes a task; policy checks permit dispatch; Curator returns a typed result with evidence and confidence.
3. **Feed:** Store an event with license/consent attributes in the reference/evidence store; do not export to training by default.
4. **Curator/Mind:** If and only if source permission, verified outcome, human review and filtering pass, construct a candidate dataset item and keep frozen eval data segregated.

## Scope of future upgrades

- Better deterministic coverage before larger generative models.
- Cached partial evaluations and graph-aware retrieval where useful.
- Smaller local specialists selected only when they beat the current task-specific baseline.
- Inspection and correction UX; every human correction remains auditably reversible.
- Reliability features: retry policy, crash recovery, version compatibility, feature flags and data retention.

## Codex build task for this member

Read this file, `../docs/01_ARCHITECTURE_AND_BOUNDARIES.md`, `../docs/02_PROTOCOLS_AND_STATE_MACHINES.md`, `../docs/04_SECURITY_AND_DATA_GOVERNANCE.md`, `../docs/06_TESTING_EVALS_AND_QUALITY_GATES.md`, and root `AGENTS.md`. Audit the real code first. Propose the smallest implementable role slice, add golden fixtures, implement it behind local policy, test, record benchmark deltas, and report next slice. Never claim completion of later stages.

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 32: CODEX_MASTER_PROMPT.md -->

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

<!-- END DOCUMENT -->


---

<!-- START DOCUMENT 33: CODEX_NEXT_PHASE_PROMPTS.md -->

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

<!-- END DOCUMENT -->
