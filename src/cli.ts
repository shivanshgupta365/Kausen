#!/usr/bin/env node
import { mapRepository } from "./atlas/map.js";
import { reviewCommits } from "./verdict/review.js";
import { reviewWithEvidence } from "./core/evidence.js";
import { impactRepository, diffRepositoryGraphs } from "./atlas/impact.js";
import { planProofs } from "./forge/plan.js";
import { runApprovedProof } from "./forge/run.js";
import { planWork } from "./navigator/plan.js";
import { proposePatches } from "./patch/propose.js";
import { scanDiff } from "./sentinel/scan.js";
import { analyzeTrace } from "./trace/analyze.js";
import { auditFeed } from "./curator/audit.js";
import { runCrew, summarizeCrew } from "./crew/run.js";
import { evaluateCrewFixture } from "./eval/crew.js";
import { addContextRoot, indexContextRoots, listContextRoots, removeContextRoot, searchContext } from "./core/context.js";
import { adjudicateLearningEvent, deleteLearningData, getMacCollectionPolicy, listLearningEvents, listLearningPolicies, recordAnalysisEvent, setMacCollectionPolicy, setTrainingPolicy } from "./core/learning.js";
import { inspectModelReadiness } from "./core/model-readiness.js";

const USAGE = `Kausen local CLI

Usage:
  kausen atlas map [--repo PATH] [--commit REF] [--format text|json]
  kausen verdict review --base REF [--head REF] [--repo PATH] [--format text|json]
  kausen evidence review --base REF [--head REF] [--repo PATH] [--format text|json]
  kausen atlas impact --path MODULE [--repo PATH] [--commit REF] [--depth 1..5] [--format text|json]
  kausen atlas diff --base REF --head REF [--repo PATH] [--format text|json]
  kausen forge plan --base REF [--head REF] [--repo PATH] [--format text|json]
  kausen forge prove --base REF [--head REF] [--repo PATH] [--format text|json]
  kausen navigator plan --goal TEXT [--path MODULE] [--repo PATH] [--commit REF] [--format text|json]
  kausen patch propose --base REF [--head REF] [--repo PATH] [--format text|json]
  kausen sentinel scan --base REF [--head REF] [--repo PATH] [--format text|json]
  kausen trace analyze --input JSONL [--repo PATH] [--commit REF] [--format text|json]
  kausen curator audit [--format text|json]
  kausen crew run --base REF [--head REF] --goal TEXT [--path MODULE] [--input JSONL] [--repo PATH] [--analysis-only on] [--format text|json|summary]
  kausen eval crew [--format text|json]
  kausen mind status --task crew_decision|speech_analysis [--format text|json]
  kausen context add --repo PATH
  kausen context list [--format text|json]
  kausen context index [--format text|json]
  kausen context search --query TEXT [--format text|json]
  kausen context remove --repo PATH
  kausen learn policy --repo PATH --training on|off [--rights BASIS] [--license ID]
  kausen learn mac-policy --discover-repositories on|off [--collect-source on|off] [--training-consent on|off]
  kausen learn status [--repo PATH] [--format text|json]
  kausen learn adjudicate --event ID --decision accepted|rejected --basis TEXT [--evidence REF]
  kausen learn delete --repo PATH

Analysis runs are recorded locally as structured metadata. Training is denied by default; consent and repository license eligibility are separate gates. No source text, prompts, or tool output are stored in the learning ledger.`;

function parseOptions(args: string[]): Map<string, string> {
  const options = new Map<string, string>();
  const allowed = new Set(["--repo", "--commit", "--base", "--head", "--format", "--query", "--training", "--license", "--rights", "--event", "--decision", "--basis", "--evidence", "--discover-repositories", "--collect-source", "--training-consent", "--goal", "--path", "--depth", "--input", "--analysis-only", "--task"]);
  for (let i = 0; i < args.length; i += 2) {
    const key = args[i];
    const value = args[i + 1];
    if (!allowed.has(key) || !value || value.startsWith("--") || options.has(key)) {
      throw new Error(`Invalid option: ${key ?? "missing"}`);
    }
    options.set(key, value);
  }
  return options;
}

