import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { inspectModelReadiness } from "../src/core/model-readiness.js";

test("Mind research reports cannot activate Crew decisions or speech analysis", () => {
  const dir = mkdtempSync(path.join(os.tmpdir(), "kausen-model-readiness-"));
  try {
    const report = path.join(dir, "run.json");
    assert.equal(inspectModelReadiness("crew_decision", "").status, "not_configured");
    writeFileSync(report, JSON.stringify({ status: "completed-research-candidate", objective: "masked causal code completion" }));
    for (const task of ["crew_decision", "speech_analysis"] as const) {
      const readiness = inspectModelReadiness(task, report);
      assert.equal(readiness.status, "incompatible");
      assert.equal(readiness.inferenceUsed, false);
    }
    writeFileSync(report, JSON.stringify({ status: "completed-research-candidate", objective: "finding review" }));
    assert.equal(inspectModelReadiness("crew_decision", report).status, "unverified");
    assert.equal(inspectModelReadiness("speech_analysis", report).status, "incompatible");
    writeFileSync(report, "not json");
    assert.equal(inspectModelReadiness("crew_decision", report).status, "invalid_report");
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test("Mind local capability command exposes a bounded task contract", () => {
  const cli = fileURLToPath(new URL("../src/cli.js", import.meta.url));
  const run = (task: string) => spawnSync(process.execPath, [cli, "mind", "status", "--task", task, "--format", "json"],
    { encoding: "utf8", env: { ...process.env, KAUSEN_MIND_RUN_REPORT: "" } });
  const valid = run("speech_analysis");
  assert.equal(valid.status, 0, valid.stderr);
  assert.deepEqual(JSON.parse(valid.stdout), {
    schema: "kausen.mind.capability.v1", status: "not_configured", task: "speech_analysis",
    inferenceUsed: false, reason: "No Kausen Mind run report was selected",
  });
  assert.notEqual(run("other").status, 0);
});
