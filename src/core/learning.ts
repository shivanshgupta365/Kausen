import { appendFileSync, chmodSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import path from "node:path";
import { randomUUID } from "node:crypto";
import { openRepository } from "./git.js";

export type LearningEligibility = "training_denied" | "quarantined" | "eligible";
export type LearningDecision = "accepted" | "rejected";
export type AnalysisEventType = "atlas_map" | "verdict_review" | "forge_plan" | "navigator_plan" | "patch_proposal" | "sentinel_scan" | "trace_analysis" | "curator_audit";

export interface TrainingPolicy {
  repoId: string;
  repositoryPath: string;
  policyVersion: string;
  trainingConsent: boolean;
  licenseId: string | null;
  rightsBasis: string | null;
  rightsBasisType?: "owner-attested";
  consentSource?: "default-deny" | "repository-policy" | "mac-owner-attestation";
  updatedAt: string;
}

export interface LearningEvent {
  schemaVersion: 1;
  eventId: string;
  timestamp: string;
  repoId: string;
  repositoryPath: string;
  commitSha: string;
  eventType: AnalysisEventType | "finding_adjudicated" | "codex_workspace_snapshot" | "codex_tool_activity" | "codex_session_end";
  parentEventId?: string;
  taskType?: "architecture_mapping" | "change_review" | "proof_planning" | "task_planning" | "patch_planning" | "security_scan" | "telemetry_correlation" | "eligibility_audit" | "workspace_context";
  summary?: Record<string, unknown>;
  sourceRefs?: Array<{ path: string; line: number; commitSha: string }>;
  decision?: LearningDecision;
  adjudicationBasis?: string;
  evidenceRef?: string;
  trainingConsent: boolean;
  policyVersion: string | null;
  policyUpdatedAt: string | null;
  licenseId: string | null;
  rightsBasis: string | null;
  dataClass: "local_private";
  redactionStatus: "validated_structured_metadata";
  eligibility: LearningEligibility;
}

interface Store {
  schemaVersion: 1;
  policies: TrainingPolicy[];
}

function dataDirectory(): string {
  return path.resolve(process.env.KAUSEN_DATA_DIR || path.join(homedir(), ".kausen"));
}

function storePath(): string {
  return path.join(dataDirectory(), "learning", "policies.json");
}

function eventsPath(): string {
  return path.join(dataDirectory(), "learning", "events.jsonl");
}

function macCollectionPolicyPath(): string {
  return path.join(dataDirectory(), "learning", "mac-collection-policy.json");
}

export interface MacCollectionPolicy {
  schemaVersion: 1;
  discoverGitRepositories: boolean;
  captureRepositorySource: boolean;
  userAttestedTrainingConsent: boolean;
  scope: "git-repositories-in-user-home";
  contentCollection: "active-codex-workspace-only" | "git-repositories-in-user-home-quarantine";
  updatedAt: string;
  ownershipAttestation?: { statement: string; scope: "local-training"; recordedAt: string };
}

export function setMacCollectionPolicy(enabled: boolean, captureRepositorySource = false, trainingConsent?: boolean): MacCollectionPolicy {
  const priorPolicy = getMacCollectionPolicy();
  const policy: MacCollectionPolicy = {
    schemaVersion: 1,
    discoverGitRepositories: enabled,
    captureRepositorySource: enabled && captureRepositorySource,
    userAttestedTrainingConsent: trainingConsent ?? priorPolicy?.userAttestedTrainingConsent ?? false,
    scope: "git-repositories-in-user-home",
    contentCollection: enabled && captureRepositorySource ? "git-repositories-in-user-home-quarantine" : "active-codex-workspace-only",
    updatedAt: new Date().toISOString(),
    ...(priorPolicy?.ownershipAttestation ? { ownershipAttestation: priorPolicy.ownershipAttestation } : {}),
  };
  const target = macCollectionPolicyPath();
  mkdirSync(path.dirname(target), { recursive: true, mode: 0o700 });
  const temporary = `${target}.${process.pid}.tmp`;
  writeFileSync(temporary, `${JSON.stringify(policy, null, 2)}\n`, { mode: 0o600 });
  try {
    renameSync(temporary, target);
  } finally {
    rmSync(temporary, { force: true });
  }
  syncMacTrainingConsent(policy.userAttestedTrainingConsent);
  return policy;
}

export function getMacCollectionPolicy(): MacCollectionPolicy | null {
  try {
    return JSON.parse(readFileSync(macCollectionPolicyPath(), "utf8")) as MacCollectionPolicy;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return null;
    throw error;
  }
}

function syncMacTrainingConsent(enabled: boolean): void {
  const inventoryPath = path.join(dataDirectory(), "repository-inventory.json");
  let repositories: Array<{ repoId: string; path: string }> = [];
  try {
    const inventory = JSON.parse(readFileSync(inventoryPath, "utf8")) as { repositories?: Array<{ repoId: string; path: string }> };
    repositories = inventory.repositories ?? [];
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
  }
  if (repositories.length === 0) return;
  const excluded = readExclusions();
  const store = readStore();
  const ownership = getMacCollectionPolicy()?.ownershipAttestation;
  const rightsBasis = ownership?.statement ?? "User authorizes private local learning; source rights have not been attested.";
  for (const repository of repositories) {
    if (excluded.includes(repository.repoId)) continue;
    const existing = store.policies.find((policy) => policy.repoId === repository.repoId);
    const source = existing?.consentSource ?? "default-deny";
    if (source === "repository-policy") continue;
    if (enabled && existing?.trainingConsent && source === "mac-owner-attestation" && (!ownership || existing.rightsBasisType === "owner-attested")) continue;
    if (enabled) {
      store.policies = store.policies.filter((policy) => policy.repoId !== repository.repoId);
      store.policies.push({
        repoId: repository.repoId,
        repositoryPath: repository.path,
        policyVersion: randomUUID(),
        trainingConsent: true,
        licenseId: null,
        rightsBasis,
        ...(ownership ? { rightsBasisType: "owner-attested" as const } : {}),
        consentSource: "mac-owner-attestation",
        updatedAt: new Date().toISOString(),
      });
    } else if (source === "mac-owner-attestation") {
      store.policies = store.policies.filter((policy) => policy.repoId !== repository.repoId);
      store.policies.push({
        repoId: repository.repoId,
        repositoryPath: repository.path,
        policyVersion: randomUUID(),
        trainingConsent: false,
        licenseId: null,
        rightsBasis: null,
        consentSource: "default-deny",
        updatedAt: new Date().toISOString(),
      });
    }
  }
  store.policies.sort((a, b) => a.repositoryPath.localeCompare(b.repositoryPath));
  writeStore(store);
}

function readStore(): Store {
  try {
    const store = JSON.parse(readFileSync(storePath(), "utf8")) as Store;
    if (store.schemaVersion !== 1 || !Array.isArray(store.policies)) throw new Error("unsupported schema");
    return store;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return { schemaVersion: 1, policies: [] };
    throw new Error(`Cannot read Kausen learning policy: ${error instanceof Error ? error.message : String(error)}`);
  }
}

function readExclusions(): string[] {
  try {
    return JSON.parse(readFileSync(path.join(dataDirectory(), "learning", "exclusions.json"), "utf8")).repoIds ?? [];
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return [];
    throw error;
  }
}

function writeExclusions(repoIds: string[]): void {
  const target = path.join(dataDirectory(), "learning", "exclusions.json");
  mkdirSync(path.dirname(target), { recursive: true, mode: 0o700 });
  const temporary = `${target}.${process.pid}.tmp`;
  writeFileSync(temporary, JSON.stringify({ schemaVersion: 1, repoIds }) + "\n", { mode: 0o600 });
  renameSync(temporary, target);
}

function writeStore(store: Store): void {
  const target = storePath();
  mkdirSync(path.dirname(target), { recursive: true, mode: 0o700 });
  const temporary = `${target}.${process.pid}.tmp`;
  writeFileSync(temporary, `${JSON.stringify(store, null, 2)}\n`, { mode: 0o600 });
  try {
    renameSync(temporary, target);
  } finally {
    rmSync(temporary, { force: true });
  }
}

function readEvents(): LearningEvent[] {
  try {
    return readFileSync(eventsPath(), "utf8").split("\n").filter(Boolean).map((line) => JSON.parse(line) as LearningEvent);
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return [];
    throw new Error(`Cannot read Kausen learning events: ${error instanceof Error ? error.message : String(error)}`);
  }
}

function policyFor(repoId: string): TrainingPolicy | undefined {
  return readStore().policies.find((policy) => policy.repoId === repoId);
}

function computeEligibility(policy: TrainingPolicy | undefined): LearningEligibility {
  if (!policy?.trainingConsent) return "training_denied";
  // The learning ledger has no independently validated proof-to-label bridge yet.
  // Keep even human-adjudicated outcomes out of model-training eligibility.
  return "quarantined";
}

function appendEvent(event: LearningEvent): void {
  const target = eventsPath();
  mkdirSync(path.dirname(target), { recursive: true, mode: 0o700 });
  appendFileSync(target, `${JSON.stringify(event)}\n`, { mode: 0o600 });
  try { chmodSync(target, 0o600); } catch { /* permissions may be managed by the host filesystem */ }
}

export function setTrainingPolicy(inputPath: string, enabled: boolean, licenseId?: string, rightsBasis?: string): TrainingPolicy {
  const repo = openRepository(inputPath);
  const license = licenseId?.trim() || null;
  const basis = rightsBasis?.trim() || null;
  if (enabled && !basis) throw new Error("Enabling training consent requires --rights; license verification remains a separate eligibility gate");
  if (license && (license.length > 128 || /[\r\n]/.test(license))) throw new Error("License identifier must be a single line of at most 128 characters");
  if (basis && (basis.length > 500 || /[\r\n]/.test(basis))) throw new Error("Rights basis must be a single line of at most 500 characters");

  const store = readStore();
  if (enabled) writeExclusions(readExclusions().filter((id) => id !== repo.id));
  const next: TrainingPolicy = {
    repoId: repo.id,
    repositoryPath: repo.root,
    policyVersion: randomUUID(),
    trainingConsent: enabled,
    licenseId: enabled ? license : null,
    rightsBasis: enabled ? basis : null,
    consentSource: "repository-policy",
    updatedAt: new Date().toISOString(),
  };
  store.policies = store.policies.filter((policy) => policy.repoId !== repo.id);
  store.policies.push(next);
  store.policies.sort((a, b) => a.repositoryPath.localeCompare(b.repositoryPath));
  writeStore(store);
  return next;
}

export function listLearningPolicies(repoPath?: string): TrainingPolicy[] {
  const repoId = repoPath ? openRepository(repoPath).id : undefined;
  return readStore().policies.filter((policy) => !repoId || policy.repoId === repoId);
}

export function recordAnalysisEvent(input: {
  repoPath: string;
  commitSha: string;
  eventType: AnalysisEventType;
  summary: Record<string, unknown>;
  sourceRefs?: Array<{ path: string; line: number; commitSha: string }>;
}): LearningEvent {
  const repo = openRepository(input.repoPath);
  const policy = policyFor(repo.id);
  const event: LearningEvent = {
    schemaVersion: 1,
    eventId: `event_${randomUUID()}`,
    timestamp: new Date().toISOString(),
    repoId: repo.id,
    repositoryPath: repo.root,
    commitSha: input.commitSha,
    eventType: input.eventType,
    taskType: ({ atlas_map: "architecture_mapping", verdict_review: "change_review", forge_plan: "proof_planning", navigator_plan: "task_planning", patch_proposal: "patch_planning", sentinel_scan: "security_scan", trace_analysis: "telemetry_correlation", curator_audit: "eligibility_audit" } as const)[input.eventType],
    summary: input.summary,
    sourceRefs: input.sourceRefs ?? [],
    trainingConsent: policy?.trainingConsent ?? false,
    policyVersion: policy?.policyVersion ?? null,
    policyUpdatedAt: policy?.updatedAt ?? null,
    licenseId: policy?.licenseId ?? null,
    rightsBasis: policy?.rightsBasis ?? null,
    dataClass: "local_private",
    redactionStatus: "validated_structured_metadata",
    eligibility: computeEligibility(policy),
  };
  appendEvent(event);
  return event;
}

export function adjudicateLearningEvent(input: {
  eventId: string;
  decision: LearningDecision;
  basis: string;
  evidenceRef?: string;
}): LearningEvent {
  const events = readEvents();
  const target = events.find((event) => event.eventId === input.eventId && event.eventType !== "finding_adjudicated");
  if (!target) throw new Error(`Learning event not found: ${input.eventId}`);
  const basis = input.basis.trim();
  const evidenceRef = input.evidenceRef?.trim();
  if (!basis || basis.length > 1000 || /[\r\n]/.test(basis)) throw new Error("Adjudication requires a single-line --basis of at most 1,000 characters");
  if (input.decision === "accepted" && !evidenceRef) throw new Error("Accepted outcomes require --evidence with a replayable proof or traceable source reference");
  if (evidenceRef && (evidenceRef.length > 1000 || /[\r\n]/.test(evidenceRef))) throw new Error("Evidence reference must be a single line of at most 1,000 characters");

  const policy = policyFor(target.repoId);
  const event: LearningEvent = {
    schemaVersion: 1,
    eventId: `event_${randomUUID()}`,
    timestamp: new Date().toISOString(),
    repoId: target.repoId,
    repositoryPath: target.repositoryPath,
    commitSha: target.commitSha,
    eventType: "finding_adjudicated",
    parentEventId: target.eventId,
    decision: input.decision,
    adjudicationBasis: basis,
    evidenceRef,
    trainingConsent: policy?.trainingConsent ?? false,
    policyVersion: policy?.policyVersion ?? null,
    policyUpdatedAt: policy?.updatedAt ?? null,
    licenseId: policy?.licenseId ?? null,
    rightsBasis: policy?.rightsBasis ?? null,
    dataClass: "local_private",
    redactionStatus: "validated_structured_metadata",
    // An evidence reference is an assertion. Human feedback can calibrate
    // advisory behavior, but cannot by itself authorize model training.
    eligibility: computeEligibility(policy),
  };
  appendEvent(event);
  return event;
}

export function listLearningEvents(repoPath?: string): Array<LearningEvent & { effectiveEligibility: LearningEligibility }> {
  const repoId = repoPath ? openRepository(repoPath).id : undefined;
  const events = readEvents().filter((event) => !repoId || event.repoId === repoId);
  const eventsById = new Map(events.map((event) => [event.eventId, event]));
  return events.map((event) => {
    const policy = policyFor(event.repoId);
    const parentEvent = event.parentEventId ? eventsById.get(event.parentEventId) : undefined;
    const consentStillApplies = Boolean(
      event.trainingConsent && policy?.trainingConsent && event.policyVersion && event.policyVersion === policy.policyVersion,
    );
    const effectivePolicy = consentStillApplies ? policy : undefined;
    const effectiveEligibility = event.eventType === "finding_adjudicated"
      ? computeEligibility(consentStillApplies && parentEvent?.trainingConsent && parentEvent.policyVersion === policy?.policyVersion ? policy : undefined)
      : computeEligibility(effectivePolicy);
    return { ...event, effectiveEligibility };
  });
}

export function deleteLearningData(inputPath: string): { repoId: string; deletedEvents: number } {
  const repo = openRepository(inputPath);
  writeExclusions([...new Set([...readExclusions(), repo.id])]);
  const store = readStore();
  store.policies = store.policies.filter((policy) => policy.repoId !== repo.id);
  writeStore(store);
  const events = readEvents();
  const retained = events.filter((event) => event.repoId !== repo.id);
  const target = eventsPath();
  mkdirSync(path.dirname(target), { recursive: true, mode: 0o700 });
  const temporary = `${target}.${process.pid}.tmp`;
  writeFileSync(temporary, retained.map((event) => JSON.stringify(event)).join("\n") + (retained.length ? "\n" : ""), { mode: 0o600 });
  try {
    renameSync(temporary, target);
  } finally {
    rmSync(temporary, { force: true });
  }
  const pluginDirectory = path.join(dataDirectory(), "plugin-data");
  // Aggregated artifacts can contain many repositories: discard and rebuild from
  // remaining authorized sources. A running trainer also checks current consent.
  for (const generated of ["datasets", "model-runs", "dataset-current.json", "feedback-policy.json", "automation-status.json"]) {
    rmSync(path.join(dataDirectory(), "learning", generated), { force: true, recursive: true });
  }
  rmSync(path.join(pluginDirectory, "contexts", `${repo.id}.json`), { force: true });
  rmSync(path.join(pluginDirectory, "quarantine", `${repo.id}.json`), { force: true });
  rmSync(path.join(pluginDirectory, "quarantine", `${repo.id}.claim.json`), { force: true });
  for (const directoryName of ["training-intake"]) {
    const directory = path.join(pluginDirectory, directoryName);
    try {
      for (const filename of readdirSync(directory)) {
        if (filename.startsWith(`${repo.id}-`) && (filename.endsWith(".json") || filename.endsWith(".claim.json"))) {
          rmSync(path.join(directory, filename), { force: true });
        }
      }
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    }
  }
  const activityPath = path.join(pluginDirectory, "activity.jsonl");
  try {
    const activity = readFileSync(activityPath, "utf8").split("\n").filter(Boolean)
      .map((line) => JSON.parse(line) as { repoId?: string })
      .filter((event) => event.repoId !== repo.id);
    const activityTemporary = `${activityPath}.${process.pid}.tmp`;
    writeFileSync(activityTemporary, activity.map((event) => JSON.stringify(event)).join("\n") + (activity.length ? "\n" : ""), { mode: 0o600 });
    try {
      renameSync(activityTemporary, activityPath);
    } finally {
      rmSync(activityTemporary, { force: true });
    }
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
  }
  const inventoryPath = path.join(dataDirectory(), "repository-inventory.json");
  try {
    const inventory = JSON.parse(readFileSync(inventoryPath, "utf8")) as { repositories?: Array<{ repoId?: string }> };
    inventory.repositories = (inventory.repositories ?? []).filter((item) => item.repoId !== repo.id);
    const inventoryTemporary = `${inventoryPath}.${process.pid}.tmp`;
    writeFileSync(inventoryTemporary, `${JSON.stringify(inventory, null, 2)}\n`, { mode: 0o600 });
    try {
      renameSync(inventoryTemporary, inventoryPath);
    } finally {
      rmSync(inventoryTemporary, { force: true });
    }
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
  }
  return { repoId: repo.id, deletedEvents: events.length - retained.length };
}
