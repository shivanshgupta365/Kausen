# Kausen

![Kausen — Local-first engineering intelligence](assets/brand/kausen-banner.png)

**Company:** Kausen  
**Team:** Kausen Crew

**Training rule for every chat and pipeline: minimum 36-hour quarantine.** Read [the workspace quarantine policy](docs/kausen/TRAINING_QUARANTINE_POLICY.md) before learning work. Expiry alone does not authorize training; current consent, rights, privacy, claims, lineage and pauses still apply.

Kausen builds local-first engineering intelligence. Kausen Crew is its optional coordinated workflow; Verdict and Atlas remain independently usable products.

**Kausen Sonar:** the current voice diagnostics engine, CLI/MCP plugin, Node
capture adapters, contracts, tests and research results are also published in
the dedicated public [Kausen-Sonar repository](https://github.com/shivanshgupta365/Kausen-Sonar).
That self-contained package includes the shared quarantine policy and a setup
guide. The older standalone Sonar 0.1.1 history remains separate on
[`codex/sonar-standalone-recovered`](https://github.com/shivanshgupta365/Kausen/tree/codex/sonar-standalone-recovered).

The local Codex plugin is `kausen-crew@personal`, sourced from `plugins/kausen-crew/`. The earlier `kausen-codex` name is retained only in historical records and a temporary path compatibility link. See [the plugin rename record](docs/kausen/PLUGIN_RENAME_2026-11-11.md).

## Kausen Mind: a model built from scratch

**Kausen Mind** is the programmable mind model under development. A separate local runtime will host it for Crew and Sonar tasks. This repository documents and implements its first small, local research experiment: a **10.94-million-parameter decoder-only Transformer initialized from random weights** and trained on this Mac with Apple's MLX framework. It uses a byte-level tokenizer implemented for this model. The run used no Qwen or other pretrained weights, no downloaded model, no pretrained tokenizer, and no hosted inference or training service.

The goal is to learn how to build and evaluate a narrowly scoped Kausen model with transparent data lineage, local control, and measurable gates. A small model is useful as a systems and data-pipeline experiment: it lets Kausen test random initialization, tokenization, training, checkpointing, and held-out evaluation on available Mac hardware before considering larger research budgets. It is **not** evidence that a small model can match established coding assistants.

The current run completed **6,200 cumulative optimizer steps** on a curated local dataset (2,081 training, 209 validation, and 683 test records). Validation next-byte loss decreased from 5.779 to 2.529; test loss was 2.750. These are language-modeling measurements, not coding-accuracy scores. Generated code was repetitive, so this checkpoint is an experimental candidate and is not suitable for release or production use.

The latest follow-up experiment uses **11.53 million parameters**, a BPE vocabulary learned from the training split, and a masked code-completion format. On 390 repository-held-out code records it reached 2.305 nats per target byte and 9.69% next-token accuracy; exact 24-token generation matched 0 of 16 samples. This is a narrow continuation benchmark, not executable task accuracy, and the output is not release-ready.

The intended eventual use is a locally evaluated specialist assistant for bounded engineering tasks, alongside Kausen's deterministic tools and source-backed evidence. Kausen Mind should not replace Verdict or Atlas, make authorization decisions, or be treated as reliable based on training loss alone. Before any release, it needs more complete training, executable repository-separated coding benchmarks, comparisons with deterministic baselines, and stronger memorization and safety checks.

Training code and the reproducible run summary are versioned here. The source corpus, lineage records, logs, and model checkpoints remain in the local-only `.kausen-local/` directory and are excluded from Git; this repository does not contain or upload those private artifacts. Training is explicitly invoked and is not automatically started by collection. See [Kausen Mind scratch training](docs/kausen/MIND_SCRATCH_TRAINING.md) for commands, measurements, data controls, and quality gates.

The [research results ledger](docs/kausen/research/RESULTS_LEDGER.md) records aggregate metrics from two additional completed local runs, with separate dataset cohorts and explicit limitations. See the [publication validation record](docs/kausen/research/PUBLICATION_VALIDATION_2026-12-23.md) for the checks performed on this source snapshot.

## Executable products

![Concept illustration of interconnected modules and layered engineering knowledge](assets/brand/kausen-concept.png)

*Concept artwork for modular engineering intelligence; not a system diagram.*

This repository now includes the first local product slice for **Kausen Verdict** and **Kausen Atlas**. The older role briefs below remain guidance documents; they are not themselves the product implementations.

### Build and run

Requires Node.js 22 or newer and npm. Install the locked development dependencies and compile:

```sh
npm ci
npm run build
```

Map a committed repository snapshot:

```sh
npm run kausen -- atlas map --repo /path/to/repo --commit HEAD --format json
```

Review two commits for a removed named export that still has a direct named importer:

```sh
npm run kausen -- verdict review --repo /path/to/repo --base main --head HEAD --format text
```

Create a local, source-referenced evidence report with Feed receipts and a Forge test plan:

```sh
npm run kausen -- evidence review --repo /path/to/repo --base BASE_COMMIT --head HEAD --format json
```

This explicit command writes sanitized metadata to `.kausen-local/evidence/receiver.sqlite` through the bundled Python Feed adapter. It does not run repository tests. Forge plans say `needs_approval` when test files are discovered, or `inconclusive` otherwise. No finding is marked as a reproduced defect. Python 3.10+ is required for this command. The [v1.0 consolidated blueprint](docs/blueprints/v1.0/README_START_HERE.md) is the current target specification; the [implementation ledger](docs/kausen/IMPLEMENTATION_LEDGER.md) records what actually works.

Both commands read Git snapshots and parse TypeScript/JavaScript locally. They do not execute project code or call model providers. They append structured run summaries and source references to the local learning ledger, but do not store source text. Verdict reports candidate findings, not confirmed runtime defects.

### Continuous improvement data foundation

Atlas maps and Verdict reviews append structured local run metadata. The personal Codex plugin captures bounded text/code snapshots and tool/file-change metadata under the current owner-enabled policy. The owner attestation remains recorded; the software does not independently verify legal ownership.

The installed Kausen Crew plugin now routes eight local product roles. Run `npm run kausen -- crew run --repo PATH --base REF --head REF --goal "GOAL" --format json` from this project for one report. Individual commands are listed in `npm run kausen -- --help`. Forge plans proof and can execute a narrow local comparison only under a matching saved approval; the plugin's automatic pass never executes project tests. Patch emits unapplied proposals; Sentinel scans added diff lines; Trace requires an explicit four-field local JSONL file; Curator reports Feed eligibility with export disabled. These role outputs are analysis and planning, not deployed fixes.

Run the local Crew contract scorecard with `npm run kausen -- eval crew --format text`. It generates an owned temporary Git fixture and checks all eight members plus Crew coordination. The plugin reruns it once when the compiled Kausen binary changes and warns if a check fails. Passing fixture checks do not establish accuracy on real projects or create training rewards. See [Crew evaluation](docs/kausen/CREW_EVALUATION.md).

The local collection path is **capture → 36-hour hold → current consent and claim checks → privacy scan → deduplicated dataset**. The earlier Qwen QLoRA result is historical and is not Kausen Mind; automatic adapter training is disabled. The separate MLX loop initializes Kausen Mind from random weights, learns its tokenizer from the train split, evaluates code continuation on repository-held-out splits, and saves research candidates locally. See [Kausen Mind scratch training](docs/kausen/MIND_SCRATCH_TRAINING.md).

All implementation is under `plugins/kausen-crew/`; private runtime, model, data, logs and weights are under `.kausen-local/`, excluded from Git. `~/.kausen` points there for compatibility. Both scratch checkpoints have no pretrained base model; the latest learns its BPE tokenizer locally. The byte-model loss and code-continuation metrics do not establish coding ability; sampled generations still fail exact continuation and remain unsuitable for release.

Evidence-backed accepted/rejected outcomes also update an advisory sample-mean bandit. This is workflow feedback learning, not LLM reinforcement learning. It has no useful learned preference until explicit outcomes exist. Codex's own weights are unchanged. Autonomous software patching and engineering benchmark promotion remain future work.

See [local learning delivery and actual verification](docs/kausen/LOCAL_LEARNING_DELIVERY.md), [plugin operation](plugins/kausen-crew/README.md), and [the broader target design](docs/kausen/AUTONOMOUS_FLYWHEEL.md). Filtering is heuristic; supported text/code, size bounds and excluded data are documented there.

The parser covers tracked TypeScript and JavaScript files, direct static imports, exported declarations, and module edges for re-exports, dynamic imports, and CommonJS requires. Committed or working-tree `tsconfig.json`/`jsconfig.json` path aliases resolve when one local target is unambiguous; external packages, inherited/ambiguous aliases, and unresolved paths remain unknown. Re-export chains and non-static relationships are not followed by Verdict. Verdict additionally emits syntactic lifecycle review candidates for caught awaited failures returning success, unawaited durable writes before success, delivery state marked before send/dial/token preparation, awaited writes before dispatch, live claims after token minting, raw failure-status bypasses, status-only live filters, separate admission checks and writes, direct schedule mutation without visible admission, and default call-time reactivation. See [Control Centre regression lessons](docs/kausen/CONTROL_CENTRE_REGRESSIONS.md) for owned positive/negative fixtures and explicit detection gaps. These are review prompts, not runtime findings; cross-file cancellation, provider outcomes, deadlines, and language semantics beyond local syntax need integration evidence. Working-tree diffs for Verdict, runtime verification, and other languages are not implemented yet. See [the baseline audit](docs/kausen/BASELINE_AUDIT.md) and [the target architecture](docs/kausen/ARCHITECTURE_TARGET.md) for current capabilities and limits.

### Local multi-project context

Register only repositories you want Kausen to inspect, then build a local graph index from their working trees:

```sh
npm run kausen -- context add --repo /path/to/project-one
npm run kausen -- context add --repo /path/to/project-two
npm run kausen -- context list
npm run kausen -- context index
npm run kausen -- context search --query Authentication
```

This opt-in index reads tracked and non-ignored untracked TypeScript/JavaScript files, including local edits, from each registered Git repository. It excludes common build/vendor directories, environment files, and common key/credential file names. It stores module names, imports/exports, source paths and line references—not source text—under `~/.kausen/indexes/`. Search returns matching modules and their evidence references across registered roots. No code is executed and no network or model call is made. `context remove --repo PATH` unregisters a repository and deletes its Kausen graph indexes. This is code-structure context, not runtime traces, review feedback, or a training dataset; those need separate, explicit consent and implementation.

### Development checks

```sh
npm run typecheck
npm test
```

The test suite builds the CLI and exercises the Atlas map, a removed-export candidate, source references, benign and empty diffs, JSON output, unknown imports, and invalid Git refs.

It also verifies automatic learning-event recording, default denial, explicit policy fields, evidence-required acceptance, consent revocation, and repository-level deletion. Rights are recorded as user assertions; the implementation does not determine legal ownership or automatically validate a repository's license.

This repository contains the first local CLI implementation, reusable role briefs, and the supplied CuraFamily audit material. **Kausen Atlas** maps repository modules; **Kausen Verdict** reviews a narrow class of changed-code dependency break.

## Review roles

### Kausen Atlas

Atlas builds a whole-product map before reporting architectural risks. It traces identity and household boundaries, voice and phone ingestion, check-ins, alerts, billing, database writes, external providers, and the journey from marketing pages into the product. It compares implementation behavior with product promises and public privacy and terms pages.

Atlas reports findings with severity, exact file and line, failure path, user impact, confidence, and the smallest fix direction. It distinguishes verified source behavior from deployment-dependent conditions and records the branch, commit, and live pages inspected.

### Kausen Verdict

Verdict focuses on the current branch and recent pull requests. It explains the change, then traces changed entry points through callers, API routes, persistence, and UI to identify regressions, security gaps, data loss, broken flows, performance issues, and authorization problems.

Verdict reports trigger, consequence, confidence, exact file and line, and the smallest fix direction. It separates confirmed defects from configuration-dependent risks, de-duplicates findings from other reviewers, and records the reviewed branch, commit, and checks.

## Shared review rules

- Inspect safely and read-only.
- Do not edit reviewed code or invoke state-changing production endpoints.
- Do not expose secret values.
- State evidence and uncertainty clearly; do not turn a source-level risk into an unsupported claim about production.

## Repository contents

- [`agents/Kausen-Atlas.md`](agents/Kausen-Atlas.md): full whole-repository architecture review brief.
- [`agents/Kausen-Verdict.md`](agents/Kausen-Verdict.md): full focused pull request review brief.
- [`audits/CuraFamily-First-Pass-Audit.md`](audits/CuraFamily-First-Pass-Audit.md): supplied code, product, and landing-page audit snapshot.
- [`audits/CuraFamily-Second-Pass-Findings.md`](audits/CuraFamily-Second-Pass-Findings.md): supplied additional, de-duplicated findings.
- [`KAUSEN_CODEX_BUILD_SPEC.md`](KAUSEN_CODEX_BUILD_SPEC.md): supplied living target specification.
- [`docs/kausen/`](docs/kausen/): baseline audit, current and target architecture, and ranked backlog.

## Audit snapshot provenance

The included CuraFamily reports identify the inspected snapshot as `CuraFamily-Health/curafamily`, branch `main`, commit `a3c3360e1d9b24fc1791bf5089f3c661ce5a9e1e`, inspected 13 October 2026. They preserve their original scope and caveats: read-only source review, safe public GET checks, no production mutations, and no tests run. Deployment-specific conditions in the reports were not independently rechecked as part of packaging this repository.

## GitHub repository description

Suggested short description: **Local-first engineering intelligence and Kausen Mind, a from-scratch model research project.**
