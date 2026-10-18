# 01 — System architecture, components and contracts

## Architectural approach

Start as **one local workspace and modular libraries/processes**. Do not begin with a service mesh or eight microservices. Keep bounded contexts for standalone products, with versioned schemas and adapters to a shared core. Existing apps may retain their current frameworks and repositories; do not force monorepo migration during MVP.

```text
Mac CLI / Electron or Web UI / IDE extension / GitHub App (optional)
           |
+----------+---------------------------------------------------+
| Kausen local API gateway + permission broker                |
| local auth / workspace / budgets / audit / schema versions  |
+----+-------------+-----------+-------------+-----------------+
     |             |           |             |
 Verdict         Atlas        Crew          Feed (existing source)
     |             |           |             |
     +-------+-----+-----------+-------------+
             | Kausen Core
             | - snapshot store, content hashing, AST symbol index
             | - typed architecture graph + provenance
             | - evidence ledger and contract compatibility
             | - local retrieval + caches
             | - provider and local model router
             | - consent / policy / evaluation hooks
             +----------------------------+
                                          |
            Crew member libraries: Forge | Navigator | Patch |
                                   Sentinel | Trace | Curator
                                          |
                  Curated rights-approved records -> Kausen Mind
```

## Bounded contexts and their ownership

- **Repo Snapshot service:** repo identity, git tree SHA, commit refs, tracked file allowlist, diff and language detection.
- **Index + Graph:** symbol nodes, API/database edges, code/config evidence and revisions; Atlas owns semantics/UI, Core stores typed structures.
- **Policy broker:** grants, path scopes, command allowlists, runtime/network boundaries, provider/data consent and expiry.
- **Evidence ledger:** immutable runs, proofs, provenance and human dispositions; avoids storing raw sensitive data when not needed.
- **Event/adapter layer:** idempotent ingestion/retrieval of `repo_change`, `finding`, `proof`, `incident`, `feedback`, `dataset_decision`.
- **Retrieval:** local snippets + semantic index where beneficial, supported by exact lexical/code graph matches.
- **Model router:** deterministic first; optional local SLM/LLM; cloud adapters opt-in, logs disabled or protected.
- **Evaluation harness:** versioned fixtures, expected evidence, regression and calibration baselines.

## Storage: minimum viable

- SQLite for local event/evidence and workspace metadata; schema version and WAL mode when appropriate.
- Content-addressed file artifacts for larger indexes/reports under an explicit workspace data directory.
- Use graph tables or a simple graph library first; choose a dedicated graph DB only if measured queries require it.
- Use local vector index only for use cases that outperform lexical/symbol search; no 'vector DB by default'.
- Event stream can be SQLite outbox/poll cursor; do not require Kafka/Redis in local Mac MVP.
- Keep a separate privacy domain for trainable data with retention/deletion lineage.

## Suggested eventual module tree (not a forced initial migration)

```text
kausen/
  apps/cli/                    # Mac-facing CLI + local UI launcher
  products/verdict/            # Code reviews, change contracts
  products/atlas/              # Symbol graph, impacts, migration plans
  crew/forge/ navigator/ patch/ sentinel/ trace/ curator/
  core/contracts/              # JSON Schema, generated types
  core/policy/                 # Approval/token broker and guards
  core/repos/                  # Git snapshots and diffs
  core/graph/                  # Typed graph and provenance
  core/evidence/               # Read/write evidence ledger
  core/models/                 # Local inference and provider adapters
  core/evals/                  # Held-out golden fixtures
  kausen_feed/                 # Existing v0.4 runnable source
  datasets/                   # Local private datasets (gitignored)
  docs/                       # Decisions and status
```

## Error and cancellation contracts

Every adapter must return `succeeded`, `partial`, `needs_approval`, `inconclusive`, `failed`, `cancelled` or `stale_snapshot`. Tool responses must include `coverage`, failure cause, side-effect summary, retryability and immutable `run_id`. Cancellation must not leave uncontrolled child processes or mutate the main worktree.

## Product independence tests

1. Run Verdict review against a fixture while Atlas/Crew binaries are absent; it must succeed with declared coverage limits.
2. Run Atlas index + dependency path while Verdict/Crew binaries are absent.
3. Running Crew must call public internal contracts, not read another product's private database tables directly.
4. Model provider unavailable -> deterministic fallback or clear `partial/failed`; never fake complete output.
5. Version-skew negotiation prevents passing unsafe future payloads into older tools.

## Failure and recovery posture

- Every long-running job has a job ID and checkpoint; retries have an idempotency key.
- Treat test runner and scraper as interruptible processes, not guaranteed always-on services.
- Re-index when graph schema changes or repository content hash no longer matches.
- A bad model release is reversible via routing configuration and pinned evaluation baseline.
- Human-readable output must link to machine evidence rather than replicate unsupported model summaries.
