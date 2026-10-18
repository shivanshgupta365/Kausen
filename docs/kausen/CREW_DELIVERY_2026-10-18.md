# Kausen Crew local role delivery — 18 October 2026

## Objective and scope

The owner requested all six roles beyond the existing Verdict and Atlas, their Codex plugin routing, and resumption of local learning. This delivery adds runnable bounded role behavior and an eight-role report. It does not claim a proof runner, applied patch, production trace adapter or trained specialist model.

## Source and behavior

- `src/atlas/impact.ts`: source-backed graph delta and reverse direct-import impact, bounded at five hops and 100 paths, with unresolved relationships counted as unknown.
- `src/forge/plan.ts`: a digest-bound base/head plan per Verdict candidate and up to 20 discovered committed test paths. Execution remains disabled without an approved isolated runner.
- `src/navigator/plan.ts`: fixed five-task acyclic plan with acceptance criteria and approval points.
- `src/patch/propose.ts`: an unapplied, line-hash-bound proposal only when an `export` modifier can be uniquely restored on an unchanged declaration.
- `src/sentinel/scan.ts`: changed-line credential/workflow pattern findings with path/line evidence and no raw matched values. No advisory lookup.
- `src/trace/analyze.ts`: at most 1 MB/10,000 explicitly supplied JSONL metadata events; rejects extra fields and reports temporal release/error correlation only.
- `src/curator/audit.ts` and `kausen_feed/kausen_feed/core_bridge.py`: read-only Feed aggregate audit plus a separate pure eligibility decision requiring current rights, consent, sanitation, elapsed hold, confirmed proof, accepted human review and no revocation. This does not authorize export.
- `src/crew/run.ts` and `src/cli.ts`: one deterministic eight-role report with Feed receipts; standalone Verdict/Atlas commands remain available.
- `plugins/kausen-codex/`: skill, manifest and README now route Codex to the real commands. `codex plugin add kausen-codex@personal --json` installed version `0.3.0+codex.20261018crew` at the standard Codex cache path. A new Codex task may be needed to load the updated skill into the model context.

The owned fixture in `tests/crew.test.ts` contains a removed export, direct consumers, a committed test declaration, a synthetic credential pattern, a workflow write permission, and explicit trace metadata. The fixture is created in a temporary local Git repository and removed after testing. Kausen did not execute its source or test file.

## Local learning state

The owner re-enabled the existing local collection/training policy and hourly heartbeat. All 60 prior quarantine entries retained their original 36-hour deadlines and claim checks. The first resumed cycle reported 60 waiting, zero staged, zero dataset examples and no model training run. The old source-language-modeling worker and new Curator evidence pipeline remain separate; neither produces a verified engineering reward from a plan or synthetic fixture.

## Verification transcript

From `/Users/ssg/Desktop/Kausen ` unless noted:

| Command | Exit | Result |
|---|---:|---|
| `npm run build` | 0 | TypeScript compiled |
| `npm test` | 0 | 12 CLI/fixture tests passed |
| `npm run typecheck` | 0 | No TypeScript errors |
| `python3 -m unittest discover -s plugins/kausen-codex/tests -v` | 0 | 14 plugin learning tests passed |
| `python3 -m unittest discover -s kausen_feed/tests -v` | 1 | Import-root invocation error; no product assertion ran |
| `python3 -m unittest discover -s tests -v` from `kausen_feed/` | 0 | 12 Feed tests passed |
| `codex plugin add kausen-codex@personal --json` | 0 | Installed plugin version `0.3.0+codex.20261018crew` |

The fixture measures contract behavior only. It does not measure defect recall, security coverage, real test reproduction or model coding quality.

## Outstanding permissions and next tasks

An approved isolated runner and explicit scope for executing untrusted repository tests remain absent. Patch apply remains gated. Trace requires a user-supplied structured file. New evidence remains quarantined and training-ineligible; model source snapshots stay under the original 36-hour hold. No remote repository write, deployment or source upload occurred.

1. Implement an approval-bound Forge runner with identical base/head environment and durable proof records.
2. Evaluate Atlas impact and Sentinel pattern accuracy on a held-out, licensed corpus.
3. Add scratch-worktree Patch validation and a durable Navigator state machine tied to trusted proof.
