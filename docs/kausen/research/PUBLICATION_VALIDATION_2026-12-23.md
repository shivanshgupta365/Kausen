# Source publication validation — 23 December 2026

This record covers the recovered Kausen source snapshot published on
`codex/recovered-source` in the existing `shivanshgupta365/Kausen` repository.
The former `Kausen-Mind` remote URL redirects to that repository.

## Included changes

- Rename the local Crew plugin to `kausen-crew`, preserving the relative
  `kausen-codex` compatibility link.
- Share the minimum 36-hour quarantine checks across learning entry points,
  with policy documentation and isolated regression fixtures.
- Expose a bounded Mind capability-status contract without model inference.
- Include the integrated Sonar 0.2.1 source, contracts, synthetic fixtures,
  existing benchmark results and audit records.
- Include the aggregate [research results ledger](RESULTS_LEDGER.md) and its
  local rendering script. Its two completed-run entries match the available
  local reports exactly; no new training run was performed for publication.

The older standalone Sonar 0.1.1 checkout has independent Git history. Its
unpublished path-handling and Mind capability-status changes are preserved on
[`codex/sonar-standalone-recovered`](https://github.com/shivanshgupta365/Kausen/tree/codex/sonar-standalone-recovered).
That preservation branch does not replace the integrated plugin.

## Checks performed

| Scope | Command | Result |
|---|---|---|
| Kausen root | `npm run typecheck` | Passed |
| Kausen root | `npm test` | Build passed; 24 tests passed |
| Crew plugin | `python3 -m unittest discover -s plugins/kausen-crew/tests -v` | 29 tests passed |
| Integrated Sonar | `.venv/bin/python -m unittest discover -s tests -v` | 45 tests passed |
| Integrated Sonar | `node --test tests/capture.test.mjs tests/boundary_capture.test.mjs` | 5 tests passed |
| Feed | `python3 -m unittest discover -s tests -v` | 12 tests passed |
| Standalone Sonar preservation branch | `python3 -m unittest discover -s tests -v` | 7 tests passed |
| Both publication snapshots | Gitleaks directory scan of staged files, with redaction and archive depth 3 | No findings |

These 122 tests are local checks and synthetic fixtures. They do not establish
real-call accuracy, model quality, installed-plugin activation, or production
behavior. Existing Sonar audit measurements retain their original scope;
benchmarks were not rerun to replace those historical measurements.

## Artifact scope

No image files were found among either checkout's publishable project files.
Private runtime state, training corpora, checkpoints, credentials, virtual
environments, dependencies, build output and macOS metadata are excluded.
The research ledger contains aggregate measurements rather than source text,
prompts, generated completions or model weights. Secret scanning is a
heuristic check, not proof that arbitrary data is safe to publish.
