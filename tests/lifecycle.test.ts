import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { mapRepository } from "../src/atlas/map.js";
import { reviewCommits } from "../src/verdict/review.js";

function withRepo(run: (root: string, save: (name: string, body: string) => void,
  commit: (message: string) => string) => void): void {
  const root = mkdtempSync(path.join(os.tmpdir(), "kausen-lifecycle-fixture-"));
  const git = (...args: string[]): string => execFileSync("git", ["-C", root, ...args], { encoding: "utf8" }).trim();
  const save = (name: string, body: string): void => {
    const target = path.join(root, name);
    mkdirSync(path.dirname(target), { recursive: true });
    writeFileSync(target, body);
  };
  const commit = (message: string): string => { git("add", "."); git("commit", "-qm", message); return git("rev-parse", "HEAD"); };
  try {
    git("init", "-q"); git("config", "user.name", "Owned Fixture"); git("config", "user.email", "fixture@example.invalid");
    run(root, save, commit);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

test("Verdict flags four lifecycle risk shapes with exact changed source references", () => withRepo((root, save, commit) => {
  save("src/jobs.ts", "export const baseline = true;\n");
  const base = commit("baseline");
  save("src/jobs.ts", `
export async function cron() {
  try { await dispatchCall(); } catch { return Response.json({ ok: true }); }
}
export async function schedule() {
  saveStoreToPg();
  return Response.json({ ok: true });
}
export async function reminder(checkin: any) {
  checkin.remindedAt = Date.now();
  await sendReminder();
}
export async function due() {
  await flushStoreSaves();
  return triggerPhoneCall();
}
`);
  const head = commit("risky lifecycle changes");
  const review = reviewCommits(root, base, head);
  assert.deepEqual(new Set(review.lifecycleCandidates.map((item) => item.rule)), new Set([
    "success_after_caught_failure", "unawaited_durable_write", "state_before_delivery", "blocking_write_before_dispatch",
  ]));
  assert.ok(review.lifecycleCandidates.every((item) => item.sourceRefs.every((ref) => ref.path === "src/jobs.ts" && ref.commitSha === head && ref.line > 0)));
  assert.ok(review.coverageGaps.some((gap) => gap.includes("runtime")));
  assert.equal(review.findings.length, 0);
}));

test("safe awaits, propagated errors and post-delivery state avoid lifecycle candidates", () => withRepo((root, save, commit) => {
  save("src/jobs.ts", "export const baseline = true;\n");
  const base = commit("baseline");
  save("src/jobs.ts", `
export async function cron() {
  try { await dispatchCall(); } catch (error) { throw error; }
}
export async function schedule() {
  await saveStoreToPg();
  return Response.json({ ok: true });
}
export async function reminder(checkin: any) {
  await sendReminder();
  checkin.remindedAt = Date.now();
}
`);
  const head = commit("safe lifecycle changes");
  assert.equal(reviewCommits(root, base, head).lifecycleCandidates.length, 0);
}));

test("unchanged lifecycle risks do not appear as newly introduced candidates", () => withRepo((root, save, commit) => {
  save("src/legacy.ts", "export async function oldCron() { try { await dispatchCall(); } catch { return { ok: true }; } }\n");
  const base = commit("existing risk");
  save("src/healthy.ts", "export async function healthy() { await dispatchCall(); return { ok: true }; }\n");
  const head = commit("unrelated safe change");
  assert.equal(reviewCommits(root, base, head).lifecycleCandidates.length, 0);
}));

test("Atlas resolves committed tsconfig path aliases and leaves unknown aliases unknown", () => withRepo((root, save, commit) => {
  save("tsconfig.json", JSON.stringify({ compilerOptions: { baseUrl: ".", paths: { "@/*": ["src/*"] } } }));
  save("src/lib.ts", "export const value = 1;\n");
  save("src/main.ts", 'import { value } from "@/lib";\nimport nope from "@/missing";\nexport const result = value;\n');
  const head = commit("alias fixture");
  const graph = mapRepository(root, head);
  assert.equal(graph.imports.find((item) => item.specifier === "@/lib")?.to, "src/lib.ts");
  assert.equal(graph.imports.find((item) => item.specifier === "@/lib")?.status, "direct");
  assert.equal(graph.imports.find((item) => item.specifier === "@/missing")?.status, "unknown");
}));

test("Atlas keeps ambiguous alias targets unknown and reports one warning", () => withRepo((root, save, commit) => {
  save("tsconfig.json", JSON.stringify({ compilerOptions: { paths: { "@/*": ["src/*", "other/*"] } } }));
  save("src/lib.ts", "export const value = 1;\n");
  save("other/lib.ts", "export const value = 2;\n");
  save("src/main.ts", 'import { value } from "@/lib";\nimport { value as second } from "@/lib";\n');
  const head = commit("ambiguous aliases");
  const graph = mapRepository(root, head);
  assert.ok(graph.imports.filter((item) => item.specifier === "@/lib").every((item) => item.status === "unknown"));
  assert.equal(graph.warnings.filter((warning) => warning.includes("Ambiguous alias @/lib")).length, 1);
}));

test("control-centre regression fixtures expose lifecycle review gaps as candidates", () => withRepo((root, save, commit) => {
  save("src/control.ts", "export const baseline = true;\n");
  const base = commit("baseline");
  save("src/control.ts", `
export async function browserSession() {
  markAppointmentsReminded(familyId, ids);
  const token = await mintRealtimeVoiceToken();
  logCall({ status: "in_progress" });
  return token;
}
export function display(call: any) {
  if (call.status !== "missed") return call.status;
  return call.acceptedAt ? "provider_failed" : "not_placed";
}
export function queue(calls: any[]) { return calls.filter(call => isActive(call.status)); }
export async function saveFamily(times: string[]) {
  if (!await scheduleFitsCapacity(times)) throw Error("conflict");
  mutateStore(store => { store.family.callTimes = times; });
}
export function saveAdmin(times: string[]) {
  mutateStore(store => { store.family.callTimes = times; });
}
export function normalize(family: any) {
  return { callTimes: family.callTimes?.length ? family.callTimes : ["08:00", "20:00"] };
}
`);
  const head = commit("unsafe lifecycle fixtures");
  const review = reviewCommits(root, base, head);
  const rules = new Set(review.lifecycleCandidates.map(candidate => candidate.rule));
  for (const rule of ["state_before_delivery", "session_live_before_connection", "ambiguous_call_outcome", "stale_live_filter", "schedule_admission_race", "schedule_write_without_admission", "default_schedule_activation"] as const)
    assert.ok(rules.has(rule), `missing fixture candidate: ${rule}`);
  assert.ok(review.lifecycleCandidates.every(candidate => candidate.status === "candidate"));
  assert.equal(review.findings.length, 0, "syntax candidates are not verified findings");
}));

test("evidence-driven outcomes, fresh browser sessions, admitted schedules and paused defaults avoid these candidates", () => withRepo((root, save, commit) => {
  save("src/control.ts", "export const baseline = true;\n");
  const base = commit("baseline");
  save("src/control.ts", `
export async function browserSession() {
  const token = await mintRealtimeVoiceToken();
  logCall({ status: "starting" });
  return token;
}
export function delivery(evidence: any) {
  if (evidence.playbackAcknowledged) markAppointmentsReminded(familyId, evidence.spokenIds);
}
export function display(call: any) { return classifyOutcomeFromEvidence(call); }
export function queue(calls: any[]) { return calls.filter(call => isActive(call.status) && isFresh(call)); }
export async function saveFamily(times: string[]) { return await saveFamilySchedule({ times }); }
export async function saveAdmin(times: string[]) { return await admitSchedule({ times }); }
export function normalize(family: any) {
  return { callTimes: family.callTimes ?? [], preferredTimes: ["08:00", "20:00"] };
}
`);
  const head = commit("safe lifecycle fixtures");
  assert.equal(reviewCommits(root, base, head).lifecycleCandidates.length, 0);
}));
