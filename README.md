# Kausen Crew

**Company:** Kausen  
**Team:** Kausen Crew

Kausen Crew is a private repository of reusable AI-assisted software review briefs and the CuraFamily audit material supplied with them. It defines two complementary Codex subagent roles: **Kausen Atlas**, which maps a whole product and reviews cross-cutting architecture, and **Kausen Verdict**, which reviews focused code changes and pull requests.

## Review roles

### Kausen Atlas

Atlas builds a whole-product map before reporting architectural risks. It traces identity and household boundaries, voice and phone ingestion, check-ins, alerts, billing, database writes, external providers, and the journey from marketing pages into the product. It compares implementation behavior with product promises and public privacy and terms pages.

Atlas reports findings with severity, exact file and line, failure path, user impact, confidence, and the smallest fix direction. It distinguishes verified source behavior from deployment-dependent conditions and records the branch, commit, and live pages inspected.

### Kausen Verdict

Verdict focuses on the current branch and recent pull requests. It explains the change, then traces changed entry points through callers, API routes, persistence, and UI to identify regressions, security gaps, data loss, broken flows, performance issues, and authorization problems.

Verdict reports trigger, consequence, confidence, exact file and line, and the smallest fix direction. It separates confirmed defects from configuration-dependent risks, de-duplicates findings from other reviewers, and records the reviewed branch, commit, and checks.

## Shared review rules

- Inspect safely and read-only.
- Do not edit reviewed code or invoke state-changing production endpoints.
- Do not expose secret values.
- State evidence and uncertainty clearly; do not turn a source-level risk into an unsupported claim about production.

## Repository contents

- [`agents/Kausen-Atlas.md`](agents/Kausen-Atlas.md): full whole-repository architecture review brief.
- [`agents/Kausen-Verdict.md`](agents/Kausen-Verdict.md): full focused pull request review brief.
- [`audits/CuraFamily-First-Pass-Audit.md`](audits/CuraFamily-First-Pass-Audit.md): supplied code, product, and landing-page audit snapshot.
- [`audits/CuraFamily-Second-Pass-Findings.md`](audits/CuraFamily-Second-Pass-Findings.md): supplied additional, de-duplicated findings.

## Audit snapshot provenance

The included CuraFamily reports identify the inspected snapshot as `CuraFamily-Health/curafamily`, branch `main`, commit `a3c3360e1d9b24fc1791bf5089f3c661ce5a9e1e`, inspected 13 October 2026. They preserve their original scope and caveats: read-only source review, safe public GET checks, no production mutations, and no tests run. Deployment-specific conditions in the reports were not independently rechecked as part of packaging this repository.

## GitHub repository description

Suggested short description: **Private home for Kausen Crew review agents, architecture briefs, code review guidance, and audit reports.**
