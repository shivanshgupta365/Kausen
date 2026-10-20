import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { mapRepository } from "../atlas/map.js";
import { diffRepositoryGraphs } from "../atlas/impact.js";
import { runCrew } from "../crew/run.js";
import { assessEligibility } from "../curator/audit.js";
import { reviewCommits } from "../verdict/review.js";

type Role = "verdict" | "atlas" | "forge" | "navigator" | "patch" | "sentinel" | "trace" | "curator" | "crew";

export interface CrewEvaluation {
  schema: "kausen.eval.crew.v1";
  origin: "owned_synthetic_fixture";
  fixtureDigest: string;
  status: "passed" | "failed";
  roles: Array<{ role: Role; passed: number; total: number; checks: Array<{ id: string; passed: boolean }> }>;
  limits: string[];
  trainingEligible: false;
  modelQualityClaim: null;
}

/** Runs only Kausen's deterministic analyzers on a generated Git fixture. */
export function evaluateCrewFixture(): CrewEvaluation {
  const temporary = mkdtempSync(path.join(os.tmpdir(), "kausen-crew-eval-"));
  const repo = path.join(temporary, "repo");
  const privateData = path.join(temporary, "data");
  mkdirSync(repo); mkdirSync(privateData);
  const previousData = process.env.KAUSEN_DATA_DIR;
  process.env.KAUSEN_DATA_DIR = privateData;
  const fixture: Record<string, string> = {
    "src/lib.ts": "export const oldName = 1;\nexport const stable = 2;\n",
    "src/main.ts": 'import { oldName } from "./lib.js";\nimport external from "external-package";\nexport const value = oldName;\n',
    "tsconfig.json": JSON.stringify({ compilerOptions: { baseUrl: ".", paths: { "@/*": ["src/*"] } } }),
    "src/alias.ts": 'import { stable } from "@/lib";\nexport const aliasValue = stable;\n',
    "tests/review.test.js": "// Owned fixture declaration. Kausen must not execute this file.\n",
  };
  const fixtureDigest = createHash("sha256").update(JSON.stringify(fixture)).digest("hex");
  const fakeSecret = `ghp_${"A".repeat(24)}`;
  const git = (...args: string[]): string => execFileSync("git", ["-C", repo, ...args], {
    encoding: "utf8", timeout: 15_000, stdio: ["ignore", "pipe", "ignore"],
    env: { ...process.env, GIT_AUTHOR_DATE: "2000-01-01T00:00:00Z", GIT_COMMITTER_DATE: "2000-01-01T00:00:00Z" },
  }).trim();
  const save = (name: string, content: string): void => {
    const target = path.join(repo, name);
    mkdirSync(path.dirname(target), { recursive: true });
    writeFileSync(target, content);
  };
  const checks = new Map<Role, Array<{ id: string; passed: boolean }>>();
  const check = (role: Role, id: string, passed: boolean): void => {
    checks.set(role, [...(checks.get(role) ?? []), { id, passed }]);
  };
  try {
    git("init", "-q");
    git("config", "user.name", "Kausen Owned Fixture");
    git("config", "user.email", "fixture@example.invalid");
    for (const [name, content] of Object.entries(fixture)) save(name, content);
    git("add", "."); git("commit", "-qm", "base fixture");
    const base = git("rev-parse", "HEAD");
    save("src/lib.ts", "const oldName = 1;\nexport const stable = 2;\n");
    save("src/scheduler.ts", 'export async function due() {\n  try { await dispatchCall(); } catch { return Response.json({ ok: true }); }\n}\n');
    save("config.ts", `export const marker = "${fakeSecret}";\n`);
    save(".github/workflows/ci.yml", "permissions: write-all\nsteps:\n  - uses: actions/checkout@v4\n");
    git("add", "."); git("commit", "-qm", "regression fixture");
    const head = git("rev-parse", "HEAD");
    save("src/notes.ts", "export const note = 1;\n");
    git("add", "."); git("commit", "-qm", "benign fixture");
    const benign = git("rev-parse", "HEAD");
    const telemetry = path.join(temporary, "trace.jsonl");
    writeFileSync(telemetry, `${JSON.stringify({ timestamp: "2000-01-02T00:00:00Z", releaseSha: head, service: "fixture", errorCode: "IMPORT_ERROR" })}\n`);

    // Crew and every standalone product operate on committed source. No fixture
    // test file, repository script, container or model is run by this evaluator.
    const report = runCrew(repo, base, head, "Evaluate owned committed regression", "src/lib.ts", telemetry, false);
    const benignReview = reviewCommits(repo, head, benign);
    const graph = mapRepository(repo, head);
    const graphDiff = diffRepositoryGraphs(repo, head, benign);
    const finding = report.roles.verdict.findings[0];
    check("verdict", "removed_export_candidate", report.roles.verdict.findings.length === 1 && finding?.removedExport === "oldName");
    check("verdict", "exact_base_head_refs", finding?.sourceRefs[0].commitSha === base && finding?.sourceRefs[1].commitSha === head);
    check("verdict", "benign_change_no_candidate", benignReview.findings.length === 0);
    check("verdict", "caught_scheduler_failure_candidate", report.roles.verdict.lifecycleCandidates.some((item) => item.rule === "success_after_caught_failure") && benignReview.lifecycleCandidates.length === 0);
    check("atlas", "direct_edge", graph.imports.some((edge) => edge.from === "src/main.ts" && edge.to === "src/lib.ts" && edge.status === "direct"));
    check("atlas", "external_edge_unknown", graph.imports.some((edge) => edge.specifier === "external-package" && edge.status === "unknown"));
    check("atlas", "configured_alias_direct", graph.imports.some((edge) => edge.specifier === "@/lib" && edge.to === "src/lib.ts" && edge.status === "direct"));
    check("atlas", "new_module_does_not_remove_edge", graphDiff.removed.length === 0);
    check("forge", "plan_needs_approval", report.roles.forge.plans.length === 1 && report.roles.forge.proofs[0]?.status === "needs_approval");
    check("forge", "no_execution_or_approval_use", report.roles.forge.proofs.every((proof) => proof.origin === "no_execution") && !existsSync(path.join(privateData, "forge", "approval-uses")));
    const tasks = report.roles.navigator.plan.tasks;
    check("navigator", "bounded_acyclic_plan", tasks.length === 5 && tasks.every((task, index) => task.dependsOn.every((id) => tasks.findIndex((candidate) => candidate.id === id) < index)));
    check("navigator", "execution_gate", tasks.some((task) => task.owner === "forge" && task.approval === "required_before_execution"));
    check("patch", "unapplied_modifier_proposal", report.roles.patch.proposals.length === 1 && report.roles.patch.proposals[0]?.status === "proposed" && report.roles.patch.proposals[0]?.applied === false);
    check("patch", "source_untouched", readFileSync(path.join(repo, "src/lib.ts"), "utf8") === "const oldName = 1;\nexport const stable = 2;\n");
    const security = report.roles.sentinel.scan;
    check("sentinel", "credential_and_workflow_patterns", ["credential_pattern", "workflow_write_permission", "unpinned_action"].every((rule) => security.findings.some((item) => item.rule === rule)));
    check("sentinel", "no_plaintext_secret", !JSON.stringify(security).includes(fakeSecret));
    check("trace", "release_correlation_only", report.roles.trace.analysis?.correlation === "release_matches_selected_commit" && report.roles.trace.analysis?.conclusion === "temporal_correlation_only");
    check("trace", "explicit_metadata_only", report.roles.trace.analysis?.source === "explicit_local_file" && report.roles.trace.analysis?.records === 1);
    check("curator", "training_denied_without_proof", report.roles.curator.receipts.every((receipt) => receipt.curation.trainingEligible === false) && !assessEligibility({ rights: "owned", currentTrainingConsent: true, proof: "none", humanReview: "accepted", sanitized: true, holdElapsed: true, revoked: false }).eligible);
    check("curator", "export_disabled", report.roles.curator.audit.exportEnabled === false && report.roles.curator.audit.eligible === 0);
    check("crew", "eight_role_report", Object.keys(report.roles).length === 8 && Object.keys(report.learningEvents).length === 8);
    check("crew", "no_false_proof_or_training_claim", report.status === "needs_approval" && report.roles.forge.proofs.every((proof) => !proof.trainingEligible && !proof.findingValidated));
    const roles = (["verdict", "atlas", "forge", "navigator", "patch", "sentinel", "trace", "curator", "crew"] as Role[])
      .map((role) => ({ role, passed: (checks.get(role) ?? []).filter((item) => item.passed).length,
        total: (checks.get(role) ?? []).length, checks: checks.get(role) ?? [] }));
    return { schema: "kausen.eval.crew.v1", origin: "owned_synthetic_fixture", fixtureDigest,
      status: roles.every((item) => item.passed === item.total) ? "passed" : "failed", roles,
      limits: ["Owned fixtures measure implemented contracts, not real-project finding accuracy",
        "No repository test, Docker proof, model training, or model promotion ran"],
      trainingEligible: false, modelQualityClaim: null };
  } finally {
    if (previousData === undefined) delete process.env.KAUSEN_DATA_DIR;
    else process.env.KAUSEN_DATA_DIR = previousData;
    rmSync(temporary, { recursive: true, force: true });
  }
}
