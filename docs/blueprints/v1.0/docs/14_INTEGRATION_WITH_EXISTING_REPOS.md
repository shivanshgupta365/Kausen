# 14 — Integrate without destroying AgentCode and AgentArch

## Audit before architecture claims

Inspect actual `AgentCode`/`AgentArch`: README, CLI, UI, package scripts, tests, feature flags, DB models, providers, API routes, CI/GitHub integrations, deployment/config, plugin usage and framework conventions. Do not assume a TypeScript or Python structure. The user expects **improvement**, not a complete rewrite.

## Feature mapping table (Codex must fill with evidence)

| Target | Source implementation path | Existing behavior | Test proof | Action |
|---|---|---|---|---|
| Verdict diff review | TBD | unknown | TBD | preserve/adapt |
| Verdict findings | TBD | unknown | TBD | preserve/adapt |
| Atlas graph | TBD | unknown | TBD | preserve/adapt |
| Atlas impact | TBD | unknown | TBD | preserve/adapt |
| Local app UX | TBD | unknown | TBD | preserve/adapt |
| GitHub integration | TBD | unknown | TBD | permission review |
| Model router | TBD | unknown | TBD | policy review |
| Feed client | TBD | unknown | TBD | implement adapter |
| Forge | TBD | target only | TBD | add safe slice |
| Navigator/Patch/Sentinel/Trace/Curator | TBD | unknown | TBD | add in phases |

## Adapter-first integration

1. Freeze current CLI/UI behavior with smoke tests.
2. Introduce interface wrappers that translate existing findings/graphs to versioned evidence envelopes.
3. Write contract tests verifying stable mapping and IDs.
4. Connect Feed through a read-only client; never let Feed mutate current app tables directly without adapter.
5. Implement Forge read-only plans; connect to Verdict finding IDs.
6. Expose optional Crew orchestration via adapter, not direct internal function monkeypatching.
7. Add feature flags for new code paths and measure accuracy/latency relative to original behavior.
8. Run old + new integration tests before enabling default paths.

## Version control rules

- Preserve branch/current uncommitted changes; record status first.
- Do not force reset, cherry-pick or rewrite history without explicit permission.
- Do not rename GitHub repositories/package names/remotes as part of feature work.
- Use separate scratch worktrees for experimental patches and proof fixtures; sandbox untrusted code independently.
- External provider requests with source are disabled until explicit decision.

## Ready-to-report outputs

`BASELINE_AUDIT.md`, `INTEGRATION_ADAPTERS.md`, `DEPENDENCY_RISKS.md`, `EVAL_BASELINE.json`, and `IMPLEMENTATION_CHANGELOG.md`; use repository-native docs where better. Each file should cite **actual paths or executed command logs** rather than speculate.
