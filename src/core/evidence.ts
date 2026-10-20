import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { mkdirSync } from "node:fs";
import type { SourceRef } from "./source.js";
import { openRepository } from "./git.js";
import { mapRepository } from "../atlas/map.js";
import { reviewCommits, type Finding } from "../verdict/review.js";
import { planProofs, type ForgePlan } from "../forge/plan.js";
import type { ForgeProof } from "../forge/run.js";

const projectRoot = fileURLToPath(new URL("../../..", import.meta.url));
const producer = "kausen-cli@0.1.0" as const;

type EvidenceKind = "source_observation" | "verdict_candidate" | "forge_plan" | "forge_proof" | "atlas_relationship";
type EvidenceLevel = "observation" | "hypothesis";
type CoreEvidence = {
  schema: "kausen.evidence.v1";
  evidenceId: string;
  contentDigest: string;
  kind: EvidenceKind;
  level: EvidenceLevel;
  producer: typeof producer;
  repository: { id: string; locator: string; baseSha: string; headSha: string };
  sourceRefs: SourceRef[];
  upstreamEvidenceIds: string[];
  data: Record<string, unknown>;
  permission: { trainingAllowed: false; externalAllowed: false; basis: "explicit-local-analysis" };
  sanitizationVersion: "feed-basic-v1";
};

