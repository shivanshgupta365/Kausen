import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { lstatSync, readFileSync, realpathSync } from "node:fs";
import path from "node:path";

export interface Repository {
  root: string;
  id: string;
}

export interface Snapshot {
  repoId: string;
  commitSha: string;
  files: Map<string, string>;
  configFiles?: Map<string, string>;
}

const MAX_SOURCE_BYTES = 64 * 1024 * 1024;
const MAX_SOURCE_FILES = 5_000;
const SOURCE_EXTENSION = /\.(?:[cm]?[jt]s|[jt]sx)$/i;
const EXCLUDED_DIRECTORY = /^(?:node_modules|dist|build|coverage|vendor)$/;
const SENSITIVE_PATH = /(?:^|\/)(?:\.env(?:\..*)?|id_(?:rsa|ed25519)|credentials(?:\.json)?|secrets?\.(?:json|ya?ml)|[^/]+\.(?:pem|key|p12|pfx))$/i;
const PROJECT_CONFIG = /(?:^|\/)(?:tsconfig|jsconfig)\.json$/i;

function git(cwd: string, args: string[], maxBuffer = 32 * 1024 * 1024): string {
  try {
    return execFileSync("git", ["-C", cwd, "--no-pager", ...args], {
      encoding: "utf8",
      timeout: 30_000,
      maxBuffer,
      stdio: ["ignore", "pipe", "pipe"],
    });
  } catch {
    throw new Error(`Git command failed: ${args[0] ?? "unknown"}`);
  }
}

export function openRepository(inputPath: string): Repository {
  let path: string;
  try {
    path = realpathSync(inputPath);
  } catch {
    throw new Error(`Repository path does not exist: ${inputPath}`);
  }
  // Preserve valid trailing spaces in repository directory names; Git adds a newline,
  // which is the only delimiter that should be removed here.
  const root = realpathSync(git(path, ["rev-parse", "--show-toplevel"]).replace(/[\r\n]+$/, ""));
  return {
    root,
    id: `repo_${createHash("sha256").update(root).digest("hex").slice(0, 16)}`,
  };
}

export function resolveCommit(repo: Repository, ref: string): string {
  if (!ref || ref.includes("\0") || ref.includes("\n")) {
    throw new Error("Invalid Git commit reference");
  }
  try {
    return git(repo.root, ["rev-parse", "--verify", "--end-of-options", `${ref}^{commit}`]).trim();
  } catch {
    throw new Error(`Invalid Git commit reference: ${ref}`);
  }
}

function supportedSource(path: string): boolean {
  return SOURCE_EXTENSION.test(path) && !SENSITIVE_PATH.test(path) && !path.split("/").some((part) => EXCLUDED_DIRECTORY.test(part));
}

export function readSnapshot(repo: Repository, commitSha: string): Snapshot {
  const treePaths = git(repo.root, ["ls-tree", "-r", "-z", "--name-only", commitSha]).split("\0");
  const paths = treePaths.filter(supportedSource);
  if (paths.length > MAX_SOURCE_FILES) {
    throw new Error("Snapshot exceeds the first-slice limit of 5,000 source files");
  }
  const files = new Map<string, string>();
  let totalBytes = 0;
  for (const path of paths) {
    const content = git(repo.root, ["show", `${commitSha}:${path}`], 2 * 1024 * 1024);
    totalBytes += Buffer.byteLength(content);
    if (totalBytes > MAX_SOURCE_BYTES) {
      throw new Error("Snapshot exceeds the first-slice limit of 64 MiB of source");
    }
    files.set(path, content);
  }
  const configFiles = new Map<string, string>();
  for (const configPath of treePaths.filter((item) => PROJECT_CONFIG.test(item) && !item.split("/").some((part) => EXCLUDED_DIRECTORY.test(part))).slice(0, 100)) {
    try {
      const content = git(repo.root, ["show", `${commitSha}:${configPath}`], 256 * 1024);
      if (Buffer.byteLength(content) <= 128 * 1024) configFiles.set(configPath, content);
    } catch { /* Oversized or unreadable optional config leaves aliases unresolved. */ }
  }
  return { repoId: repo.id, commitSha, files, configFiles };
}

export function readWorkingTreeSnapshot(repo: Repository): Snapshot {
  const commitSha = resolveCommit(repo, "HEAD");
  const paths = git(repo.root, ["ls-files", "--cached", "--others", "--exclude-standard", "-z"])
    .split("\0")
    .filter((filePath) => filePath.length > 0 && supportedSource(filePath));
  if (paths.length > MAX_SOURCE_FILES) {
    throw new Error(`Working tree exceeds the first-slice limit of ${MAX_SOURCE_FILES} source files`);
  }
  const files = new Map<string, string>();
  let totalBytes = 0;
  for (const filePath of paths) {
    const absolutePath = path.resolve(repo.root, filePath);
    if (!absolutePath.startsWith(`${repo.root}${path.sep}`)) continue;
    try {
      if (!lstatSync(absolutePath).isFile()) continue;
      const content = readFileSync(absolutePath, "utf8");
      totalBytes += Buffer.byteLength(content);
      if (totalBytes > MAX_SOURCE_BYTES) {
        throw new Error("Working tree exceeds the first-slice limit of 64 MiB of source");
      }
      files.set(filePath, content);
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === "ENOENT") continue;
      throw error;
    }
  }
  const configFiles = new Map<string, string>();
  for (const configPath of git(repo.root, ["ls-files", "--cached", "--others", "--exclude-standard", "-z"]).split("\0")
    .filter((item) => PROJECT_CONFIG.test(item) && !item.split("/").some((part) => EXCLUDED_DIRECTORY.test(part))).slice(0, 100)) {
    const absolutePath = path.resolve(repo.root, configPath);
    try {
      if (!absolutePath.startsWith(`${repo.root}${path.sep}`) || !lstatSync(absolutePath).isFile()) continue;
      const content = readFileSync(absolutePath, "utf8");
      if (Buffer.byteLength(content) <= 128 * 1024) configFiles.set(configPath, content);
    } catch { /* Deleted working-tree config is unavailable. */ }
  }
  return { repoId: repo.id, commitSha: `working-tree@${commitSha}`, files, configFiles };
}

export function changedPaths(repo: Repository, baseSha: string, headSha: string): Set<string> {
  return new Set(
    git(repo.root, ["diff", "--no-ext-diff", "--name-only", "-z", baseSha, headSha, "--"])
      .split("\0")
      .filter(Boolean),
  );
}
