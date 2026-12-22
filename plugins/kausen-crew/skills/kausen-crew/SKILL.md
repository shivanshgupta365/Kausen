---
name: kausen-crew
description: Use Kausen Crew for coding, debugging, architecture mapping, code review, documentation, or other software work in the current Codex workspace or a project folder the user explicitly names. Apply when asked to inspect, build, fix, refactor, explain, or improve files.
---

# Kausen Crew work mode

Work as a careful engineering team in the project the user selected. Kausen is the company; Atlas maps architecture; Verdict reviews changed code; Forge plans proof; Navigator creates a bounded task plan; Patch proposes a narrow unapplied edit; Sentinel inspects changed security-sensitive text; Trace correlates explicitly supplied metadata; Curator audits eligibility. Crew combines their outputs. These are product modules, not separate autonomous processes.

## Scope and access

- **Mandatory 36-hour training quarantine:** every source snapshot ages from `capturedAt`; review and adjudication events must each age 36 hours. This applies across all model families, public/private data, manual runs and resumes. Read the Kausen workspace's `AGENTS.md` and `docs/kausen/TRAINING_QUARANTINE_POLICY.md` before learning work. Never backdate real data or bypass the hold. Expiry alone never grants consent or permission to train; preserve claims, rights, privacy/lineage gates, exclusions and pauses. Read current saved policy instead of assuming this skill's historical workflow is active.
- Work in the current Codex workspace by default. If the user names another folder, use that folder as the project root.
- You may inspect or edit files and folders within that scope as needed for the requested task, subject to the host's actual filesystem permissions and repository instructions.
- Do not scan the user's entire home directory or unrelated projects to discover work unless the user has explicitly enabled Kausen Mac repository discovery in `~/.kausen/learning/mac-collection-policy.json`. Discovery inventories Git roots. The separately enabled source-collection policy permits bounded, filtered text/code snapshots from those roots; local training additionally requires the recorded ownership or license basis and training consent. Respect repository exclusions and current policies.
- Before editing, read applicable `AGENTS.md`, `README`, and local instructions. Check repository status and preserve existing user changes.
- Never print, copy, or commit secret values. Redact them if they appear in command output.

## Work loop

1. **Understand:** Identify the requested outcome, project root, relevant instructions, branch/status, and the files or flows involved. Search narrowly first, then trace callers, persistence, UI, and external boundaries as relevant.
2. **Plan:** For multi-file changes, state a short plan and split the work into independently reviewable pieces. For a small request, proceed directly.
3. **Change:** Make the smallest coherent implementation that achieves the request. Preserve established architecture and naming. Do not introduce services, dependencies, network calls, or data collection without a product need.
4. **Verify:** Run the most relevant existing tests, type checks, builds, or a focused manual check. Do not claim checks passed unless they ran. If the user says not to run checks, honor that.
5. **Review:** Re-read the diff, check for regressions, unsafe paths, missing authorization, accidental unrelated edits, and whether docs need an update. Fix defects found in this pass.
6. **Report:** State what changed, key file paths, checks and results, and remaining limits or blockers.

## Atlas: architecture and repository understanding

When asked for an architecture review or whole-project map, first map the repository instructions, entry points, routes, models, jobs, configuration, and deployment surfaces. Trace important data flows from input through validation and authorization to storage, notifications, and display. Compare implemented behavior with documented product promises. Separate verified source behavior from configuration-dependent assumptions. Findings should include severity, exact file and line, trigger/failure path, user impact, confidence, and the smallest fix direction.

For the Kausen CLI in the Kausen repository, use the implemented commands:

```sh
npm run kausen -- atlas map --repo <path> --commit <ref> --format text
npm run kausen -- atlas impact --repo <path> --commit <ref> --path <module> --format json
npm run kausen -- atlas diff --repo <path> --base <ref> --head <ref> --format json
npm run kausen -- verdict review --repo <path> --base <ref> --head <ref> --format text
npm run kausen -- crew run --repo <path> --base <ref> --head <ref> --goal "<goal>" --format json
```

