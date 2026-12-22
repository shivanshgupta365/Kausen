import { createHash } from "node:crypto";
import { reviewWithEvidence, storeForgeProofs } from "../core/evidence.js";
import { impactRepository, diffRepositoryGraphs } from "../atlas/impact.js";
import { planWork } from "../navigator/plan.js";
import { proposePatches } from "../patch/propose.js";
import { scanDiff } from "../sentinel/scan.js";
import { analyzeTrace } from "../trace/analyze.js";
import { auditFeed } from "../curator/audit.js";
import { recordAnalysisEvent } from "../core/learning.js";
import { runApprovedProof } from "../forge/run.js";
import type { ReviewResult } from "../verdict/review.js";
import { inspectModelReadiness, type ModelReadiness } from "../core/model-readiness.js";

export interface CrewResult {
  schema: "kausen.crew.report.v1";
  runId: string;
  repoId: string;
  baseSha: string;
  headSha: string;
  status: "needs_approval" | "analyzed";
  model: ModelReadiness;
  learningEvents: Partial<Record<"verdict" | "atlas" | "forge" | "navigator" | "patch" | "sentinel" | "trace" | "curator", string>>;
  roles: {
    verdict: { status: "analyzed"; findings: ReturnType<typeof reviewWithEvidence>["findings"];
      lifecycleCandidates: ReturnType<typeof reviewWithEvidence>["lifecycleCandidates"]; coverageGaps: string[] };
    atlas: { status: "analyzed"; graphDiff: ReturnType<typeof diffRepositoryGraphs>; impact: ReturnType<typeof impactRepository> | null };
    forge: { status: "needs_approval" | "inconclusive" | "analyzed"; plans: ReturnType<typeof reviewWithEvidence>["forgePlans"]; proofs: ReturnType<typeof runApprovedProof>[]; receipts: ReturnType<typeof storeForgeProofs>["receipts"] };
    navigator: { status: "planned"; plan: ReturnType<typeof planWork> };
    patch: { status: "proposed" | "needs_design" | "not_needed"; proposals: ReturnType<typeof proposePatches> };
    sentinel: { status: "analyzed"; scan: ReturnType<typeof scanDiff> };
    trace: { status: "analyzed" | "not_requested"; analysis: ReturnType<typeof analyzeTrace> | null };
    curator: { status: "quarantined"; audit: ReturnType<typeof auditFeed>; receipts: ReturnType<typeof reviewWithEvidence>["feed"]["receipts"] };
  };
}

export interface CrewSummary {
  schema: "kausen.crew.summary.v1";
  runId: string;
  repoId: string;
  baseSha: string;
  headSha: string;
  status: CrewResult["status"];
  analysisOnly: boolean;
  model: ModelReadiness;
  counts: {
    verdictCandidates: number;
    lifecycleCandidates: number;
    atlasAddedEdges: number;
    atlasRemovedEdges: number;
    atlasUnknownEdges: number;
    forgePlans: number;
    forgeExecutedProofs: number;
    navigatorTasks: number;
    patchProposals: number;
    sentinelFindings: number;
    traceRecords: number;
    curatorReceipts: number;
  };
  learningEvents: CrewResult["learningEvents"];
}

export function summarizeCrew(result: CrewResult, analysisOnly: boolean): CrewSummary {
  return {
    schema: "kausen.crew.summary.v1", runId: result.runId, repoId: result.repoId,
    baseSha: result.baseSha, headSha: result.headSha, status: result.status, analysisOnly, model: result.model,
    counts: {
      verdictCandidates: result.roles.verdict.findings.length,
      lifecycleCandidates: result.roles.verdict.lifecycleCandidates.length,
      atlasAddedEdges: result.roles.atlas.graphDiff.added.length,
      atlasRemovedEdges: result.roles.atlas.graphDiff.removed.length,
      atlasUnknownEdges: result.roles.atlas.graphDiff.unknown,
      forgePlans: result.roles.forge.plans.length,
      forgeExecutedProofs: result.roles.forge.proofs.filter((proof) => proof.origin === "approved_isolated_container").length,
      navigatorTasks: result.roles.navigator.plan.tasks.length,
      patchProposals: result.roles.patch.proposals.length,
      sentinelFindings: result.roles.sentinel.scan.findings.length,
      traceRecords: result.roles.trace.analysis?.records ?? 0,
      curatorReceipts: result.roles.curator.receipts.length,
    },
    learningEvents: result.learningEvents,
  };
}

