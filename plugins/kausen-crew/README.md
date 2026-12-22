# Kausen Crew for Codex

**Mandatory across all learning paths: minimum 36-hour quarantine.** See [the canonical workspace policy](../../docs/kausen/TRAINING_QUARANTINE_POLICY.md). Each source snapshot, review and adjudication must complete its own hold. Manual runs and resumes use the same gate. Read current saved authorization; the historical automatic-operation description below does not enable any process. The source startup hook announces the rule even without captures or while processing is paused; installed copies must be refreshed to receive changes.

Atlas maps architecture; Verdict reviews changed code; Forge plans proofs; Navigator plans bounded tasks; Patch proposes unapplied edits; Sentinel inspects changed security-sensitive text; Trace analyzes explicitly supplied metadata; Curator audits training eligibility. Crew coordinates their current local outputs. The standalone TypeScript CLI remains deterministic and offline. The plugin also supports explicitly enabled local collection and learning.

## Crew commands

Build once from the Kausen root with `npm run build`. Invoke the combined report with `npm run kausen -- crew run --repo PATH --base REF --head REF --goal "GOAL" --format json`. Each role also has a separate command: `atlas impact`, `atlas diff`, `forge plan`, `navigator plan`, `patch propose`, `sentinel scan`, `trace analyze`, and `curator audit`. Run `npm run kausen -- --help` for exact options. These commands accept explicit repository paths; the installed Codex skill tells Codex when to use them in other projects.

This release provides bounded analysis. Forge can run a one-use, exact-scope local container comparison only with a saved approval and available Docker image; automatic plugin analysis never consumes that approval. Patch does not apply edits, Trace reads only a supplied four-field JSONL file, and Curator keeps new evidence out of training. The separate source-language-modeling worker below remains governed by its own consent and hold policy. Neither pipeline trains Codex weights or proves engineering quality improvement.

`npm run kausen -- eval crew --format json` runs a generated, owned fixture through all eight members and Crew coordination. The plugin caches this scorecard per compiled CLI digest and warns Codex if it fails. It does not execute the fixture's test file or grant a learning reward. See [Crew evaluation](../../docs/kausen/CREW_EVALUATION.md).

## Automatic operation on the configured Mac

1. Trusted `SessionStart` hooks discover Git roots under the home folder, honor repository exclusions, collect bounded supported text/code when source collection is enabled, and refresh active-workspace context. Tool hooks record limited metadata and refresh changed files. No commands are needed for each capture.
   With `autoCrewAnalysis` enabled in the saved local automation policy, SessionStart and SessionEnd also run the eight-role analysis against the opened Git repository's latest committed change. It runs at most once per base/head/policy version and caches a private counts-only summary. It does not inspect uncommitted changes, execute Forge tests, read telemetry, apply patches or generate reward labels. Trace is `not_requested` without explicit input.
2. Source snapshots retain a 36-hour hold from capture. An hourly Codex heartbeat in the existing Kausen task stages expired unclaimed snapshots, then removes only the duplicate quarantine copy. The original project files are never deleted.
3. The dataset builder checks current ownership/license authorization and consent, claims, source hashes and a second privacy scan. It redacts common emails/phone numbers, deduplicates exact chunks and separates train/valid/test by repository hash. Minimum sizes are 32/8/8 examples.
4. The offline MLX runner trains a local QLoRA candidate, evaluates base and candidate loss on the same held-out split, and records model/dataset/policy/adapter lineage. Defaults: 30 iterations, batch 1, 256 tokens, four adapted layers, 3 GiB device limit, at least 3 GiB free disk and a 24-hour run cooldown. A process lock prevents overlapping training; each phase times out after 15 minutes.
5. Explicit accepted/rejected Atlas/Verdict adjudications with evidence references update a sample-mean bandit after the hold. Workspace advice requires at least five outcomes for each role. Cross-project advice additionally requires at least three contributing repositories per role, and the two role means must differ. It is injected into the next Codex workspace as optional workflow ordering advice. Tool success never generates reward; an evidence reference is not independently verified proof.

