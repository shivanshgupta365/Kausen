import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { openRepository, resolveCommit } from "../core/git.js";

export interface SentinelFinding {
  id: string;
  rule: "credential_pattern" | "workflow_write_permission" | "unpinned_action";
  severity: "high" | "medium";
  path: string;
  line: number;
  fingerprint: string;
  confidence: "pattern";
  note: string;
}

export interface SentinelResult {
  schema: "kausen.sentinel.scan.v1";
  baseSha: string;
  headSha: string;
  findings: SentinelFinding[];
  coverage: "changed_text_only";
  advisoryStatus: "not_queried_offline";
  warnings: string[];
}

export function scanDiff(repoPath: string, baseRef: string, headRef: string): SentinelResult {
  const repo = openRepository(repoPath);
  const baseSha = resolveCommit(repo, baseRef);
  const headSha = resolveCommit(repo, headRef);
  let patch: string;
  try {
    patch = execFileSync("git", ["-C", repo.root, "-c", "core.quotePath=false", "diff", "--no-ext-diff", "--no-textconv", "--no-color", "--unified=0", baseSha, headSha, "--"],
      { encoding: "utf8", timeout: 20_000, maxBuffer: 8 * 1024 * 1024, stdio: ["ignore", "pipe", "ignore"] });
  } catch { throw new Error("Sentinel could not read the bounded committed diff"); }
  const findings: SentinelFinding[] = [];
  const warnings: string[] = [];
  let file = "";
  let line = 0;
  const seen = new Set<string>();
  for (const part of patch.split("\n")) {
    if (part.startsWith("+++ b/")) { file = part.slice(6); continue; }
    if (part.startsWith("+++ /dev/null")) { file = ""; continue; }
    const hunk = /^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@/.exec(part);
    if (hunk) { line = Number(hunk[1]); continue; }
    if (!part.startsWith("+") || part.startsWith("+++")) {
      if (part.startsWith(" ")) line++;
      continue;
    }
    if (!file || file.includes("\0") || file.includes("\n")) { warnings.push("Unparseable diff path skipped"); line++; continue; }
    const added = part.slice(1);
    const credential = /\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|(?:sk-|sk_proj_)[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})\b|\b(?:password|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*["']?[^\s"',;]{6,}/i.exec(added);
    const workflow = /^\.github\/workflows\/[^/]+\.ya?ml$/i.test(file);
    const rules: Array<{ rule: SentinelFinding["rule"]; severity: SentinelFinding["severity"]; note: string }> = [];
    if (credential) rules.push({ rule: "credential_pattern", severity: "high", note: "Credential-like content added; inspect locally and rotate if real" });
    if (workflow && /\b(?:permissions\s*:\s*write-all|contents\s*:\s*write|id-token\s*:\s*write)\b/i.test(added))
      rules.push({ rule: "workflow_write_permission", severity: "medium", note: "Workflow requests write access; review scope" });
    if (workflow && /\buses\s*:\s*[^\s#]+@(main|master|latest|v\d+)\b/i.test(added))
      rules.push({ rule: "unpinned_action", severity: "medium", note: "Action reference is not pinned to a full commit" });
    for (const item of rules) {
      const key = `${item.rule}:${file}:${line}`;
      if (seen.has(key)) continue;
      seen.add(key);
      // Fingerprint the location, not the credential value; short secrets are guessable from a raw hash.
      const fingerprint = createHash("sha256").update(`${headSha}:${key}`).digest("hex");
      findings.push({ id: `ks_${createHash("sha256").update(`${headSha}:${key}:${fingerprint}`).digest("hex").slice(0, 24)}`,
        rule: item.rule, severity: item.severity, path: file, line, fingerprint, confidence: "pattern", note: item.note });
    }
    line++;
  }
  return { schema: "kausen.sentinel.scan.v1", baseSha, headSha, findings, coverage: "changed_text_only", advisoryStatus: "not_queried_offline", warnings: [...new Set(warnings)] };
}
