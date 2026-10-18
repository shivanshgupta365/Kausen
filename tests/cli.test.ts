import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, mkdirSync, readFileSync, realpathSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { after, before, test } from "node:test";
import { mapRepository } from "../src/atlas/map.js";
import { openRepository } from "../src/core/git.js";
import { adjudicateLearningEvent, deleteLearningData, getMacCollectionPolicy, listLearningEvents, listLearningPolicies, recordAnalysisEvent, setMacCollectionPolicy, setTrainingPolicy } from "../src/core/learning.js";
import { reviewCommits } from "../src/verdict/review.js";
import { reviewWithEvidence } from "../src/core/evidence.js";
import { classifyFixtureRuns } from "../src/forge/classify.js";

const cliPath = fileURLToPath(new URL("../src/cli.js", import.meta.url));
const repoRoot = fileURLToPath(new URL("../..", import.meta.url));
let fixtureRoot: string;
let baseSha: string;
let headSha: string;
let benignSha: string;
const originalDataDir = process.env.KAUSEN_DATA_DIR;
const learningDataRoot = mkdtempSync(path.join(os.tmpdir(), "kausen-learning-test-"));
process.env.KAUSEN_DATA_DIR = learningDataRoot;

function git(args: string[]): string {
  return execFileSync("git", ["-C", fixtureRoot, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
}

function save(relativePath: string, contents: string): void {
  const fullPath = path.join(fixtureRoot, relativePath);
  mkdirSync(path.dirname(fullPath), { recursive: true });
  writeFileSync(fullPath, contents);
}

before(() => {
  fixtureRoot = mkdtempSync(path.join(os.tmpdir(), "kausen-fixture-"));
  git(["init", "-q"]);
  git(["config", "user.name", "Kausen Fixture"]);
  git(["config", "user.email", "fixture@example.invalid"]);

  save("src/lib.ts", "export const legacy = 1;\nexport const stable = 2;\n");
  save("src/main.ts", 'import { legacy } from "./lib.js";\nimport remote from "external-package";\nexport const value = legacy;\nexport default function sample() {}\nexport { remote } from "./missing.js";\nasync function lazy() { return import("./lazy.js"); }\n');
  save("tests/review.test.ts", 'import { stable } from "../src/lib.js";\nexport const expected = stable;\n');
  git(["add", "."]);
  git(["commit", "-q", "-m", "fixture base"]);
  baseSha = git(["rev-parse", "HEAD"]);

  save("src/lib.ts", "export const modern = 1;\nexport const stable = 2;\n");
  git(["add", "."]);
  git(["commit", "-q", "-m", "remove legacy export"]);
  headSha = git(["rev-parse", "HEAD"]);

  save("src/notes.ts", 'export const note = "benign edit";\n');
  git(["add", "."]);
  git(["commit", "-q", "-m", "benign addition"]);
  benignSha = git(["rev-parse", "HEAD"]);
});

after(() => {
  rmSync(fixtureRoot, { recursive: true, force: true });
  rmSync(learningDataRoot, { recursive: true, force: true });
  if (originalDataDir === undefined) delete process.env.KAUSEN_DATA_DIR;
  else process.env.KAUSEN_DATA_DIR = originalDataDir;
});

test("Atlas maps direct relative imports and marks external imports unknown", () => {
  const result = mapRepository(fixtureRoot, headSha);
  assert.equal(result.schemaVersion, 1);
  assert.equal(result.snapshot.commitSha, headSha);
  const relative = result.imports.find((item) => item.specifier === "./lib.js");
  assert.equal(relative?.status, "direct");
  assert.equal(relative?.to, "src/lib.ts");
  assert.equal(relative?.sourceRef.path, "src/main.ts");
  assert.equal(relative?.sourceRef.line, 1);
  const external = result.imports.find((item) => item.specifier === "external-package");
  assert.equal(external?.status, "unknown");
  assert.ok(external?.reason);
  assert.equal(result.imports.find((item) => item.kind === "reexport")?.status, "unknown");
  assert.equal(result.imports.find((item) => item.kind === "dynamic")?.status, "unknown");
  assert.ok(result.modules.some((item) => item.path === "src/lib.ts" && item.exports.some((entry) => entry.name === "modern")));
  assert.ok(result.modules.some((item) => item.path === "src/main.ts" && item.exports.some((entry) => entry.name === "default")));
});

test("Verdict reports a removed direct export as a candidate with base and head source refs", () => {
  const result = reviewCommits(fixtureRoot, baseSha, headSha);
  assert.equal(result.schemaVersion, 1);
  assert.equal(result.findings.length, 1);
  const [finding] = result.findings;
  assert.equal(finding.status, "candidate");
  assert.equal(finding.evidenceLevel, "supported");
  assert.equal(finding.removedExport, "legacy");
  assert.deepEqual(finding.sourceRefs.map((source) => [source.repoId, source.path, source.line, source.commitSha]), [
    [result.repoId, "src/lib.ts", 1, baseSha],
    [result.repoId, "src/main.ts", 1, headSha],
  ]);
  assert.match(git(["show", `${baseSha}:src/lib.ts`]).split("\n")[finding.sourceRefs[0].line - 1], /legacy/);
  assert.match(git(["show", `${headSha}:src/main.ts`]).split("\n")[finding.sourceRefs[1].line - 1], /legacy/);
});

test("benign and empty diffs produce no findings", () => {
  assert.equal(reviewCommits(fixtureRoot, headSha, benignSha).findings.length, 0);
  assert.equal(reviewCommits(fixtureRoot, headSha, headSha).findings.length, 0);
});

test("evidence review stores Verdict, Atlas and Forge plan with durable denied receipts", () => {
  const first = reviewWithEvidence(fixtureRoot, baseSha, headSha);
  assert.equal(first.findings.length, 1);
  assert.equal(first.forgePlans[0]?.status, "needs_approval");
  assert.deepEqual(first.forgePlans[0]?.discoveredTests, ["tests/review.test.ts"]);
  assert.equal(first.atlas.commitSha, headSha);
  assert.ok(first.atlas.relationshipCount > 0);
  assert.ok(first.atlas.unknownCount > 0);
  assert.equal(first.feed.inserted, 4);
  assert.equal(first.feed.receipts.length, 4);
  assert.ok(first.feed.receipts.every((receipt) => receipt.curation.state === "quarantined" && receipt.curation.trainingEligible === false));
  const dbPath = path.join(learningDataRoot, "evidence", "receiver.sqlite");
  const stored = JSON.parse(execFileSync("python3", ["-c", "import sqlite3,json,sys; db=sqlite3.connect(sys.argv[1]); print(json.dumps([json.loads(row[0])['payload']['evidence'] for row in db.execute('SELECT event_json FROM events ORDER BY rowid')]))", dbPath], { encoding: "utf8" })) as Array<{ kind: string; repository: { headSha: string }; sourceRefs: Array<{ path: string; line: number; commitSha: string }>; data: { edges?: Array<{ status: string }> } }>;
  assert.equal(stored.find((item) => item.kind === "atlas_relationship")?.repository.headSha, headSha);
  assert.ok(stored.find((item) => item.kind === "atlas_relationship")?.data.edges?.some((edge) => edge.status === "unknown"));
  assert.deepEqual(stored.find((item) => item.kind === "verdict_candidate")?.sourceRefs.map((ref) => [ref.path, ref.line, ref.commitSha]), [["src/lib.ts", 1, baseSha], ["src/main.ts", 1, headSha]]);
  const replay = reviewWithEvidence(fixtureRoot, baseSha, headSha);
  assert.equal(replay.feed.inserted, 0);
  assert.equal(replay.feed.duplicates, 4);
  assert.deepEqual(replay.feed.receipts, first.feed.receipts);
  const benign = reviewWithEvidence(fixtureRoot, headSha, benignSha);
  assert.equal(benign.findings.length, 0);
  assert.equal(benign.forgePlans.length, 0);
  assert.equal(benign.feed.receipts.length, 2);
  assert.throws(() => reviewWithEvidence(fixtureRoot, "missing-ref", headSha), /Invalid Git commit reference/);
  const cli = spawnSync(process.execPath, [cliPath, "evidence", "review", "--repo", fixtureRoot, "--base", baseSha, "--head", headSha, "--format", "json"], { encoding: "utf8" });
  assert.equal(cli.status, 0);
  assert.equal((JSON.parse(cli.stdout) as { schema: string }).schema, "kausen.evidence.review.v1");
});

test("synthetic Forge classification distinguishes regression from pre-existing and unknown", () => {
  assert.deepEqual(classifyFixtureRuns("pass", "fail"), { classification: "confirmed_regression", evidenceOrigin: "synthetic_fixture" });
  assert.equal(classifyFixtureRuns("fail", "fail").classification, "pre_existing_failure");
  assert.equal(classifyFixtureRuns("unknown", "fail").classification, "inconclusive");
});

test("CLI emits JSON and rejects invalid refs with a nonzero exit", () => {
  const output = execFileSync("npm", ["run", "--silent", "kausen", "--", "verdict", "review", "--repo", fixtureRoot, "--base", baseSha, "--head", headSha, "--format", "json"], { cwd: repoRoot, encoding: "utf8" });
  const parsed = JSON.parse(output) as ReturnType<typeof reviewCommits>;
  assert.equal(parsed.findings[0]?.status, "candidate");
  const recorded = listLearningEvents(fixtureRoot).find((event) => event.eventType === "verdict_review" && event.commitSha === headSha);
  assert.equal(recorded?.effectiveEligibility, "training_denied");
  assert.equal(recorded?.sourceRefs?.[0]?.path, "src/lib.ts");
  const failed = spawnSync(process.execPath, [cliPath, "atlas", "map", "--repo", fixtureRoot, "--commit", "missing-ref"], { encoding: "utf8" });
  assert.notEqual(failed.status, 0);
  assert.match(failed.stderr, /Invalid Git commit reference/);
});

test("Verdict text output shows candidate status and both source revisions", () => {
  const output = execFileSync("npm", ["run", "--silent", "kausen", "--", "verdict", "review", "--repo", fixtureRoot, "--base", baseSha, "--head", headSha, "--format", "text"], { cwd: repoRoot, encoding: "utf8" });
  assert.match(output, /1 candidate findings/);
  assert.match(output, new RegExp(`src/lib\\.ts:1@${baseSha}`));
  assert.match(output, new RegExp(`src/main\\.ts:1@${headSha}`));
});

test("Atlas CLI emits a valid JSON graph", () => {
  const output = execFileSync("npm", ["run", "--silent", "kausen", "--", "atlas", "map", "--repo", fixtureRoot, "--commit", headSha, "--format", "json"], { cwd: repoRoot, encoding: "utf8" });
  const parsed = JSON.parse(output) as ReturnType<typeof mapRepository>;
  assert.equal(parsed.snapshot.commitSha, headSha);
  assert.ok(parsed.imports.some((item) => item.status === "unknown"));
});

test("learning ledger keeps asserted adjudications quarantined despite consent", () => {
  const priorEventCount = listLearningEvents(fixtureRoot).length;
  const defaultEvent = recordAnalysisEvent({
    repoPath: fixtureRoot,
    commitSha: headSha,
    eventType: "verdict_review",
    summary: { findingCount: 1 },
    sourceRefs: [{ path: "src/lib.ts", line: 1, commitSha: headSha }],
  });
  assert.equal(defaultEvent.eligibility, "training_denied");
  assert.equal(JSON.stringify(defaultEvent).includes("export const"), false);

  assert.throws(() => setTrainingPolicy(fixtureRoot, true), /requires --rights/);
  const consentOnly = setTrainingPolicy(fixtureRoot, true, undefined, "User explicitly authorizes local training collection; license review is pending");
  assert.equal(consentOnly.trainingConsent, true);
  assert.equal(consentOnly.licenseId, null);
  assert.equal(consentOnly.consentSource, "repository-policy");
  const quarantinedEvent = recordAnalysisEvent({ repoPath: fixtureRoot, commitSha: headSha, eventType: "verdict_review", summary: { findingCount: 0 } });
  assert.equal(quarantinedEvent.eligibility, "quarantined");
  const policy = setTrainingPolicy(fixtureRoot, true, "MIT", "Repository owner authorized local training");
  assert.equal(policy.trainingConsent, true);
  assert.equal(listLearningPolicies(fixtureRoot)[0]?.licenseId, "MIT");
  assert.equal(listLearningEvents(fixtureRoot).find((event) => event.eventId === defaultEvent.eventId)?.effectiveEligibility, "training_denied");
  const consentedEvent = recordAnalysisEvent({
    repoPath: fixtureRoot,
    commitSha: headSha,
    eventType: "verdict_review",
    summary: { findingCount: 1 },
  });
  assert.equal(consentedEvent.eligibility, "quarantined");
  assert.throws(() => adjudicateLearningEvent({ eventId: consentedEvent.eventId, decision: "accepted", basis: "Checked finding" }), /require --evidence/);

  const adjudication = adjudicateLearningEvent({
    eventId: consentedEvent.eventId,
    decision: "accepted",
    basis: "Reproduced in the owned fixture",
    evidenceRef: `test://fixture/${headSha}`,
  });
  assert.equal(adjudication.eligibility, "quarantined");
  assert.equal(listLearningEvents(fixtureRoot).find((event) => event.eventId === consentedEvent.eventId)?.effectiveEligibility, "quarantined");

  setTrainingPolicy(fixtureRoot, false);
  assert.equal(listLearningEvents(fixtureRoot).find((event) => event.eventId === consentedEvent.eventId)?.effectiveEligibility, "training_denied");
  setTrainingPolicy(fixtureRoot, true, "MIT", "Repository owner reauthorized local training");
  assert.equal(listLearningEvents(fixtureRoot).find((event) => event.eventId === consentedEvent.eventId)?.effectiveEligibility, "training_denied");
  const pluginRoot = path.join(learningDataRoot, "plugin-data");
  mkdirSync(path.join(pluginRoot, "contexts"), { recursive: true });
  mkdirSync(path.join(pluginRoot, "quarantine"), { recursive: true });
  mkdirSync(path.join(pluginRoot, "training-intake"), { recursive: true });
  writeFileSync(path.join(pluginRoot, "contexts", `${defaultEvent.repoId}.json`), "{}\n");
  writeFileSync(path.join(pluginRoot, "quarantine", `${defaultEvent.repoId}.json`), "{}\n");
  writeFileSync(path.join(pluginRoot, "quarantine", `${defaultEvent.repoId}.claim.json`), "{}\n");
  writeFileSync(path.join(pluginRoot, "training-intake", `${defaultEvent.repoId}-abc123.json`), "{}\n");
  writeFileSync(path.join(pluginRoot, "training-intake", `${defaultEvent.repoId}-abc123.claim.json`), "{}\n");
  writeFileSync(path.join(pluginRoot, "training-intake", "another-repository-abc123.json"), "{}\n");
  mkdirSync(path.join(learningDataRoot, "learning", "datasets", "fixture"), { recursive: true });
  writeFileSync(path.join(learningDataRoot, "learning", "datasets", "fixture", "train.jsonl"), "{}\n");
  writeFileSync(path.join(pluginRoot, "activity.jsonl"), `${JSON.stringify({ repoId: defaultEvent.repoId })}\n${JSON.stringify({ repoId: "another-repository" })}\n`);
  writeFileSync(path.join(learningDataRoot, "repository-inventory.json"), `${JSON.stringify({ repositories: [{ repoId: defaultEvent.repoId }, { repoId: "another-repository" }] })}\n`);
  const deleted = deleteLearningData(fixtureRoot);
  assert.equal(deleted.deletedEvents, priorEventCount + 4);
  assert.equal(listLearningEvents(fixtureRoot).length, 0);
  assert.equal(listLearningPolicies(fixtureRoot).length, 0);
  assert.equal(existsSync(path.join(pluginRoot, "contexts", `${defaultEvent.repoId}.json`)), false);
  assert.equal(existsSync(path.join(pluginRoot, "quarantine", `${defaultEvent.repoId}.json`)), false);
  assert.equal(existsSync(path.join(pluginRoot, "quarantine", `${defaultEvent.repoId}.claim.json`)), false);
  assert.equal(existsSync(path.join(pluginRoot, "training-intake", `${defaultEvent.repoId}-abc123.json`)), false);
  assert.equal(existsSync(path.join(pluginRoot, "training-intake", `${defaultEvent.repoId}-abc123.claim.json`)), false);
  assert.equal(existsSync(path.join(pluginRoot, "training-intake", "another-repository-abc123.json")), true);
  assert.equal(existsSync(path.join(learningDataRoot, "learning", "datasets")), false);
  assert.ok(JSON.parse(readFileSync(path.join(learningDataRoot, "learning", "exclusions.json"), "utf8")).repoIds.includes(defaultEvent.repoId));
  assert.deepEqual(readFileSync(path.join(pluginRoot, "activity.jsonl"), "utf8").trim().split("\n").map((line) => JSON.parse(line).repoId), ["another-repository"]);
  assert.deepEqual(JSON.parse(readFileSync(path.join(learningDataRoot, "repository-inventory.json"), "utf8")).repositories.map((item: { repoId: string }) => item.repoId), ["another-repository"]);
});

test("Mac collection policy defaults off and only enables repository metadata discovery", () => {
  rmSync(path.join(learningDataRoot, "learning", "exclusions.json"), { force: true });
  assert.equal(getMacCollectionPolicy(), null);
  writeFileSync(path.join(learningDataRoot, "repository-inventory.json"), `${JSON.stringify({ repositories: [{ repoId: openRepository(fixtureRoot).id, path: fixtureRoot }] })}\n`);
  const enabled = setMacCollectionPolicy(true, true, true);
  assert.equal(enabled.discoverGitRepositories, true);
  assert.equal(enabled.captureRepositorySource, true);
  assert.equal(enabled.scope, "git-repositories-in-user-home");
  assert.equal(enabled.contentCollection, "git-repositories-in-user-home-quarantine");
  assert.equal(enabled.userAttestedTrainingConsent, true);
  assert.deepEqual(getMacCollectionPolicy(), enabled);
  const consentedPolicy = listLearningPolicies(fixtureRoot)[0];
  assert.equal(consentedPolicy?.trainingConsent, true);
  assert.equal(consentedPolicy?.licenseId, null);
  assert.equal(consentedPolicy?.consentSource, "mac-owner-attestation");
  const quarantined = recordAnalysisEvent({ repoPath: fixtureRoot, commitSha: headSha, eventType: "verdict_review", summary: { findingCount: 0 } });
  assert.equal(quarantined.eligibility, "quarantined");
  const disabled = setMacCollectionPolicy(true, true, false);
  assert.equal(disabled.discoverGitRepositories, true);
  assert.equal(disabled.captureRepositorySource, true);
  assert.equal(disabled.userAttestedTrainingConsent, false);
  assert.equal(listLearningPolicies(fixtureRoot)[0]?.trainingConsent, false);
});

test("repository roots preserve valid trailing spaces in directory names", () => {
  const parent = mkdtempSync(path.join(os.tmpdir(), "kausen-space-path-"));
  const spacedRoot = path.join(parent, "repo ");
  mkdirSync(spacedRoot);
  execFileSync("git", ["-C", spacedRoot, "init", "-q"]);
  assert.equal(openRepository(spacedRoot).root, realpathSync(spacedRoot));
  rmSync(parent, { recursive: true, force: true });
});
