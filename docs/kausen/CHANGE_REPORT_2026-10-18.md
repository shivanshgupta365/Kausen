# First evidence integration change report — 18 October 2026

## Objective and inspected source

Integrate the existing standalone Verdict and Atlas functions with a local evidence/Feed path and a non-executing Forge plan. Inspected `src/`, `tests/`, plugin hooks and private saved policy, all current blueprint `docs/`, eight `crew/` specs, six templates, and the bundled Feed source/tests. The actual checkout has no separate AgentCode/AgentArch application repositories.

## Exact files changed or added

- Root instructions and usage: `AGENTS.md`, `README.md`.
- Consolidated blueprint: every file in `docs/blueprints/v1.0/` was copied from the ZIP, including its complete manifest and historical reference archives. Its file-level inventory is `docs/blueprints/v1.0/MANIFEST.sha256`; all 71 listed paths are present. The blueprint files themselves remain unchanged.
- Feed copied from the ZIP into `kausen_feed/`. Changed imported files: `README.md`, `kausen_feed/__main__.py`, `kausen_feed/collectors.py`, `kausen_feed/events.py`, `kausen_feed/receiver.py`, `kausen_feed/storage.py`, `tests/test_kausen_feed.py`. Added `kausen_feed/core_bridge.py` and `kausen_feed/evidence.py`. Other imported Feed files remain as supplied.
- Product code: changed `src/cli.ts`; added `src/core/evidence.ts` and `src/forge/classify.ts`; changed `tests/cli.test.ts`.
- Plugin source: changed `plugins/kausen-codex/hooks/capture_local_context.py` and `plugins/kausen-codex/tests/test_local_learning.py`.
- Existing docs updated: `docs/kausen/BASELINE_AUDIT.md`, `ARCHITECTURE_CURRENT.md`, `ARCHITECTURE_TARGET.md`, `BACKLOG.md`. New docs: `IMPLEMENTATION_LEDGER.md`, `EVIDENCE_REPORT_EXAMPLE.md`, `evidence_event_v1.schema.json`, and this report.
- Private local settings changed: `.kausen-local/learning/automation.json` and `.kausen-local/learning/mac-collection-policy.json`. Existing private data and original quarantine timestamps were retained.
- Installed Codex plugin cache changed: `~/.codex/plugins/cache/personal/kausen-codex/0.2.0+codex.20261017105256/hooks/hooks.json` (automatic hook registration emptied) and its `capture_local_context.py` (early policy gate). The `kausen-local-learning` Codex heartbeat was paused through the app automation tool. No Git remote state changed.

## Actual commands and results

| Command or check | Result |
|---|---|
| `npm test` | 11 passed, 0 failed; build included |
| `npm run typecheck` | Passed |
| `python3 -m unittest discover -s tests -p 'test_*.py' -v` from `kausen_feed/` | 12 passed, 0 failed |
| `python3 -m unittest discover -s plugins/kausen-codex/tests -p 'test_*.py' -v` from project root | 14 passed, 0 failed |
| `git diff --check` | Passed for tracked changes |
| Saved policy / heartbeat check | Processing, training, discovery and capture false; heartbeat `PAUSED` |
| `node dist/src/cli.js evidence review --repo '/Users/ssg/Desktop/Kausen ' --base HEAD --head HEAD --format text` | Passed: 0 candidates, 0 relationships, 2 local receipts, training denied |

The real-path check used the existing documentation-only committed HEAD, so zero code relationships are expected. The owned fixture check produced one removed-export candidate, one Forge `needs_approval` plan, Atlas source references and four denied receipts; an identical replay returned four duplicates. Synthetic Forge pass/fail classification is fixture data, not an executed repository proof.

## Remaining limits and next work

The existing Feed v0.4 `verify`, `approve` and `export` commands now refuse action because they cannot yet enforce isolated execution and trusted proof. Feed manual collectors and loopback server were not started. Secret filtering is best effort. Verdict and Atlas still cover a narrow TS/JS syntax subset. The next task is an approval-bound isolated Forge runner with comparable base/head execution, followed by Atlas graph differences and then bounded Navigator/Patch workflows. No model training or deployment occurred.
