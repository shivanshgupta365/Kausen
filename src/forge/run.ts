import { createHash, randomUUID } from "node:crypto";
import { execFileSync, spawnSync } from "node:child_process";
import { chmodSync, lstatSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { openRepository } from "../core/git.js";
import type { ForgePlan } from "./plan.js";

const projectRoot = fileURLToPath(new URL("../../..", import.meta.url));
const MAX_FILES = 2_000;
const MAX_BYTES = 32 * 1024 * 1024;
const BLOCKED_PATH = /(?:^|\/)(?:\.env(?:\..*)?|id_(?:rsa|ed25519)|credentials(?:\.json)?|secrets?\.(?:json|ya?ml)|[^/]+\.(?:pem|key|p12|pfx))$/i;

export interface ForgeApproval {
  schema: "kausen.forge.approval.v1";
  repoId: string;
  baseSha: string;
  headSha: string;
  planDigest: string;
  imageId: string;
  testPath: string;
  expiresAt: string;
  approvedBy: "human";
}

export interface ForgeProof {
  schema: "kausen.forge.proof.v1";
  proofId: string;
  planDigest: string;
  repoId: string;
  baseSha: string;
  headSha: string;
  status: "confirmed_regression" | "pre_existing_failure" | "not_reproduced" | "inconclusive" | "needs_approval";
  origin: "approved_isolated_container" | "no_execution";
  baseExitCode: number | null;
  headExitCode: number | null;
  baseOutputSha256: string | null;
  headOutputSha256: string | null;
  reason: string;
  findingValidated: false;
  trainingEligible: false;
}

function dataRoot(): string {
  return path.resolve(process.env.KAUSEN_DATA_DIR ?? path.join(projectRoot, ".kausen-local"));
}

export function approvalPath(planDigest: string): string {
  if (!/^[0-9a-f]{64}$/.test(planDigest)) throw new Error("Invalid Forge plan digest");
  return path.join(dataRoot(), "forge", "approvals", `${planDigest}.json`);
}

export function validateApproval(plan: ForgePlan, value: unknown, now = Date.now()): ForgeApproval {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Invalid Forge approval");
  const approval = value as Record<string, unknown>;
  if (Object.keys(approval).sort().join(",") !== "approvedBy,baseSha,expiresAt,headSha,imageId,planDigest,repoId,schema,testPath" ||
      approval.schema !== "kausen.forge.approval.v1" || approval.approvedBy !== "human" ||
      approval.repoId !== plan.repoId || approval.baseSha !== plan.baseSha || approval.headSha !== plan.headSha ||
      approval.planDigest !== plan.planDigest || typeof approval.imageId !== "string" ||
      !/^sha256:[0-9a-f]{64}$/.test(approval.imageId) || typeof approval.testPath !== "string" ||
      !plan.discoveredTests.includes(approval.testPath) ||
      !/^(?:[A-Za-z0-9_][A-Za-z0-9_.-]*\/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.(?:test|spec)\.js$/.test(approval.testPath) ||
      typeof approval.expiresAt !== "string" || !Number.isFinite(Date.parse(approval.expiresAt)) ||
      Date.parse(approval.expiresAt) <= now || Date.parse(approval.expiresAt) > now + 7 * 86400_000) {
    throw new Error("Forge approval does not match this plan or has expired");
  }
  return approval as unknown as ForgeApproval;
}

function snapshotFiles(repoRoot: string, sha: string, destination: string): void {
  const raw = execFileSync("git", ["-C", repoRoot, "ls-tree", "-r", "-z", sha], { timeout: 30_000, maxBuffer: 4 * 1024 * 1024 });
  const entries = raw.toString("utf8").split("\0").filter(Boolean);
  if (entries.length > MAX_FILES) throw new Error("Forge snapshot exceeds file limit");
  let bytes = 0;
  for (const entry of entries) {
    const match = /^(100644|100755) blob ([0-9a-f]{40,64})\t(.+)$/.exec(entry);
    if (!match) continue; // Never materialize symlinks or submodules.
    const relative = match[3];
    if (relative.startsWith("/") || relative.split("/").some((part) => part === "." || part === ".." || !part) || BLOCKED_PATH.test(relative)) continue;
    const body = execFileSync("git", ["-C", repoRoot, "cat-file", "blob", match[2]], { timeout: 30_000, maxBuffer: 2 * 1024 * 1024 });
    bytes += body.length;
    if (bytes > MAX_BYTES) throw new Error("Forge snapshot exceeds byte limit");
    const target = path.join(destination, relative);
    mkdirSync(path.dirname(target), { recursive: true, mode: 0o755 });
    writeFileSync(target, body, { mode: 0o644 });
  }
}

export function parseNodeTestOutcome(output: Buffer, exit: number | null): number | null {
  const text = output.toString("utf8");
  const tests = /^# tests (\d+)\s*$/m.exec(text);
  const passed = /^# pass (\d+)\s*$/m.exec(text);
  const failed = /^# fail (\d+)\s*$/m.exec(text);
  if (!tests || !passed || !failed || Number(tests[1]) < 1 || Number(passed[1]) + Number(failed[1]) !== Number(tests[1])) return null;
  if (exit === 0 && Number(failed[1]) === 0) return 0;
  if (exit === 1 && Number(failed[1]) > 0) return 1;
  return null;
}

function classify(base: number | null, head: number | null): ForgeProof["status"] {
  if (base === null || head === null) return "inconclusive";
  if (base === 0 && head === 1) return "confirmed_regression";
  if (base === 1 && head === 1) return "pre_existing_failure";
  if (base === 0 && head === 0) return "not_reproduced";
  return "inconclusive";
}

function noProof(plan: ForgePlan, status: ForgeProof["status"], reason: string): ForgeProof {
  return {
    schema: "kausen.forge.proof.v1", proofId: `kp_${createHash("sha256").update(`${plan.planDigest}:${status}:${reason}`).digest("hex").slice(0, 32)}`,
    planDigest: plan.planDigest, repoId: plan.repoId, baseSha: plan.baseSha, headSha: plan.headSha,
    status, origin: "no_execution", baseExitCode: null, headExitCode: null,
    baseOutputSha256: null, headOutputSha256: null, reason, findingValidated: false, trainingEligible: false,
  };
}

export function runApprovedProof(repoPath: string, plan: ForgePlan, allowExecution = true): ForgeProof {
  const repo = openRepository(repoPath);
  if (repo.id !== plan.repoId) throw new Error("Forge plan repository differs");
  if (!allowExecution) return noProof(plan, "needs_approval", "Automatic Crew analysis does not execute repository tests");
  let approval: ForgeApproval;
  try {
    const location = approvalPath(plan.planDigest);
    const stat = lstatSync(location);
    if (!stat.isFile() || stat.isSymbolicLink() || stat.size > 4096) throw new Error("Invalid approval file");
    approval = validateApproval(plan, JSON.parse(readFileSync(location, "utf8")));
  }
  catch { return noProof(plan, "needs_approval", "No current scope-matched Forge approval"); }
  const context = spawnSync("docker", ["context", "inspect", "--format", "{{json .Endpoints.docker.Host}}"], { encoding: "utf8", timeout: 10_000, maxBuffer: 1024 });
  let localHost: string;
  try { localHost = JSON.parse(context.stdout.trim()) as string; }
  catch { return noProof(plan, "inconclusive", "Local Docker context unavailable"); }
  if (context.error || context.status !== 0 || typeof localHost !== "string" || !/^unix:\/\/\/[^\r\n]+$/.test(localHost)) {
    return noProof(plan, "inconclusive", "Forge requires a local Unix-socket Docker context");
  }
  const dockerEnv: NodeJS.ProcessEnv = { ...process.env, DOCKER_HOST: localHost };
  delete dockerEnv.DOCKER_CONTEXT;
  const inspect = spawnSync("docker", ["image", "inspect", approval.imageId, "--format", "{{.Id}}"], { encoding: "utf8", timeout: 10_000, maxBuffer: 1024, env: dockerEnv });
  if (inspect.error || inspect.status !== 0 || inspect.stdout.trim() !== approval.imageId) {
    return noProof(plan, "inconclusive", "Approved local container image or Docker daemon unavailable");
  }
  // The approval permits one comparative run. Reserve it before starting Docker
  // so a crash cannot silently turn it into unlimited unattended execution.
  const approvalDigest = createHash("sha256").update(JSON.stringify(approval)).digest("hex");
  const usePath = path.join(dataRoot(), "forge", "approval-uses", `${approvalDigest}.json`);
  mkdirSync(path.dirname(usePath), { recursive: true, mode: 0o700 });
  try { writeFileSync(usePath, JSON.stringify({ schema: "kausen.forge.approval-use.v1", planDigest: plan.planDigest, reservedAt: new Date().toISOString() }) + "\n", { flag: "wx", mode: 0o600 }); }
  catch {
    try {
      const use = JSON.parse(readFileSync(usePath, "utf8")) as { proofId?: string };
      if (typeof use.proofId === "string" && /^kp_[0-9a-f]{32}$/.test(use.proofId)) {
        const prior = JSON.parse(readFileSync(path.join(dataRoot(), "forge", "proofs", `${use.proofId}.json`), "utf8")) as ForgeProof;
        if (prior.proofId === use.proofId && prior.planDigest === plan.planDigest && prior.repoId === plan.repoId && prior.baseSha === plan.baseSha && prior.headSha === plan.headSha) return prior;
      }
    } catch { /* incomplete reservation cannot authorize another run */ }
    return noProof(plan, "inconclusive", "Forge approval was already consumed or another run is active");
  }
  const runRoot = path.join(dataRoot(), "forge", "runs", randomUUID());
  const results: Array<{ exit: number | null; digest: string | null }> = [];
  try {
    for (const [name, sha] of [["base", plan.baseSha], ["head", plan.headSha]] as const) {
      const source = path.join(runRoot, name);
      if (/[\r\n,]/.test(source)) throw new Error("Unsupported Forge mount path");
      mkdirSync(source, { recursive: true, mode: 0o755 });
      snapshotFiles(repo.root, sha, source);
      const child = spawnSync("docker", ["run", "--rm", "--pull", "never", "--network", "none", "--read-only",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "64", "--memory", "512m", "--cpus", "1",
        "--user", "65534:65534", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m", "--mount", `type=bind,src=${source},dst=/work,readonly`,
        "--workdir", "/work", approval.imageId, "node", "--test", approval.testPath],
      { encoding: "buffer", timeout: 120_000, maxBuffer: 1024 * 1024, env: dockerEnv });
      // Exit 125-127 are Docker/runtime errors, not test failures. Never retain raw output.
      const exit = child.error || child.signal || child.status === null || child.status >= 125
        ? null : parseNodeTestOutcome(child.stdout ?? Buffer.alloc(0), child.status);
      results.push({ exit, digest: child.stdout ? createHash("sha256").update(child.stdout).digest("hex") : null });
      if (exit === null) break;
    }
    const base = results[0] ?? { exit: null, digest: null };
    const head = results[1] ?? { exit: null, digest: null };
    const status = classify(base.exit, head.exit);
    const body = { planDigest: plan.planDigest, repoId: plan.repoId, baseSha: plan.baseSha, headSha: plan.headSha,
      status, origin: "approved_isolated_container" as const, baseExitCode: base.exit, headExitCode: head.exit,
      baseOutputSha256: base.digest, headOutputSha256: head.digest,
      reason: status === "inconclusive" ? "Container run failed or produced an unsupported exit status" : "Comparable approved base and head test runs" };
    const proof: ForgeProof = { schema: "kausen.forge.proof.v1", proofId: `kp_${createHash("sha256").update(JSON.stringify(body)).digest("hex").slice(0, 32)}`,
      ...body, findingValidated: false, trainingEligible: false };
    const target = path.join(dataRoot(), "forge", "proofs", `${proof.proofId}.json`);
    mkdirSync(path.dirname(target), { recursive: true, mode: 0o700 });
    const temporary = `${target}.${randomUUID()}.tmp`;
    try { writeFileSync(temporary, `${JSON.stringify(proof, null, 2)}\n`, { mode: 0o600 }); renameSync(temporary, target); chmodSync(target, 0o600); }
    finally { rmSync(temporary, { force: true }); }
    writeFileSync(usePath, JSON.stringify({ schema: "kausen.forge.approval-use.v1", planDigest: plan.planDigest, proofId: proof.proofId }) + "\n", { mode: 0o600 });
    return proof;
  } catch {
    const proof = noProof(plan, "inconclusive", "Snapshot preparation or isolated runner failed");
    writeFileSync(usePath, JSON.stringify({ schema: "kausen.forge.approval-use.v1", planDigest: plan.planDigest, proofId: proof.proofId }) + "\n", { mode: 0o600 });
    return proof;
  } finally {
    rmSync(runRoot, { recursive: true, force: true });
  }
}
