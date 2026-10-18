import { createHash } from "node:crypto";
import { openRepository, readSnapshot } from "../core/git.js";
import type { Finding, ReviewResult } from "../verdict/review.js";

export interface ForgePlan {
  schema: "kausen.forge.plan.v1";
  planDigest: string;
  repoId: string;
  baseSha: string;
  headSha: string;
  findingId: string;
  status: "needs_approval" | "inconclusive";
  discoveredTests: string[];
  reason: string;
  execution: "disabled";
}

export function planProofs(repoPath: string, review: ReviewResult): ForgePlan[] {
  const repo = openRepository(repoPath);
  if (review.repoId !== repo.id) throw new Error("Forge review repository differs");
  const snapshot = readSnapshot(repo, review.headSha);
  const tests = [...snapshot.files.keys()]
    .filter((file) => /(?:^|\/)(?:test|tests|__tests__)\/|(?:\.test|\.spec)\.[cm]?[jt]sx?$/.test(file))
    .sort().slice(0, 20);
  return review.findings.map((finding: Finding) => {
    const body = { repoId: repo.id, baseSha: review.baseSha, headSha: review.headSha, findingId: finding.id, discoveredTests: tests };
    return {
      schema: "kausen.forge.plan.v1" as const,
      planDigest: createHash("sha256").update(JSON.stringify(body)).digest("hex"),
      ...body,
      status: tests.length ? "needs_approval" as const : "inconclusive" as const,
      reason: tests.length ? "Repository tests require a separate approved isolated runner" : "No supported committed test declarations discovered",
      execution: "disabled" as const,
    };
  });
}
