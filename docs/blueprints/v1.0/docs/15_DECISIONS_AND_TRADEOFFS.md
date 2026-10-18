# 15 — Architecture decision log (proposals to validate)

## ADR-001: Modular monolith / local library architecture first

**Why:** Lower setup, easier Mac runtime/debugging, fewer service permission seams. **Reconsider when:** independent scaling or separate language runtimes require it. **Test:** app remains usable offline with no distributed dependencies.

## ADR-002: Evidence records are first-class types

**Why:** Review commentary without reproducible source/test evidence is hard to trust. **Tradeoff:** artifact storage and schema work. **Test:** every major finding links to evidence or is explicitly hypothetical.

## ADR-003: SQLite + files before graph database/message broker

**Why:** Local-first, simple backups and installation. **Tradeoff:** complex graph queries may need optimization. **Test:** benchmark real fixture graph and events under expected repo size.

## ADR-004: Core graph supports Atlas but doesn't require Atlas UI

**Why:** Verdict and Forge may use shared symbol provenance; Atlas's independent value is architecture-specific user workflows. **Test:** standalone products launch separately.

## ADR-005: No model training in initial product phase

**Why:** Weak data provenance makes self-training harmful. **Gate:** enough rights-cleared, verified labeled records and frozen holdout.

## ADR-006: Test execution never implicitly follows from read permission

**Why:** Building/running arbitrary repositories has real side effects. **Test:** Forge denies without exact approval and suitable runner.

## ADR-007: Data source licensing is separate from access

**Why:** Publicly accessible content need not be trainable or redistributable. **Test:** unknown training rights fail Curator export gate.

## ADR-008: Crew as DAG workflow, not recursive autonomous swarm

**Why:** Bounded cost, interpretable results, easier audits. **Test:** cycle/maximum-step/retry limits stop workflow deterministically.

## ADR-009: Mac local is default, cloud optional

**Why:** Privacy and user ownership; no required GPU. **Tradeoff:** some model training and large scans may exceed resources. **Test:** non-model functionality on baseline local hardware.

## ADR-010: One shared small model vs eight specialized models remains undecided

**Why:** A single compact backbone may simplify memory and maintenance, while isolated specialists may improve narrow accuracy. **Decision evidence:** benchmark quality/resource tradeoffs across tasks after Curator data is ready.
