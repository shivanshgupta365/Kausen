---
name: kausen-sonar
description: Inspect an authorized repository's voice stack, analyze supplied call events, and request missing evidence with local deterministic tools.
---

# Kausen Sonar

Use the bundled `sonar_*` MCP tools when available. Ask the user for a repository path only if the active workspace cannot be established. Inspect the active repository first. Treat lexical source matches as candidate architecture, and supplied event timelines as partial observations. For call analysis, request an explicitly provided normalized event array and a call ID; never fetch production logs, provider APIs, recordings, or customer calls without separate authorization. `sonar_index_evidence` stores local metadata only and runs only when the user requests persistent indexing. `sonar_analyze_audio` requires explicit recording authorization. Report evidence IDs, file and line references, unobserved stages, and what would verify a candidate. State that a stage-level candidate is not a confirmed root cause. Do not modify the host repository or run training.

If the MCP server is unavailable, use `python3 ${PLUGIN_ROOT}/src/cli.py inspect <repo>` locally. Its current commands are `inspect`, `index`, `status`, `analyze`, and `audio`; see README for arguments. Do not claim tools beyond those listed by the running server.
