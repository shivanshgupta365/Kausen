# Forge scoped proof runner — 18 October 2026

## Delivered behavior

`kausen forge plan --repo PATH --base REF --head REF --format json` remains read-only. `kausen forge prove` and `kausen crew run` now look for an exact approval at `.kausen-local/forge/approvals/<planDigest>.json`. No approval means no execution. The approval must match repository identity, immutable base/head commits, plan digest, one discovered JavaScript test path, a locally present Docker image ID, and an expiry no more than seven days away. The project never creates this approval on its own.

For a matching approval, Forge first requires a local Unix-socket Docker context and a locally installed image with the exact approved ID. It materializes regular Git blobs from each commit in private temporary directories, skipping symlinks, submodules and common credential paths. It runs the exact same `node --test TEST_PATH` in a local container for base and head, one at a time, with no network, a read-only source mount, no privileges, 512 MiB memory, one CPU, a 120-second timeout per side and capped output. It retains only output hashes and exit classifications, then removes the temporary source copies. The approval is one-use; a later Crew run reuses the stored proof without rerunning the container while that approval remains current. A renewed approval needs a new expiry value. The runner never pulls an image.

The private proof record is under `.kausen-local/forge/proofs/`. Crew sends a source-free proof observation to Feed and returns its receipt. A base-pass/head-fail result is `confirmed_regression` for the selected test, with `findingValidated: false` and `trainingEligible: false`. This does not prove the Verdict finding caused that test failure. No automatic reward or training label is generated.

## Approval contract

The following is a **template, not an approval**. Fill it only after inspecting a concrete Forge plan, the selected test, image and target repository. Save it at the exact digest path shown above only when the user explicitly approves that scope.

```json
{
  "schema": "kausen.forge.approval.v1",
  "repoId": "repo_<from plan>",
  "baseSha": "<exact base commit>",
  "headSha": "<exact head commit>",
  "planDigest": "<64-character digest from plan>",
  "imageId": "sha256:<64-character locally installed Docker image ID>",
  "testPath": "tests/example.test.js",
  "expiresAt": "<ISO timestamp no more than seven days ahead>",
  "approvedBy": "human"
}
```

The runner supports regular committed JavaScript tests that work with Node built-ins and the approved local image. TypeScript tests, dependency installation, network access, custom scripts and arbitrary shell commands remain unsupported. Docker/Colima was installed but Colima was stopped during this delivery; no real repository code was run in a container.

## Verification and limits

The owned synthetic fixture uses a fake Docker executable that reads fixture source and emits TAP summaries without executing the fixture repository code. It covers missing/stale approval, base-pass/head-fail classification, one-use replay, Feed receipt and denied training eligibility. This verifies orchestration and contracts, **not** Docker isolation on this Mac. An actual local image and running isolated daemon, plus a scope-matched human approval, are needed before claiming a real proof run. Other Crew roles still lack independent outcome verification and full autonomous policy improvement. Kausen Mind candidates remain inactive until an engineering-quality evaluation exists.

At this delivery, `npm test` passed 13 CLI/fixture tests, `npm run typecheck` passed, the plugin suite passed 18 tests, the Feed suite passed 12 tests, and `git diff --check` passed. The installed Codex plugin is `0.3.5+codex.20261018forge`. No real Docker proof, model training, push or deployment occurred in this change.
