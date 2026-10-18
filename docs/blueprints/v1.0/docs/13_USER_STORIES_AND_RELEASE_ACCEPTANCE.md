# 13 — End-to-end user stories, acceptance and release gates

## Story A: One developer checks local PR offline

Given a local branch and no external tokens, when the developer invokes Verdict, then the tool produces deterministic findings with source spans, a coverage statement, no uploads and stable results across identical reruns. If Atlas is absent it must still work.

## Story B: Engineer needs architecture impact before changing an API

Given a fixture API contract with two direct consumers and one unknown reflection call, Atlas returns observed paths with source refs, marks reflection uncertainty and proposes migration ordering. No fake runtime observation is invented.

## Story C: Suspected bug is confirmed

Given an approved Forge sandbox on two comparable commits where the same test passes base and fails HEAD, classify introduced regression. Without a runner, classify inconclusive. Never run arbitrary commands on host without approval.

## Story D: Proposal gets a safe minimal fix

Given a confirmed bug and a user request, Patch generates a candidate diff in a scratch copy; Forge verifies improvement. The primary worktree remains untouched until explicit scope approval; failed tests remain visible.

## Story E: Security scan is privacy preserving

Given a fake token inserted in a fixture, Sentinel detects suspected exposure and writes only a safe fingerprint or contextual notice to logs/evidence, not the token. Security issue stays out of general model training.

## Story F: Incident evidence informs but doesn't overclaim

Given synthetic sampled traces around a deployment, Trace creates a release error timeline and impacted services through Atlas; labels correlation not confirmed causation, preserves sampling metadata, and sends a scoped Forge hypothesis plan.

## Story G: User builds a multi-step change plan

Given a target goal and constraints, Navigator emits a finite DAG with owners, approvals, tests and rollback notes; if a step is stale or inconclusive, the workflow cannot be silently marked complete.

## Story H: Training data export is rights aware

Given a proof record with valid consent, verification and human review, Curator can include it in a candidate manifest. Given a public article with unknown training rights, Curator must reject/quarantine training export even if the Feed collector ingested reference metadata. Revocation invalidates downstream manifests.

## Story I: System improves without model training

Given a labeled false-positive case, Verdict rule tuning and dedup changes reduce repeat alert rate on the frozen fixture while retaining recall on seeded true regressions; record the delta. This counts as Kausen intelligence improvement even if no model weights change.

## Story J: Kausen Mind is introduced safely

Given frozen held-out task scores and licensed data, a new specialist model is only routed for that task if it demonstrably exceeds the baseline without unacceptable security/latency regressions; previous route can be restored instantly.

## Release gate table

| Gate | Prototype | Private local beta | Mature local release |
|---|---|---|---|
| Feature tests | seeded fixtures | seeded + authorized repo | broad language/scale coverage |
| Evidence | exact references | repro and audit trail | high-confidence calibration and review UX |
| Security | local-only defaults | permission + sandbox fuzz | threat review + migration/recovery |
| Reliability | basic retries | cancellation + crash tests | backup/rollback and upgrades |
| Usability | CLI | human workflow trials | polished local UI and docs |
| Mind | none required | offline benchmarks | gated specialists optional |

**Stop conditions:** silent data upload; secret logs; unapproved repo execution/write; fabricated test evidence; training rights bypass; loss of existing work; or a major test regression without explicit user decision.
