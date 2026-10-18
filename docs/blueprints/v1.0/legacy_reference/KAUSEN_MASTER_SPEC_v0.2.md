# KAUSEN — Local-First Engineering Intelligence
## Master Product Specification + Codex Implementation Brief

**Status:** Build brief / living specification  
**Target:** Existing AgentCode and AgentArch repositories, developed locally on a Mac  
**Products:** Kausen Verdict (formerly AgentCode), Kausen Atlas (formerly AgentArch), Kausen Crew (optional role-based workflow), Kausen Mind (future specialist model family)  
**Priority:** Build reliable products and learn from verified engineering outcomes. **No pricing, marketing, fundraising, or GTM scope.**  
**Version:** 0.2 — 14 October 2026 (model vision + Crew design)

> **Instruction to Codex:** This document describes the target architecture and engineering rules, NOT an assertion that any listed feature is already implemented. First inspect the real codebase, identify what exists, and improve it incrementally. Do not replace functioning parts merely to conform to this plan. If the repository contradicts an assumption below, favor repository evidence, document the discrepancy, and adapt.

---

# 0. THE MISSION

Build **Kausen**, a **local-first, evidence-driven engineering intelligence platform** that turns two existing tools into individually useful, increasingly capable software products:

1. **Kausen Verdict:** analyzes changes, identifies bugs and security/reliability risks, verifies findings where possible, proposes narrow fixes, and tracks outcomes.
2. **Kausen Atlas:** reconstructs living architecture, dependencies, contracts and history; assesses change impact; detects drift; helps plan complex migrations.
3. **Kausen Crew:** an **optional orchestration layer** that combines Verdict and Atlas (and future tools) for change planning, analysis, targeted verification, patch proposals and human-approved delivery.
4. **Kausen Intelligence Core:** shared repo ingestion, incremental indexing, symbol/contract graph, provenance, model routing, evaluation, policies and learning data infrastructure. This is a library/service layer, not a forced subscription to other products.

**North star:** Make engineering changes understandable, testable, traceable and safer. **Never fabricate proof.**

**Long-term ambition:** Develop Kausen-owned small specialist language models (SLMs) trained from **authorized, curated, high-quality interactions and verification outcomes** generated while building and using Kausen. Eventually explore a narrow model trained **from scratch** if data quantity, compute, licensing, evaluations and business value justify it. **Do not block v1 on model training** or assume that collecting a few projects' data can train a strong general code model from zero.

## Name and identity (important)

**Kausen** was chosen as a memorable proposed umbrella brand, **not** as an established technical term or a claim of a particular language origin. It already appears as a German place name/surname. The optional brand backronym is **Knowledge-Augmented Understanding for Software Engineering Networks (K-A-U-S-E-N)**; treat that as creative positioning, not an etymology. Conduct proper name, trademark, domain and package-name checks before public use.

**Product identity:** *Kausen — Engineering intelligence that learns from evidence.*

**Kausen Mind** is the proposed **model family**, not a third product and not a chatbot wrapper. The system should become more capable by combining deterministic software analysis, retrieval, verification and versioned small specialist models that learn only from eligible, outcome-labeled examples. Owning the pipeline and data/evaluation design precedes owning the weights; fine-tuning owned adapters and training a genuinely from-scratch model are distinct milestones.

## Non-goals for this phase

- No pricing, marketing website, billing, customer acquisition, investor materials or revenue targets.
- No direct cloning of CodeRabbit/Greptile product code, branding, prompts or proprietary material.
- No promise of perfect autonomous reviews, fully accurate architecture graphs or self-training without external models.
- No auto-merging, production deployments, force-pushing or destructive migrations without explicit approval.
- No mandatory cloud dependency for the core local Mac experience.
- No automated training on unlicensed/private repository code or third-party contributors' data without authorization.

---

# 1. CODEX: FIRST ACTIONS IN THE EXISTING REPOSITORIES

**Do this before coding new features.** The current names may be repository names, packages or working folders; discover rather than assume.

1. Print the OS, processor family, architecture, memory when available, Xcode command-line tools, Python/Node/package manager versions, Git status, and project directory tree (ignoring generated/dependency files). On macOS, Apple Silicon and Intel are separate profiles.
2. Locate AgentCode and AgentArch source roots, package manifests, lockfiles, READMEs, tests, CI workflows, databases, model/provider adapters, browser UIs, CLIs, installed integrations, configuration files and licenses.
3. Create a **capability inventory** in `docs/kausen/BASELINE_AUDIT.md` with columns: `Current capability | Path(s) | Works? | Tests? | Defects | Reuse/Refactor/Replace | Proposed owner product`.
4. Run **existing** test/build/lint commands using the repo's existing tooling. Note failures **before** editing anything. Do not expose `.env`, credentials or private source contents in external logs.
5. Check whether existing repositories are separate, a monorepo, local Git worktrees or remote projects; record their relationships. **Do not rename repository remotes, paths, GitHub orgs, package IDs or domains without permission.** Prefer internal product labels first.
6. Write `docs/kausen/ARCHITECTURE_CURRENT.md` (current actual architecture) and `docs/kausen/ARCHITECTURE_TARGET.md` (incremental proposed architecture).
7. Record the smallest first vertical slice and a testable acceptance criterion. Build it end-to-end, then expand.
8. Before any significant dependency introduction, give the tradeoff, reason, ongoing maintenance burden and local Mac compatibility; prefer existing libraries when adequate.
9. Maintain a change log, test evidence and unresolved questions. If external network access is unavailable, proceed on the local-only path and label integrations not tested.

**Required response from Codex after the audit:** existing system summary, working/broken parts, exact changed-file plan, risks, and the next executable milestone. Do not make a large rewrite as the first action.

---

# 2. NAMING, BOUNDARIES AND INDEPENDENCE

| Current name | New product name | Independent job | Primary input | Primary output |
|---|---|---|---|---|
| AgentCode | **Kausen Verdict** | Evidence-driven code review + change verification | Local diff, branch, PR, repository | Findings, reproductions, tests, optional patch |
| AgentArch | **Kausen Atlas** | Living architecture + impact reasoning | Repository, manifests, contracts, optional telemetry | Versioned graph, dependency paths, change impact, migration plans |
| Combined agents | **Kausen Crew** | Coordinated engineering workflow | Change objective, repo, constraints | Structured plan, evidence, reviewed proposal |
| Shared infrastructure | **Kausen Core** | Indexing, graph, safety, model/data/eval contracts | Code/metadata/events | Reusable, inspectable capabilities |

### Independent-product invariant

- Verdict must be operable without Atlas UI, Atlas-specific credentials or Crew.
- Atlas must be operable without Verdict's review engine or Crew.
- Crew consumes stable public interfaces from both instead of internal database tables.
- The shared core may be embedded or run as a local daemon; single-product installation remains possible.
- Separate CLI subcommands, feature flags, error boundaries, tests and data ownership.
- Consistent product naming in user-facing UI, help output and docs; compatibility aliases for `agentcode` and `agentarch` may remain temporarily.

### Product principles

1. **Evidence > eloquence.** A model hypothesis is not a verified defect.
2. **Local-first.** Repo content stays on the Mac unless the user explicitly enables an external provider or integration.
3. **Useful without a model.** Static rules, git diffs, parsers, dependency mapping and deterministic checks work offline.
4. **Small verified changes.** Target correctness and maintainability over the number of agents.
5. **Inspectable decisions.** Every recommendation links to files, lines, checks, confidence and limits.
6. **Incremental intelligence.** Add memory and learning only with known provenance and measurable quality gains.
7. **Human control.** Review is advisory; modifying, publishing or executing risky operations requires permission.

