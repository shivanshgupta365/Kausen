import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { evaluateCrewFixture } from "../src/eval/crew.js";

const cli = fileURLToPath(new URL("../src/cli.js", import.meta.url));

test("owned Crew evaluation covers eight roles without claiming real-world quality", () => {
  const report = evaluateCrewFixture();
  assert.equal(report.schema, "kausen.eval.crew.v1");
  assert.equal(report.origin, "owned_synthetic_fixture");
  assert.equal(report.status, "passed");
  assert.equal(report.roles.length, 9); // eight members plus Crew coordination
  assert.equal(report.roles.reduce((sum, role) => sum + role.total, 0), 22);
  assert.ok(report.roles.every((role) => role.passed === role.total));
  assert.equal(report.trainingEligible, false);
  assert.equal(report.modelQualityClaim, null);
  assert.match(report.fixtureDigest, /^[a-f0-9]{64}$/);
});

test("Crew evaluation CLI emits bounded JSON and rejects unsupported options", () => {
  const child = spawnSync(process.execPath, [cli, "eval", "crew", "--format", "json"], {
    encoding: "utf8", timeout: 30_000, maxBuffer: 64 * 1024,
  });
  assert.equal(child.status, 0, child.stderr);
  const report = JSON.parse(child.stdout);
  assert.equal(report.schema, "kausen.eval.crew.v1");
  assert.equal(report.status, "passed");
  assert.equal(report.trainingEligible, false);
  const invalid = spawnSync(process.execPath, [cli, "eval", "crew", "--repo", "."], { encoding: "utf8" });
  assert.notEqual(invalid.status, 0);
});
