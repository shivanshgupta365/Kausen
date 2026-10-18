import { mapRepository } from "./map.js";
import type { ModuleImport, SourceRef } from "../core/source.js";

export interface ImpactPath {
  module: string;
  depth: number;
  via: SourceRef[];
}

export interface ImpactResult {
  schema: "kausen.atlas.impact.v1";
  snapshot: { repoId: string; commitSha: string };
  target: string;
  maxDepth: number;
  status: "supported" | "unknown";
  paths: ImpactPath[];
  unknownRelationships: number;
  truncated: boolean;
}

export function impactRepository(repoPath: string, commitRef: string, target: string, maxDepth = 3): ImpactResult {
  if (!Number.isInteger(maxDepth) || maxDepth < 1 || maxDepth > 5) throw new Error("Atlas impact depth must be 1..5");
  const graph = mapRepository(repoPath, commitRef);
  const modules = new Set(graph.modules.map((item) => item.path));
  if (!modules.has(target)) throw new Error(`Atlas target is not a supported module: ${target}`);
  const incoming = new Map<string, ModuleImport[]>();
  for (const edge of graph.imports) {
    if (!edge.to || edge.status !== "direct") continue;
    incoming.set(edge.to, [...(incoming.get(edge.to) ?? []), edge]);
  }
  const paths: ImpactPath[] = [];
  const queue: ImpactPath[] = [{ module: target, depth: 0, via: [] }];
  const visited = new Set([target]);
  let truncated = false;
  while (queue.length) {
    const current = queue.shift()!;
    if (current.depth >= maxDepth) {
      if ((incoming.get(current.module) ?? []).some((edge) => !visited.has(edge.from))) truncated = true;
      continue;
    }
    for (const edge of (incoming.get(current.module) ?? []).sort((a, b) => a.from.localeCompare(b.from))) {
      if (visited.has(edge.from)) continue;
      visited.add(edge.from);
      const item: ImpactPath = { module: edge.from, depth: current.depth + 1, via: [...current.via, edge.sourceRef] };
      paths.push(item);
      queue.push(item);
      if (paths.length >= 100) { truncated = true; queue.length = 0; break; }
    }
  }
  return {
    schema: "kausen.atlas.impact.v1", snapshot: graph.snapshot, target, maxDepth,
    status: graph.imports.some((edge) => edge.status === "unknown") ? "unknown" : "supported",
    paths, unknownRelationships: graph.imports.filter((edge) => edge.status === "unknown").length, truncated,
  };
}

export interface GraphDiffResult {
  schema: "kausen.atlas.diff.v1";
  baseSha: string;
  headSha: string;
  added: Array<{ from: string; specifier: string; to: string | null; sourceRef: SourceRef }>;
  removed: Array<{ from: string; specifier: string; to: string | null; sourceRef: SourceRef }>;
  unknown: number;
}

export function diffRepositoryGraphs(repoPath: string, baseRef: string, headRef: string): GraphDiffResult {
  const base = mapRepository(repoPath, baseRef);
  const head = mapRepository(repoPath, headRef);
  const key = (edge: ModuleImport): string => JSON.stringify([edge.from, edge.specifier, edge.to, edge.kind]);
  const old = new Set(base.imports.map(key));
  const now = new Set(head.imports.map(key));
  const format = (edge: ModuleImport) => ({ from: edge.from, specifier: edge.specifier, to: edge.to, sourceRef: edge.sourceRef });
  return {
    schema: "kausen.atlas.diff.v1", baseSha: base.snapshot.commitSha, headSha: head.snapshot.commitSha,
    added: head.imports.filter((edge) => !old.has(key(edge))).map(format),
    removed: base.imports.filter((edge) => !now.has(key(edge))).map(format),
    unknown: head.imports.filter((edge) => edge.status === "unknown").length,
  };
}