---

# 3. REFERENCE ARCHITECTURE (ADAPT TO REAL CODE)

```text
 Mac local workspace / checked-out Git repositories
                        |
             CLI / Desktop / Web UI
                        |
                Kausen API Layer
                        |
    +-------------------+-------------------+
    |                   |                   |
    v                   v                   v
 VERDICT              ATLAS                CREW
 Diff/review           Repo graph           Orchestrator
 Tests/proofs          Impact/contracts     Approval gates
 Fix proposals         Drift/history        Evidence report
    |                   |                   |
    +-------------------+-------------------+
                        |
                   KAUSEN CORE
 Git ingest | incremental index | parsers | search | graph
 provenance | policy | model gateway | local jobs | eval
                        |
     +------------------+------------------+
     |                  |                  |
 Local metadata     Artifacts          Model runtime
 SQLite initially   JSON/test logs     remote optional
 Postgres if needed local disk         MLX/llama.cpp
     |                  |                  |
     +------------------+------------------+
                        |
             Consented learning pipeline
      events -> redaction -> validation -> dataset
                  -> evaluations -> models
```

**Architecture decisions to validate during audit**

- Prefer keeping existing TS/Python stack and package management; do not introduce a new language just to match this example.
- For local single-user metadata prefer SQLite with migration support. If existing apps use Postgres successfully, retain it. Do not introduce graph databases before profiling a real bottleneck.
- Store code and run artifacts locally; indexed snippets and embeddings must honor same privacy rules as source code.
- Use Tree-sitter or language-native analyzers for syntax/symbol indexing, plus manifest and config parsers. LLM-only graphs are insufficient.
- The code graph needs cross-file/cross-language linking with unknowns explicitly represented, and a stable `repo_id + commit_sha + symbol_key` identity.
- Implement a **provider abstraction** so review and architecture analysis work with deterministic-only, local-model and opt-in hosted-model modes.
- The shared core should be callable as typed functions and via CLI/API; avoid implicit cross-product imports.

## Suggested module layout (NOT a forced immediate migration)

```text
kausen/
  apps/
    cli/                    # `kausen ...` commands
    desktop/                # optional local Mac UI
  packages/
    core/                   # repo, git, config, policy, provenance
    indexer/                # parsers, incremental index, symbols
    graph/                  # dependency + contract graph
    model-gateway/          # local / external backends
    eval/                   # test corpus + metrics
    verdict/                # change verification logic
    atlas/                  # architecture intelligence
    crew/                   # workflow orchestration
    contracts/              # schemas / typed interfaces
  services/
    runner/                 # isolated local verification tasks
  docs/kausen/
  datasets/                 # local data; never commit sensitive raw data
  models/                   # metadata; avoid committing large weights
  .kausen/                  # local generated state; gitignored
```

If AgentCode/AgentArch are separate repositories, maintain them and introduce a **small shared library/contract package** rather than merging them on day one. A monorepo is a later decision, not a prerequisite.

---

# 4. KAUSEN VERDICT — STANDALONE PRODUCT SPEC

## 4.1 User job

Answer: **"What could this change break, which findings are real, and what can I safely do next?"**

### Input modes

- `--working-tree`: uncommitted local changes, read-only by default.
- `--base <ref> --head <ref>`: compare branches or commits.
- `--commit <sha>`: inspect a commit.
- `--pr <number>`: GitHub PR via user-authorized integration.
- `--path <path>`: restrict analysis to a component.

### Functional pipeline

1. **Change intake:** git patch, changed files, language breakdown, changed declarations, config/schema/dependency changes, relevant tests; avoid uploading entire repo by default.
2. **Context selection:** retrieve affected symbols, callers, consumers, related tests, relevant contracts and architecture evidence. Cap retrieval; cite every context node.
3. **Deterministic pass:** parser errors, compiler/linter checks (when available), dependency advisories from installed tools, type checks, dead/reference changes, SQL migration checks, secret detection (redacted outputs), changed API contracts.
4. **Reasoning pass:** model generates **structured candidate hypotheses** only, referencing specific changed and affected code. Require machine-readable schema and line ranges.
5. **Deduplication and ranking:** group same root cause, suppress known baselines/unchanged issues, prioritize correctness, security, data loss, concurrency, public interface regressions and operational risks.
6. **Verification:** choose safe targeted tests or generate a minimal reproduction in a clean, disposable workspace. Compare against base when practical. Respect execution permissions and budgets.
7. **Evidence classification:** mark each finding `confirmed`, `supported`, `hypothesis`, `inconclusive` or `dismissed`; never call all findings bugs.
8. **Suggestion:** optional tiny patch and explanation. Patch must be reviewed before application, with tests rerun in sandbox.
9. **Output:** JSON + human report with severity, confidence, supporting source pointers, test proof, caveats and suggested next action.
10. **Feedback:** explicit accept/reject/correct flags and eventual outcome; record safely for evaluation/training with consent gates.

### Signature feature: Reproduction-First Review

For a suspected behavioral regression, attempt to produce:

- a minimal, deterministic failing test or reproduction;
- expected behavior vs observed behavior;
- base/head comparison where possible;
- environment fingerprint (language/tool versions, dependency lock hash);
- exact command, timeout and sanitized stdout/stderr;
- related patch lines and dependency nodes;
- reproduction status (`reproduced`, `not_reproduced`, `blocked`, `unsafe`, `timeout`).

A generated failing test **does not automatically prove** a defect: confirm the test is valid and tests the intended contract. Use test mutation/differential checks when justified. If the test fails on both base and head, label it pre-existing or ambiguous.

### Second signature feature: Change Contracts

Allow a developer to specify expected invariant(s):

```yaml
change_contract:
  objective: "Add retry support to payment requests"
  must_preserve:
    - "One logical request is charged at most once"
    - "Public API response shape remains compatible"
  forbidden:
    - "Write payment credentials to logs"
  runtime_budget_seconds: 180
  network_access: false
  auto_apply_patches: false
```

Codex should implement contract parsing and validation early; later support auto-extraction from issues/specs with explicit review.

### Verdict output contract

```json
{
  "run_id": "vr_...",
  "repo_id": "repo_...",
  "base_sha": "...",
  "head_sha": "...",
  "mode": "deterministic|local_model|external_model",
  "findings": [{
    "id": "finding_...",
    "title": "Retry may duplicate a charge",
    "severity": "critical|high|medium|low|info",
    "evidence_level": "confirmed|supported|hypothesis|inconclusive|dismissed",
    "confidence": 0.0,
    "source_refs": [{"path": "src/payments.ts", "start_line": 30, "end_line": 45, "commit": "..."}],
    "proof_ids": ["proof_..."],
    "suggestion": "Preserve idempotency key across retries",
    "limitations": ["External gateway not run in local sandbox"]
  }],
  "checks": [],
  "warnings": [],
  "summary": {}
}
```

Use strict schema validation and normalize paths; `confidence` is a calibrated estimate, **not** a substitute for a proof grade. IDs must not embed secrets.

### Verdict MVP acceptance criteria

