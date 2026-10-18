# Current architecture

**18 October 2026 update:** The latest implementation is documented in [IMPLEMENTATION_LEDGER.md](IMPLEMENTATION_LEDGER.md). The historical baseline below remains as an audit trail. `src/crew/run.ts` combines eight bounded local roles; `src/core/evidence.ts` sends Verdict/Atlas/Forge metadata through `kausen_feed/kausen_feed/core_bridge.py` to Feed SQLite. `src/forge/classify.ts` only classifies supplied synthetic fixture outcomes. The owner resumed the separate, consent-gated local capture/training worker; the imported Feed receiver and collectors are not started automatically.

At baseline commit `fd2237177ef626aa793bf8cb856aaf38ae066734`, Kausen was a documentation repository. The root README linked to two independent Codex reviewer briefs and two historical CuraFamily audit reports. The briefs described human-guided roles; there was no executable runtime, shared core, parser, graph, persistence, network service, or model integration.

The private GitHub repository is the only project repository identified. The CuraFamily paths in the reports refer to a separate codebase and do not establish a dependency or deployed Kausen integration.

The v0.2 ZIP is product planning material placed at the working root after this baseline. `AGENTS.md` and the master spec guide future work, but they do not change the observed baseline.

## Implemented first slice

The current source is one private npm package (`kausen`) built with Node 22 and TypeScript 5.9.3. `src/core` reads committed Git snapshots and parses TypeScript/JavaScript into source-referenced module, import, and export records. `src/atlas` maps one commit. `src/verdict` compares two commits and detects a removed direct export with a remaining direct named importer. `src/cli.ts` exposes the independent commands and text/JSON output.

The only cross-product dependency is that both commands use Core. Atlas and Verdict do not import one another. Analysis uses local `git` reads and the TypeScript parser; it does not execute project code, invoke a model, or make network calls.

The CLI also has a local context registry. `kausen context add --repo PATH` registers a Git repository for local analysis; `context index` parses tracked and non-ignored untracked TypeScript/JavaScript files from each registered working tree, including edits. `context search --query TEXT` finds matching paths, exports, imports, and imported names across the newest index per root. It writes graph metadata and source references under `~/.kausen/indexes/`, not source text. It excludes common generated directories and common environment/key/credential file names. `context remove --repo PATH` unregisters that root and deletes its graph index artifacts.

Atlas and Verdict CLI runs now append schema-versioned metadata events to `~/.kausen/learning/events.jsonl`; `learn status` inspects the ledger, `learn policy` records per-repository training consent and a user-supplied license/rights basis, `learn adjudicate` records an outcome, and `learn delete` removes one repository's learning records and policy. Consent defaults to off. Events have source references and small structured summaries, not code text, prompts, or tool output. They are denied by default and remain quarantined until adjudication. The `eligible` state is based on recorded user-provided rights assertions; it does not prove that a license is compatible. The plugin now shares this ledger and implements local dataset construction, a bounded MLX trainer and a candidate registry with before/after held-out loss evaluation. Automatic promotion and frozen engineering evaluation remain unimplemented. See [LOCAL_LEARNING_DELIVERY.md](LOCAL_LEARNING_DELIVERY.md). The current CLI tests verify the analysis ledger and policy gating, but the separate working-tree context index has not been exercised in this change pass.

## Local learning worker

`plugins/kausen-codex/hooks/capture_local_context.py` handles hooks, inventory, source filtering and 36-hour intake staging. `privacy_filter.py` is shared by capture and export. `local_learning.py` rechecks consent/claims, builds hashed train/valid/test datasets, derives evidence-backed bandit values and controls an offline `run_mlx.py` subprocess. Collection and training have separate process locks. The worker checks current consent every second during model jobs and discards derived adapters after revocation. Repository deletion records an exclusion and conservatively invalidates aggregate datasets and model runs.

Private state and the Python/model runtime live in `.kausen-local/`. An hourly Codex heartbeat in the existing Kausen task invokes this project's source script; Codex keeps its standard installed plugin cache. The supplied LaunchAgent is unloaded after macOS denied it Desktop access. The source registry's previous path and `~/.kausen` are compatibility symlinks into this project. No service, database or upload endpoint was added.