function canonical(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(canonical).join(",")}]`;
  if (value !== null && typeof value === "object") {
    const record = value as Record<string, unknown>;
    return `{${Object.keys(record).sort().map((key) => `${JSON.stringify(key)}:${canonical(record[key])}`).join(",")}}`;
  }
  return JSON.stringify(value);
}

function evidence(kind: EvidenceKind, level: EvidenceLevel, repository: CoreEvidence["repository"], sourceRefs: SourceRef[], upstreamEvidenceIds: string[], data: Record<string, unknown>): CoreEvidence {
  const body = {
    schema: "kausen.evidence.v1" as const, kind, level, producer, repository, sourceRefs,
    upstreamEvidenceIds, data,
    permission: { trainingAllowed: false as const, externalAllowed: false as const, basis: "explicit-local-analysis" as const },
    sanitizationVersion: "feed-basic-v1" as const,
  };
  const digest = createHash("sha256").update(canonical(body)).digest("hex");
  return { ...body, evidenceId: `ke_${digest.slice(0, 32)}`, contentDigest: digest };
}

export interface EvidenceReviewResult {
  schema: "kausen.evidence.review.v1";
  repoId: string;
  baseSha: string;
  headSha: string;
  findings: Finding[];
  lifecycleCandidates: ReturnType<typeof reviewCommits>["lifecycleCandidates"];
  coverageGaps: string[];
  forgePlans: ForgePlan[];
  atlas: { commitSha: string; relationshipCount: number; unknownCount: number };
  feed: { inserted: number; duplicates: number; receipts: Array<{ eventId: string; receiptId: string; curation: { state: string; reason: string; trainingEligible: false } }> };
  warnings: string[];
}

function ingestRecords(repoRoot: string, records: CoreEvidence[]): EvidenceReviewResult["feed"] {
  const feedDir = path.join(projectRoot, "kausen_feed");
  const dataDir = path.resolve(process.env.KAUSEN_DATA_DIR ?? path.join(projectRoot, ".kausen-local"));
  const dbPath = path.join(dataDir, "evidence", "receiver.sqlite");
  mkdirSync(path.dirname(dbPath), { recursive: true, mode: 0o700 });
  const events = records.map((record) => ({
    schema_version: "kausen.feed.event.v1", kind: "core_evidence",
    source: { type: "kausen_core", locator: repoRoot, native_id: record.evidenceId, rights: "metadata_only", license: "unknown", training_opt_in: false },
    payload: { evidence: record },
  }));
  const child = spawnSync("python3", ["-m", "kausen_feed.core_bridge", "--db", dbPath], {
    cwd: feedDir, env: { ...process.env, PYTHONPATH: feedDir },
    input: JSON.stringify({ events }), encoding: "utf8", timeout: 20_000, maxBuffer: 2 * 1024 * 1024,
  });
  if (child.error || child.status !== 0) throw new Error("Local Feed evidence intake failed");
  let response: EvidenceReviewResult["feed"];
  try { response = JSON.parse(child.stdout) as typeof response; }
  catch { throw new Error("Local Feed returned an invalid receipt"); }
  if (!Array.isArray(response.receipts) || response.receipts.length !== records.length) throw new Error("Local Feed receipt count mismatch");
  return response;
}

export function storeForgeProofs(repoPath: string, pairs: Array<{ plan: ForgePlan; proof: ForgeProof; sourceRefs: SourceRef[] }>): EvidenceReviewResult["feed"] {
  const repo = openRepository(repoPath);
  const approved = pairs.filter(({ proof }) => proof.origin === "approved_isolated_container");
  if (approved.length === 0) return { inserted: 0, duplicates: 0, receipts: [] };
  const records = approved.map(({ plan, proof, sourceRefs }) => {
    if (plan.repoId !== repo.id || proof.repoId !== repo.id || plan.planDigest !== proof.planDigest ||
        plan.baseSha !== proof.baseSha || plan.headSha !== proof.headSha) throw new Error("Forge proof provenance mismatch");
    return evidence("forge_proof", "observation", { id: repo.id, locator: repo.root, baseSha: proof.baseSha, headSha: proof.headSha },
      sourceRefs, [], { proofId: proof.proofId, planDigest: plan.planDigest, findingId: plan.findingId,
        status: proof.status, baseExitCode: proof.baseExitCode, headExitCode: proof.headExitCode,
        baseOutputSha256: proof.baseOutputSha256, headOutputSha256: proof.headOutputSha256,
        findingValidated: false, trainingEligible: false });
  });
  return ingestRecords(repo.root, records);
}

export function reviewWithEvidence(repoPath: string, baseRef: string, headRef = "HEAD"): EvidenceReviewResult {
  const repo = openRepository(repoPath);
  const review = reviewCommits(repo.root, baseRef, headRef);
  if (review.findings.length + review.lifecycleCandidates.length > 40) throw new Error("Evidence workflow exceeds 40 candidate observations; narrow the diff");
  const atlas = mapRepository(repo.root, review.headSha);
  const forgePlans = planProofs(repo.root, review);
  const repository = { id: repo.id, locator: repo.root, baseSha: review.baseSha, headSha: review.headSha };
  const records: CoreEvidence[] = [];
  const observation = evidence("source_observation", "observation", repository, [], [], {
    mode: "deterministic", findingCount: review.findings.length,
    lifecycleCandidateCount: review.lifecycleCandidates.length, coverageGaps: review.coverageGaps,
    warnings: review.warnings.slice(0, 20),
  });
  records.push(observation);
  const relevant = new Set([...review.findings, ...review.lifecycleCandidates].flatMap((finding) => finding.sourceRefs.map((ref) => ref.path)));
  const edges = atlas.imports.filter((item) => relevant.has(item.from) || (item.to !== null && relevant.has(item.to))).slice(0, 20);
  const graph = evidence("atlas_relationship", "observation", repository, edges.map((edge) => edge.sourceRef), [observation.evidenceId], {
    commitSha: atlas.snapshot.commitSha,
    relationshipCount: atlas.imports.length,
    unknownCount: atlas.imports.filter((edge) => edge.status === "unknown").length,
    edges: edges.map((edge) => ({ from: edge.from, to: edge.to, specifier: edge.specifier, status: edge.status })),
  });
  records.push(graph);
  for (const finding of review.findings) {
    const candidate = evidence("verdict_candidate", "hypothesis", repository, finding.sourceRefs, [observation.evidenceId, graph.evidenceId], {
      findingId: finding.id, title: finding.title, removedExport: finding.removedExport, status: finding.status, severity: finding.severity, limitation: finding.limitation,
    });
    records.push(candidate);
    const plan = forgePlans.find((item) => item.findingId === finding.id)!;
    records.push(evidence("forge_plan", "hypothesis", repository, finding.sourceRefs, [candidate.evidenceId], { ...plan }));
  }
  for (const candidate of review.lifecycleCandidates) {
    records.push(evidence("verdict_candidate", "hypothesis", repository, candidate.sourceRefs,
      [observation.evidenceId, graph.evidenceId], { findingId: candidate.id, title: candidate.title,
        rule: candidate.rule, status: candidate.status, limitation: candidate.limitation }));
  }

  // Feed owns event identity and sanitation; construct the envelope there, then ingest in one transaction.
  const response = ingestRecords(repo.root, records);
  return {
    schema: "kausen.evidence.review.v1", repoId: repo.id, baseSha: review.baseSha, headSha: review.headSha,
    findings: review.findings, lifecycleCandidates: review.lifecycleCandidates, coverageGaps: review.coverageGaps, forgePlans,
    atlas: { commitSha: atlas.snapshot.commitSha, relationshipCount: atlas.imports.length, unknownCount: atlas.imports.filter((edge) => edge.status === "unknown").length },
    feed: response, warnings: review.warnings,
  };
}