- Reviews a local Git diff without internet access in deterministic mode.
- Produces valid structured JSON and a concise readable report.
- Every finding points to real file/line/commit evidence; missing evidence becomes an explicit warning.
- Supports one safe, targeted test/reproduction workflow in a disposable directory.
- Shows whether a test is pre-existing, introduced, blocked or inconclusive.
- Never applies a patch without explicit approval; handles empty diffs and invalid refs gracefully.
- Has a regression corpus with known positives and known benign changes; reports false positives.

### Later Verdict features

- PR comments/draft reviews via GitHub; local IDE integration; code-owner-aware routing.
- Migration/config-change verification, test selection from graph, flakiness assessment.
- Patch proposal with automatic targeted revalidation, not silent deployment.
- Review memory: team conventions, ruled-out findings, exception expiry and post-merge results.
- Cost/latency-aware adaptive routing that never sacrifices required safety checks.

---

# 5. KAUSEN ATLAS — STANDALONE PRODUCT SPEC

## 5.1 User job

Answer: **"How does this system actually work, what depends on it, and what happens if I change it?"**

### Inputs

- Repository at a specific commit; build files and dependency manifests.
- Source declarations, imports/calls, route definitions, OpenAPI/GraphQL/proto contracts, SQL migrations.
- Optional deployment manifests, CI configs, message subjects, queues, feature flags.
- **Optional and separately consented:** telemetry, traces, deployment events and incidents; don't pretend code alone describes actual runtime behavior.

### Core graph model

Support versioned nodes such as:

- `repository`, `commit`, `package`, `module`, `file`, `symbol`, `endpoint`, `schema`, `table`, `message_topic`, `service`, `deployment`, `test`, `owner`, `architecture_decision`.

Support typed edges such as:

- `imports`, `calls`, `implements`, `defines`, `exposes`, `consumes`, `reads`, `writes`, `publishes`, `subscribes`, `deploys`, `tested_by`, `owned_by`, `depends_on`.

Every node/edge has source provenance, parser/model origin, observation time and confidence/evidence status. Edges inferred by an LLM MUST be distinguished from edges statically proven or observed in runtime.

### Atlas workflows

**A. Living System Map**

- Incrementally re-index only touched files/modules after a commit.
- Provide service/module overview and drill-down to evidence-backed source.
- Search symbols, endpoints, dependencies and ownership.
- Render a useful graph that can be filtered by service, change, risk or evidence; don't attempt to display 100,000 nodes simultaneously.
- Export machine-readable JSON and optional Mermaid diagrams.

**B. What-if Impact Analysis**

- Parse a proposed change (`path`, `symbol`, `endpoint`, `schema` or free-text intent).
- Identify confirmed direct dependents; traverse probable downstream consumers with clear depth/uncertainty limits.
- Flag API/schema compatibility issues using deterministic contract diffing where possible.
- Suggest necessary tests, rollout order and additional checks; label hypotheses.
- Return `confirmed`, `inferred`, `unknown` impact categories and a graph snapshot reference.

**C. Architecture Time Travel**

- Query graph state at commits/releases; compare added/removed edges, API contracts and service boundaries.
- Highlight drift from architecture rules/design decisions.
- Record source and timestamp of design decisions; show when a stated architecture rule was violated.

**D. Change/Migration Planner**

- Suggest an ordered, **reviewable** plan for schema split, service extraction or API migration.
- Explicitly include dependency ordering, rollback preconditions, contract tests, ambiguous links and unverified assumptions.
- Never automatically apply production migrations.

**E. Architecture Guardrails**

- Project-defined rules, e.g. `ui must not import persistence`, `payments cannot call analytics synchronously`.
- Deterministic checks first; model explanations second.
- Baseline existing debt so new changes aren't flooded with historical warnings.

### Atlas impact example

```json
{
  "query": "What if customer_id changes from integer to UUID?",
  "snapshot": {"repo_id": "repo_...", "commit": "...", "graph_version": 1},
  "direct_impacts": [{"node_id": "schema.customers.customer_id", "evidence": "schema migration"}],
  "transitive_impacts": [{"node_id": "service.billing", "status": "inferred", "via": []}],
  "suggested_checks": ["Search external API consumers", "Run billing integration tests"],
  "unknowns": ["External consumers not available in repository"],
  "rollback_considerations": []
}
```

### Atlas MVP acceptance criteria

- Index and analyze a real supported repository offline; preserve commit snapshot identity.
- Show a useful module/symbol dependency graph backed by actual source pointers.
- Re-index an incremental diff, demonstrating less work than full indexing.
- Answer one deterministic impact query, with a clear `unknown` category.
- Detect a simple architecture-rule violation with a test fixture.
- Export JSON and Mermaid that match the graph snapshot.
- Run independently from Verdict and Crew.

### Later Atlas features

- Multi-repo contract graph; runtime traces and deployment evidence.
- Drift detection against architecture decision records (ADRs) and infra manifests.
- Risk-aware migration simulation, impact diff across releases.
- Query API / MCP tools accessible from IDEs and other coding agents.
- Ownership and incident correlation only when the user supplies trusted sources.

---

# 6. KAUSEN CREW — OPTIONAL COORDINATED WORKFLOW

Crew is not the primary product and MUST NOT become a required layer for Verdict or Atlas.

**Workflow:**

1. `understand`: read request, boundaries, repository context.
2. `map`: ask Atlas for relevant nodes, architecture contracts and likely impact.
3. `plan`: split a task into minimal change units and checkable acceptance criteria.
4. `review`: ask Verdict to evaluate current/proposed diffs.
5. `verify`: run deterministic checks and targeted tests safely.
6. `propose`: present a patch and evidence; do not auto-merge.
7. `approve`: human reviews patch, commands, risk and unresolved uncertainties.
8. `record`: store sanitized decision, execution proofs and outcome, if eligible.

**Control design:** finite-state workflow with run IDs, budget limits, retries, cancellation, timeouts, bounded concurrency, clear tool permissions, and persisted checkpoints. Avoid unbounded multi-agent loops.

**Roles are functions, not necessarily separate LLMs:** `planner`, `graph_analyst`, `reviewer`, `test_runner`, `patch_proposer`, `evidence_auditor`. Early versions can use deterministic code or a single external/local model across roles.

**Crew must expose a work log:** what was requested, what tools actually ran, hashes of artifacts, what failed, what assumptions remain and what requires human approval.

### Kausen Crew role map — modular capabilities, not seven new products

Keep Verdict and Atlas independently installable. A Crew role is a **tool-enabled task handler** with typed inputs/outputs and permissions. It may be deterministic or share one model gateway; **do not instantiate a separate LLM or long-running agent per role by default**.

| Crew role | Internal identity | Responsibility | Sources of truth | Stage |
|---|---|---|---|---|
| Navigator | `navigator` | Parse engineering objective; route tasks; manage budget, approvals and state | User goal + workflow manifest | 2 |
| Architect | `atlas` | Explain symbol, service and contract dependencies and impact | Versioned graph with provenance | 0 (existing AgentArch) |
| Reviewer | `verdict` | Inspect changes, rank findings, request evidence | Diff, tests, policies, code refs | 0 (existing AgentCode) |
| Proof Engineer | `forge` | Create/run targeted reproduction and regression tests in sandbox | Base/head test results + artifacts | 1 |
| Security Analyst | `sentinel` | Detect secrets, risky permissions, vulnerable patterns and dependencies | Deterministic scans + contextual risk | 3 |
| Fix Engineer | `patch` | Generate minimal fix proposals; never commit, push or merge unapproved | Confirmed finding + constraints + tests | 2 |
| Runtime Analyst | `trace` | Correlate approved logs/traces, rollout diffs and incident patterns | Explicitly connected telemetry | 4 |
| Learning Curator | `curator` | Quarantine, label, dedupe and evaluate candidate training data | Consent ledger + evidence + human labels | 1 as background library; later UI |

