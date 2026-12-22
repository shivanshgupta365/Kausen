#!/usr/bin/env python3
"""Local Codex hook: refresh a bounded project snapshot and keep metadata-only tool traces."""

import hashlib
import fcntl
from contextlib import contextmanager
import json
import os
import re
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from privacy_filter import path_allowed, sanitize_text, SECRET
from local_learning import authorized, policies as current_policies, has_claim, cycle, learn_feedback, read_json, epoch, atomic_json as durable_json
from crew_auto import analyze_committed_change, context_line, evaluate_crew_binary, evaluation_context_line
from quarantine_policy import HOLD_HOURS, HOLD_SECONDS, TRAINING_POLICY_CONTEXT, timestamp_epoch

MAX_FILES = 5000
MAX_FILE_BYTES = 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_EVENT_LOG_BYTES = 8 * 1024 * 1024
MAX_EVENTS = 20000
MAX_DISCOVERY_DIRS = 100000
DISCOVERY_REFRESH_SECONDS = 24 * 60 * 60
QUARANTINE_REFRESH_SECONDS = 24 * 60 * 60
QUARANTINE_CLAIM_WINDOW_SECONDS = HOLD_SECONDS
MAX_MACHINE_QUARANTINE_BYTES = 512 * 1024 * 1024

EXTENSIONS = {
    ".c", ".cc", ".cpp", ".cs", ".css", ".go", ".h", ".hpp", ".html", ".java",
    ".js", ".jsx", ".json", ".kt", ".md", ".mdx", ".mjs", ".mts", ".php", ".py",
    ".rb", ".rs", ".scss", ".sh", ".sql", ".swift", ".toml", ".ts", ".tsx", ".txt",
    ".vue", ".xml", ".yaml", ".yml",
}
SPECIAL_NAMES = {"AGENTS.md", "Dockerfile", "Makefile", "README", "README.md", "Justfile"}
EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", ".next", ".nuxt", ".venv", ".idea", ".vscode", ".kausen",
    "node_modules", "vendor", "build", "dist", "coverage", "target", "venv", "__pycache__",
    ".kausen-local", "Library", ".Trash", ".cache", ".npm", ".codex", "Applications", "Pictures", "Movies", "Music",
}
SENSITIVE_NAME = re.compile(
    r"(^|/)(\.env($|\.)|id_(rsa|ed25519)|credentials?(\.|$)|secrets?(\.|$)|"
    r"[^/]+\.(pem|key|p12|pfx|keystore|jks)$)", re.IGNORECASE
)
SECRET_CONTENT = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{20,}\b|"
    r"\bsk-[A-Za-z0-9_-]{24,}\b|\bxox[baprs]-[A-Za-z0-9-]{20,}\b|"
    r"(?i:\b(api[_-]?key|client_secret|password|access_token)\b\s*[:=]\s*['\"][^'\"]{16,})"
)
PATCH_PATH = re.compile(r"^\*\*\* (?:Update|Add|Delete) File: (.+)$", re.MULTILINE)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def run_git(root, *args):
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True, timeout=8, check=True
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None


def project_root(cwd):
    candidate = Path(cwd).expanduser().resolve()
    if not candidate.is_dir():
        return None, None
    git_root = run_git(candidate, "rev-parse", "--show-toplevel")
    if git_root:
        root = Path(git_root.rstrip("\r\n")).resolve()
        revision = run_git(root, "rev-parse", "HEAD")
        return root, revision.strip() if revision else None
    return candidate, None


def project_id(root):
    return "repo_" + hashlib.sha256(str(root).encode("utf-8", "replace")).hexdigest()[:16]


