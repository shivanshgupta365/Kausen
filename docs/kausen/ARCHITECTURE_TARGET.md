# Incremental target architecture

**18 October 2026 update:** The v1.0 target is in `docs/blueprints/v1.0/`; the first evidence bridge and bounded eight-role Crew analysis are implemented as described in [IMPLEMENTATION_LEDGER.md](IMPLEMENTATION_LEDGER.md). The next dependency is an isolated Forge runner with explicit approval bound to immutable base/head snapshots. Curator may classify actual results only after trusted proof and current consent checks. Broader Navigator execution, validated Patch apply, dependency-aware Sentinel, richer opt-in Trace correlation and evaluated Mind behaviors remain later stages. The historical first-slice design below predates the Feed integration.

## First executable slice

One Node 22 / TypeScript package provides a local `kausen` CLI with separate Verdict and Atlas commands. A shared Core reads Git commit snapshots through argument-safe `git` calls, normalizes repository-relative paths, parses supported source using the TypeScript compiler API, and attaches commit and line references. Atlas maps static imports plus detected re-export, dynamic import, and CommonJS edges; unresolved targets are explicit unknowns. Verdict compares direct export sets and named static imports across base and head commits. Both emit versioned JSON or a short text report.

```text
CLI
├── Atlas map ────┐
├── Verdict review ┤
└── Core: Git snapshots, TypeScript/JavaScript parsing, source refs
```

The process is offline and read-only for analyzed repositories. It stores no repository content, invokes no project scripts, and does not call a model or external provider. The CLI modules do not import each other's product logic. An owned temporary Git fixture supplies reproducible verification.

## Later, after observed need

Add working-tree intake, broader module resolution, graph snapshots and impact queries, targeted reproduction with explicit execution controls, local metadata persistence, and optional Crew orchestration. Model and training work remain separate gated research and product milestones. Do not present these as implemented by the first slice.

## Dependency choice

`typescript` supplies the language-native parser and compiler API for the first supported source family; `@types/node` provides type checking for the Node API. TypeScript 5.9.3 is pinned because npm's then-current TypeScript 7 package changed the public API used here. The parser and type definitions add install size and version maintenance but no runtime service; Node's built-in test runner avoids a separate test framework. Runtime analysis uses local Git and the installed parser; the CLI makes no network requests.
