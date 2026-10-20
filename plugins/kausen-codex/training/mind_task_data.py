#!/usr/bin/env python3
"""Prepare local, evidence-linked Kausen Mind task datasets.

This path is deliberately separate from source-text language-modeling. It reads
only the explicitly supplied JSONL file and local policy/evidence metadata; it
never discovers repositories or reads quarantine/training-intake snapshots.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import datetime, timezone

PROJECT = Path(__file__).resolve().parents[3]
LOCAL = PROJECT / ".kausen-local"
LEARNING = LOCAL / "learning"
TASK_DATASETS = LEARNING / "mind-task-datasets"
HOLD_SECONDS = 36 * 60 * 60
REPO_ID = re.compile(r"^repo_[0-9a-f]{16}$")
COMMIT = re.compile(r"^[0-9a-f]{40,64}$")
PROOF_ID = re.compile(r"^kp_[0-9a-f]{32}$")
EVENT_ID = re.compile(r"^event_[0-9a-f-]{36}$")
ALLOWED_TYPES = {"finding_review"}
MAX_EXAMPLES = 20_000
MAX_FIELD_BYTES = 32_000

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
from privacy_filter import sanitize_text  # noqa: E402


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if default is not None:
            return default
        raise


def require_local_task_training_policy() -> dict:
    """Demand an explicit, separate local opt-in; never create or edit it here."""
    config = read_json(LEARNING / "automation.json", {})
    policy_path = LEARNING / "mind-task-training-policy.json"
    if policy_path.is_symlink():
        raise ValueError("local Mind task-training policy must not be a symlink")
    try:
        task_policy = read_json(policy_path)
    except FileNotFoundError:
        raise ValueError("task training is not authorized: local Mind task policy is absent")
    if (config.get("enabled") is not True or config.get("scratchTrainingEnabled") is not True
            or config.get("trainingMode") != "from-scratch-only"):
        raise ValueError("current local policy does not authorize from-scratch task training")
    if (task_policy.get("schemaVersion") != 1 or task_policy.get("enabled") is not True
            or task_policy.get("destination") != "local-only"
            or task_policy.get("trainingMode") != "from-scratch-only"
            or task_policy.get("scope") != "verified-finding-review-examples"):
        raise ValueError("explicit local Mind task-training policy is disabled or invalid")
    return task_policy


def current_policies() -> tuple[dict[str, dict], set[str]]:
    document = read_json(LEARNING / "policies.json", {"policies": []})
    exclusions = read_json(LEARNING / "exclusions.json", {"repoIds": []})
    if not isinstance(document.get("policies"), list) or not isinstance(exclusions.get("repoIds"), list):
        raise ValueError("local consent or exclusion registry has an invalid shape")
    policies = {item.get("repoId"): item for item in document["policies"] if isinstance(item, dict)}
    return policies, set(exclusions["repoIds"])


def validate_current_permissions(lineage: list[dict]) -> None:
    """Cheap per-checkpoint revocation check; evidence itself is verified at load."""
    require_local_task_training_policy()
    policies, excluded = current_policies()
    for row in lineage:
        repo_id = row.get("repoId")
        policy = policies.get(repo_id)
        if (repo_id in excluded or not policy or policy.get("trainingConsent") is not True
                or policy.get("policyVersion") != row.get("policyVersion")
                or not policy.get("rightsBasis")
                or not (policy.get("licenseId") or policy.get("rightsBasisType") == "owner-attested")):
            raise ValueError("task dataset consent, rights, or repository exclusion changed")


def load_events() -> dict[str, dict]:
    path = LEARNING / "events.jsonl"
    events = {}
    if not path.exists():
        return events
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        value = json.loads(line)
        event_id = value.get("eventId")
        if isinstance(event_id, str):
            events[event_id] = value
    return events


def parse_time(value: object) -> float:
    if not isinstance(value, str):
        raise ValueError("evidence event has no valid timestamp")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def eligible_example(raw: object, policies: dict[str, dict], excluded: set[str],
                     events: dict[str, dict], now: float) -> tuple[dict, dict]:
    if (not isinstance(raw, dict) or raw.get("schema") != "kausen.mind.task-example.v1"
            or set(raw) != {"schema", "repoId", "policyVersion", "baseSha", "headSha",
                            "taskType", "prompt", "sourceRefs", "proofId", "adjudicationEventId"}):
        raise ValueError("unsupported task-example schema")
    repo_id = raw.get("repoId")
    policy_version = raw.get("policyVersion")
    base_sha, head_sha = raw.get("baseSha"), raw.get("headSha")
    task_type = raw.get("taskType")
    prompt = raw.get("prompt")
    proof_id, review_id = raw.get("proofId"), raw.get("adjudicationEventId")
    source_refs = raw.get("sourceRefs")
    if (not isinstance(repo_id, str) or not REPO_ID.fullmatch(repo_id) or repo_id in excluded
            or not isinstance(policy_version, str) or not policy_version
            or not isinstance(base_sha, str) or not COMMIT.fullmatch(base_sha)
            or not isinstance(head_sha, str) or not COMMIT.fullmatch(head_sha)
            or task_type not in ALLOWED_TYPES or not isinstance(prompt, str)
            or len(prompt.encode("utf-8")) > MAX_FIELD_BYTES
            or not isinstance(source_refs, list) or not 1 <= len(source_refs) <= 32
            or not isinstance(proof_id, str) or not PROOF_ID.fullmatch(proof_id)
            or not isinstance(review_id, str) or not EVENT_ID.fullmatch(review_id)):
        raise ValueError("task example is malformed, unsupported, or excluded")
    policy = policies.get(repo_id)
    if (not policy or policy.get("trainingConsent") is not True
            or policy.get("policyVersion") != policy_version
            or not policy.get("rightsBasis")
            or not (policy.get("licenseId") or policy.get("rightsBasisType") == "owner-attested")):
        raise ValueError("current repository consent or rights basis is missing or changed")
    safe_prompt = sanitize_text(prompt)
    if safe_prompt is None or safe_prompt != prompt:
        raise ValueError("task prompt failed the secret/privacy filter; curate it before submission")
    for ref in source_refs:
        ref_path = ref.get("path", "") if isinstance(ref, dict) else ""
        normalized_ref = ref_path.replace("\\", "/") if isinstance(ref_path, str) else ""
        if (not isinstance(ref, dict) or set(ref) != {"path", "line", "commitSha"}
                or not isinstance(ref["path"], str) or not ref["path"]
                or normalized_ref.startswith("/") or re.match(r"^[A-Za-z]:", normalized_ref)
                or ".." in Path(normalized_ref).parts
                or not isinstance(ref["line"], int) or ref["line"] < 1
                or ref["commitSha"] != head_sha):
            raise ValueError("source references must be safe, line-specific refs at the head commit")

    proof_path = LOCAL / "forge" / "proofs" / f"{proof_id}.json"
    if (proof_path.is_symlink() or not proof_path.is_file() or proof_path.stat().st_size > 64_000
            or not proof_path.resolve().is_relative_to(LOCAL.resolve())):
        raise ValueError("referenced local Forge proof is missing or invalid")
    proof = read_json(proof_path)
    if (proof.get("schema") != "kausen.forge.proof.v1" or proof.get("proofId") != proof_id
            or proof.get("repoId") != repo_id or proof.get("headSha") != head_sha
            or proof.get("baseSha") != base_sha or proof.get("origin") != "approved_isolated_container"
            or proof.get("status") != "confirmed_regression" or proof.get("headExitCode") != 1
            or proof.get("findingValidated") is not False or proof.get("trainingEligible") is not False):
        raise ValueError("Forge proof does not establish the expected approved base/head regression")

    outcome = events.get(review_id)
    if (not outcome or outcome.get("eventType") != "finding_adjudicated"
            or outcome.get("repoId") != repo_id or outcome.get("commitSha") != head_sha
            or outcome.get("policyVersion") != policy_version
            or outcome.get("decision") not in ("accepted", "rejected")
            or outcome.get("evidenceRef") != f"kausen://forge-proof/{proof_id}"
            or not isinstance(outcome.get("adjudicationBasis"), str)):
        raise ValueError("human adjudication must link to this exact Forge proof and current repo policy")
    parent = events.get(outcome.get("parentEventId"))
    if (not parent or parent.get("eventType") != "verdict_review" or parent.get("repoId") != repo_id
            or parent.get("commitSha") != head_sha or parent.get("policyVersion") != policy_version):
        raise ValueError("adjudication parent does not match the reviewed repository snapshot")
    if sorted(parent.get("sourceRefs", []), key=canonical) != sorted(source_refs, key=canonical):
        raise ValueError("task source references differ from the adjudicated review")
    if min(parse_time(parent.get("timestamp")), parse_time(outcome.get("timestamp"))) + HOLD_SECONDS > now:
        raise ValueError("task example is still inside the original 36-hour hold")
    for event in (parent, outcome):
        if (event.get("trainingConsent") is not True or event.get("policyVersion") != policy_version
                or event.get("eligibility") != "quarantined"):
            raise ValueError("review/adjudication event no longer matches current training policy")

    target = canonical({"decision": outcome["decision"], "basis": outcome["adjudicationBasis"]})
    if sanitize_text(target) is None or sanitize_text(target) != target:
        raise ValueError("adjudicated target failed the secret/privacy filter")
    identity = {
        "schema": raw["schema"], "repoId": repo_id, "baseSha": base_sha, "headSha": head_sha,
        "taskType": task_type, "prompt": safe_prompt, "target": target,
        "sourceRefs": source_refs, "proofId": proof_id, "adjudicationEventId": review_id,
        "policyVersion": policy_version,
    }
    example_id = "ex_" + digest_bytes(canonical(identity).encode())
    record = {"exampleId": example_id, "repoId": repo_id, "taskType": task_type,
              "prompt": safe_prompt, "target": target}
    lineage = {"exampleId": example_id, "repoId": repo_id, "baseSha": base_sha,
               "headSha": head_sha, "sourceRefs": source_refs, "proofId": proof_id,
               "adjudicationEventId": review_id, "policyVersion": policy_version,
               "rightsBasisType": policy.get("rightsBasisType", "recorded-license"),
               "licenseId": policy.get("licenseId"),
               "promptSha256": digest_bytes(safe_prompt.encode()),
               "targetSha256": digest_bytes(target.encode())}
    return record, lineage


def repo_split(repo_id: str) -> str:
    # A repository is indivisible: no repo can leak across the three splits.
    bucket = int(hashlib.sha256(("kausen-mind-task-v1:" + repo_id).encode()).hexdigest()[:8], 16) % 10
    return "train" if bucket < 8 else "valid" if bucket == 8 else "test"


def atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".mind-task-", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
        os.chmod(path, 0o600)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def build_dataset(input_path: Path, reviewed: bool, no_claims: bool, now: float | None = None) -> dict:
    if not reviewed:
        raise ValueError("review every prompt/answer record and pass --confirm-reviewed-input")
    if not no_claims:
        raise ValueError("check claims for every source and pass --confirm-no-active-claims")
    require_local_task_training_policy()
    input_path = input_path.expanduser().absolute()
    if input_path.is_symlink() or not input_path.is_file() or input_path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("explicit task-example input must be a regular file under 64 MiB")
    policies, excluded = current_policies()
    events = load_events()
    now = datetime.now(timezone.utc).timestamp() if now is None else now
    rows: dict[str, list[dict]] = {name: [] for name in ("train", "valid", "test")}
    lineage = []
    seen = set()
    lines = input_path.read_text(encoding="utf-8").splitlines()
    if len(lines) > MAX_EXAMPLES:
        raise ValueError("task-example input exceeds the record limit")
    for line_number, line in enumerate(lines, 1):
        if not line:
            continue
        raw = json.loads(line)
        record, provenance = eligible_example(raw, policies, excluded, events, now)
        if record["exampleId"] in seen:
            continue
        seen.add(record["exampleId"])
        split = repo_split(record["repoId"])
        rows[split].append(record)
        lineage.append({"split": split, **provenance})
    repo_counts = {split: len({row["repoId"] for row in values}) for split, values in rows.items()}
    if len(seen) < 40 or min(len(rows[split]) for split in rows) < 8 or min(repo_counts.values()) < 3:
        raise ValueError("not enough verified examples for task training (need >=40 examples, >=8 per split, and >=3 repositories per split)")
    serialized = {split: ("".join(canonical(row) + "\n" for row in values)).encode("utf-8")
                  for split, values in rows.items()}
    hashes = {split: digest_bytes(body) for split, body in serialized.items()}
    manifest_body = {"schemaVersion": 1, "schema": "kausen.mind.task-dataset.v1",
                     "splitPolicy": "sha256-repository-bucket-v1", "recordCount": len(seen),
                     "counts": {split: len(values) for split, values in rows.items()},
                     "repositoryGroupCounts": repo_counts, "fileSha256": hashes,
                     "sourceSnapshotStored": False, "taskTextStored": True,
                     "destination": "local-only",
                     "networkUpload": False, "modelQualityClaim": None,
                     "eligibility": "verified-finding-review; current consent; approved Forge proof; human adjudication; 36-hour hold",
                     "lineageSha256": digest_bytes(("".join(canonical(item) + "\n" for item in sorted(lineage, key=lambda item: item["exampleId"]))).encode())}
    dataset_id = digest_bytes(canonical(manifest_body).encode())
    manifest = {**manifest_body, "datasetId": dataset_id}
    destination = TASK_DATASETS / dataset_id
    if destination.exists():
        existing = read_json(destination / "manifest.json")
        if existing != manifest:
            raise ValueError("dataset digest collision or existing dataset corruption")
        return manifest
    TASK_DATASETS.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=".mind-task-dataset-", dir=TASK_DATASETS.parent))
    try:
        os.chmod(temporary, 0o700)
        for split, body in serialized.items():
            atomic_write(temporary / f"{split}.jsonl", body)
        atomic_write(temporary / "lineage.jsonl",
                     ("".join(canonical(item) + "\n" for item in sorted(lineage, key=lambda item: item["exampleId"]))).encode())
        atomic_write(temporary / "manifest.json", (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode())
        TASK_DATASETS.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.replace(temporary, destination)
        os.chmod(destination, 0o700)
    finally:
        if temporary.exists():
            import shutil
            shutil.rmtree(temporary)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Explicit human-curated task-example JSONL")
    parser.add_argument("--confirm-reviewed-input", action="store_true",
                        help="Attest that every task prompt and answer was reviewed for correctness and sensitive content")
    parser.add_argument("--confirm-no-active-claims", action="store_true",
                        help="Attest that every referenced source is unclaimed after its hold")
    args = parser.parse_args()
    try:
        manifest = build_dataset(Path(args.input), args.confirm_reviewed_input,
                                 args.confirm_no_active_claims)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        raise SystemExit(str(error))
    print(json.dumps({"status": "prepared", "datasetId": manifest["datasetId"],
                      "counts": manifest["counts"], "repositoryGroupCounts": manifest["repositoryGroupCounts"],
                      "networkUpload": False, "modelQualityClaim": None}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
