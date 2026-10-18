# 18 — Release, operations, troubleshooting and maintenance

## Local release checklist

- [ ] Dependencies are pinned; licenses reviewed; no surprising installation hooks.
- [ ] All role schema fixtures and product independence tests pass.
- [ ] Existing AgentCode and AgentArch baseline features still pass.
- [ ] No internet access occurs in offline mode.
- [ ] Forge policy denies unapproved execution; Patch denies unapproved real-worktree edits.
- [ ] No secrets or private payloads in exported examples, logs or crash reports.
- [ ] SQLite migration from previous version tested, backup/restore verified.
- [ ] Model training/export switches off unless separately opted in.
- [ ] GUI and CLI reports show evidence, unknowns and failure cases.
- [ ] Build validated on exact target Mac architecture and macOS version.

## Common issues

**No graph edges:** check language/parser coverage and file allowlists; do not invent relationships. **Forge cannot execute:** sandbox runtime may not be available; return read-only plan and explicit blocked status. **GitHub rate limits:** use official API headers, conditional requests, backoff and reduce scope; never scrape HTML to bypass API quotas. **Code too large:** incremental indexing and safe caps; show coverage. **Model too slow:** fall back to rules, smaller context, retrieval/symbol paths, or disable model. **Training export empty:** expected if no human-reviewed/rights-approved examples; don't loosen the gate to fill it. **Trace incomplete:** show sampling/time-window caveats. **Patch conflict:** mark stale and replan; no force apply.

## Upgrades and compatibility

Version event schemas, maintain migration scripts and sample data, release notes with capabilities still missing, and explicit data model rollback behavior. Never claim feature support from a documentation file alone.
