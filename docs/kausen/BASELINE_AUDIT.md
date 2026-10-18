# Kausen baseline audit

**18 October 2026 checkpoint:** The historical baseline below is preserved. The current implementation, eight-role inventory, permissions and top ten gaps are recorded in [IMPLEMENTATION_LEDGER.md](IMPLEMENTATION_LEDGER.md). The consolidated ZIP was imported into `docs/blueprints/v1.0/` and `kausen_feed/`; the earlier v0.2/v0.5 files remain historical. The active checkout is still on `main` at `fd2237177ef626aa793bf8cb856aaf38ae066734` with uncommitted changes. No separate AgentCode or AgentArch project source was found in the searched locations. Baseline before this slice: `npm test` 9/9, plugin tests 13/13, bundled Feed tests 9/9, build and typecheck passed. The latest test transcript is below in the new checkpoint section.

### First evidence slice verification transcript

| Command | Observed result |
|---|---|
| `npm test` | Passed 11/11, including the owned removed-export fixture, Atlas provenance, Feed receipt replay, benign diff, invalid ref and synthetic Forge classification |
| `npm run typecheck` | Passed |
| `python3 -m unittest discover -s tests -p 'test_*.py' -v` (cwd `kausen_feed/`) | Passed 12/12, including raw-secret HTTP rejection, conflict rollback and disabled training export |
| `python3 -m unittest discover -s plugins/kausen-codex/tests -p 'test_*.py' -v` | Passed 14/14, including a disabled-hook no-capture fixture |
| `git diff --check` | Passed for tracked changes |

All integration and Feed tests use owned temporary Git repositories, SQLite files, transient loopback servers or mocked remote responses. They do not establish a finding in an external project. Feed's previous approval/export fixture was updated to assert the intentional training gate. See [EVIDENCE_REPORT_EXAMPLE.md](EVIDENCE_REPORT_EXAMPLE.md) for the sample CLI output.

**Audit date:** 14 October 2026  
**Repository:** `shivanshgupta365/Kausen`, local branch `main`, initial commit `fd2237177ef626aa793bf8cb856aaf38ae066734`  
**Basis:** State before importing the v0.2 bundle or adding product code.

## Environment

| Item | Observed |
|---|---|
| OS and architecture | macOS Darwin 24.6.0, arm64 |
| Memory | 8 GiB |
| Xcode developer tools | `/Applications/Xcode.app/Contents/Developer` |
| Node / npm / pnpm | 22.23.1 / 10.9.8 / 9.15.0 |
| Python / Git | 3.11.9 / Apple Git 2.50.1 |
| Git state | Clean `main`; `origin` is the private Kausen GitHub repository |

## Actual repository state

The repository contained `README.md`, two reusable Codex review briefs in `agents/`, and two historical CuraFamily audit reports in `audits/`. There was no AgentCode or AgentArch application source in this checkout. A search of common local project locations and the signed-in GitHub account found no separate AgentCode or AgentArch source repositories. The user chose to build in this docs-only Kausen repository.

There were no package manifests, lockfiles, CLIs, APIs, UIs, databases, model adapters, CI workflows, licenses, build scripts, or tests. No pre-existing test, build, or lint command could be run. The audit reports record behavior in another repository; they are evidence examples, not Kausen features or executable tests.

## Capability inventory before implementation

| Current capability | Path(s) | Works? | Tests? | Defects | Reuse/Refactor/Replace | Proposed owner product |
|---|---|---|---|---|---|---|
| Review role instructions | `agents/Kausen-Verdict.md` | Usable as a prompt | None | No executable reviewer | Reuse as guidance | Verdict |
| Architecture role instructions | `agents/Kausen-Atlas.md` | Usable as a prompt | None | No executable mapper | Reuse as guidance | Atlas |
| Historical review evidence | `audits/*.md` | Readable | None | Snapshot is external and historical | Preserve unchanged | Documentation |
| Local Git intake | None | No | None | Missing | Build narrow first slice | Core |
| Source graph | None | No | None | Missing | Build narrow first slice | Atlas |
| Diff review | None | No | None | Missing | Build narrow first slice | Verdict |
| Verification runner, persistence, models, Crew | None | No | None | Missing | Defer until evidence warrants | Future milestones |

## First milestone and acceptance

Build a local TypeScript CLI that analyzes Git commit snapshots offline. Atlas maps direct TypeScript/JavaScript module imports with source lines and explicit unknowns. Verdict compares two commits and reports a candidate when a removed direct export still has a named importer. Both commands return text or JSON and work independently. An owned generated Git fixture must demonstrate a regression and a benign edit without fabricating confirmed defects.

## Current limits and open questions

- The first slice maps direct static imports, supported re-export edges, and detectable dynamic/CommonJS references; re-export chains are not expanded and Verdict only checks direct static named imports. Path aliases, runtime behavior, and non-JS languages remain unsupported.
- No target customer repository was supplied, so verification uses an owned fixture and this repository. A later integration run should use a user-selected real codebase.
- The bundle describes a target architecture and assumes existing products. Its claims were not treated as evidence of implementation.

