import { openRepository, readSnapshot, resolveCommit } from "../core/git.js";
import { buildModuleMap, type ModuleMap } from "../core/source.js";

export function mapRepository(repoPath: string, commitRef = "HEAD"): ModuleMap {
  const repo = openRepository(repoPath);
  const commitSha = resolveCommit(repo, commitRef);
  return buildModuleMap(readSnapshot(repo, commitSha));
}