function main(args: string[]): void {
  if (args.includes("--help") || args.length === 0) {
    process.stdout.write(`${USAGE}\n`);
    return;
  }
  const [product, command, ...rest] = args;
  const options = parseOptions(rest);
  const format = options.get("--format") ?? "text";
  if (format !== "text" && format !== "json" && !(product === "crew" && command === "run" && format === "summary")) throw new Error(`Unsupported format: ${format}`);
  if (product === "mind" && command === "status") {
    const task = options.get("--task");
    if ((task !== "crew_decision" && task !== "speech_analysis") || [...options.keys()].some((key) => key !== "--task" && key !== "--format"))
      throw new Error("Usage: kausen mind status --task crew_decision|speech_analysis [--format text|json]");
    const result = { schema: "kausen.mind.capability.v1", ...inspectModelReadiness(task) };
    if (format === "json") process.stdout.write(`${JSON.stringify(result)}\n`);
    else process.stdout.write(`Kausen Mind ${task}: ${result.status}; ${result.reason}; inference used: no\n`);
    return;
  }
  if (product === "eval" && command === "crew") {
    if ([...options.keys()].some((key) => key !== "--format")) throw new Error("Crew evaluation accepts only --format");
    const result = evaluateCrewFixture();
    if (format === "json") process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    else {
      process.stdout.write(`Kausen Crew owned-fixture evaluation: ${result.status}\n`);
      for (const role of result.roles) process.stdout.write(`${role.role}: ${role.passed}/${role.total} contract checks\n`);
      process.stdout.write("No real-project accuracy or model-quality claim.\n");
    }
    if (result.status !== "passed") process.exitCode = 1;
    return;
  }
  if (product === "context") {
    if (command === "add") {
      const repoPath = options.get("--repo");
      if (!repoPath || options.size !== 1) throw new Error("Usage: kausen context add --repo PATH");
      const root = addContextRoot(repoPath);
      process.stdout.write(`Registered ${root.path} for local analysis (${root.repoId}).\n`);
      return;
    }
    if (command === "list") {
      if ([...options.keys()].some((key) => key !== "--format")) throw new Error("Usage: kausen context list [--format text|json]");
      const roots = listContextRoots();
      if (format === "json") process.stdout.write(`${JSON.stringify({ schemaVersion: 1, roots }, null, 2)}\n`);
      else if (roots.length === 0) process.stdout.write("No local context roots registered. Add one with: kausen context add --repo PATH\n");
      else for (const root of roots) process.stdout.write(`${root.path} (${root.repoId}) added ${root.addedAt}\n`);
      return;
    }
    if (command === "index") {
      if ([...options.keys()].some((key) => key !== "--format")) throw new Error("Usage: kausen context index [--format text|json]");
      const result = indexContextRoots();
      if (format === "json") process.stdout.write(`${JSON.stringify({ schemaVersion: 1, ...result }, null, 2)}\n`);
      else {
        for (const item of result.results) process.stdout.write(`Indexed ${item.path}@${item.commitSha}: ${item.modules} modules, ${item.imports} imports\n  ${item.indexPath}\n`);
        for (const item of result.errors) process.stdout.write(`Could not index ${item.path}: ${item.error}\n`);
        if (result.results.length === 0 && result.errors.length === 0) process.stdout.write("No local context roots registered. Add one with: kausen context add --repo PATH\n");
      }
      if (result.errors.length > 0) process.exitCode = 1;
      return;
    }
    if (command === "search") {
      const query = options.get("--query");
      if (!query || [...options.keys()].some((key) => key !== "--query" && key !== "--format")) {
        throw new Error("Usage: kausen context search --query TEXT [--format text|json]");
      }
      const result = searchContext(query);
      if (format === "json") process.stdout.write(`${JSON.stringify({ schemaVersion: 1, ...result }, null, 2)}\n`);
      else if (result.matches.length === 0) process.stdout.write(`No indexed context matched: ${query}\n`);
      else {
        for (const match of result.matches) {
          process.stdout.write(`${match.repositoryPath}/${match.filePath} @ ${match.snapshot}\n`);
          for (const item of match.exports) process.stdout.write(`  export ${item.name} at line ${item.line}\n`);
          for (const item of match.imports) process.stdout.write(`  import ${item.specifier}${item.names.length ? ` {${item.names.join(", ")}}` : ""} at line ${item.line} [${item.status}]\n`);
        }
        if (result.truncated) process.stdout.write("Results capped at 100 modules. Narrow the query.\n");
      }
      return;
    }
    if (command === "remove") {
      const repoPath = options.get("--repo");
      if (!repoPath || options.size !== 1) throw new Error("Usage: kausen context remove --repo PATH");
      const removed = removeContextRoot(repoPath);
      process.stdout.write(`Removed local context and its indexes for ${removed}.\n`);
      return;
    }
  }
  if (product === "learn") {
    if (command === "mac-policy") {
      const discovery = options.get("--discover-repositories");
      const collection = options.get("--collect-source") ?? "off";
      const trainingConsent = options.get("--training-consent");
      if ((discovery !== "on" && discovery !== "off") || (collection !== "on" && collection !== "off") || (trainingConsent !== undefined && trainingConsent !== "on" && trainingConsent !== "off") || [...options.keys()].some((key) => !["--discover-repositories", "--collect-source", "--training-consent"].includes(key))) {
        throw new Error("Usage: kausen learn mac-policy --discover-repositories on|off [--collect-source on|off] [--training-consent on|off]");
      }
      const policy = setMacCollectionPolicy(discovery === "on", collection === "on", trainingConsent === undefined ? undefined : trainingConsent === "on");
      process.stdout.write(`Git repository discovery ${policy.discoverGitRepositories ? "enabled" : "disabled"} for ${policy.scope}; source collection: ${policy.contentCollection}; Mac-wide user training consent: ${policy.userAttestedTrainingConsent ? "recorded" : "off"}. Unknown repository licenses remain quarantined.\n`);
      return;
    }
    if (command === "policy") {
      const repoPath = options.get("--repo");
      const training = options.get("--training");
      if (!repoPath || (training !== "on" && training !== "off") || [...options.keys()].some((key) => !["--repo", "--training", "--license", "--rights"].includes(key))) {
        throw new Error("Usage: kausen learn policy --repo PATH --training on|off [--rights BASIS] [--license ID]");
      }
      const policy = setTrainingPolicy(repoPath, training === "on", options.get("--license"), options.get("--rights"));
      process.stdout.write(`Training ${policy.trainingConsent ? "enabled" : "disabled"} for ${policy.repositoryPath} (${policy.repoId}).\n`);
      return;
    }
    if (command === "status") {
      const repoPath = options.get("--repo");
      if ([...options.keys()].some((key) => !["--repo", "--format"].includes(key))) throw new Error("Usage: kausen learn status [--repo PATH] [--format text|json]");
      const policies = listLearningPolicies(repoPath);
      const events = listLearningEvents(repoPath);
      const summary = {
        schemaVersion: 1,
        macCollectionPolicy: getMacCollectionPolicy(),
        policies,
        eventCounts: {
          total: events.length,
          trainingDenied: events.filter((event) => event.effectiveEligibility === "training_denied").length,
          quarantined: events.filter((event) => event.effectiveEligibility === "quarantined").length,
          eligible: events.filter((event) => event.effectiveEligibility === "eligible").length,
        },
        events,
      };
      if (format === "json") process.stdout.write(`${JSON.stringify(summary, null, 2)}\n`);
      else {
        process.stdout.write(`Learning ledger: ${events.length} events; ${summary.eventCounts.eligible} eligible, ${summary.eventCounts.quarantined} quarantined, ${summary.eventCounts.trainingDenied} denied.\n`);
        for (const policy of policies) process.stdout.write(`Training ${policy.trainingConsent ? "on" : "off"}: ${policy.repositoryPath}${policy.licenseId ? ` [${policy.licenseId}]` : ""}\n`);
        for (const event of events) process.stdout.write(`${event.eventId} ${event.eventType} ${event.commitSha} [${event.effectiveEligibility}]\n`);
      }
      return;
    }
    if (command === "adjudicate") {
      const eventId = options.get("--event");
      const decision = options.get("--decision");
      const basis = options.get("--basis");
      if (!eventId || (decision !== "accepted" && decision !== "rejected") || !basis || [...options.keys()].some((key) => !["--event", "--decision", "--basis", "--evidence"].includes(key))) {
        throw new Error("Usage: kausen learn adjudicate --event ID --decision accepted|rejected --basis TEXT [--evidence REF]");
      }
      const event = adjudicateLearningEvent({ eventId, decision, basis, evidenceRef: options.get("--evidence") });
      process.stdout.write(`Recorded ${event.decision} adjudication for ${event.parentEventId}; current eligibility: ${event.eligibility}.\n`);
      return;
    }
    if (command === "delete") {
      const repoPath = options.get("--repo");
      if (!repoPath || options.size !== 1) throw new Error("Usage: kausen learn delete --repo PATH");
      const result = deleteLearningData(repoPath);
      process.stdout.write(`Deleted ${result.deletedEvents} learning events and the training policy for ${repoPath} (${result.repoId}).\n`);
      return;
    }
  }
  const repo = options.get("--repo") ?? ".";
  const only = (...keys: string[]) => [...options.keys()].every((key) => [...keys, "--format"].includes(key));
  const printResult = (result: unknown, summary: string) => process.stdout.write(format === "json" ? `${JSON.stringify(result, null, 2)}\n` : `${summary}\n`);
  const base = options.get("--base");
  const head = options.get("--head") ?? "HEAD";
  if (product === "atlas" && command === "impact") {
    const target = options.get("--path");
    if (!target || !only("--path", "--repo", "--commit", "--depth")) throw new Error("Atlas impact requires --path MODULE");
    const result = impactRepository(repo, options.get("--commit") ?? "HEAD", target, Number(options.get("--depth") ?? "3"));
    printResult(result, `Atlas impact ${result.snapshot.commitSha}: ${result.paths.length} downstream modules, ${result.unknownRelationships} unknown relationships${result.truncated ? " (truncated)" : ""}`);
    return;
  }
  if (product === "atlas" && command === "diff") {
    if (!base || !options.get("--head") || !only("--base", "--head", "--repo")) throw new Error("Atlas diff requires --base REF --head REF");
    const result = diffRepositoryGraphs(repo, base, head);
    printResult(result, `Atlas graph diff: ${result.added.length} added, ${result.removed.length} removed, ${result.unknown} unknown at head`);
    return;
  }
  if (product === "forge" && command === "plan") {
    if (!base || !only("--base", "--head", "--repo")) throw new Error("Forge plan requires --base REF");
    const review = reviewCommits(repo, base, head);
    const result = planProofs(repo, review);
    printResult({ schema: "kausen.forge.plans.v1", baseSha: review.baseSha, headSha: review.headSha, plans: result }, `Forge: ${result.length} plans; execution requires an approved isolated runner`);
    return;
  }
  if (product === "forge" && command === "prove") {
    if (!base || !only("--base", "--head", "--repo")) throw new Error("Forge prove requires --base REF");
    const review = reviewCommits(repo, base, head);
    const plans = planProofs(repo, review);
    const proofs = plans.map((plan) => runApprovedProof(repo, plan));
    printResult({ schema: "kausen.forge.proofs.v1", baseSha: review.baseSha, headSha: review.headSha, proofs },
      `Forge: ${proofs.length} proofs; ${proofs.filter((proof) => proof.status === "confirmed_regression").length} confirmed regressions; ${proofs.filter((proof) => proof.status === "needs_approval").length} need approval`);
    return;
  }
  if (product === "navigator" && command === "plan") {
    const goal = options.get("--goal");
    if (!goal || !only("--goal", "--path", "--repo", "--commit")) throw new Error("Navigator plan requires --goal TEXT");
    const result = planWork(repo, options.get("--commit") ?? "HEAD", goal, options.get("--path"));
    printResult(result, `Navigator ${result.planId}: ${result.tasks.length} bounded tasks at ${result.commitSha}`);
    return;
  }
  if (product === "patch" && command === "propose") {
    if (!base || !only("--base", "--head", "--repo")) throw new Error("Patch propose requires --base REF");
    const review = reviewCommits(repo, base, head);
    const result = proposePatches(repo, review);
    printResult({ schema: "kausen.patch.proposals.v1", baseSha: review.baseSha, headSha: review.headSha, proposals: result }, `Patch: ${result.filter((item) => item.status === "proposed").length} structured proposals, ${result.filter((item) => item.status === "needs_design").length} needing design; none applied`);
    return;
  }
  if (product === "sentinel" && command === "scan") {
    if (!base || !only("--base", "--head", "--repo")) throw new Error("Sentinel scan requires --base REF");
    const result = scanDiff(repo, base, head);
    printResult(result, `Sentinel: ${result.findings.length} pattern findings in changed text; no advisory lookup`);
    return;
  }
  if (product === "trace" && command === "analyze") {
    const input = options.get("--input");
    if (!input || !only("--input", "--repo", "--commit")) throw new Error("Trace analyze requires --input JSONL");
    const result = analyzeTrace(input, options.has("--repo") ? repo : undefined, options.get("--commit"));
    printResult(result, `Trace: ${result.records} explicit local metadata events; ${result.releases.length} releases; correlation only`);
    return;
  }
  if (product === "curator" && command === "audit") {
    if (!only()) throw new Error("Curator audit accepts only --format");
    const result = auditFeed();
    printResult(result, `Curator: ${result.stored} stored, ${result.quarantined} quarantined, ${result.eligible} eligible; export disabled`);
    return;
  }
  if (product === "crew" && command === "run") {
    const goal = options.get("--goal");
    const analysisOnly = options.get("--analysis-only");
    if (!base || !goal || (analysisOnly !== undefined && analysisOnly !== "on") || !only("--base", "--head", "--goal", "--path", "--input", "--repo", "--analysis-only")) throw new Error("Crew run requires --base REF --goal TEXT; --analysis-only accepts on");
    const result = runCrew(repo, base, head, goal, options.get("--path"), options.get("--input"), analysisOnly !== "on");
    if (format === "summary") { process.stdout.write(`${JSON.stringify(summarizeCrew(result, analysisOnly === "on"))}\n`); return; }
    printResult(result, `Kausen Crew ${result.runId}: ${result.status}; ${result.roles.verdict.findings.length} export candidates, ${result.roles.verdict.lifecycleCandidates.length} lifecycle candidates, ${result.roles.sentinel.scan.findings.length} Sentinel findings, ${result.roles.curator.receipts.length} Feed receipts`);
    return;
  }
  if (product === "evidence" && command === "review") {
    if (!base || options.has("--commit") || [...options.keys()].some((key) => !["--base", "--head", "--repo", "--format"].includes(key))) {
      throw new Error("Usage: kausen evidence review --base REF [--head REF] [--repo PATH] [--format text|json]");
    }
    const result = reviewWithEvidence(repo, base, options.get("--head") ?? "HEAD");
    if (format === "json") process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    else {
      process.stdout.write(`Kausen evidence ${result.baseSha}..${result.headSha}: ${result.findings.length} export candidates, ${result.lifecycleCandidates.length} lifecycle candidates, ${result.atlas.relationshipCount} Atlas relationships\n`);
      for (const finding of result.findings) {
        const plan = result.forgePlans.find((item) => item.findingId === finding.id);
        process.stdout.write(`- ${finding.title} [candidate; Forge ${plan?.status ?? "inconclusive"}]\n`);
        for (const ref of finding.sourceRefs) process.stdout.write(`  ${ref.path}:${ref.line}@${ref.commitSha}\n`);
      }
      for (const candidate of result.lifecycleCandidates) {
        process.stdout.write(`- ${candidate.title} [candidate; ${candidate.rule}; no Forge proof]\n`);
        for (const ref of candidate.sourceRefs) process.stdout.write(`  ${ref.path}:${ref.line}@${ref.commitSha}\n`);
      }
      for (const gap of result.coverageGaps) process.stdout.write(`Coverage gap: ${gap}\n`);
      process.stdout.write(`Feed: ${result.feed.inserted} stored, ${result.feed.duplicates} replayed; ${result.feed.receipts.length} receipts; training denied\n`);
    }
    return;
  }
  if (product === "atlas" && command === "map") {
    if (options.has("--base") || options.has("--head")) throw new Error("Atlas map accepts --commit, not --base or --head");
    const result = mapRepository(repo, options.get("--commit") ?? "HEAD");
    const learningEvent = recordAnalysisEvent({
      repoPath: repo,
      commitSha: result.snapshot.commitSha,
      eventType: "atlas_map",
      summary: { moduleCount: result.modules.length, importCount: result.imports.length, warningCount: result.warnings.length },
    });
    if (format === "json") {
      process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    } else {
      process.stdout.write(`Atlas map ${result.snapshot.commitSha}\n`);
      process.stdout.write(`${result.modules.length} modules, ${result.imports.length} imports\n`);
      for (const item of result.imports) {
        process.stdout.write(`${item.from}:${item.sourceRef.line} -> ${item.to ?? item.specifier} [${item.status}]\n`);
      }
      for (const warning of result.warnings) process.stdout.write(`Warning: ${warning}\n`);
      process.stdout.write(`Learning event: ${learningEvent.eventId} [${learningEvent.eligibility}]\n`);
    }
    return;
  }
  if (product === "verdict" && command === "review") {
    if (options.has("--commit")) throw new Error("Verdict review accepts --base and --head, not --commit");
    const base = options.get("--base");
    if (!base) throw new Error("Verdict review requires --base REF");
    const result = reviewCommits(repo, base, options.get("--head") ?? "HEAD");
    const learningEvent = recordAnalysisEvent({
      repoPath: repo,
      commitSha: result.headSha,
      eventType: "verdict_review",
      summary: { findingCount: result.findings.length, baseSha: result.baseSha, headSha: result.headSha },
      sourceRefs: result.findings.flatMap((finding) => finding.sourceRefs.map(({ path, line, commitSha }) => ({ path, line, commitSha }))),
    });
    if (format === "json") {
      process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
    } else {
      process.stdout.write(`Verdict review ${result.baseSha}..${result.headSha}\n`);
      process.stdout.write(`${result.findings.length} candidate findings\n`);
      for (const finding of result.findings) {
        const [removed, consumer] = finding.sourceRefs;
        process.stdout.write(`- ${finding.title}\n  Removed: ${removed.path}:${removed.line}@${removed.commitSha}\n  Import: ${consumer.path}:${consumer.line}@${consumer.commitSha}\n`);
      }
      process.stdout.write(`${result.lifecycleCandidates.length} lifecycle review candidates\n`);
      for (const candidate of result.lifecycleCandidates) {
        process.stdout.write(`- ${candidate.title} [${candidate.rule}]\n`);
        for (const ref of candidate.sourceRefs) process.stdout.write(`  ${ref.path}:${ref.line}@${ref.commitSha}\n`);
      }
      for (const gap of result.coverageGaps) process.stdout.write(`Coverage gap: ${gap}\n`);
      for (const warning of result.warnings) process.stdout.write(`Warning: ${warning}\n`);
      process.stdout.write(`Learning event: ${learningEvent.eventId} [${learningEvent.eligibility}]\n`);
    }
    return;
  }
  throw new Error(`Unknown command: ${product ?? ""} ${command ?? ""}`.trim());
}

try {
  main(process.argv.slice(2));
} catch (error) {
  process.stderr.write(`Error: ${error instanceof Error ? error.message : String(error)}\n`);
  process.exitCode = 1;
}