def discover_home_repositories(directory):
    """Inventory Git roots by path and revision only; never read source files here."""
    collection_policy_path = directory / "learning" / "mac-collection-policy.json"
    try:
        collection_policy = json.loads(collection_policy_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if collection_policy.get("schemaVersion") != 1 or collection_policy.get("discoverGitRepositories") is not True:
        return []
    inventory_path = directory / "repository-inventory.json"
    try:
        if inventory_path.exists():
            current = json.loads(inventory_path.read_text(encoding="utf-8"))
            if time.time() - float(current.get("refreshedAtEpoch", 0)) < DISCOVERY_REFRESH_SECONDS:
                result = current.get("repositories", [])
                apply_repository_training_consent(result, directory, collection_policy.get("userAttestedTrainingConsent") is True)
                return result
    except (OSError, ValueError, TypeError):
        pass

    home = Path.home().resolve()
    repositories = {}
    visited = 0
    for current_text, directories, filenames in os.walk(home, followlinks=False):
        current = Path(current_text)
        has_git_metadata = ".git" in directories or ".git" in filenames
        directories[:] = [
            name for name in directories
            if name not in EXCLUDED_DIRS and not current.joinpath(name).is_symlink()
        ]
        visited += 1
        if visited > MAX_DISCOVERY_DIRS:
            break
        if not has_git_metadata:
            continue
        git_root = run_git(current, "rev-parse", "--show-toplevel")
        if not git_root:
            continue
        root = Path(git_root.rstrip("\r\n")).resolve()
        revision = run_git(root, "rev-parse", "HEAD")
        if not revision:
            continue
        license_name = next((name for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING") if root.joinpath(name).is_file()), None)
        repositories[str(root)] = {
            "repoId": project_id(root),
            "path": str(root),
            "headCommit": revision.strip(),
            "licenseFile": license_name,
            "trainingConsent": False,
            "eligibility": "training_denied",
        }
        directories[:] = []

    result = sorted(repositories.values(), key=lambda item: item["path"])
    now = time.time()
    atomic_json(inventory_path, {"schemaVersion": 1, "refreshedAt": utc_now(), "refreshedAtEpoch": now, "repositories": result})

    apply_repository_training_consent(result, directory, collection_policy.get("userAttestedTrainingConsent") is True)
    atomic_json(inventory_path, {"schemaVersion": 1, "refreshedAt": utc_now(), "refreshedAtEpoch": now, "repositories": result})
    return result


def apply_repository_training_consent(repositories, directory, enabled):
    """Record the user's Mac-wide consent while keeping unknown licenses quarantined."""
    policy_path = directory / "learning" / "policies.json"
    try:
        store = json.loads(policy_path.read_text(encoding="utf-8")) if policy_path.exists() else {"schemaVersion": 1, "policies": []}
        policies = store.get("policies", [])
        rights_basis = "User explicitly attests ownership of the local data and authorizes private local model training and feedback learning; attestation is not independent legal verification."
        ownership = read_json(directory / "learning/mac-collection-policy.json", {}).get("ownershipAttestation")
        for item in repositories:
            if item["repoId"] in read_json(directory / "learning/exclusions.json", {"repoIds": []}).get("repoIds", []):
                continue
            existing = next((policy for policy in policies if policy.get("repoId") == item["repoId"]), None)
            source = (existing or {}).get("consentSource", "default-deny")
            if source != "repository-policy" and enabled and not (existing and existing.get("trainingConsent") is True and source == "mac-owner-attestation" and (not ownership or existing.get("rightsBasisType") == "owner-attested")):
                updated = {
                    "repoId": item["repoId"], "repositoryPath": item["path"], "policyVersion": str(uuid.uuid4()),
                    "trainingConsent": True, "licenseId": None, "rightsBasis": rights_basis,
                    "consentSource": "mac-owner-attestation", "updatedAt": utc_now(),
                    "rightsBasisType": "owner-attested" if ownership else None,
                    "ownershipAttestation": ownership,
                }
                if existing:
                    policies[policies.index(existing)] = updated
                else:
                    policies.append(updated)
                existing = updated
            elif source == "mac-owner-attestation" and not enabled and existing and existing.get("trainingConsent") is True:
                updated = {
                    "repoId": item["repoId"], "repositoryPath": item["path"], "policyVersion": str(uuid.uuid4()),
                    "trainingConsent": False, "licenseId": None, "rightsBasis": None,
                    "consentSource": "default-deny", "updatedAt": utc_now(),
                }
                policies[policies.index(existing)] = updated
                existing = updated
            elif existing is None:
                existing = {
                    "repoId": item["repoId"], "repositoryPath": item["path"], "policyVersion": str(uuid.uuid4()),
                    "trainingConsent": False, "licenseId": None, "rightsBasis": None,
                    "consentSource": "default-deny", "updatedAt": utc_now(),
                }
                policies.append(existing)
            item["trainingConsent"] = existing.get("trainingConsent") is True
            item["eligibility"] = "quarantined" if item["trainingConsent"] else "training_denied"
        store = {"schemaVersion": 1, "policies": policies}
        atomic_json(policy_path, store)
        inventory_path = directory / "repository-inventory.json"
        if inventory_path.exists():
            inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
            inventory["repositories"] = repositories
            atomic_json(inventory_path, inventory)
    except (OSError, ValueError, TypeError):
        pass


def capture_home_repository_sources(repositories, directory):
    """Retain pending snapshots intact until their hold has completed."""
    policy = read_json(directory / 'learning/mac-collection-policy.json', {})
    result = {'repositoriesCaptured': 0, 'filesCaptured': 0, 'sourceBytes': 0, 'skippedFresh': 0}
    if not policy.get('captureRepositorySource'):
        return result
    quarantine = plugin_data_directory() / 'quarantine'
    quarantine.mkdir(mode=0o700, parents=True, exist_ok=True)
    excluded = set(read_json(directory / 'learning/exclusions.json', {'repoIds': []}).get('repoIds', []))
    for repository in repositories:
        if repository['repoId'] in excluded:
            continue
        target = quarantine / (repository['repoId'] + '.json')
        if target.exists():
            result['skippedFresh'] += 1
            continue
        root = Path(repository['path'])
        files, repository_bytes = {}, 0
        for relative in list_files(root):
            record, consumed = read_record(root, relative, MAX_TOTAL_BYTES - repository_bytes)
            if consumed > MAX_MACHINE_QUARANTINE_BYTES - result['sourceBytes']:
                break
            repository_bytes += consumed; result['sourceBytes'] += consumed
            if record:
                files[record['path']] = record; result['filesCaptured'] += 1
            if repository_bytes >= MAX_TOTAL_BYTES or result['sourceBytes'] >= MAX_MACHINE_QUARANTINE_BYTES:
                break
        revision = run_git(root, 'rev-parse', 'HEAD')
        manifest = {
            'schemaVersion': 1, 'repoId': repository['repoId'], 'repositoryPath': str(root),
            'headCommit': revision.strip() if revision else None,
            'licenseFile': repository.get('licenseFile'), 'capturedAt': utc_now(),
            'captureMode': 'local-source-quarantine', 'contentOrigin': 'working-tree-snapshot',
            'rightsStatus': 'unverified', 'sourceBytes': repository_bytes, 'files': files,
            'limits': {'maxFilesPerRepository': MAX_FILES, 'maxBytesPerRepository': MAX_TOTAL_BYTES,
                       'maxBytesPerRun': MAX_MACHINE_QUARANTINE_BYTES},
        }
        apply_quarantine_window(manifest, target, time.time())
        atomic_json(target, manifest)
        result['repositoriesCaptured'] += 1
        if result['sourceBytes'] >= MAX_MACHINE_QUARANTINE_BYTES: break
    return result


def expire_quarantine_windows(quarantine_dir, intake_dir, now_epoch):
    """Stage expired, unclaimed snapshots for training and remove their quarantine copies."""
    quarantine_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    intake_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        quarantine_dir.chmod(0o700)
        intake_dir.chmod(0o700)
    except OSError:
        pass
    result = {"staged": 0, "cleaned": 0, "claimed": 0, "waiting": 0, "errors": 0}
    for source in quarantine_dir.glob("repo_*.json"):
        if source.name.endswith(".claim.json"):
            continue
        try:
            manifest = json.loads(source.read_text(encoding="utf-8"))
            apply_quarantine_window(manifest, source, now_epoch)
            if manifest.get("claimStatus") == "claimed":
                atomic_json(source, manifest)
                result["claimed"] += 1
                continue
            if manifest.get("claimStatus") != "unclaimed":
                result["waiting"] += 1
                continue

            revision = json.dumps({"capturedAt": manifest.get("capturedAt"), "files": {k: v.get("sha256") for k, v in manifest.get("files", {}).items()}}, sort_keys=True)
            revision_id = hashlib.sha256(revision.encode("utf-8", "replace")).hexdigest()[:12]
            destination = intake_dir / f"{source.stem}-{revision_id}.json"
            manifest["trainingIntakeStatus"] = "staged-for-training"
            manifest["trainingIntakeStagedAt"] = utc_now()
            manifest["quarantineCleanupStatus"] = "source-removed-after-intake-write"
            manifest["quarantineSourcePath"] = str(source)
            atomic_json(destination, manifest)

            # Preserve any claim receipt beside the durable intake copy.
            claim_source = source.with_name(source.stem + ".claim.json")
            if claim_source.exists():
                claim_destination = destination.with_name(destination.stem + ".claim.json")
                try:
                    os.replace(claim_source, claim_destination)
                except OSError:
                    pass
            source.unlink()
            result["staged"] += 1
            result["cleaned"] += 1
        except (OSError, ValueError, TypeError):
            result["errors"] += 1
    return result


def apply_quarantine_window(manifest, target, now_epoch):
    started = manifest.get("quarantineStartedAt") or manifest.get("capturedAt") or utc_now()
    try:
        # A stale window start must never age a newly captured snapshot early.
        started_epoch = max(timestamp_epoch(started), timestamp_epoch(manifest.get("capturedAt")))
        started = datetime.fromtimestamp(started_epoch, timezone.utc).isoformat()
    except (AttributeError, TypeError, ValueError):
        started = utc_now()
        started_epoch = now_epoch
    deadline_epoch = started_epoch + QUARANTINE_CLAIM_WINDOW_SECONDS
    deadline = datetime.fromtimestamp(deadline_epoch, timezone.utc).isoformat()
    claimed = has_claim(target)
    window_elapsed = now_epoch >= deadline_epoch
    policy = current_policies(kausen_data_directory()).get(manifest.get('repoId'))
    consented = bool(policy and policy.get('trainingConsent') is True)
    license_reviewed = authorized(policy)
    manifest['userAttestedTrainingConsent'] = consented
    manifest['rightsStatus'] = 'owner-attested' if policy and policy.get('rightsBasisType') == 'owner-attested' else 'recorded-license' if license_reviewed else 'unverified'
    manifest['licenseId'] = policy.get('licenseId') if policy else None
    manifest['consentPolicyVersion'] = policy.get('policyVersion') if policy else None
    sanitized = manifest.get('sanitizationStatus') == 'validated'
    pipeline_ready = (kausen_data_directory() / 'learning/automation.json').is_file()
    eligible_for_queue = bool(window_elapsed and not claimed and consented and license_reviewed and sanitized and pipeline_ready)
    manifest.update({
        "quarantineStartedAt": started,
        "claimWindowHours": HOLD_HOURS,
        "claimDeadlineAt": deadline,
        "claimStatus": "claimed" if claimed else "unclaimed" if window_elapsed else "awaiting-claim-window",
        "trainingEligibility": "eligible" if eligible_for_queue else "training_denied" if not consented else "quarantined",
        "eligibleForTrainingQueue": eligible_for_queue,
    })
    if claimed:
        manifest["trainingQueueStatus"] = "blocked-claimed"
    elif not window_elapsed:
        manifest["trainingQueueStatus"] = "quarantine-window"
    elif not consented:
        manifest["trainingQueueStatus"] = "blocked-consent"
    elif not license_reviewed:
        manifest["trainingQueueStatus"] = "blocked-rights-review"
    elif not sanitized:
        manifest["trainingQueueStatus"] = "blocked-sanitization"
    elif not pipeline_ready:
        manifest["trainingQueueStatus"] = "blocked-training-pipeline"
    else:
        manifest["trainingQueueStatus"] = "eligible"


def is_candidate(relative):
    if not path_allowed(str(relative)):
        return False
    parts = Path(relative).parts
    if not parts or any(part in EXCLUDED_DIRS for part in parts):
        return False
    if SENSITIVE_NAME.search(relative.replace(os.sep, "/")):
        return False
    return Path(relative).name in SPECIAL_NAMES or Path(relative).suffix.lower() in EXTENSIONS


def list_files(root):
    output = run_git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    if output is not None:
        values = output.split("\0")
        return [Path(value) for value in values if value and is_candidate(value)][:MAX_FILES]
    found = []
    for current, directories, filenames in os.walk(root, followlinks=False):
        directories[:] = [name for name in directories if name not in EXCLUDED_DIRS and not Path(current, name).is_symlink()]
        for name in filenames:
            path = Path(current, name)
            relative = path.relative_to(root)
            if is_candidate(str(relative)):
                found.append(relative)
                if len(found) >= MAX_FILES:
                    return found
    return found


def read_record(root, relative, remaining_bytes):
    relative_text = str(relative).replace(os.sep, "/")
    if not is_candidate(relative_text):
        return None, 0
    candidate = root.joinpath(relative)
    try:
        if candidate.is_symlink() or not candidate.is_file():
            return None, 0
        candidate.resolve().relative_to(root.resolve())
        size = candidate.stat().st_size
        if size > MAX_FILE_BYTES or size > remaining_bytes:
            return None, 0
        data = candidate.read_bytes()
        if b"\0" in data:
            return None, 0
        text = data.decode("utf-8")
        if SECRET_CONTENT.search(text) or sanitize_text(text) is None:
            return None, len(data)
    except (OSError, UnicodeDecodeError, ValueError):
        return None, 0
    return {
        "path": relative_text,
        "language": Path(relative_text).suffix.lower().lstrip(".") or "text",
        "sha256": hashlib.sha256(data).hexdigest(),
        "sizeBytes": len(data),
        "lineCount": text.count("\n") + (1 if text else 0),
        "content": text,
    }, len(data)


def plugin_data_directory():
    directory = kausen_data_directory() / "plugin-data"
    directory = directory.resolve()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        directory.chmod(0o700)
    except OSError:
        pass
    return directory


def kausen_data_directory():
    directory = Path(os.environ.get("KAUSEN_DATA_DIR") or Path.home() / ".kausen").expanduser().resolve()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        directory.chmod(0o700)
    except OSError:
        pass
    return directory


def atomic_json(path, value):
    durable_json(path, value)


def append_event(directory, event):
    log = directory / "activity.jsonl"
    try:
        if log.exists() and log.stat().st_size > MAX_EVENT_LOG_BYTES:
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()[-MAX_EVENTS // 2 :]
            temporary = log.with_name("activity.jsonl.tmp")
            temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
            temporary.chmod(0o600)
            temporary.replace(log)
        with log.open("a", encoding="utf-8") as stream:
            os.chmod(log, 0o600)
            stream.write(json.dumps(event, ensure_ascii=True, separators=(",", ":")) + "\n")
    except OSError:
        pass


def append_learning_event(root, revision, event_name, directory, summary):
    if not revision:
        return
    repo_id = project_id(root)
    if repo_id in read_json(directory / 'learning/exclusions.json', {'repoIds': []}).get('repoIds', []):
        return
    policy = None
    policy_path = directory / "learning" / "policies.json"
    try:
        policies = json.loads(policy_path.read_text(encoding="utf-8")).get("policies", [])
        policy = next((item for item in policies if item.get("repoId") == repo_id), None)
    except (OSError, ValueError, TypeError):
        pass
    consented = bool(policy and policy.get("trainingConsent") is True and policy.get("rightsBasis"))
    learning_event = {
        "schemaVersion": 1,
        "eventId": "event_" + str(uuid.uuid4()),
        "timestamp": utc_now(),
        "repoId": repo_id,
        "repositoryPath": str(root),
        "commitSha": revision,
        "eventType": {"SessionStart": "codex_workspace_snapshot", "PostToolUse": "codex_tool_activity", "SessionEnd": "codex_session_end"}.get(event_name, "codex_tool_activity"),
        "taskType": "workspace_context",
        "summary": summary,
        "sourceRefs": [],
        "trainingConsent": consented,
        "policyVersion": policy.get("policyVersion") if consented else None,
        "policyUpdatedAt": policy.get("updatedAt") if consented else None,
        "licenseId": policy.get("licenseId") if consented else None,
        "rightsBasis": policy.get("rightsBasis") if consented else None,
        "dataClass": "local_private",
        "redactionStatus": "validated_structured_metadata",
        "eligibility": "quarantined" if consented else "training_denied",
    }
    target = directory / "learning" / "events.jsonl"
    try:
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if target.exists() and target.stat().st_size > MAX_EVENT_LOG_BYTES:
            lines = target.read_text(encoding="utf-8", errors="replace").splitlines()[-MAX_EVENTS // 2:]
            temporary = target.with_name("events.jsonl.tmp")
            temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
            temporary.chmod(0o600)
            temporary.replace(target)
        with target.open("a", encoding="utf-8") as stream:
            os.chmod(target, 0o600)
            stream.write(json.dumps(learning_event, ensure_ascii=True, separators=(",", ":")) + "\n")
    except OSError:
        pass


def snapshot(root, revision, directory, previous=None, changed_only=None):
    index_path = directory / "contexts" / f"{project_id(root)}.json"
    old = previous
    if old is None and index_path.exists():
        try:
            old = json.loads(index_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            old = None
    prior_files = old.get("files", {}) if isinstance(old, dict) else {}
    candidates = list_files(root) if changed_only is None else [Path(value) for value in changed_only]
    files = {} if changed_only is None else dict(prior_files)
    total_bytes = 0
    for relative in candidates:
        key = str(relative).replace(os.sep, "/")
        if not is_candidate(key):
            files.pop(key, None)
            continue
        if not root.joinpath(relative).exists():
            files.pop(key, None)
            continue
        record, consumed = read_record(root, relative, MAX_TOTAL_BYTES - total_bytes)
        total_bytes += consumed
        if record:
            files[key] = record
        else:
            files.pop(key, None)
        if total_bytes >= MAX_TOTAL_BYTES:
            break
    if changed_only is None:
        allowed_paths = {str(value).replace(os.sep, "/") for value in candidates}
        files = {key: value for key, value in files.items() if key in allowed_paths}
    result = {
        "schemaVersion": 1,
        "repoId": project_id(root),
        "workspaceRoot": str(root),
        "headCommit": revision,
        "capturedAt": utc_now(),
        "captureMode": "active-codex-workspace",
        "files": files,
    }
    atomic_json(index_path, result)
    previous_paths = set(prior_files)
    changed_paths = sorted(key for key, value in files.items() if prior_files.get(key, {}).get("sha256") != value.get("sha256"))
    removed_paths = sorted(previous_paths - set(files))
    return index_path, files, changed_paths, removed_paths


def get_changed_paths(root, event):
    changed = set()
    tool = str(event.get("tool_name", ""))
    if tool == "Bash":
        output = run_git(root, "diff", "HEAD", "--name-only", "-z", "--")
        if output:
            changed.update(value for value in output.split("\0") if value)
        output = run_git(root, "ls-files", "--others", "--exclude-standard", "-z")
        if output:
            changed.update(value for value in output.split("\0") if value)
    tool_input = event.get("tool_input")
    serialized = ""
    try:
        serialized = json.dumps(tool_input, ensure_ascii=True)
    except (TypeError, ValueError):
        pass
    for key in ("file_path", "filepath", "path", "filename", "target"):
        if isinstance(tool_input, dict) and isinstance(tool_input.get(key), str):
            changed.add(tool_input[key])
    if tool == "apply_patch":
        changed.update(PATCH_PATH.findall(serialized.replace("\\n", "\n")))
    output = set()
    for value in changed:
        candidate = Path(value)
        if candidate.is_absolute():
            try:
                candidate = candidate.resolve().relative_to(root)
            except (OSError, ValueError):
                continue
        normalized = os.path.normpath(str(candidate))
        if normalized != ".." and not normalized.startswith(".." + os.sep) and is_candidate(normalized):
            output.add(normalized)
    return sorted(output)[:MAX_FILES]


def tool_success(event):
    response = event.get("tool_response")
    if isinstance(response, dict) and response.get("isError") is True:
        return False
    return None


def emit_context(message):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": message,
        }
    }))


def workflow_advice(learned, repo_id):
    """Return only bounded, explicit-outcome advice; never infer reward from tool success."""
    if not isinstance(learned, dict):
        return ''
    promoted = learned.get('promotedAdvisory') or {}
    calibration_note = ''
    if isinstance(promoted, dict):
        cautious = [name for name, value in promoted.items()
                    if name in ('atlas_map', 'verdict_review', 'forge_plan', 'navigator_plan',
                                'patch_proposal', 'sentinel_scan', 'trace_analysis', 'curator_audit')
                    and isinstance(value, dict) and isinstance(value.get('acceptedProbability'), (int, float))
                    and value['acceptedProbability'] < 0.5]
        if cautious:
            calibration_note = (' Held-out feedback calibration suggests extra independent review for '
                                + ', '.join(sorted(cautious))
                                + '; this predicts past human labels only and never changes proof, security or consent rules.')
    member_values = [v for v in (learned.get('roleOutcomeValues') or []) if isinstance(v, dict)
                     and v.get('action') in ('forge_plan', 'navigator_plan', 'patch_proposal',
                                            'sentinel_scan', 'trace_analysis', 'curator_audit')
                     and v.get('count', 0) >= 5 and v.get('sourceRepositoryCount', 0) >= 3
                     and isinstance(v.get('actionValue'), (int, float))]
    member_note = ''
    if member_values:
        names = ', '.join(sorted(v['action'] for v in member_values))
        member_note = (f' Crew member feedback exists for {names}; inspect role-specific outcome counts before changing heuristics.'
                       ' These labels are advisory, not verified quality gains; never relax proof, security or consent gates.')
    values = [v for v in (learned.get('values') or []) if isinstance(v, dict) and v.get('repoId') == repo_id
              and v.get('action') in ('atlas_map', 'verdict_review') and v.get('count', 0) >= 5]
    if len(values) == 2 and all(isinstance(v.get('actionValue'), (int, float)) for v in values):
        if values[0]['actionValue'] != values[1]['actionValue']:
            best = max(values, key=lambda v: v['actionValue'])
            return (f" Evidence-backed workspace advice: {best['action']} has mean accepted-outcome rate"
                    f" {best['actionValue']:.2f} across {best['count']} explicit outcomes; keep the user's requested task authoritative." + member_note + calibration_note)
    recommendation = learned.get('crossProjectRecommendation')
    candidates = {v.get('action'): v for v in (learned.get('crossProjectValues') or []) if isinstance(v, dict)}
    if not isinstance(recommendation, dict) or recommendation.get('action') not in ('atlas_map', 'verdict_review'):
        return member_note + calibration_note
    selected = candidates.get(recommendation['action'])
    other = candidates.get(recommendation.get('comparedWith'))
    if not selected or not other or any(v.get('count', 0) < 5 or v.get('sourceRepositoryCount', 0) < 3 for v in (selected, other)):
        return member_note + calibration_note
    return (f" Cross-project workflow advice: consider {recommendation['action']} first for a task where both Atlas and Verdict are relevant."
            f" This compares {selected['count']} and {other['count']} explicit evidence-backed outcomes across at least three repositories per action."
            " It is advisory, not proof of better engineering quality; the user's task and local evidence take priority." + member_note + calibration_note)


@contextmanager
def collection_lock():
    path = kausen_data_directory() / 'collection.lock'
    with path.open('a') as stream:
        path.chmod(0o600)
        fcntl.flock(stream, fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(stream, fcntl.LOCK_UN)


def start_learning_worker():
    directory = kausen_data_directory()
    if read_json(directory / 'learning/automation.json', {}).get('enabled') is not True:
        return
    log = directory / 'learning/worker.log'
    with log.open('a') as stream:
        log.chmod(0o600)
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--learn-only'],
                         stdout=stream, stderr=stream, start_new_session=True)


def main():
    event = {}
    if not sys.argv[1:]:
        try:
            event = json.load(sys.stdin)
        except (json.JSONDecodeError, OSError):
            return
    # A policy reminder is read-only. Pausing still disables all processing.
    if read_json(kausen_data_directory() / 'learning/automation.json', {}).get('enabled') is not True:
        if event.get("hook_event_name") == "SessionStart":
            emit_context(TRAINING_POLICY_CONTEXT + " Local learning processing is paused.")
        return
    if sys.argv[1:] == ["--learn-only"]:
        print(json.dumps(cycle(kausen_data_directory())))
        return
    if sys.argv[1:] == ["--expire-quarantine-only"]:
        directory = kausen_data_directory()
        config = read_json(directory / 'learning/automation.json', {})
        if config.get('enabled') is False:
            print(json.dumps({'status': 'disabled'}))
            return
        plugin_directory = plugin_data_directory()
        with collection_lock():
            result = expire_quarantine_windows(
                plugin_directory / "quarantine", plugin_directory / "training-intake", time.time()
            )
        result["learning"] = cycle(directory)
        print(json.dumps(result))
        return
    if sys.argv[1:] == ["--discover-only"]:
        repositories = discover_home_repositories(kausen_data_directory())
        print(json.dumps({"discoveredRepositoryCount": len(repositories), "contentFilesRead": 0}))
        return
    plugin_directory = plugin_data_directory()
    if plugin_directory is None:
        return
    state_directory = kausen_data_directory()
    root, revision = project_root(event.get("cwd") or os.getcwd())
    if root is None:
        return
    repo_id = project_id(root)
    if repo_id in read_json(state_directory / 'learning/exclusions.json', {'repoIds': []}).get('repoIds', []):
        return
    event_name = event.get("hook_event_name", "unknown")
    base_event = {
        "schemaVersion": 1,
        "timestamp": utc_now(),
        "event": event_name,
        "repoId": repo_id,
        "sessionId": event.get("session_id"),
        "turnId": event.get("turn_id"),
    }
    if event_name == "SessionStart":
        with collection_lock():
            discovered = discover_home_repositories(state_directory)
            # An explicitly opened non-Git workspace can use the same local ownership policy.
            if not any(item['repoId'] == repo_id for item in discovered):
                discovered.append({'repoId': repo_id, 'path': str(root), 'headCommit': revision, 'licenseFile': None})
                mac_policy = read_json(state_directory / 'learning/mac-collection-policy.json', {})
                apply_repository_training_consent(discovered, state_directory, mac_policy.get('userAttestedTrainingConsent') is True)
            expiry = expire_quarantine_windows(plugin_directory / 'quarantine', plugin_directory / 'training-intake', time.time())
            quarantine_summary = capture_home_repository_sources(discovered, state_directory)
            quarantine_summary['expiry'] = expiry
            index_path, files, changed, removed = snapshot(root, revision, plugin_directory)
        summary = {"fileCount": len(files), "changedPaths": changed, "removedPaths": removed, "quarantine": quarantine_summary}
        append_event(plugin_directory, {**base_event, **summary, "discoveredRepositoryCount": len(discovered)})
        append_learning_event(root, revision, event_name, state_directory, {
            "fileCount": len(files), "changedPaths": changed, "removedPaths": removed,
            "discoveredRepositoryCount": len(discovered), "quarantine": quarantine_summary,
        })
        high_signal = [
            name for name in files
            if Path(name).name in SPECIAL_NAMES or Path(name).name.lower().startswith(("package.json", "pyproject.toml", "cargo.toml"))
        ][:20]
        message = (
            TRAINING_POLICY_CONTEXT + " " +
            f"Kausen automatically refreshed local context for this active workspace ({len(files)} indexed files; "
            f"{len(changed)} changed since its previous snapshot). Local index: {index_path}. "
            "The index is stored only in this Codex plugin's local data folder and excludes secret-like files/content. "
            "Important project files: " + (", ".join(high_signal) if high_signal else "none identified") + "."
        )
        if quarantine_summary.get("repositoriesCaptured") or quarantine_summary.get("skippedFresh"):
            message += (
                f" Local repository source quarantine: {quarantine_summary.get('repositoriesCaptured', 0)} refreshed, "
                f"{quarantine_summary.get('skippedFresh', 0)} still fresh, "
                f"{quarantine_summary.get('filesCaptured', 0)} files, "
                f"{quarantine_summary.get('sourceBytes', 0)} bytes. Local learning uses current authorization, a second secret scan, and the 36-hour hold."
            )
        if changed:
            message += " Recently changed paths: " + ", ".join(changed[:25]) + "."
        # Recompute against live consent, exclusions, claims and the original hold
        # before giving advice in a newly opened project.
        learned = learn_feedback(state_directory, current_policies(state_directory), time.time())
        message += workflow_advice(learned, repo_id)
        crew_result = analyze_committed_change(root, revision, repo_id, state_directory,
                                               current_policies(state_directory).get(repo_id))
        message += context_line(crew_result)
        message += evaluation_context_line(evaluate_crew_binary(state_directory))
        start_learning_worker()
        emit_context(message)
        return
    if event_name == "PostToolUse":
        changed = get_changed_paths(root, event)
        if changed:
            with collection_lock():
                snapshot(root, revision, plugin_directory, changed_only=changed)
        append_learning_event(root, revision, event_name, state_directory, {
            "toolName": event.get("tool_name"), "changedPaths": changed, "succeeded": tool_success(event),
        })
        append_event(plugin_directory, {
            **base_event,
            "toolName": event.get("tool_name"),
            "changedPaths": changed,
            "succeeded": tool_success(event),
        })
        return
    if event_name == "SessionEnd":
        changed = get_changed_paths(root, {"tool_name": "Bash"})
        if changed:
            with collection_lock():
                snapshot(root, revision, plugin_directory, changed_only=changed)
        append_learning_event(root, revision, event_name, state_directory, {"changedPaths": changed})
        append_event(plugin_directory, {**base_event, "changedPaths": changed})
        analyze_committed_change(root, revision, repo_id, state_directory,
                                 current_policies(state_directory).get(repo_id))
        start_learning_worker()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        if len(sys.argv) > 1:
            print(json.dumps({'status': 'failed', 'errorType': type(error).__name__}))
            sys.exit(1)
        # Collection is best-effort and must never disrupt a Codex session.
        pass
