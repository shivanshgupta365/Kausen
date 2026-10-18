# 00 — North Star, product map, scope and end-state

## North star

Kausen is **Engineering Intelligence Software**: a platform that can inspect and explain real software systems, plan responsible changes, provide test-backed evidence, produce controlled fixes, understand runtime outcomes and improve its specialist models only through eligible verified experiences.

**Tagline:** Engineering intelligence that learns from evidence.

## Four layers

```text
  Standalone user software                     Optional composed workflows
+----------------------+  +----------------------+  +--------------------+
| VERDICT              |  | ATLAS                |  | KAUSEN CREW        |
| review / change risk |  | architecture / impact|  | navigation & gates |
+----------+-----------+  +-----------+----------+  +----------+---------+
           \                         /                        /
            +-----------------------+------------------------+
                                    |
                       +------------v-------------+
                       | KAUSEN CORE              |
                       | snapshots/graph/policy   |
                       | event/evidence/model API |
                       +------+--------------+----+
                              |              |
                   +----------v--+       +---v-------------------+
                   | KAUSEN FEED |       | KAUSEN MIND           |
                   | collectors  |       | selective SLM routing |
                   | local store |       | model/eval registry   |
                   +-------------+       +-----------------------+

    Crew's six additional modules: Forge, Navigator, Patch, Sentinel, Trace, Curator
```

## All eight roles and their jobs

| Role | Core job | Runs without the others? | External side-effect policy |
|---|---|---|---|
| Verdict | Review code changes and rank actionable risks | Yes; standalone product | Read-only by default |
| Atlas | Map architecture, contracts and change impact | Yes; standalone product | Read-only by default |
| Forge | Reproduce issues and attribute regressions | Planning yes; runs only after approval | Explicit sandbox authorization |
| Navigator | Plan bounded tasks and coordinate Crew | Yes for planning | Dispatch gate; no arbitrary writes |
| Patch | Propose/validate minimal corrections | Propose yes | Human approval for applying writes |
| Sentinel | Check secrets, deps, CI and risky changes | Yes for local checks | Never emit plaintext secrets |
| Trace | Correlate sanitized runtime evidence to code | Yes for imported fixtures | Read-only and opt-in telemetry |
| Curator | Decide if verified records can become training data | Yes for eligibility review | Rights, consent, human review |

## End-state vision, not a promise of timelines

An engineer can open a local workspace, inspect a live architecture map, ask which subsystems a proposed migration affects, review the resulting PR with confident and falsifiable findings, reproduce regressions in a safe sandbox, accept a minimal patch, compare post-release evidence and (only if authorized) add the resulting experience to a versioned learning corpus. On supported hardware, smaller Kausen-owned specialist models take over bounded tasks when their held-out results prove sufficient; deterministic analyzers remain mandatory.

## Design priorities

1. Trustworthiness over coverage claims; every important statement explains its evidence and its uncertainty.
2. Real software products rather than an 'eight agents' demo.
3. Small, testable, permission-gated incremental work on existing AgentCode and AgentArch repos.
4. Model-agnostic now, selective specialized models later; **not** a general from-scratch coding model from a few repositories.
5. Separate `reference knowledge`, `engineering evidence`, and `training-eligible examples` in storage, policy and UI.
6. User ownership: local deletion, opt-in routes, exportability, provider abstraction, versioned datasets and policies.

## Out of scope

No pricing, billing, GTM, marketing, fundraising or artificial branding campaigns. No fully autonomous production deployment, no live malware/restricted crawling, no automatic private-source cloud uploads, and no model training by default.