export function runCrew(repoPath: string, baseRef: string, headRef: string, goal: string, target?: string, telemetryPath?: string, allowProofExecution = true): CrewResult {
  const evidence = reviewWithEvidence(repoPath, baseRef, headRef);
  const review: ReviewResult = {
    schemaVersion: 1, mode: "deterministic", repoId: evidence.repoId,
    baseSha: evidence.baseSha, headSha: evidence.headSha, findings: evidence.findings,
    lifecycleCandidates: evidence.lifecycleCandidates, coverageGaps: evidence.coverageGaps, warnings: evidence.warnings,
  };
  const graphDiff = diffRepositoryGraphs(repoPath, evidence.baseSha, evidence.headSha);
  const impact = target ? impactRepository(repoPath, evidence.headSha, target) : null;
  const navigation = planWork(repoPath, evidence.headSha, goal, target);
  const patches = proposePatches(repoPath, review);
  const proofs = evidence.forgePlans.map((plan) => runApprovedProof(repoPath, plan, allowProofExecution));
  const proofFeed = storeForgeProofs(repoPath, evidence.forgePlans.map((plan, index) => ({
    plan, proof: proofs[index], sourceRefs: evidence.findings.find((finding) => finding.id === plan.findingId)?.sourceRefs ?? [],
  })));
  const security = scanDiff(repoPath, evidence.baseSha, evidence.headSha);
  const trace = telemetryPath ? analyzeTrace(telemetryPath, repoPath, evidence.headSha) : null;
  const curator = auditFeed();
  const runId = `kc_${createHash("sha256").update(JSON.stringify([evidence.repoId,evidence.baseSha,evidence.headSha,goal,target ?? null,telemetryPath ?? null])).digest("hex").slice(0,32)}`;
  // Only bounded counts and fixed status labels enter the learning ledger. A run is
  // an observation, never a reward or a verified proof of correctness.
  const record = (eventType: Parameters<typeof recordAnalysisEvent>[0]["eventType"], summary: Record<string, number | string>) =>
    recordAnalysisEvent({ repoPath, commitSha: evidence.headSha, eventType,
      summary: { runId, baseSha: evidence.baseSha, ...summary } }).eventId;
  const learningEvents: CrewResult["learningEvents"] = {
    verdict: record("verdict_review", { candidateCount: evidence.findings.length, lifecycleCandidateCount: evidence.lifecycleCandidates.length }),
    atlas: record("atlas_map", { addedEdges: graphDiff.added.length, removedEdges: graphDiff.removed.length }),
    forge: record("forge_plan", { planCount: evidence.forgePlans.length, proofCount: proofs.filter((proof) => proof.origin === "approved_isolated_container").length,
      status: proofs.some((proof) => proof.status === "needs_approval") ? "needs_approval" : "inconclusive" }),
    navigator: record("navigator_plan", { taskCount: navigation.tasks.length }),
    patch: record("patch_proposal", { proposalCount: patches.length }),
    sentinel: record("sentinel_scan", { findingCount: security.findings.length }),
    curator: record("curator_audit", { storedCount: curator.stored, eligibleCount: curator.eligible }),
  };
  if (trace) learningEvents.trace = record("trace_analysis", { recordCount: trace.records, conclusion: trace.conclusion });
  return {
    schema: "kausen.crew.report.v1", runId, repoId: evidence.repoId, baseSha: evidence.baseSha, headSha: evidence.headSha, learningEvents,
    model: inspectModelReadiness("crew_decision"),
    status: proofs.some((proof) => proof.status === "needs_approval") ? "needs_approval" : "analyzed",
    roles: {
      verdict: { status: "analyzed", findings: evidence.findings,
        lifecycleCandidates: evidence.lifecycleCandidates, coverageGaps: evidence.coverageGaps },
      atlas: { status: "analyzed", graphDiff, impact },
      forge: { status: proofs.some((proof) => proof.status === "needs_approval") ? "needs_approval" : proofs.length === 0 || proofs.some((proof) => proof.status === "inconclusive") ? "inconclusive" : "analyzed", plans: evidence.forgePlans, proofs, receipts: proofFeed.receipts },
      navigator: { status: "planned", plan: navigation },
      patch: { status: patches.length === 0 ? "not_needed" : patches.some((item) => item.status === "proposed") ? "proposed" : "needs_design", proposals: patches },
      sentinel: { status: "analyzed", scan: security },
      trace: { status: trace ? "analyzed" : "not_requested", analysis: trace },
      curator: { status: "quarantined", audit: curator, receipts: evidence.feed.receipts },
    },
  };
}
