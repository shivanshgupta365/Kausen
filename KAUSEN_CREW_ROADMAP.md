# KAUSEN CREW — Role roadmap and standalone product boundaries

**Parent:** Kausen | **Software products:** Verdict and Atlas | **Orchestration:** Crew | **Learning/model family:** Kausen Mind

Kausen Crew is an optional team assembled from small typed capabilities. It is not an excuse to replace working software with a framework of autonomous agents. Verdict and Atlas are the only initial standalone products. Maintain their independent CLIs/APIs, error handling, deployment, and tests.

| Role | Core job | Suggested maturity |
|---|---|---|
| Verdict | Audit code changes, separate suspected/verified issues | Preserve/refine existing app |
| Atlas | Model dependencies, explain downstream impact | Preserve/refine existing app |
| Forge | Reproduce and verify regressions in a sandbox | First added capability |
| Navigator | Scope and orchestrate finite-state workflows | After reliable tool contracts |
| Patch | Propose small fixes with approvals and tests | After proof engine |
| Sentinel | Apply security policies and analyze vulnerabilities | Later |
| Trace | Interpret explicitly connected runtime signals | Later |
| Curator | Govern consent, label and evaluate learning examples | Data-library now, product role later |

**Crew workflow:** user request → Atlas map → Verdict review → Forge proof → optional Patch → human approval → replayed verification → Curator eligibility check. Unknown impact and unproven claims remain explicit. Execution is permission-gated and can be cancelled.

**No product pricing or GTM work. No unapproved code upload, destructive action, model training or repository rename.**
