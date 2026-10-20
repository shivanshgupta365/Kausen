import { createHash } from "node:crypto";
import { changedPaths, openRepository, readSnapshot, resolveCommit } from "../core/git.js";
import { buildModuleMap, type SourceRef } from "../core/source.js";
import { inspectLifecycle, type LifecycleCandidate } from "./lifecycle.js";

export interface Finding {
  id: string;
  status: "candidate";
  evidenceLevel: "supported";
  severity: "medium";
  title: string;
  removedExport: string;
  sourceRefs: [SourceRef, SourceRef];
  explanation: string;
  limitation: string;
}

export interface ReviewResult {
  schemaVersion: 1;
  mode: "deterministic";
  repoId: string;
  baseSha: string;
  headSha: string;
  findings: Finding[];
  lifecycleCandidates: LifecycleCandidate[];
  coverageGaps: string[];
  warnings: string[];
}

export function reviewCommits(repoPath: string, baseRef: string, headRef = "HEAD"): ReviewResult {
  const repo = openRepository(repoPath);
  const baseSha = resolveCommit(repo, baseRef);
  const headSha = resolveCommit(repo, headRef);
  const base = buildModuleMap(readSnapshot(repo, baseSha));
  const headSnapshot = readSnapshot(repo, headSha);
  const head = buildModuleMap(headSnapshot);
  const changed = changedPaths(repo, baseSha, headSha);
  const baseByPath = new Map(base.modules.map((module) => [module.path, module]));
  const headByPath = new Map(head.modules.map((module) => [module.path, module]));
  const findings: Finding[] = [];
  const warnings = [...new Set([...base.warnings, ...head.warnings])];
  const lifecycle = inspectLifecycle(headSnapshot, changed);

  for (const changedPath of [...changed].sort()) {
    const oldModule = baseByPath.get(changedPath);
    if (!oldModule) continue;
    const currentExports = new Set(headByPath.get(changedPath)?.exports.map((item) => item.name) ?? []);
    for (const oldExport of oldModule.exports) {
      if (currentExports.has(oldExport.name)) continue;
      for (const imported of head.imports.filter((item) => item.to === changedPath)) {
        for (const name of imported.importedNames.filter((item) => item.name === oldExport.name)) {
          const importerRef: SourceRef = { repoId: head.snapshot.repoId, path: imported.from, line: name.line, commitSha: headSha };
          const key = `${baseSha}:${headSha}:${changedPath}:${oldExport.name}:${imported.from}:${name.line}`;
          findings.push({
            id: `finding_${createHash("sha256").update(key).digest("hex").slice(0, 16)}`,
            status: "candidate",
            evidenceLevel: "supported",
            severity: "medium",
            title: `Removed export ${oldExport.name} still has a named importer`,
            removedExport: oldExport.name,
            sourceRefs: [oldExport.sourceRef, importerRef],
            explanation: `${changedPath} no longer directly exports ${oldExport.name}, but ${imported.from} still imports it.`,
            limitation: "Static direct-export/import check only; inherited or ambiguous aliases, re-export chains, generated code, and runtime behavior were not verified.",
          });
        }
      }
    }
  }

  return {
    schemaVersion: 1,
    mode: "deterministic",
    repoId: repo.id,
    baseSha,
    headSha,
    findings,
    lifecycleCandidates: lifecycle.slice(0, 20),
    coverageGaps: ["Lifecycle candidates are single-file syntax patterns, not proof of reachable failures or end-to-end schedule behavior",
      "Cancellation across queues, provider outcomes and runtime deadlines require explicit integration tests and telemetry",
      "Admission atomicity, browser liveness and delivery evidence are name-based local review candidates; helper implementations, SQL locks, callbacks and upstream filters remain unverified",
      "Default schedule activation and outcome labels require end-to-end fixtures; absence of a syntax candidate is not coverage",
      ...(lifecycle.length > 20 ? [`Lifecycle candidate output was capped at 20 of ${lifecycle.length}; narrow the diff`] : [])],
    warnings,
  };
}