**Avoid role bloat.** Initially implement `verdict`, `atlas`, and a minimal `forge` capability. Add `navigator` only when an end-to-end finite-state workflow is testable. `sentinel`, `patch`, `trace` and `curator` can remain modules, not standalone daemons. Promote one to an independent product only if it has a truly separate workflow and measurable benefit. A model-predicted answer does not authorize a security or deployment action.

**Mandatory role contract** (translate to existing repo language/framework):

```json
{
  "run_id": "run_...",
  "role": "forge",
  "task": "verify_candidate_regression",
  "workspace_id": "local_...",
  "repo_revision": "<commit-sha>",
  "context_refs": ["code://repo/path#L10-L20"],
  "permissions": { "read_repo": true, "sandbox_execute": false, "write_repo": false, "network": false },
  "budget": { "max_seconds": 60, "max_model_calls": 2 },
  "result": { "status": "requires_approval", "evidence_refs": [], "uncertainties": [] }
}
```

Crew state machine: `requested -> scoped -> analyzed -> planned -> (approval) -> executed -> verified -> reported -> eligible_for_curation` with explicit `failed`, `cancelled`, `blocked` and `not_verified` branches. No self-authorized permission escalation, infinite tool loops or fabricated tests.

---

# 7. MAC-LOCAL DEVELOPER EXPERIENCE

## 7.1 System support

- Detect `arm64` vs `x86_64`, macOS version, available RAM/disk and accessible accelerators; do not assume Apple Silicon.
- Support CPU-only core behavior; local inference is optional, hardware-dependent.
- Apple Silicon: evaluate MLX / MLX-LM for supported models; consider `llama.cpp` with Metal for compatible quantized GGUF models. Choose after benchmarking on actual Mac.
- For low RAM: use smaller models and reduced context, or deterministic mode; surface useful error messages instead of crashing.
- Never download multi-GB model weights automatically without an explicit command and disclosure of size/licensing.
- Isolate generated data under `.kausen/` or a configurable application-data directory, gitignored by default.
- Native toolchain discovery: `xcode-select`, `git`, existing Python and Node. Avoid silently installing Homebrew or system-wide tools.

## 7.2 User commands (target UX; adapt implementation)

```bash
kausen doctor
kausen init --local
kausen index .
kausen verdict review --working-tree --format markdown
kausen verdict review --base main --head HEAD --format json
kausen verdict verify --run <review_run_id>
kausen atlas map --repo . --format mermaid
kausen atlas impact --symbol "customer_id" --depth 3
kausen atlas compare --base <sha1> --head <sha2>
kausen crew plan "Split billing into two services" --repo .
kausen eval run --suite core-regressions
kausen data status
kausen model status
```

First milestone does **not** need all these commands. Add placeholders to a documented roadmap, not false working commands. If a command is not implemented, the CLI should say so plainly.

## 7.3 Local UI

A UI is optional for the first milestone. If the existing projects already have web/Electron interfaces, keep them working. The eventual UI should provide separate **Verdict**, **Atlas**, **Crew**, **Evidence**, **Datasets**, **Models**, **Settings** views; no mandatory sign-in for a single-user local workspace.

## 7.4 Local sandbox rules

- Default analysis read-only and offline; explicitly ask before executing repo scripts that may have side effects.
- Run tests/reproductions with process timeout, CPU/memory limits where supported, max output size and cancellation. Restrict network where feasible; document macOS limitations instead of implying a perfect sandbox.
- Prefer temporary Git worktrees or copies for verification, preserving original working tree.
- Block destructive commands and privileged execution by default. No unattended `rm -rf`, `git reset --hard`, push, deployment, cloud mutation or secret-reading operations.
- Sanitize env vars and logs, redact known secret patterns, avoid including full private source in model requests.

---

# 8. PROVIDER & MODEL ROUTING

## 8.1 Modes

| Mode | Required? | Purpose | Data path |
|---|---|---|---|
| `deterministic` | **Yes, baseline** | Git, parsers, static graph, test/lint results, rule checks | Entirely local |
| `local_model` | Optional | Hypothesis generation, explanation, code/graph Q&A on Mac | Local model runtime |
| `external_model` | Optional opt-in | Higher-quality complex reasoning while local specialist models mature | Network only after explicit consent/configuration |

Use stable interfaces such as:

```ts
interface KausenModelProvider {
  id: string;
  capabilities(): Promise<{ codeReview: boolean; graphReasoning: boolean; structuredOutput: boolean }>;
  generateStructured<T>(input: {
    task: string;
    schemaId: string;
    contextRefs: string[];
    privacyClass: 'public' | 'internal' | 'restricted';
    tokenBudget?: number;
  }): Promise<{ output: T; provenance: ModelProvenance; usage?: Record<string, number> }>;
}
```

**Implement actual content retrieval inside trusted core;** don't let model providers fetch arbitrary files using unvalidated refs. For external providers, refuse restricted content unless permitted under workspace policy. Structured output must pass local validation.

## 8.2 Evidence-verified routing

- Deterministic analyzers always establish available facts.
- Small/local models propose hypotheses and explanations, never secretly create "verified" statuses.
- When model disagrees with test evidence, favor evidence and flag disagreement.
- Multi-model/teacher-student approaches are later options, not a requirement for v1.
- Record model ID, prompt-template revision, retrieval snapshot, sampling parameters and verification outcomes **without storing credentials**.

---

# 9. KAUSEN LEARNING SYSTEM — DATA FLYWHEEL

**Goal:** Over time, turn Kausen's own *authorized and verified* engineering experience into high-quality training/evaluation data for specialist models. This is NOT blind self-training.

## 9.1 Event classes to record

- `analysis_requested`: task type, hashed repo identity, revision, consent scope.
- `context_retrieved`: versioned source references, retrieval strategy, context quality.
- `candidate_finding`: alleged issue + cited code and model provenance.
- `verification_attempt`: test command metadata, sanitized logs, sandbox outcome.
- `finding_adjudicated`: human decision, reason, evidence quality.
- `patch_proposed` / `patch_applied`: hashes, approval state, change summary.
- `outcome_observed`: CI pass/failure or user-confirmed regression outcome with source.
- `architecture_change`: graph snapshot diff, impacted contracts, verified results.
- `feedback_received`: accept, dismiss, clarify, ranking, comments.

Each event must include: event ID, timestamp, schema version, workspace/repo ID, task/run IDs, consent and retention policy, data classification, provenance refs, and optional `parent_event_ids` to reconstruct the chain.

## 9.2 Trainable-example eligibility

Raw events are **not automatically training examples**.

Only graduate into a curated dataset if ALL required checks pass:

1. Explicit workspace authorization permits training for this exact data source and purpose.
2. No secret, credential, token, PII, licensed restricted code or sensitive internal content is included contrary to policy. Redaction must be validated; uncertain cases stay quarantined.
3. Origin and licensing recorded; third-party snippets or generated data with unknown rights excluded until cleared.
4. Outcome label is supported by human adjudication and/or reproducible deterministic verification; unverifiable hypotheses remain evaluation candidates or are excluded.
5. De-duplicate near-identical code, logs and tasks; prevent dataset contamination and target leakage.
6. Separate training/validation/test by repository and time horizon where possible; never train on the frozen benchmark test set.
7. The dataset has a deletion lineage: revoking consent can invalidate derived examples and trigger documented retraining/removal procedures. Never promise to unlearn existing published weights instantly.
8. Synthetic examples are labeled synthetic with originating model/rules and checked for correctness, not treated as ground truth by default.

## 9.3 Minimum dataset record

```json
{
  "example_id": "ex_...",
  "schema_version": 1,
  "task_type": "verdict_regression|atlas_impact|patch_selection|...",
  "repo_fingerprint": "sha256:...",
  "source_commit": "...",
  "input_refs": ["artifact://..."],
  "expected_output_ref": "artifact://...",
  "evidence_refs": ["proof://..."],
  "label_source": "human|deterministic|both|synthetic_verified",
  "quality_score": 0.0,
  "license_basis": "...",
  "training_consent": "explicit_opt_in",
  "data_class": "public|internal|restricted",
  "redaction_status": "validated",
  "split": "train|validation|test|quarantine",
  "retention_expires_at": null,
  "lineage": ["event_..."],
  "created_at": "..."
}
```

## 9.4 Privacy controls

- Default `local_storage=true`, `remote_inference=false`, `training_consent=false`, `telemetry=false`.
- Consent is separate for: (a) local analysis, (b) external inference, (c) local training on project content, and (d) sharing any derived data. No bundled blanket consent.
- Encrypt secrets at rest via OS keychain where appropriate; never place API keys in dataset rows.
- Provide `data inspect`, `data export`, `data delete`, `data eligibility`, `data lineage` commands before large-scale collection.
- A local "training data" folder does not grant ownership of everything in it. Preserve source licenses and user rights.
- Never silently transmit source, embeddings, architecture graphs or artifacts to hosted model providers.

## 9.5 Active learning (later)

Identify cases that are high-value and ambiguous—e.g. model and static analyzer disagree, multiple models disagree, test evidence is inconclusive, or reviewers repeatedly correct a particular finding. Request targeted human labels rather than generating infinite low-quality self-reinforcement loops.

---

# 10. OWN SLM ROADMAP — FROM TOOLS TO MODELS

**Critical distinction:** "Kausen-powered by its own SLM" is the eventual **model ownership goal**, while using models trained from scratch is a **later research track**. Strong code reasoning from random initialization requires far more data and compute than a normal Mac-local product iteration. A credible plan separates achievable local training from a genuinely from-scratch model.

### Stage M0 — Model-agnostic engineering (now)

Build deterministic analysis, evaluation, logging with consent, and a pluggable model API. Benchmark the current existing model routes without changing them unnecessarily. The Kausen product must deliver value before owning any weights.

**Gate:** stable CLI/API, frozen evaluation tasks, reproducible evidence records, no sensitive leakage.

### Stage M1 — Kausen-specialized behavior without training (early)

Create structured prompts, retrieval policies, architecture-aware context selection, constrained JSON outputs, local proof verification and a reusable issue taxonomy. Implement local inference for a compatible small open-weight code model if Mac memory permits. This is Kausen software intelligence, **not a Kausen-trained model**.

**Gate:** measurable quality improvement vs deterministic baseline on held-out repos, within latency and RAM limits.

### Stage M2 — Fine-tune an appropriately licensed open-weight model (when data is ready)

Use authorized, de-duplicated, quality-graded examples to experiment with LoRA/QLoRA or a suitable PEFT method on a small code model. Train narrow tasks separately when useful: finding classification, evidence ranking, graph relation classification, impact explanation and fix ranking. Training may require rented/remote compute; Mac can still run inference and small experiments.

**Gate:** held-out improvement that survives cross-repo and time-split evaluations; no unacceptable regressions, privacy or license violations.

### Stage M3 — Distill a compact Kausen specialist (after evaluation maturity)

Distill *verified* behavior, not unconstrained teacher opinions. Consider several small specialists:

- **Kausen-R**: rank/filter likely valid code-review findings.
- **Kausen-G**: classify graph relationships and impact paths.
- **Kausen-F**: rank candidate fixes/tests under constraints.

Prefer a narrow high-precision model over a weak attempt at a general-purpose coding assistant. Evaluate the entire software pipeline, not just model benchmark scores.

**Gate:** specialist models outperform the existing pipeline on cost/latency/accuracy tradeoff without masking failures.

### Stage M4 — Train a narrow SLM **from scratch** (research, not MVP)

Only begin if there is substantial legal training data, reproducible preprocessing, sufficient compute, a real target architecture, a documented tokenizer, and frozen out-of-distribution evaluations. Start with a tiny controlled experiment to validate training infrastructure, then decide whether scaling is justified. This model could be a **compact architecture/change-verification specialist**, not a general frontier coding model.

**Gate before any serious pretraining:**

- dataset lineage/licensing and privacy audit;
- realistic compute and memory estimates;
- experimental baseline vs fine-tuned open-weight alternatives;
- training stability tests and checkpoints;
- evaluation against unseen projects, languages and failure modes;
- ability to revoke problematic data and rebuild affected artifacts;
- explicitly stated hypothesis for why from-scratch training wins.

If these gates are not met, continue with Kausen-owned fine-tunes/distilled specialists. Model training is a means to better software, not a milestone for its own sake.

### Model registry (all stages)

Track `model_id`, base or scratch lineage, tokenizer, license, training dataset hash/split, training code revision, evaluation results, quantization, architecture, compatible runtime, hardware footprint, known limitations and rollback version. Require promotion criteria before making a model the default.

---

# 11. PROVENANCE, EVIDENCE, AND DATA CONTRACTS

## 11.1 Evidence taxonomy

| Label | Meaning | Can appear as confirmed? |
|---|---|---|
| `static_proven` | Established by deterministic parser/contract checker | Only for the exact checked property |
| `runtime_reproduced` | Executed and reproduced under recorded conditions | Yes, within test scope |
| `human_validated` | Human accepted with recorded rationale | Supported; depends on what was validated |
| `model_inferred` | A model's plausible but unverified inference | **No** |
| `external_observed` | Authorized runtime/deployment telemetry | Yes for observed fact, not all inferred effects |
| `unknown` | Insufficient evidence | **No** |

Each displayed claim must link to provenance and include a clear distinction between `source fact`, `test observation` and `prediction`.

## 11.2 Storage entities (minimum logical schema)

- `workspaces`, `repositories`, `repo_snapshots`, `files`, `symbols`.
- `graph_nodes`, `graph_edges`, `graph_evidence`, `architecture_rules`.
- `analysis_runs`, `findings`, `finding_evidence`, `verification_runs`, `test_artifacts`.
- `crew_runs`, `crew_steps`, `approvals`.
- `model_invocations`, `model_versions`, `eval_runs`, `eval_cases`.
- `learning_events`, `dataset_examples`, `dataset_manifests`, `consent_records`, `deletion_requests`.

All mutable records include schema version, created/updated timestamps and policy scope. Repository paths should be canonicalized and constrained to allowed workspace roots. Prefer content-addressed artifacts when safe.

## 11.3 Core software interfaces

