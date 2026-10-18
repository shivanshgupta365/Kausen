# Kausen

**Company:** Kausen  
**Team:** Kausen Crew

Kausen builds local-first engineering intelligence. Kausen Crew is its optional coordinated workflow; Verdict and Atlas remain independently usable products.

## Executable products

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

The automated path is **collection → 36-hour hold → current consent and claim checks → privacy scan → deduplicated dataset → local QLoRA candidate → held-out loss evaluation**. The owner re-enabled saved local capture and training on 18 October 2026; the original deadlines and claims remain in force. Current counts and trainer status are in the local `.kausen-local/learning/automation-status.json`. The explicit evidence-review command above does not use that training pipeline.

All implementation is under `plugins/kausen-codex/`; private runtime, model, data, logs and adapters are under `.kausen-local/`, excluded from Git. `~/.kausen` points there for compatibility. The configured local base is Qwen2.5-Coder-0.5B-Instruct in 4-bit MLX form. Training is bounded to 30 iterations per candidate with a 24-hour cooldown and no automatic adapter promotion. Candidate evaluation measures language-model loss, not coding ability.

Evidence-backed accepted/rejected outcomes also update an advisory sample-mean bandit. This is workflow feedback learning, not LLM reinforcement learning. It has no useful learned preference until explicit outcomes exist. Codex's own weights are unchanged. Autonomous software patching and engineering benchmark promotion remain future work.

See [local learning delivery and actual verification](docs/kausen/LOCAL_LEARNING_DELIVERY.md), [plugin operation](plugins/kausen-codex/README.md), and [the broader target design](docs/kausen/AUTONOMOUS_FLYWHEEL.md). Filtering is heuristic; supported text/code, size bounds and excluded data are documented there.

The initial parser covers tracked TypeScript and JavaScript files, direct static imports, exported declarations, and module edges for re-exports, dynamic imports, and CommonJS requires. External packages, aliases, and unresolved paths appear as unknown when detected. Re-export chains and non-static relationships are not followed by Verdict. Working-tree diffs for Verdict, runtime verification, and other languages are not implemented yet. See [the baseline audit](docs/kausen/BASELINE_AUDIT.md) and [the target architecture](docs/kausen/ARCHITECTURE_TARGET.md) for current capabilities and limits.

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

Suggested short description: **Private home for Kausen Crew review agents, architecture briefs, code review guidance, and audit reports.**
