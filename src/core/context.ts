import { homedir } from "node:os";
import path from "node:path";
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from "node:fs";
import { buildModuleMap } from "./source.js";
import { openRepository, readWorkingTreeSnapshot } from "./git.js";
import type { ModuleMap } from "./source.js";

interface RegisteredRoot {
  repoId: string;
  path: string;
  addedAt: string;
  localAnalysisConsent: true;
}

interface RootRegistry {
  schemaVersion: 1;
  roots: RegisteredRoot[];
}

export interface ContextIndexResult {
  repoId: string;
  path: string;
  commitSha: string;
  modules: number;
  imports: number;
  indexPath: string;
}

export interface ContextSearchMatch {
  repoId: string;
  repositoryPath: string;
  snapshot: string;
  filePath: string;
  exports: Array<{ name: string; line: number }>;
  imports: Array<{ specifier: string; names: string[]; line: number; status: "direct" | "unknown" }>;
}

function stateDirectory(): string {
  return path.resolve(process.env.KAUSEN_DATA_DIR || path.join(homedir(), ".kausen"));
}

function registryPath(): string {
  return path.join(stateDirectory(), "workspaces.json");
}

function readRegistry(): RootRegistry {
  const file = registryPath();
  try {
    const parsed = JSON.parse(readFileSync(file, "utf8")) as RootRegistry;
    if (parsed.schemaVersion !== 1 || !Array.isArray(parsed.roots) || parsed.roots.some((root) =>
      !root || !/^repo_[a-f0-9]{16}$/.test(root.repoId) || typeof root.path !== "string" ||
      !path.isAbsolute(root.path) || root.localAnalysisConsent !== true || typeof root.addedAt !== "string")) {
      throw new Error("unsupported registry schema");
    }
    return parsed;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return { schemaVersion: 1, roots: [] };
    throw new Error(`Cannot read Kausen workspace registry: ${error instanceof Error ? error.message : String(error)}`);
  }
}

function writeRegistry(registry: RootRegistry): void {
  const directory = stateDirectory();
  mkdirSync(directory, { recursive: true, mode: 0o700 });
  const target = registryPath();
  const temporary = `${target}.${process.pid}.tmp`;
  writeFileSync(temporary, `${JSON.stringify(registry, null, 2)}\n`, { mode: 0o600 });
  try {
    renameSync(temporary, target);
  } finally {
    rmSync(temporary, { force: true });
  }
}

export function addContextRoot(inputPath: string): RegisteredRoot {
  const repo = openRepository(inputPath);
  const registry = readRegistry();
  const existing = registry.roots.find((root) => root.repoId === repo.id);
  if (existing) return existing;
  const root: RegisteredRoot = {
    repoId: repo.id,
    path: repo.root,
    addedAt: new Date().toISOString(),
    localAnalysisConsent: true,
  };
  registry.roots.push(root);
  registry.roots.sort((a, b) => a.path.localeCompare(b.path));
  writeRegistry(registry);
  return root;
}

export function listContextRoots(): RegisteredRoot[] {
  return readRegistry().roots;
}

export function searchContext(query: string): { query: string; matches: ContextSearchMatch[]; truncated: boolean } {
  const normalizedQuery = query.trim().toLocaleLowerCase();
  if (normalizedQuery.length < 2) throw new Error("Context search query must contain at least 2 characters");
  const roots = readRegistry().roots;
  const matches: ContextSearchMatch[] = [];
  for (const root of roots) {
    const directory = path.join(stateDirectory(), "indexes", root.repoId);
    let snapshots: string[];
    try {
      snapshots = readdirSync(directory)
        .filter((name) => name.endsWith(".json"))
        .map((name) => path.join(directory, name))
        .sort((a, b) => statSync(b).mtimeMs - statSync(a).mtimeMs);
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === "ENOENT") continue;
      throw error;
    }
    const newest = snapshots[0];
    if (!newest) continue;
    const index = JSON.parse(readFileSync(newest, "utf8")) as ModuleMap;
    for (const module of index.modules) {
      const moduleImports = index.imports.filter((item) => item.from === module.path);
      const matchingExports = module.exports.filter((item) => item.name.toLocaleLowerCase().includes(normalizedQuery));
      const matchingImports = moduleImports.filter((item) => item.specifier.toLocaleLowerCase().includes(normalizedQuery) ||
        item.importedNames.some((name) => name.name.toLocaleLowerCase().includes(normalizedQuery)));
      const pathMatches = module.path.toLocaleLowerCase().includes(normalizedQuery) || root.path.toLocaleLowerCase().includes(normalizedQuery);
      if (!pathMatches && matchingExports.length === 0 && matchingImports.length === 0) continue;
      matches.push({
        repoId: root.repoId,
        repositoryPath: root.path,
        snapshot: index.snapshot.commitSha,
        filePath: module.path,
        exports: (pathMatches ? module.exports : matchingExports).map((item) => ({ name: item.name, line: item.sourceRef.line })),
        imports: (pathMatches ? moduleImports : matchingImports).map((item) => ({
          specifier: item.specifier,
          names: item.importedNames.map((name) => name.name),
          line: item.sourceRef.line,
          status: item.status,
        })),
      });
      if (matches.length >= 100) return { query, matches, truncated: true };
    }
  }
  return { query, matches, truncated: false };
}

export function removeContextRoot(inputPath: string): string {
  const repo = openRepository(inputPath);
  const registry = readRegistry();
  const root = registry.roots.find((item) => item.repoId === repo.id);
  if (!root) throw new Error(`Repository is not registered with Kausen: ${repo.root}`);
  registry.roots = registry.roots.filter((item) => item.repoId !== repo.id);
  writeRegistry(registry);
  const indexDirectory = path.join(stateDirectory(), "indexes", repo.id);
  rmSync(indexDirectory, { recursive: true, force: true });
  return root.path;
}

export function indexContextRoots(): { results: ContextIndexResult[]; errors: Array<{ path: string; error: string }> } {
  const results: ContextIndexResult[] = [];
  const errors: Array<{ path: string; error: string }> = [];
  for (const root of readRegistry().roots) {
    try {
      const repo = openRepository(root.path);
      if (repo.id !== root.repoId) throw new Error("Repository identity changed since registration");
      const snapshot = readWorkingTreeSnapshot(repo);
      const map = buildModuleMap(snapshot);
      mkdirSync(stateDirectory(), { recursive: true, mode: 0o700 });
      const directory = path.join(stateDirectory(), "indexes", root.repoId);
      mkdirSync(directory, { recursive: true, mode: 0o700 });
      const commitSha = snapshot.commitSha;
      const content = `${JSON.stringify(map, null, 2)}\n`;
      const digest = createHash("sha256").update(content).digest("hex").slice(0, 16);
      const filePath = path.join(directory, `${commitSha.replace(/[^a-zA-Z0-9@._-]/g, "_")}-${digest}.json`);
      const temporary = `${filePath}.${process.pid}.tmp`;
      writeFileSync(temporary, content, { mode: 0o600 });
      try {
        renameSync(temporary, filePath);
      } finally {
        rmSync(temporary, { force: true });
      }
      results.push({
        repoId: root.repoId,
        path: root.path,
        commitSha,
        modules: map.modules.length,
        imports: map.imports.length,
        indexPath: filePath,
      });
    } catch (error) {
      errors.push({ path: root.path, error: error instanceof Error ? error.message : String(error) });
    }
  }
  return { results, errors };
}
