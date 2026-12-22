# Kausen Sonar 0.1.1

Local, deterministic first slice of voice repository and call diagnostics. It is an independent personal plugin. It does not invoke providers, Kausen Mind model inference, or Kausen Crew; it can query the separate local Mind runtime for capability status when configured. It never modifies the repository being inspected. The current implementation is a bounded evidence tool, not a complete voice forensics product.

## Install

Requires Python 3.11+ and Git. Run `python3 scripts/install.py` from this repository. Use `python3 scripts/install.py --upgrade` for a recoverable update of an existing local copy. Run `codex plugin add kausen-sonar@personal` for Codex CLI. Restart the ChatGPT desktop app, open Plugins > Personal, and install **kausen-sonar** if it is not already shown as installed. Start a new Codex chat and invoke `$kausen-sonar` or select its skill. The `sonar` MCP server starts on demand through stdio. No daemon or credentials are used. The skill invocation requires a new chat and has not yet been exercised through the desktop UI.

## CLI

Run `python3 src/cli.py inspect /path/to/repo` to inspect the voice stack. `index /path/to/repo` explicitly persists source hashes and references under `~/.kausen-sonar/`; `status /path/to/repo` checks staleness. `analyze /path/to/repo /path/to/events.json --call-id CALL` reconstructs a supplied metadata timeline. `audio /path/to/recording.wav --authorized` computes local PCM statistics after explicit recording authorization. The event file is a JSON array with `call_id`, `stage`, `outcome`, `evidence_id`, and optional ISO 8601 `timestamp`. Stages are scheduler, telephony, media, asr, inference, tts, post_call; outcomes are ok, failed, missing.

MCP operations currently implemented: `sonar_inspect_repo`, `sonar_detect_voice_stack`, `sonar_index_evidence`, `sonar_repo_status`, `sonar_analyze_call`, `sonar_diagnose_failure`, and `sonar_analyze_audio`. The remaining requested operations are not exposed until implemented.

Source scanning is limited to 2,000 files, 2 MB total and 128 KB per file. It excludes common secret, log, recording and generated paths. Persisted index has hashes and file/line references, no source text. Trace analysis requires a stable call ID and never correlates by time alone. Audio analysis supports mono/stereo 8/16-bit PCM WAV up to 32 MB; it provides sample statistics only. Set `KAUSEN_MIND_CLI` to an explicitly installed local Kausen executable to query `mind status` on demand, or set `KAUSEN_MIND_RUN_REPORT` to inspect a selected local `run.json` directly. These checks send no audio or repository data to Mind and load no model weights.

## Verify

`python3 -m unittest discover -s tests -v`

See [status](docs/STATUS.md) for proof and limitations. No real-call validation, provider API connector, verified learning, or PBM runtime integration is claimed.
