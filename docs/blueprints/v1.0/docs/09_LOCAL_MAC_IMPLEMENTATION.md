# 09 — Local Mac development and deployment manual

## Discover first; do not assume hardware

```bash
uname -a
uname -m
sw_vers
sysctl -n hw.memsize
xcode-select -p 2>/dev/null || true
python3 --version
node --version 2>/dev/null || true
git --version
```

Record Apple Silicon vs Intel, available memory, disk, Xcode tools, Python/Node locks, whether Docker/OrbStack/VM is installed, and existing project frameworks. Avoid blindly installing packages with shell pipelines.

## Intended developer UX

- Locally installed CLI (`kausen`) that can inspect repos offline.
- Optional web UI bound to loopback; Electron app only if reuse from existing product makes sense.
- Per-workspace security settings and approval history.
- Deterministic analyzers work without any external model credential.
- Model adapter config opt-in, with local MLX/Metal route only when detected and benchmarked.

## Source layout strategy

Option A: keep AgentCode/AgentArch repositories independent and introduce `kausen-core` library plus a `kausen-workspace` orchestration folder. Prefer when repo architecture is stable. Option B: adopt a monorepo only after dependencies, release process and maintenance benefits are verified; do not rewrite early. Kausen Feed remains a discrete Python package initially.

## Package tooling

Reuse current lockfiles, lint/test scripts and language runtime versions. Favor TypeScript/Node or Python where the actual code already exists; don't force two languages for a tiny component. Use typed schemas and generated DTOs at language boundaries. Pin dependency versions and identify allowed OS features.

## Security modes

- **inspect-only:** parse code/config, no repo execution.
- **local-sandbox:** exact approved commands, disposable environment, no network by default.
- **connected-reference:** explicit opt-in external metadata/feed source with source permission.
- **remote-inference:** separate explicit provider and payload permission, not enabled automatically.
- **approved-write:** precise path-specific apply/push/deploy operations; separate approval per side effect.

## Local persistence

Use an app data directory (e.g., macOS Application Support or explicitly configured location) and do not write large caches into tracked source repos. Store config.example safely, keep `.env`, raw secrets, private data and derived training sets gitignored. Check space/retention before indexing multi-gigabyte monorepos.

## Tests and smoke

```bash
cd kausen_feed
python3 -m unittest discover -s tests -v
# After reviewing included README and permissions, run demo safely.
python3 -m kausen_feed demo
```

No `kausen` CLI is asserted to exist in this bundle beyond the inherited Feed module. Other commands in specs are aspirational targets for Codex to implement.

## Release engineering (later)

- Signed or checksummed Mac packages; universal Intel/ARM builds only if validated.
- Upgrade/migration tests from previous SQLite schema, rollback compatibility and backup/export options.
- Daemons/launchd optional and explicitly user-enabled, not auto-started after unzip.
- Telemetry off by default; crash dumps and logs scrubbed locally.
- Local performance dashboard for index duration, tool latencies, model throughput and retries.

## Resource budgets

Start with profile-specific resource caps: repo index file count, tokens/task, prompt context, graph traversal depth, concurrent subprocesses, sandbox wall time and evidence retention. Measure actual system before setting hard values; do not invent guaranteed performance.
