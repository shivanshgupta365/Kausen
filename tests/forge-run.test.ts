import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { chmodSync, existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { planProofs } from "../src/forge/plan.js";
import { approvalPath, parseNodeTestOutcome, runApprovedProof, validateApproval } from "../src/forge/run.js";
import { reviewCommits } from "../src/verdict/review.js";
import { runCrew } from "../src/crew/run.js";

test("Forge requires exact one-use approval and classifies owned synthetic base/head observations", () => {
  const root = mkdtempSync(path.join(os.tmpdir(), "kausen-forge-repo-"));
  const data = mkdtempSync(path.join(os.tmpdir(), "kausen-forge-data-"));
  const bin = mkdtempSync(path.join(os.tmpdir(), "kausen-forge-bin-"));
  const priorData = process.env.KAUSEN_DATA_DIR;
  const priorPath = process.env.PATH;
  const imageId = `sha256:${"a".repeat(64)}`;
  const git = (args: string[]) => execFileSync("git", ["-C", root, ...args], { encoding: "utf8" }).trim();
  try {
    process.env.KAUSEN_DATA_DIR = data;
    process.env.PATH = `${bin}${path.delimiter}${priorPath ?? ""}`;
    git(["init", "-q"]);
    git(["config", "user.name", "Fixture"]);
    git(["config", "user.email", "fixture@example.invalid"]);
    mkdirSync(path.join(root, "src")); mkdirSync(path.join(root, "tests"));
    writeFileSync(path.join(root, "src/lib.js"), "export const legacy = 1;\n");
    writeFileSync(path.join(root, "src/main.js"), 'import { legacy } from "./lib.js";\nexport const value = legacy;\n');
    writeFileSync(path.join(root, "tests/review.test.js"), "// owned declaration; mock Docker never executes this file\n");
    git(["add", "."]); git(["commit", "-qm", "base"]);
    const base = git(["rev-parse", "HEAD"]);
    writeFileSync(path.join(root, "src/lib.js"), "const legacy = 1;\n");
    git(["add", "."]); git(["commit", "-qm", "removed export"]);
    const head = git(["rev-parse", "HEAD"]);
    const plan = planProofs(root, reviewCommits(root, base, head))[0];
    assert.ok(plan);
    assert.equal(runApprovedProof(root, plan).status, "needs_approval");
    const approval = { schema: "kausen.forge.approval.v1", repoId: plan.repoId, baseSha: base, headSha: head,
      planDigest: plan.planDigest, imageId, testPath: "tests/review.test.js",
      expiresAt: new Date(Date.now() + 3600_000).toISOString(), approvedBy: "human" };
    assert.throws(() => validateApproval(plan, { ...approval, headSha: base }), /does not match/);
    const target = approvalPath(plan.planDigest);
    mkdirSync(path.dirname(target), { recursive: true }); writeFileSync(target, `${JSON.stringify(approval)}\n`);
    const automatic = runCrew(root, base, head, "Automatic committed-change analysis", undefined, undefined, false);
    assert.equal(automatic.roles.forge.proofs[0]?.origin, "no_execution");
    assert.equal(automatic.roles.forge.proofs[0]?.status, "needs_approval");
    assert.equal(existsSync(path.join(data, "forge", "approval-uses")), false);
    const mock = path.join(bin, "docker");
    writeFileSync(mock, `#!/usr/bin/env node\nconst fs=require('fs');\nconst a=process.argv.slice(2);\n` +
      `if(a[0]==='context'){process.stdout.write(JSON.stringify('unix:///tmp/kausen-owned-fixture.sock')+'\\n');process.exit(0)}\n` +
      `if(a[0]==='image'){process.stdout.write('${imageId}\\n');process.exit(0)}\n` +
      `const mount=a[a.indexOf('--mount')+1];const source=mount.match(/src=([^,]+)/)[1];\n` +
      `const ok=fs.readFileSync(source+'/src/lib.js','utf8').includes('export const');\n` +
      `process.stdout.write('TAP version 13\\n# tests 1\\n# pass '+(ok?'1':'0')+'\\n# fail '+(ok?'0':'1')+'\\n');process.exit(ok?0:1);\n`);
    chmodSync(mock, 0o755);
    const crew = runCrew(root, base, head, "Review removed export");
    const proof = crew.roles.forge.proofs[0];
    assert.ok(proof);
    assert.equal(proof.status, "confirmed_regression");
    assert.equal(proof.origin, "approved_isolated_container"); // synthetic Docker stand-in in this fixture
    assert.equal(proof.trainingEligible, false);
    assert.equal(proof.baseExitCode, 0); assert.equal(proof.headExitCode, 1);
    assert.equal(crew.roles.forge.receipts.length, 1);
    assert.equal(crew.roles.forge.receipts[0].curation.trainingEligible, false);
    assert.equal(existsSync(path.join(data, "forge", "proofs", `${proof.proofId}.json`)), true);
    assert.equal(readFileSync(path.join(root, "src/lib.js"), "utf8"), "const legacy = 1;\n");
    assert.equal(runApprovedProof(root, plan).proofId, proof.proofId);
    assert.equal(runCrew(root, base, head, "Review removed export").roles.forge.proofs[0]?.proofId, proof.proofId);
    assert.equal(parseNodeTestOutcome(Buffer.from("unexpected process crash"), 1), null);
  } finally {
    if (priorData === undefined) delete process.env.KAUSEN_DATA_DIR; else process.env.KAUSEN_DATA_DIR = priorData;
    if (priorPath === undefined) delete process.env.PATH; else process.env.PATH = priorPath;
    rmSync(root, { recursive: true, force: true }); rmSync(data, { recursive: true, force: true }); rmSync(bin, { recursive: true, force: true });
  }
});
