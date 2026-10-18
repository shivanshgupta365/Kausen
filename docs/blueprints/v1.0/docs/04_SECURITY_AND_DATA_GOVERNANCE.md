# 04 — Security, privacy, source permissions and training governance

## Default-deny boundaries

- Local filesystem: read repo paths allowed by user; write only app data directories or approved scratch worktrees.
- Network: disabled unless a source/endpoint is explicitly opted in; never infer that 'public' grants crawling rights.
- Model calls: local-only default; outbound model calls require provider and payload authorization.
- Test execution: repository scripts, pre/post install hooks, build steps and subprocesses are untrusted code; require isolation and scope-matched approval.
- Remote Git: read API with permission only; never push/merge, open issues, comment or deploy silently.
- Training: an **independent** permission from reading/scanning a repository. Revocation must be modeled.

## Scraper source policy

Allowed starter sources: explicitly approved local Git roots, GitHub API resources permitted by scope, publisher RSS/Atom feeds with usage permission, official documentation/release/advisory metadata subject to rights. Do not bypass robots.txt, authentication, anti-bot controls, CAPTCHA, paywalls or rate limits; do not scrape credentials or private developer discussions. Respect per-source caching, backoff, user-agent identity and takedowns.

## Data classes

1. `reference_only`: URL, metadata, official reference snippets within license; retrieval, not default training.
2. `local_engineering_evidence`: hashes, internal graphs, reviewer corrections, approved proofs; user private by default.
3. `training_candidate_quarantine`: rights/consent/verification not yet sufficient.
4. `trainable_approved`: rights, opt-in, quality, secret/PII filtering and lineage recorded.
5. `evaluation_holdout`: permanent frozen no-train fixtures grouped by repo/time/issue lineage.
6. `denied/revoked`: must not be exported for training; downstream manifests invalidated.

## Threats and controls

| Threat | Control | Test |
|---|---|---|
| Prompt injection in repo/PR/RSS | treat as data, no arbitrary tool execution | malicious instruction fixture ignored |
| Credential leakage | regex+entropy+path filters, secret fingerprints only | fake token absent from logs/artifacts |
| Symlink/path traversal | resolve allowed roots and reject escape | symlink escape fixture blocked |
| Command injection | argv allowlist, no shell interpolation | hostile filename safe |
| Malicious tests | sandbox, no network, CPU/time/resource quotas | execution denied absent approval |
| Dataset contamination | confirmed labels, human review, dedup, holdout partition | model guesses do not become ground truth |
| Third-party license misuse | explicit rights policy, source provenance, retention | unknown rights -> reject/quarantine |
| Data exfiltration by inference tool | provider routing consent, payload redaction | cloud route disabled by default |
| Unsafe patch | unapplied proposal, scratch validation, approval on real worktree | original SHA unchanged until approved |
| Erroneous model rollout | frozen evals + shadow/canary + rollback | regression triggers route revert |

## Consent and revocation

Record consent target, scope (`read`, `collect`, `store_evidence`, `train`, `export`), owner, grant date, version, expiration and withdrawal. A repository's read permission does not imply training permission. For multi-author code, rights may require additional review. Provide source-level deletion and derived-data lineage. A trained model cannot be promised instant selective forgetting; remove dataset descendants, stop use and retrain where necessary.

## Local Mac runner safety

A scratch worktree is **not** a security sandbox. Prefer a configured disposable VM/container with verified restrictions; verify Mac platform and runtime support. If only host execution is available, Forge must decline untrusted commands until explicit user authorization for that exact command and scope. Disable network for untrusted execution, limit disk/CPU/memory/wall time, scrub environment and terminate descendants on cancellation.

## Security review cadence

Treat secrets, permissions, model provider payloads, collected source rights and execution boundaries as release-blocking checks at every milestone. Sentinel adds detection; it does not replace baseline platform security.