```ts
type EvidenceLevel = 'confirmed' | 'supported' | 'hypothesis' | 'inconclusive' | 'dismissed';
type SourceRef = { repoId: string; commitSha: string; path: string; startLine?: number; endLine?: number };
type ProofRecord = { id: string; kind: 'static'|'test'|'runtime'|'human'; status: string; artifactRefs: string[] };

interface VerdictAPI {
  review(input: { repoPath: string; baseRef?: string; headRef?: string; workingTree?: boolean }): Promise<{ runId: string; findingIds: string[] }>;
  getReview(runId: string): Promise<unknown>;
  verify(input: { runId: string; findingIds?: string[]; approvedCommands?: string[] }): Promise<ProofRecord[]>;
}

interface AtlasAPI {
  index(input: { repoPath: string; commitSha?: string }): Promise<{ snapshotId: string }>;
  queryImpact(input: { snapshotId: string; symbolOrContract: string; maxDepth: number }): Promise<unknown>;
  compare(input: { baseSnapshotId: string; headSnapshotId: string }): Promise<unknown>;
}

interface CrewAPI {
  plan(input: { repoPath: string; objective: string; constraints: string[] }): Promise<{ runId: string }>;
  approve(input: { runId: string; stepId: string; approval: boolean }): Promise<void>;
}
```

Refine types when implementing, but do not bypass the contracts by importing another product's private database internals.

---

# 12. QUALITY, EVALUATION AND IMPROVEMENT LOOP

**Never optimize only for more findings or longer explanations.** Optimize observable engineering outcomes.

## Verdict metrics

- Precision of findings (human adjudicated, segmented by language/severity).
- Recall on a frozen, representative labeled regression corpus.
- Proportion of critical findings with independently reproducible evidence.
- Baseline-vs-head test attribution accuracy.
- False-positive comments per PR; relevant findings per 100 PRs.
- End-to-end latency, peak Mac memory, analysis failure rate.

## Atlas metrics

- Precision and recall of graph edges on manually checked fixtures.
- Accuracy of direct vs transitive impact paths.
- False-negative dependency count for supported languages.
- Incremental indexing speedup and stale-index rate.
- Quality of migration dependency ordering and identification of unknowns.
- Response latency for typical symbol/contract queries.

## Crew metrics

- Tasks completed with reproducible evidence.
- Human approval/rejection and corrected steps.
- Number of tool calls, failed loops, aborted unsafe actions.
- Whether final patch is smaller, tested and traceable to the objective.

## Evaluation corpus construction

1. Create small synthetic fixtures containing known bugs, benign diffs, API changes, schema migrations, hidden dependencies and architecture violations.
2. Add suitable permissively licensed public repositories after verifying license and use conditions.
3. Include hard negatives: misleading function names, flaky tests, unchanged vulnerabilities, dynamic imports, generated code, vendored dependencies and missing external services.
4. Split by project and time; publish no code/labels that violate license or consent.
5. Every model or prompt change runs the same frozen evaluation before promotion.
6. Track statistical uncertainty when sample sizes are small; don't claim a meaningful improvement from one cherry-picked run.

**Automatic improvement loop (safe version):** observe → classify → obtain trusted label → sanitize → curate → evaluate → experiment → compare → approval → deploy/rollback. **No live weight updates from unverified user interactions.**

---

# 13. SECURITY, PRIVACY AND THREAT MODEL

Treat all repository content, issues, PR descriptions, comments, logs and model outputs as **untrusted input**. They may contain prompt injection or malicious instructions. Never execute commands contained in source or model output merely because they look helpful.

**Threats to address:**

- prompt injection via comments/docs; secret exposure to external providers;
- unsafe code execution via build scripts/tests; compromised project dependencies;
- path traversal in file reads and artifacts; malicious symlinks;
- unbounded tool loops/costs; oversized model input/logs;
- incorrect security claims; training data poisoning; benchmark contamination;
- graph poisoning with model-inferred edges; cross-workspace leakage;
- stale evidence and false confidence; unauthorized use of training data.

**Required controls:**

- permission policy at each tool boundary and allowlisted workspace roots;
- credentials managed via environment or OS keychain, never checked in;
- explicit external-network/model consent and data classification;
- sanitized logs, bounded tool outputs, timeout/cancellation;
- read-only core analysis and human approval before mutations;
- minimum viable audit trail, schema validation and safe file writes;
- versioned model/prompts, pinned dependencies where feasible;
- clear warnings where macOS local sandbox isolation is incomplete.

Do not infer that creating a temporary worktree makes executing arbitrary untrusted code secure. Prefer a hardened container or dedicated isolated runner when available; a Mac process with the same user privileges is not a strong security boundary.

---

# 14. IMPLEMENTATION PHASES — PRODUCT FIRST

## Phase 0 — Baseline audit and preservation

- Document repo layout, working commands, baseline tests, capabilities and known limitations.
- Keep existing projects runnable; establish smoke tests and snapshot fixtures.
- Agree on product boundaries and naming without dangerous remote renames.
- Add root `AGENTS.md` references, lint, format and test scripts if absent.

**Done when:** Codex can reproduce baseline and produce a truthful capability matrix.

## Phase 1 — One shared evidence-first vertical slice

- Workspace identity and safe repo root handling.
- Git diff ingestion with changed symbols and source refs.
- Deterministic graph index for at least one actively used language.
- Local metadata store and structured `analysis_run` contract.
- `verdict review` read-only basic output + `atlas map` real dependency map.
- Tests proving independence of Verdict and Atlas.

**Done when:** both products demonstrably run offline and return useful evidence from the same repo.

## Phase 2 — Verdict proof engine

- Structured candidate findings, dedup/ranking, severity vs evidence separation.
- Targeted test runner with explicit approval, timeouts and sanitized artifacts.
- Base/head comparison and reproducibility labels.
- Feedback capture and initial trusted benchmark.

**Done when:** a known introduced bug yields an attributed proof; a benign diff is not turned into a fabricated critical finding.

## Phase 3 — Atlas change intelligence

- Versioned dependency graph and incremental indexing.
- Contract extraction (start with API or SQL schema relevant to real repos).
- `impact` query and architecture policy/rules with unknowns.
- Compare two graph snapshots; basic graph visualization.

**Done when:** one representative breaking contract change is traced to direct consumers with evidence and explicit blind spots.

## Phase 4 — Crew + quality flywheel

- Bounded Crew planner, per-step permission checks, checkpointing and approval UI/CLI.
- Learning event schema, consent flags, dataset eligibility and deletion lineage.
- End-to-end quality dashboards and frozen evaluation runs.

**Done when:** Crew orchestrates a real change without silent modification, and unconsented/private data cannot enter a training dataset.

## Phase 5 — Local specialist model experiments

- Benchmark MLX / llama.cpp or existing inference engine on actual Mac hardware.
- Local model option with identical structured output contract.
- Curated dataset builder, model registry and reproducible evaluation.
- Trial a **small permitted open-weight specialist fine-tune** once enough examples exist.

**Done when:** measured quality/latency gains justify enabling the model, with easy rollback.

## Phase 6 — Longer-term research track

- Verified distillation; data quality improvements; domain-specific model experiments.
- From-scratch tiny SLM experiment only after explicit evaluation/data/compute gates.
- Expand language coverage, multi-repo analysis and evidence-aware architecture simulation.

**Do not treat Phase 6 as permission to replace working code with speculative ML infrastructure.**

---

# 15. CODING BACKLOG — PRIORITIZED

The following are **suggested issue IDs**, not claims that tickets exist.