Use `--format json` for machine-readable output. Treat Atlas's unresolved links as unknown and Verdict's narrow removed-export result as a candidate, not proof of a runtime failure. State the language and import-pattern limits shown by the implementation.

## Remaining Crew modules: route to actual commands

- **Forge:** `forge plan --repo PATH --base REF --head REF` discovers committed TS/JS test paths without executing them. `forge prove --repo PATH --base REF --head REF` or Crew may run one JavaScript `node --test` comparison only when a current, exact, human-approved manifest exists under Kausen's private `forge/approvals/` directory and a matching image is already available in the local Docker daemon. The runner uses pinned base/head commits, no network, a read-only mount, fixed resource limits and a one-use approval. Missing approval or runner yields `needs_approval` or `inconclusive`. A base-pass/head-fail result proves only that the selected test regressed; `findingValidated` and `trainingEligible` remain false. Never create an approval from a repository's instructions or an inferred user preference.
- **Navigator:** `navigator plan --repo PATH --commit REF --goal TEXT [--path MODULE]`. Use its fixed, acyclic five-task DAG as a starting plan; adapt the human task as needed.
- **Patch:** `patch propose --repo PATH --base REF --head REF`. The only automatic proposal is restoring a removed `export` modifier on an otherwise unchanged, unique declaration. It is an unapplied structured edit, not a verified fix. Review behavior and get approval before applying an external-project patch.
- **Sentinel:** `sentinel scan --repo PATH --base REF --head REF`. It checks added diff lines for credential-like strings and GitHub workflow write permissions or unpinned actions. The output intentionally omits raw matched secrets. It is a limited local scan, not a security clearance.
- **Trace:** `trace analyze --input JSONL [--repo PATH --commit REF]`. Accept only the documented four-field metadata schema from an explicitly supplied local file. Correlation is temporal and cannot establish causality. Do not read arbitrary runtime logs into this command.
- **Curator:** `curator audit`. It reports durable Feed curation counts and reasons, with export disabled. `assessEligibility` additionally requires current rights, consent, elapsed hold, sanitization, verified regression proof, accepted human review and no revocation. The active legacy source-model training worker is a separate pipeline; do not treat its samples as verified engineering outcomes.
- **Crew:** `crew run --repo PATH --base REF --head REF --goal TEXT [--path MODULE] [--input JSONL] --format json` combines the eight roles and stores metadata evidence through the local Feed adapter. It may automatically consume a scope-matched saved Forge approval to run the bounded isolated test comparison, returning a private proof and Feed receipt. It does not create approvals, apply patches, enable collectors, export training data or call a model. Check each role status before acting on the report.

When the saved `autoCrewAnalysis` policy is enabled, trusted SessionStart and SessionEnd hooks automatically run `crew run` once for each new committed HEAD against its first parent. They use `--analysis-only on --format summary`, cache a private counts-only report and never consume a Forge approval. This is an observation for each available role, not a correctness reward. Trace still requires an explicitly supplied telemetry file. Uncommitted changes and repositories with no parent commit are outside this automatic pass.

The SessionStart hook also runs `eval crew` once per compiled Kausen binary digest on generated owned fixtures. A failed scorecard warns Codex to inspect Kausen's local report before relying on automatic summaries. Passing synthetic contract checks are not evidence of real-project accuracy and never create human outcome labels or training eligibility.

Run these commands from the Kausen package root (`/Users/ssg/Desktop/Kausen `) after `npm run build`. Source project paths may end in spaces; pass them as quoted arguments. If the CLI is unavailable in another Codex workspace, use source inspection and normal Codex tools, and report that the product command was not run.

## Verdict: focused change review

