"""Run a bounded, read-only Crew pass once per committed change in an opened workspace.

The optional pass records observations, never rewards. It cannot consume a Forge
execution approval, read telemetry, apply a Patch, or promote a model.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from local_learning import authorized, atomic_json, has_claim, read_json


AUTO_VERSION = 1
REPO_ID = re.compile(r"^repo_[0-9a-f]{16}$")
SHA = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")


def _claimed(data_dir, repo_id):
    return any(has_claim(data_dir / "plugin-data" / folder / (repo_id + ".json"))
               for folder in ("quarantine", "training-intake"))


def _parent_commit(root, revision):
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-list", "--parents", "-n", "1", revision],
            capture_output=True, text=True, timeout=10, check=True,
        )
        commits = result.stdout.strip().split()
        if len(commits) >= 2 and commits[0] == revision and SHA.fullmatch(commits[1]):
            return commits[1]
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def analyze_committed_change(root, revision, repo_id, data_dir, policy, cli_path=None):
    """Return a cached private summary or a fixed skip/error status.

    Current consent, Mac source policy, exclusions and automation settings are
    checked before any source analysis. The CLI is always analysis-only.
    """
    data_dir = Path(data_dir).resolve()
    root = Path(root).resolve()
    if not isinstance(repo_id, str) or not REPO_ID.fullmatch(repo_id) or not isinstance(revision, str) or not SHA.fullmatch(revision):
        return {"status": "unsupported_repository"}
    config = read_json(data_dir / "learning/automation.json", {})
    mac_policy = read_json(data_dir / "learning/mac-collection-policy.json", {})
    exclusions = read_json(data_dir / "learning/exclusions.json", {"repoIds": []}).get("repoIds", [])
    if (config.get("enabled") is not True or config.get("autoCrewAnalysis") is not True):
        return {"status": "disabled"}
    if (not isinstance(exclusions, list) or repo_id in exclusions or not authorized(policy)
            or _claimed(data_dir, repo_id)
            or mac_policy.get("captureRepositorySource") is not True):
        return {"status": "not_authorized"}
    base = _parent_commit(root, revision)
    if not base:
        return {"status": "no_parent_commit"}
    cli = Path(cli_path) if cli_path else data_dir.parent / "dist/src/cli.js"
    node = shutil.which("node")
    if not node or not cli.is_file():
        return {"status": "cli_unavailable"}
    output_dir = data_dir / "plugin-data/crew-auto"
    output_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    cache_path = output_dir / (repo_id + ".json")
    lock_path = output_dir / (repo_id + ".lock")
    with lock_path.open("a") as lock:
        lock_path.chmod(0o600)
        fcntl.flock(lock, fcntl.LOCK_EX)
        # Recheck permissions after waiting for the lock. A revocation during
        # another session must not authorize this invocation.
        current = read_json(data_dir / "learning/policies.json", {}).get("policies", [])
        latest = next((p for p in current if isinstance(p, dict) and p.get("repoId") == repo_id), None)
        if (repo_id in read_json(data_dir / "learning/exclusions.json", {"repoIds": []}).get("repoIds", [])
                or _claimed(data_dir, repo_id)
                or not authorized(latest) or latest.get("policyVersion") != policy.get("policyVersion")):
            return {"status": "not_authorized"}
        previous = read_json(cache_path, {})
        if (previous.get("autoVersion") == AUTO_VERSION and previous.get("baseSha") == base
                and previous.get("headSha") == revision and previous.get("policyVersion") == latest.get("policyVersion")
                and isinstance(previous.get("summary"), dict)):
            return {"status": "cached", "summary": previous["summary"]}
        env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""),
               "KAUSEN_DATA_DIR": str(data_dir)}
        try:
            child = subprocess.run(
                [node, str(cli), "crew", "run", "--repo", str(root), "--base", base,
                 "--head", revision, "--goal", "Review latest committed change",
                 "--analysis-only", "on", "--format", "summary"],
                capture_output=True, env=env, timeout=60, check=False,
            )
            if child.returncode != 0 or len(child.stdout) > 64_000:
                return {"status": "analysis_failed"}
            summary = json.loads(child.stdout)
            if (summary.get("schema") != "kausen.crew.summary.v1" or summary.get("repoId") != repo_id
                    or summary.get("baseSha") != base or summary.get("headSha") != revision
                    or summary.get("analysisOnly") is not True
                    or summary.get("counts", {}).get("forgeExecutedProofs") != 0):
                return {"status": "invalid_summary"}
            refreshed = read_json(data_dir / "learning/policies.json", {}).get("policies", [])
            latest_after = next((p for p in refreshed if isinstance(p, dict) and p.get("repoId") == repo_id), None)
            if (not authorized(latest_after) or latest_after.get("policyVersion") != latest.get("policyVersion")
                    or repo_id in read_json(data_dir / "learning/exclusions.json", {"repoIds": []}).get("repoIds", [])
                    or _claimed(data_dir, repo_id)
                    or read_json(data_dir / "learning/automation.json", {}).get("enabled") is not True):
                return {"status": "not_authorized"}
            record = {"autoVersion": AUTO_VERSION, "baseSha": base, "headSha": revision,
                      "policyVersion": latest["policyVersion"], "summary": summary}
            atomic_json(cache_path, record)
            return {"status": "analyzed", "summary": summary}
        except (OSError, subprocess.SubprocessError, ValueError, TypeError):
            return {"status": "analysis_failed"}


def context_line(result):
    if result.get("status") not in ("analyzed", "cached"):
        return ""
    summary = result.get("summary", {})
    counts = summary.get("counts", {})
    if not isinstance(counts, dict):
        return ""
    priorities = []
    if counts.get("sentinelFindings", 0):
        priorities.append("inspect Sentinel patterns locally")
    if counts.get("verdictCandidates", 0):
        priorities.append("verify Verdict candidates independently")
    if counts.get("atlasUnknownEdges", 0):
        priorities.append("trace unknown Atlas relationships")
    if counts.get("forgePlans", 0):
        priorities.append("seek a scoped approval before Forge execution")
    if counts.get("patchProposals", 0):
        priorities.append("review unapplied Patch proposals")
    next_step = " Next checks: " + "; ".join(priorities[:5]) + "." if priorities else ""
    return (" Kausen Crew analyzed the latest committed change locally: "
            f"{counts.get('verdictCandidates', 0)} Verdict candidates, "
            f"{counts.get('atlasUnknownEdges', 0)} unknown Atlas relationships, "
            f"{counts.get('sentinelFindings', 0)} Sentinel patterns, "
            f"{counts.get('forgePlans', 0)} Forge plans. "
            "Navigator and Patch ran in proposal mode; Curator kept records quarantined. "
            "Trace needs explicit telemetry. No repository test ran and no outcome was labeled."
            + next_step)


def evaluate_crew_binary(data_dir, cli_path=None):
    """Evaluate the installed local CLI once per binary digest on owned fixtures.

    The result is a regression signal, never a reward or model-training label.
    """
    data_dir = Path(data_dir).resolve()
    config = read_json(data_dir / "learning/automation.json", {})
    if config.get("enabled") is not True or config.get("autoCrewAnalysis") is not True:
        return {"status": "disabled"}
    cli = Path(cli_path) if cli_path else data_dir.parent / "dist/src/cli.js"
    binary_root = cli.parent
    files = sorted(binary_root.rglob("*.js")) if binary_root.is_dir() else []
    if (not cli.is_file() or cli.is_symlink() or not files or len(files) > 200
            or any(p.is_symlink() or not p.is_file() for p in files)
            or sum(p.stat().st_size for p in files) > 4_000_000):
        return {"status": "cli_unavailable"}
    node = shutil.which("node")
    if not node:
        return {"status": "cli_unavailable"}
    digest = hashlib.sha256()
    for source in files:
        digest.update(str(source.relative_to(binary_root)).encode())
        digest.update(source.read_bytes())
    binary_digest = digest.hexdigest()
    output_dir = data_dir / "plugin-data/quality"
    output_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = output_dir / "crew-eval.json"
    lock_path = output_dir / "crew-eval.lock"
    with lock_path.open("a") as lock:
        lock_path.chmod(0o600)
        fcntl.flock(lock, fcntl.LOCK_EX)
        current_config = read_json(data_dir / "learning/automation.json", {})
        if current_config.get("enabled") is not True or current_config.get("autoCrewAnalysis") is not True:
            return {"status": "disabled"}
        try:
            cached = read_json(target, {})
        except (OSError, ValueError, TypeError):
            cached = {}
        if not isinstance(cached, dict):
            cached = {}
        if cached.get("binaryDigest") == binary_digest and _valid_eval_report(cached.get("report")):
            return {"status": "cached", "report": cached["report"]}
        env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""),
               "KAUSEN_DATA_DIR": str(data_dir)}
        try:
            child = subprocess.run([node, str(cli), "eval", "crew", "--format", "json"],
                                   capture_output=True, env=env, timeout=60, check=False)
            if len(child.stdout) > 64_000:
                return {"status": "evaluation_failed"}
            report = json.loads(child.stdout)
            if (not _valid_eval_report(report)
                    or (child.returncode == 0) != (report["status"] == "passed")):
                return {"status": "evaluation_failed"}
            # Never cache a result after processing has been disabled mid-run.
            current_config = read_json(data_dir / "learning/automation.json", {})
            if current_config.get("enabled") is not True or current_config.get("autoCrewAnalysis") is not True:
                return {"status": "disabled"}
            atomic_json(target, {"schemaVersion": 1, "binaryDigest": binary_digest, "report": report})
            return {"status": "evaluated", "report": report}
        except (OSError, subprocess.SubprocessError, ValueError, TypeError):
            return {"status": "evaluation_failed"}


def _valid_eval_report(report):
    if not isinstance(report, dict):
        return False
    roles = report.get("roles")
    return (report.get("schema") == "kausen.eval.crew.v1"
            and report.get("origin") == "owned_synthetic_fixture"
            and report.get("trainingEligible") is False
            and report.get("modelQualityClaim") is None
            and report.get("status") in ("passed", "failed")
            and isinstance(roles, list) and len(roles) == 9
            and all(isinstance(role, dict) and role.get("passed") == role.get("total")
                    for role in roles) == (report.get("status") == "passed"))


def evaluation_context_line(result):
    report = result.get("report", {})
    if result.get("status") in ("evaluated", "cached") and report.get("status") == "failed":
        return " Kausen Crew's owned-fixture contract evaluation failed; inspect the local report before trusting automatic role summaries."
    if result.get("status") == "evaluated" and report.get("status") == "passed":
        return " Kausen Crew's owned-fixture contract evaluation passed; this does not measure real-project accuracy."
    if result.get("status") == "evaluation_failed":
        return " Kausen Crew could not complete its local contract evaluation."
    return ""
