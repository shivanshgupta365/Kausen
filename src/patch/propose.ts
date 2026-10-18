import { createHash } from "node:crypto";
import { openRepository, readSnapshot } from "../core/git.js";
import type { Finding, ReviewResult } from "../verdict/review.js";

export interface PatchProposal {
  schema: "kausen.patch.proposal.v1";
  findingId: string;
  headSha: string;
  status: "proposed" | "needs_design";
  reason: string;
  edit: null | { path: string; line: number; operation: "restore_export_modifier"; expectedLineSha256: string };
  applied: false;
}

export function proposePatches(repoPath: string, review: ReviewResult): PatchProposal[] {
  const repo = openRepository(repoPath);
  if (repo.id !== review.repoId) throw new Error("Patch review repository differs");
  const base = readSnapshot(repo, review.baseSha);
  const head = readSnapshot(repo, review.headSha);
  return review.findings.map((finding: Finding) => {
    const path = finding.sourceRefs[0].path;
    const baseLine = base.files.get(path)?.split("\n")[finding.sourceRefs[0].line - 1];
    const headLines = head.files.get(path)?.split("\n") ?? [];
    const plain = baseLine?.replace(/^([ \t]*)export[ \t]+/, "$1");
    const matches = plain && plain !== baseLine ? headLines.flatMap((line, index) => line === plain ? [index] : []) : [];
    const safe = /^\s*export\s+(?:const|let|var|function|class|interface|type|enum)\b/.test(baseLine ?? "") &&
      !/(?:gh[pousr]_|github_pat_|sk-|password|secret|token|api[_-]?key)/i.test(baseLine ?? "");
    if (!safe || matches.length !== 1) {
      return { schema: "kausen.patch.proposal.v1", findingId: finding.id, headSha: review.headSha,
        status: "needs_design", reason: "No unique safe modifier restoration was found", edit: null, applied: false };
    }
    return { schema: "kausen.patch.proposal.v1", findingId: finding.id, headSha: review.headSha,
      status: "proposed", reason: "Restore the removed export modifier on the unchanged declaration; review behavior before applying",
      edit: { path, line: matches[0] + 1, operation: "restore_export_modifier", expectedLineSha256: createHash("sha256").update(plain!).digest("hex") }, applied: false };
  });
}
