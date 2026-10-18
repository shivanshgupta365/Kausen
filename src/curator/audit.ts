import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const projectRoot = fileURLToPath(new URL("../../..", import.meta.url));

export interface EligibilityInput {
  rights: "owned" | "explicit_permission" | "open_license_reviewed" | "metadata_only" | "reference_only";
  currentTrainingConsent: boolean;
  proof: "confirmed_regression" | "pre_existing_failure" | "not_reproduced" | "inconclusive" | "none";
  humanReview: "accepted" | "rejected" | "pending";
  sanitized: boolean;
  holdElapsed: boolean;
  revoked: boolean;
}

export function assessEligibility(input: EligibilityInput): { eligible: boolean; reason: string } {
  if (input.revoked) return { eligible: false, reason: "revoked" };
  if (!input.currentTrainingConsent) return { eligible: false, reason: "training_consent_missing" };
  if (!input.holdElapsed) return { eligible: false, reason: "quarantine_hold" };
  if (!input.sanitized) return { eligible: false, reason: "sanitization_failed" };
  if (!["owned", "explicit_permission", "open_license_reviewed"].includes(input.rights)) return { eligible: false, reason: "rights_not_cleared" };
  if (input.proof !== "confirmed_regression") return { eligible: false, reason: "verified_proof_missing" };
  if (input.humanReview !== "accepted") return { eligible: false, reason: "human_review_missing" };
  return { eligible: true, reason: "eligible_for_curated_dataset_only" };
}

export interface CuratorAudit {
  schema: "kausen.curator.audit.v1";
  stored: number;
  quarantined: number;
  eligible: number;
  reasons: Array<{ reason: string; count: number }>;
  exportEnabled: false;
}

export function auditFeed(): CuratorAudit {
  const feedDir = path.join(projectRoot, "kausen_feed");
  const dataDir = path.resolve(process.env.KAUSEN_DATA_DIR ?? path.join(projectRoot, ".kausen-local"));
  const dbPath = path.join(dataDir, "evidence", "receiver.sqlite");
  const child = spawnSync("python3", ["-m", "kausen_feed.core_bridge", "--db", dbPath, "--audit"], {
    cwd: feedDir, env: { ...process.env, PYTHONPATH: feedDir }, encoding: "utf8", timeout: 10_000, maxBuffer: 1024 * 1024,
  });
  if (child.error || child.status !== 0) throw new Error("Local Curator audit failed");
  try { return JSON.parse(child.stdout) as CuratorAudit; }
  catch { throw new Error("Local Curator audit returned invalid JSON"); }
}
