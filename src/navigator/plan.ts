import { createHash } from "node:crypto";
import { mapRepository } from "../atlas/map.js";
import { impactRepository } from "../atlas/impact.js";

export interface NavigatorTask {
  id: string;
  owner: "atlas" | "verdict" | "sentinel" | "forge" | "patch";
  dependsOn: string[];
  objective: string;
  acceptance: string;
  approval: "none" | "required_before_execution" | "required_before_apply";
  status: "planned";
}

export interface NavigatorPlan {
  schema: "kausen.navigator.plan.v1";
  planId: string;
  repoId: string;
  commitSha: string;
  goal: string;
  target: string | null;
  affectedModules: string[];
  coverage: "source_backed" | "unknown";
  tasks: NavigatorTask[];
  assumptions: string[];
}

export function planWork(repoPath: string, commitRef: string, goal: string, target?: string): NavigatorPlan {
  if (goal.trim().length < 5 || goal.length > 500) throw new Error("Navigator goal must be 5..500 characters");
  const graph = mapRepository(repoPath, commitRef);
  const impact = target ? impactRepository(repoPath, graph.snapshot.commitSha, target) : null;
  const affectedModules = impact ? [target!, ...impact.paths.map((item) => item.module)] : [];
  const tasks: NavigatorTask[] = [
    { id: "atlas", owner: "atlas", dependsOn: [], objective: "Map affected modules and unknown relationships", acceptance: "Source paths and unresolved edges are cited at the selected commit", approval: "none", status: "planned" },
    { id: "verdict", owner: "verdict", dependsOn: ["atlas"], objective: "Review the scoped change when base and head are available", acceptance: "Findings cite exact base/head lines or report no supported finding", approval: "none", status: "planned" },
    { id: "sentinel", owner: "sentinel", dependsOn: ["atlas"], objective: "Check changed security-sensitive content", acceptance: "Report fingerprints and path/line references without raw secrets", approval: "none", status: "planned" },
    { id: "forge", owner: "forge", dependsOn: ["verdict", "sentinel"], objective: "Prepare comparable base/head proof", acceptance: "Plan identifies test declarations and approval scope; no run is inferred", approval: "required_before_execution", status: "planned" },
    { id: "patch", owner: "patch", dependsOn: ["forge"], objective: "Propose a minimal correction if evidence supports one", acceptance: "Proposal is bound to the exact head and leaves the source worktree unchanged", approval: "required_before_apply", status: "planned" },
  ];
  const planId = `kn_${createHash("sha256").update(JSON.stringify([graph.snapshot.repoId, graph.snapshot.commitSha, goal.trim(), target ?? null])).digest("hex").slice(0, 32)}`;
  return {
    schema: "kausen.navigator.plan.v1", planId, repoId: graph.snapshot.repoId, commitSha: graph.snapshot.commitSha,
    goal: goal.trim(), target: target ?? null, affectedModules,
    coverage: target && impact?.status === "supported" ? "source_backed" : "unknown", tasks,
    assumptions: target ? (impact?.truncated ? ["Impact traversal reached its configured limit"] : []) : ["No target module was supplied; affected modules remain unknown"],
  };
}