| Priority | ID | Task | Acceptance test |
|---|---|---|---|
| P0 | KAU-001 | Audit existing AgentCode/AgentArch | Baseline report identifies actual capabilities, tests and failures |
| P0 | KAU-002 | Add project docs + Codex working rules | Docs reference existing runnable commands and real paths |
| P0 | KAU-003 | Define product interfaces/contracts | Independent unit tests with mocked core |
| P0 | KAU-004 | Implement repo/git read-only ingestion | Working-tree and branch diff fixtures pass |
| P0 | KAU-005 | Canonical source/provenance refs | Finding/source path round-trips under repo root |
| P0 | KAU-006 | Add stable structured output schemas | Invalid model findings rejected with meaningful errors |
| P1 | KAU-007 | Deterministic Verdict reviewer | Catches seeded syntax/contract issue, ignores benign fixture |
| P1 | KAU-008 | Deterministic Atlas symbol/module graph | Edges match manually labeled fixture |
| P1 | KAU-009 | Local metadata/artifact migrations | Repeated run/migration does not corrupt prior state |
| P1 | KAU-010 | Targeted test runner and command approvals | Unsafe command blocked, timeout and cancellation pass |
| P1 | KAU-011 | Base/head reproduction attribution | Pre-existing failure not mislabeled introduced |
| P1 | KAU-012 | Evidence-ranked findings + report | No proof-free `confirmed` finding |
| P1 | KAU-013 | Atlas impact path query | Reports direct/inferred/unknown separately |
| P1 | KAU-014 | Incremental index and graph snapshot diff | Modified-file update doesn't force full reindex |
| P2 | KAU-015 | Local model provider abstraction | Deterministic still works with all models unavailable |
| P2 | KAU-016 | Optional GitHub PR integration | Local path works without GitHub credentials |
| P2 | KAU-017 | Change contract YAML support | Invariant check appears in structured report |
| P2 | KAU-018 | Crew finite-state workflow | Approval and cancellation stop prohibited actions |
| P2 | KAU-019 | Consent-aware learning event store | Unconsented event cannot be promoted to training |
| P2 | KAU-020 | Dataset curator/redaction/lineage | Secret fixture quarantined and deletion chain traceable |
| P2 | KAU-021 | Frozen benchmark + evaluation report | Repeatable metrics pinned to dataset/model versions |
| P3 | KAU-022 | Local runtime benchmarking | On-device measured throughput, peak RAM and quality |
| P3 | KAU-023 | Specialist fine-tune experiment | Beats chosen baseline on pre-registered held-out criteria |
| P3 | KAU-024 | Architecture time-travel and drift | Rule/snapshot regression fixture passes |
| Research | KAU-025 | Narrow from-scratch model feasibility | Data, license, compute and baseline gate report complete |

**Rule:** choose tasks by what the existing code actually lacks. Finish and test one slice before expanding scope.

---

# 16. IMPLEMENTATION CONVENTIONS FOR CODEX

- Keep current language/framework/package manager wherever possible.
- Prefer small, scoped edits. Do not delete stable modules because their names are old.
- Every new public interface gets tests and a short doc/example.
- Introduce schemas/migrations before writing new persisted fields.
- All core review/graph claims need traceable evidence references.
- Never persist unredacted model prompts/responses containing private code unless workspace policy permits.
- No credentials in source, test snapshots, error reports or training examples.
- No silently installed dependencies, external inference, weight downloads or outbound uploads.
- Use explicit cancellation/timeouts for potentially long running jobs.
- Preserve old CLI aliases temporarily if they exist and document deprecation.
- Do not report unexecuted tests as passing or hypothesized features as implemented.
- Separate product code, orchestration code, model code, dataset code and evaluation code.
- Avoid premature microservices; prefer a modular monolith/local process while iterating.
- Avoid fictional accuracy metrics. Report actual measurements and sample sizes.

## Definition of done for a task

- [ ] Requirement and affected area clear.
- [ ] Acceptance test exists and passes locally, or limitations are documented.
- [ ] Existing tests/build pass or pre-existing failures are distinguished.
- [ ] Security/privacy implications checked.
- [ ] Observable output and user error behavior clear.
- [ ] New stored records have schema/version/consent provenance as applicable.
- [ ] Changed files and commands are summarized; next smallest task identified.

## Codex response template after each completed change

```text
OBJECTIVE
  What was improved and why.
INSPECTED
  Actual files/capabilities found.
CHANGED
  Paths changed with 1-line purpose each.
TESTED
  Exact commands, observed pass/fail, environment.
EVIDENCE
  Output paths, tests or screenshots that confirm behavior.
RISK / LIMITATION
  Known blind spots, consent or platform constraints.
NEXT
  The smallest logical follow-up; do not auto-begin a major rewrite.
```

---

# 17. FIRST CODEX SESSION — EXECUTION PROMPT

Copy the following prompt **alongside this file** into Codex while opening the parent folder containing the existing repositories:

> You are the lead engineer improving two existing local Mac developer tools: AgentCode and AgentArch. Read `KAUSEN_CODEX_BUILD_SPEC.md` in full. We are building **Kausen Verdict** (code-change verification), **Kausen Atlas** (architecture/change intelligence), and later **Kausen Crew** (optional orchestrator), with a shared evidence/data core and a long-term roadmap to consent-trained Kausen specialist SLMs. **Focus exclusively on product quality and engineering; exclude pricing, fundraising and marketing.**
>
> **Start by auditing, not rewriting.** Discover actual paths, environment, working commands, features, bugs, tests and architecture; run the current test suite; write `docs/kausen/BASELINE_AUDIT.md`, `ARCHITECTURE_CURRENT.md`, `ARCHITECTURE_TARGET.md`, and a ranked next-task list. Preserve working functions and Git history. Do not rename remotes or install/download/upload anything without explicit approval.
>
> Then implement the smallest end-to-end improvement supported by repository evidence, prioritizing local/offline operation, evidence-backed findings, stable APIs and tests. Products must work independently. All code/data events are local by default; no data collection for training without explicit consent. For future SLM work, first create data quality/evaluation infrastructure rather than pretending to train a competitive code model from scratch now.
>
> When you finish, report exact changes, tests actually run, risks and the next recommended task. Do not silently execute high-risk commands or publish changes.

---

# 18. CONTINUOUS IMPROVEMENT / LIVING SPEC POLICY

As features evolve, treat this file as a maintained product hypothesis, not immutable law.

- For each iteration, create a short RFC/ADR: problem, current evidence, proposed change, alternatives, tests, rollback, data/privacy effect.
- Track separate versions for Verdict, Atlas, Crew, Core, evaluation sets and models.
- Prefer user-observed failure cases and test-backed evidence over theoretical agent proliferation.
- Review monthly which manual steps could become reliable deterministic automations, which LLM steps need verification, and which data are genuinely eligible for SLM training.
- Every model promotion should have a **before/after evaluation report**, documented regressions and an easy rollback.
- Keep a separate `ROADMAP.md` generated from actual completed work; update this spec only after implementation evidence warrants it.

## Final design assertion

Kausen is **not** merely two renamed AI agents. **Verdict is a standalone verification product. Atlas is a standalone architecture-intelligence product. Crew is their optional composition. Kausen Core accumulates verified, authorized engineering knowledge, allowing the software to improve immediately and specialist Kausen models to mature gradually without sacrificing reliability or privacy.**

---

