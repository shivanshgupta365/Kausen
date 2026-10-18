"""Bounded opt-in collectors: local Git, GitHub REST PRs, and RSS metadata."""
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timedelta, timezone
import urllib.error
import urllib.parse
import urllib.request
from xml.etree import ElementTree
from .events import make_event
from .safety import safe_path, safe_diff, sanitize_text

MAX_REMOTE_BYTES = 2_000_000

def _git(repo: Path, *args: str, timeout: int = 25) -> str:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                            text=True, errors="replace", timeout=timeout, check=False)
    if result.returncode:
        raise RuntimeError(f"Git command failed ({result.returncode}): {sanitize_text(result.stderr, 500)}")
    return result.stdout

def local_git(source: dict):
    repo = Path(source["path"]).expanduser().resolve()
    root = Path(_git(repo, "rev-parse", "--show-toplevel").rstrip('\r\n')).resolve()
    assert root.is_dir()
    rights = source.get("rights", "metadata_only")
    content_ok = source.get("include_patches", False) and rights in ("owned", "explicit_permission", "open_license_reviewed")
    limit = max(1, min(int(source.get("max_commits", 25)), 100))
    days = max(1, min(int(source.get("since_days", 14)), 3650))
    lines = _git(root, "log", f"--since={days}.days", f"--max-count={limit}", "--format=%H%x1f%aI%x1f%s")
    label = source.get("label", root.name)
    for line in lines.splitlines():
        parts = line.split("\x1f", 2)
        if len(parts) != 3:
            continue
        sha, timestamp, subject = parts
        changed = _git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", sha).splitlines()
        changed = [p for p in changed if safe_path(p)][:100]
        payload = {"repo_label": label, "commit": sha, "subject": sanitize_text(subject, 500),
                   "files": changed, "outcome": "commit_exists_not_verified"}
        if content_ok:
            raw_diff = _git(root, "show", "--format=", "--no-ext-diff", "--no-textconv", "--no-renames", "--unified=3", sha)
            payload["patch_excerpt"] = safe_diff(raw_diff, int(source.get("max_patch_chars", 24000)))
        yield make_event(kind="git_commit", source_kind="local_git", locator=str(root), native_id=sha,
                         payload=payload, rights=rights, license_id=source.get("license", "unknown"),
                         observed_at=timestamp, training_opt_in=source.get("training_opt_in", False))

def _http_json(url: str, token: str | None) -> object:
    headers = {"User-Agent": "KausenFeed/0.3 (local engineering collector)",
               "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as r:
            body = r.read(MAX_REMOTE_BYTES + 1)
            if len(body) > MAX_REMOTE_BYTES:
                raise RuntimeError("GitHub response over size limit")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            raise RuntimeError("GitHub API rate limit or access restriction; stop and retry later") from None
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}") from None

def github_prs(source: dict):
    repo = source["repo"].strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("GitHub repo must be owner/name")
    rights = source.get("rights", "metadata_only")
    content_ok = bool(source.get("include_patches", False)) and rights in ("owned", "explicit_permission", "open_license_reviewed")
    limit = max(1, min(int(source.get("max_pulls", 20)), 100))
    days = max(1, min(int(source.get("since_days", 30)), 365))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    token = os.environ.get("GITHUB_TOKEN")
    pulls = _http_json(f"https://api.github.com/repos/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page={limit}", token)
    if not isinstance(pulls, list):
        raise RuntimeError("Unexpected GitHub API response")
    for pr in pulls:
        if not pr.get("merged_at"):
            continue
        updated = datetime.fromisoformat(pr["updated_at"].replace("Z", "+00:00"))
        if updated < cutoff:
            continue
        number = int(pr["number"])
        payload = {"repo": repo, "number": number, "url": pr.get("html_url"),
                   "title": sanitize_text(pr.get("title") or "", 700),
                   "description_excerpt": sanitize_text(pr.get("body") or "", 3500),
                   "base_sha": pr.get("base", {}).get("sha"), "head_sha": pr.get("head", {}).get("sha"),
                   "merged_at": pr.get("merged_at"), "outcome": "merged_not_verified"}
        if source.get("include_file_metadata", True):
            files = _http_json(f"https://api.github.com/repos/{repo}/pulls/{number}/files?per_page=100", token)
            if isinstance(files, list):
                eligible_files = [f for f in files if safe_path(f.get("filename", ""))][:60]
                payload["files"] = [{"path": f["filename"], "status": f.get("status"),
                                      "additions": f.get("additions"), "deletions": f.get("deletions")}
                                     for f in eligible_files]
                if content_ok:
                    payload["patch_excerpt"] = sanitize_text("\n".join(
                        f"## {f['filename']}\n{f.get('patch') or ''}" for f in eligible_files),
                        int(source.get("max_patch_chars", 24000)))
        yield make_event(kind="github_pr", source_kind="github", locator=f"https://github.com/{repo}",
                         native_id=str(number), payload=payload, rights=rights,
                         license_id=source.get("license", "unknown"),
                         observed_at=pr.get("merged_at", ""), training_opt_in=source.get("training_opt_in", False))

def rss_references(source: dict):
    url = source["url"]
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("RSS source must be an explicit HTTPS URL")
    headers = {"User-Agent": "KausenFeed/0.3 (RSS metadata)", "Accept": "application/rss+xml, application/atom+xml, application/xml"}
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as resp:
        if urllib.parse.urlsplit(resp.geturl() if hasattr(resp, 'geturl') else url).scheme != 'https':
            raise ValueError('Refusing RSS redirect to non-HTTPS endpoint')
        xml = resp.read(MAX_REMOTE_BYTES + 1)
        if len(xml) > MAX_REMOTE_BYTES:
            raise RuntimeError("RSS response over size limit")
    root = ElementTree.fromstring(xml)
    items = root.findall(".//item")
    atom = not items
    if atom:
        items = root.findall("{http://www.w3.org/2005/Atom}entry")
    limit = max(1, min(int(source.get("max_items", 15)), 100))
    for item in items[:limit]:
        if atom:
            ns = "{http://www.w3.org/2005/Atom}"
            title = item.findtext(ns + "title") or ""
            link_node = item.find(ns + "link")
            link = link_node.get("href", "") if link_node is not None else ""
            published = item.findtext(ns + "updated") or item.findtext(ns + "published") or ""
            native_id = item.findtext(ns + "id") or link
        else:
            title = item.findtext("title") or ""
            link = item.findtext("link") or ""
            published = item.findtext("pubDate") or ""
            native_id = item.findtext("guid") or link
        if not native_id or not link.startswith("https://"):
            continue
        yield make_event(kind="rss_reference", source_kind="rss", locator=url,
                         native_id=native_id, payload={"title": sanitize_text(title, 500),
                         "url": link, "published": published, "outcome": "reference_only_no_content_copied"},
                         rights="reference_only", observed_at="", training_opt_in=False)