## Implementation verification

The first local slice is now implemented in `src/`. It reads only committed snapshots and supports tracked TS/JS-family files, with limits of 5,000 source files and 64 MiB total source per snapshot. TypeScript 5.9.3 and `@types/node` 22.20.5 are pinned in `package-lock.json`; npm initially selected TypeScript 7.0.2, whose API no longer matched the compiler API used by this slice, so the parser dependency was pinned to 5.9.3.

Commands run on macOS arm64 with Node 22.23.1:

| Command | Result |
|---|---|
| `npm run typecheck` | Passed |
| `npm test` | Passed: 6 tests, 0 failures; builds before running tests |
| `git diff --check` | Passed |
| `node dist/src/cli.js --help` | Printed both command forms |

The fixture tests exercised direct `.js`-specifier to `.ts` resolution, default export labeling, explicit unknown external imports, a removed-export candidate, exact base/head source lines and commits, benign and empty diffs, JSON CLI output, and invalid refs. The regression is deliberately reported as a candidate; no runtime or build behavior of arbitrary target projects is claimed.

## Historical collection checkpoint — 17 October 2026 (superseded below)

The personal `kausen-codex` plugin is installed and enabled at version `0.2.0+codex.20261017100658`. Its local Mac discovery, source-quarantine, and user-attested training-consent policies are enabled. The inventory contains 60 Git repository roots beneath the home directory. Discovery recorded paths, HEAD revisions, and root license filenames and reported `contentFilesRead: 0`. Following the user's explicit local collection request, a separate bounded pass copied 14,540 filtered text/code files (123,309,717 source bytes) from those roots into `~/.kausen/plugin-data/quarantine/`. The user's `mac-owner-attestation` is recorded on all 60 policies, including future roots discovered under this policy. Each policy has `licenseId: null`; all 60 snapshots therefore remain `rightsStatus: unverified` and `trainingEligibility: quarantined`, with no training-ready repository. The active Kausen workspace snapshot contains 26 filtered files in `~/.kausen/plugin-data/contexts/`. Two earlier ledger events remain training-denied because consent is not applied retroactively; the event recorded after the attestation is quarantined. Quarantine snapshots are private local staging data, not a curated training dataset. Each snapshot has a 36-hour local claim window from its capture time. A loaded macOS LaunchAgent at `~/Library/LaunchAgents/com.kausen.quarantine-expiry.plist` checks every five minutes, stages expired unclaimed manifests and their bounded text/code content in `~/.kausen/plugin-data/training-intake/`, then removes the quarantine copy after the intake write succeeds. A local `<repoId>.claim.json` sidecar records a claim. This is a local training-intake handoff, not a dataset or model-training run; intake stays blocked until rights/license, sanitization and trainer readiness gates pass. Current state: all 60 snapshots are awaiting their deadline, 0 have moved, 0 are training-eligible, and no source licenses/rights reviews are recorded. 

The local preflight found Apple M2, 8 GiB unified memory, about 11 GiB free on `/`, Python 3.11.9, and no installed PyTorch, MLX, Transformers, Datasets, or PEFT runtime. The event ledger has no curated labeled examples, and this repository has no dataset builder, trainer, evaluation harness, or model candidate registry. Therefore no training job was launched. The installed Codex model itself is not fine-tunable through the supported API. A local Kausen Mind experiment needs a separately licensed local model/runtime, more disk headroom, governed examples, and held-out evaluation before a useful run can start.

Post-change verification on this machine: `npm run build` passed; `npm run typecheck` passed; `npm test` passed (9 tests, 0 failures); `git diff --check` passed; isolated Python hook fixtures passed for metadata-only discovery, rights-pending capture, the 36-hour claim window, all eligibility gates, a claimed snapshot remaining in quarantine, and expired unclaimed intake staging before quarantine cleanup; `python3 -m py_compile`, `plutil -lint`, and plugin validation passed. The LaunchAgent was bootstrapped and manually triggered; it reported 60 snapshots waiting and staged/cleaned 0 before the deadline. Fixtures verified metadata discovery reads zero source files, quarantine snapshots are not training-ready, active-workspace snapshots stay separate from training events, and learning events do not include session IDs or source text. Tests cover per-repository deletion across the ledger, context snapshot, quarantine snapshot and claim receipt, training-intake files, activity file, and inventory, plus repository paths ending in a space because the active Kausen folder has that name.

## Local learning delivery — later on 17 October 2026

The ownership basis is now recorded as owner-attested and permits local training without an invented license ID. MLX-LM 0.32.2 / MLX 0.32.4 and a pinned public Qwen 0.5B 4-bit base are installed inside the project. A versioned dataset builder, bounded QLoRA runner, before/after loss evaluation and feedback-value learner are implemented. Synthetic fixtures completed an actual two-step adapter training run. Actual repository snapshots retain their 36-hour hold. See [LOCAL_LEARNING_DELIVERY.md](LOCAL_LEARNING_DELIVERY.md) for current state, exact verification, and remaining limits; the earlier checkpoint describes the pre-trainer state.
