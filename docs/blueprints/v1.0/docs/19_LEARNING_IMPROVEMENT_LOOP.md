# 19 — How Kausen gets measurably better over time

## Improvement loop

```text
Engineer asks real question / changes code
    -> deterministic/graph/model-assisted tool produces evidence-linked result
    -> tests and human feedback validate or reject it
    -> outcome persisted with provenance, confidence, repo snapshot and policy
    -> Curator detects duplicates, permission issues and conflicting labels
    -> update rule/graph/parser/UX first if cheapest sufficient fix
    -> frozen eval suite measures precision/recall/latency/resource delta
    -> only if justified: route a specialist local model or finetune
    -> rollback if regressions; version every release
```

## Three equally valid forms of 'learning'

1. **Software refinement:** fixes to parsers, rules, retrieval, graph edges and test selectors. No weight update needed.
2. **Dynamic memory:** store verified per-repo findings, engineering decisions and graph snapshots for retrieval; controlled expiration.
3. **Model learning:** curated approved examples used to train/evaluate specialized weights in a separate explicitly authorized workflow.

## Do not reward wrong proxies

Number of PR comments, lines scraped, generated tests, embeddings stored, agents spawned or tokens consumed do not themselves measure correctness or value. Require held-out human-labeled engineering outcomes.

## Suggested feedback events

`finding_confirmed`, `finding_rejected`, `bug_reproduced`, `test_flaky`, `patch_accepted`, `patch_rejected`, `architecture_edge_verified`, `impact_missed`, `root_cause_confirmed`, `training_consent_revoked`. Every event includes source and human identity or anonymized reviewer key, time, code snapshot, evidence references and deletion policy.

## Regression policy

A candidate improvement ships only if it passes relevant baseline fixtures, meets accuracy/safety thresholds and has a clear rollback. Test false negatives, not just reduced false positives. Keep evaluation holdouts isolated from iterative prompt/rule tuning where possible.