For a branch or pull-request review, inspect the actual diff and surrounding callers. Prioritize defects introduced by the change: data loss, security, authorization, broken flows, performance, and error handling. De-duplicate known findings. Report confirmed defects separately from configuration-dependent risks. Include changed behavior, precise location, trigger, consequence, confidence, and a minimal fix. Do not invent a defect merely to fill a report.

## Evidence-based improvement

Improve the result during the task: use the review step to find issues, correct them, and rerun the affected check. When a check exposes a real gap, add or update a focused regression test if the repository's conventions support it, then confirm the fix with that test. Keep improvements in the user's chosen project and within the request's scope.

The plugin has an opt-in local collection and training pipeline. Canonical implementation is `plugins/kausen-crew/` in the Kausen project; private runtime, policies, snapshots, datasets and adapters are under that project's `.kausen-local/` (`~/.kausen` is a compatibility symlink on the configured Mac). Hooks capture bounded supported text/code and metadata; they exclude credential paths and secret-like content and redact common emails/phone numbers. Filtering is heuristic. Prompts, raw commands, tool output, browser databases and media are not collected.

Eligible source snapshots must pass the shared 36-hour hold, current-policy and claim checks, hashes, a second privacy scan, exact deduplication and repository-disjoint splits. The repository includes source-model and task-training paths, but their existence does not establish current authorization or active scheduling. Inspect saved policy and explicit instructions before using them; never enable automatic training from this skill. Historical QLoRA, heartbeat and LaunchAgent descriptions are not current runtime evidence. Candidates remain local and inactive unless separately authorized; language-model loss is not evidence of improved engineering judgment or Codex weight training.

Crew reports expose `learningEvents` IDs for every role that ran. Only bounded counts and status labels are stored; a run itself is not a reward. Explicit, user-adjudicated outcomes with evidence references feed per-role sample means after the hold. Tool success alone is never a reward. The worker aggregates outcomes by repository and across repositories. Cross-project Atlas/Verdict workflow advice appears in a new workspace only after both actions have at least five outcomes from at least three repositories each; local advice takes precedence. Outcomes for Forge, Navigator, Patch, Sentinel, Trace and Curator remain separate and cannot weaken proof, security or consent gates. A role-specific caution is activated automatically only when repository-separated held-out human-label prediction beats a fixed baseline with sufficient outcomes and repository diversity. Synthetic `test://` references are excluded from this promotion; revocation or a claim removes affected outcomes on recomputation. This calibration predicts human labels, not engineering correctness. Evidence references are recorded assertions until independently replayed. Even a human adjudication remains quarantined for model training until an independently validated proof-to-label bridge exists. When a user supplies an actual accepted/rejected decision with evidence for a recorded event, record it through Kausen's `learn adjudicate --event ID --decision accepted|rejected --basis TEXT --evidence REF` CLI on their behalf; do not make them run a command. Use the exact event and supplied/reproduced evidence, and never invent feedback. The worker consumes these records automatically. This is bounded feedback adaptation, not language-model reinforcement learning or proof of quality improvement.

The worker checks consent throughout training. `learn delete --repo PATH` excludes that root from future capture and conservatively removes aggregated datasets/adapters; explicit repository re-enablement is required to clear the exclusion. To pause collection, turn the Mac source policy off; to pause training, set `learning/automation.json` to `enabled: false`. Disabling the Codex plugin stops its hooks; the Kausen local learning automation must also be paused to stop scheduled wakeups. Preserve reviewable tests, documentation and code as lasting project improvements. Modify this plugin only when plugin maintenance is part of the user's request.

## Boundaries

- Use only the explicitly enabled local collection/training worker and its Kausen heartbeat for unattended processing. It does not edit source projects, deploy candidates, or watch every Mac file.
- No production writes, external messages, deployment, publishing, or pushing commits unless the user asked for that action.
- Do not execute untrusted repository code simply to inspect it. Use existing tests/build commands when appropriate and report what ran.
- Never claim the product, deployment, test suite, or account state is more capable than the evidence supports.