The user explicitly enabled this policy and attested ownership for local training. A recorded ownership basis does not require inventing a license. Current consent is checked throughout training; changed consent or claims stop the run and discard its derived candidate.

## Storage

Canonical code: `/Users/ssg/Desktop/Kausen /plugins/kausen-crew/`.

Private runtime, base model, snapshots, datasets, policies, logs and adapters: `/Users/ssg/Desktop/Kausen /.kausen-local/`. This hidden directory is excluded from Git. The space at the end of the project folder name is real. `~/.kausen` and the former plugin source path point into this project for compatibility. Codex's installed cache and macOS's LaunchAgent registration remain in their standard system locations.

Useful state files under `.kausen-local/learning/`:

- `automation-status.json`: latest processing and trainer status.
- `automation.json`: local runtime/model, enablement and bounded training settings.
- `mac-collection-policy.json`, `policies.json`, `exclusions.json`: authorization and exclusions.
- `dataset-current.json`, `datasets/`: hashed manifests, sanitized examples and source lineage.
- `feedback-policy.json`: evidence-backed action values.
- `model-runs/`: candidate adapters, evaluation results and logs.

## Privacy and limits

Supported input is bounded text/code in Git repositories and explicitly opened workspaces. Collection skips common credential/configuration paths, secret-like content, build/vendor directories and the private learning store. It does not ingest media, browser/keychain databases, prompts, raw shell commands or tool output. The filters are heuristic and cannot guarantee removal of every sensitive value. Hooks and the training runner do not upload source data; public package/model downloads were used during setup.

Per capture limits: 5,000 files / 64 MiB per root, 1 MiB per file, 512 MiB across a collection pass. Dataset limits: 4,096 examples, 128 per repository, up to four 2,048-character chunks per file. Exact deduplication does not detect near duplicates between forks. The repository split is stable; it is not a time holdout or a coding benchmark.

QLoRA source-language-modeling candidates and advisory bandit learning are implemented. LLM reinforcement learning, automatic source-code self-modification, adapter promotion and proven engineering-quality improvement are not. Codex's hosted weights are unchanged. Models keep their original Qwen lineage. No public claim service exists. Codex availability and machine sleep can delay scheduled execution. The macOS LaunchAgent template remains supplied, but its installed job is unloaded because macOS denied it access to this Desktop project.

## Use and controls

Enable Kausen Crew in Codex and use a new task to pick up updated skills/hooks. Accept Codex's hook trust prompt if shown. Work normally in the project you select; collection follows the saved policy automatically. A manually replayed hook verifies script behavior, not host delivery in a future live task.

- Pause collection: turn `captureRepositorySource` off in the Mac policy. To stop workspace hooks as well, disable the plugin.
- Pause processing and training: set `enabled: false` in `learning/automation.json`. An active trainer rechecks this state each second and stops. The heartbeat respects disabled processing.
- Stop scheduled wakeups: pause the **Kausen local learning** automation in Codex. Disabling the plugin alone does not pause the automation.
- Remove a repository: run the project's `kausen learn delete --repo PATH`. It records a persistent exclusion, removes its collected data/events and conservatively invalidates all aggregate datasets/adapters. Explicit re-enablement is needed before recapture.
- A local `<snapshot-stem>.claim.json` with `{"claimed": true}` beside quarantine or intake data blocks it. Malformed claim files also block eligibility.

## Verification

From the Kausen root:

```sh
npm run typecheck
npm test
python3 -m unittest discover -s plugins/kausen-crew/tests -v
python3 plugins/kausen-crew/tests/smoke_training.py
```

The final command uses generated synthetic code and an isolated private verification directory with the configured local MLX runtime/base model. It never trains on the real collected corpus. See `docs/kausen/LOCAL_LEARNING_DELIVERY.md` for recorded results.