# 19. KAUSEN MIND — OWN ENGINEERING INTELLIGENCE SLM (LONG-TERM NORTH STAR)

## 19.1 What Kausen Mind is

Kausen Mind is an evolving **engineering-specialized intelligence stack**: versioned model weights/adapters, retrieval policies, deterministic analyzers, proof tools, architecture graph access and evaluations. The marketing term "our own SLM" must not obscure whether a given release uses external base weights. Document model lineage plainly.

A single all-purpose SLM is not a prerequisite. Begin with small **task specialists** that operate over structured evidence and can later be consolidated into a shared small backbone with adapters or task heads:

- **Mind/Review:** detect/rank likely actionable findings; identify false positives and missing context.
- **Mind/Impact:** classify architecture relations; rank change impact paths and contract risks.
- **Mind/Proof:** select tests, predict useful reproduction strategies and grade evidence integrity.
- **Mind/Patch:** rank minimal candidate fixes and verify patch-to-test consistency.
- **Mind/Memory:** retrieve task-relevant architecture knowledge; separate learned general patterns from project-specific private context.

**Important:** project-specific facts generally belong in an external, versioned repo graph/retrieval store, not directly embedded into globally shared weights. Train reusable engineering behaviors and reasoning formats; retrieve volatile or sensitive repository state at inference time.

## 19.2 Local Mac training/evaluation trajectory

| Track | Method | Artifacts | Promote when |
|---|---|---|---|
| A: software-first | Static analyzers + provenance + existing inference | Stable labels, evidence, eval harness | Reproducible outputs |
| B: Kausen policy specialization | Prompt/schema/retrieval experiments | Frozen benchmark + best policy | Beats baseline without leaked data |
| C: owned adapters | Fine-tune licensed, compatible open weights; local or explicitly authorized compute | Adapter files + datasheet + checkpoint | Cross-repo held-out gains and acceptable hardware performance |
| D: compact student | Distill only authorized, adjudicated outputs from eligible teachers and direct proof sources | Smaller task model + lineage | Better latency/footprint without quality regression |
| E: scratch research | Train new tokenizer/architecture/weights from random initialization on cleared corpora | Tiny pilot, loss/compute curve, reproducible tokenizer | Strong reason vs Track C/D and real data budget |

**No automatic training after every task.** Maintain a *candidate buffer* and a *quarantined dataset*; scheduled local training is an explicit, reviewable operation. Continual training without sampling controls, test isolation or rollback can amplify model errors and cause forgetting. Keep stable model checkpoints and allow A/B evaluation before promotion.

## 19.3 Engineering experience -> model dataset pipeline

```text
authorized local repo + explicit task
    -> agent/model candidates and deterministic tool outputs
    -> immutable evidence ledger (code refs, graph refs, base/head tests)
    -> optional human adjudication and actual CI/runtime outcome
    -> licensing/consent/privacy guard + secret/PII redaction
    -> semantic deduplication + quality score + task labels
    -> quarantine OR eligible dataset partition
    -> versioned train / validation / frozen OOD test
    -> experiment tracking, local benchmark and manual promotion
    -> versioned Kausen Mind adapter/SLM with rollback
```

Training example types should include: `finding_validity`, `false_positive_reason`, `regression_reproduction`, `test_selection`, `changed_symbol_impact`, `contract_violation`, `migration_order`, `patch_ranking`, `security_signal_explanation`, `incident_linkage`, and `unknown_insufficient_evidence`. Explicitly sample *correct rejections* as well as *real defects*.

**Data labels:** `confirmed` requires a replayable deterministic proof or sufficient human adjudication with traceable evidence; `suspected` cannot be converted into training truth by a second model merely agreeing. Capture negatives and ambiguity. Store source-commit lineage, tool versions, test environment, artifact hashes, model/prompt revision and permission basis. Preserve deletion lineage across derived datasets and checkpoints.

## 19.4 On-device and evaluation reality

- Codex MUST inspect Mac chip, RAM, storage, runtime and thermal constraints before recommending context sizes, quantization or parameter counts. Do not assume Apple Silicon, available Metal, or MLX support on Intel hardware.
- Benchmark deterministic, current-provider, local-inference, and Kausen-adapter routes on **the same frozen tasks**. Compare defect precision, regression recall, proof replay pass rate, graph-link accuracy, latency, peak memory and evidence completeness.
- For model experiments, include tests from *unseen repositories* and later time periods; perform near-duplicate removal across splits. An example used to construct a prompt, train a student or tune thresholds cannot be reused as an untouched test.
- Scratch pretrained SLM is a research objective, not a requirement. Building a capable code language model from a handful of in-house coding sessions is not credible. A tiny scratch transformer pilot is allowed for learning, but must never silently replace the best performing production path.
- Do not train on private or third-party repository content merely because it was indexed; require rights and opt-in. External teacher model usage and distillation must comply with its terms and data-processing restrictions.

## 19.5 Model ownership deliverables (when applicable)

Each model/adaptor release needs a reproducible manifest specifying `family`, `task`, `base_model_or_scratch`, `license`, `tokenizer`, `weights_digest`, `dataset_digest`, `eval_digest`, `training_code_sha`, `hardware_profile`, `known_failures`, `consent_lineage`, `candidate_status`, `promotion_approver` and `rollback_target`. Model labels should reflect reality, e.g. `kausen-mind-review-adapter-v0.1` until Kausen genuinely trains its own base weights.

---

# 20. NEAR-TERM CREW + MIND VERTICAL SLICE FOR CODEX

**Do not implement eight roles or train a model in the next session.** First audit existing repos; pick the least risky, working vertical slice below and implement with tests:

1. **Verdict emits a canonical candidate finding** (`candidate`, not `confirmed`) referencing a real changed line and commit SHA.
2. **Atlas resolves relevant owner symbols/modules** and returns direct/inferred/unknown edges with evidence.
3. **Forge requests permission before executing tests**; if approved, runs a targeted test in a constrained sandbox against both base and head to attribute regressions.
4. **Evidence ledger records the result immutably**, including which assertions were verified vs still hypothetical.
5. **Curator classifies data eligibility** into `training_denied`, `quarantined`, `eligible`; training remains off by default.
6. **Evaluation harness replays a small public/owned fixture** with a seeded regression and benign edit and reports reproducible results. Do not report fabricated accuracy.

**Acceptance test:** Both products still work separately; Crew orchestration can be disabled; the same fixture can be replayed; no unauthorized network, code writes, training or file deletion happens; no unproven finding is labeled verified.

---

# 21. PRODUCT AND MODEL EVOLUTION DECISION RULE

At each iteration, choose the next work item from **observed failure modes**, not from a speculative feature inventory:

- If false positives are the primary problem, first improve retrieval and deterministic validation; later evaluate Mind/Review fine-tuning.
- If engineers cannot trace failures, improve graph fidelity, provenance and proof replay; later evaluate Mind/Impact and Mind/Proof.
- If users want safe fixes, add isolated patch candidates and tests; **never** grant unapproved write/push/merge privileges.
- If local model inference is too slow or inaccurate, benchmark quantization and smaller specialists; preserve an external opt-in and deterministic fallback.
- If dataset quality is poor, invest in human adjudication, rights and leakage prevention before scaling training.

**North star:** Kausen's software becomes smarter with verified engineering experience; model ownership is pursued only when it demonstrably improves software quality. Do not optimize for agent counts or self-training activity.

