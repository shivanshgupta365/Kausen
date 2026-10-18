"""Defensive, best-effort sanitation; not a substitute for dedicated secret scanning."""
from __future__ import annotations
import re
from typing import Any

BLOCKED_PATH = re.compile(
    r"(^|/)(\.env($|\.)|\.git/|\.ssh/|id_rsa($|\.)|id_ed25519($|\.)|"
    r"credentials($|\.)|secrets?($|[._/-])|.*\.(pem|p12|pfx|key|keystore)$)", re.I
)
_PATTERNS = [
    (re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----[\s\S]*?-----END (?:[A-Z ]+ )?PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "[REDACTED_TOKEN]"),
    (re.compile(r"\b(?:sk-|sk_proj_)[A-Za-z0-9_-]{20,}\b"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_ACCESS_KEY]"),
    (re.compile(r"(?im)\b(password|passwd|secret|access[_-]?token|api[_-]?key)\b\s*[:=]\s*[\"']?[^\s\"',;]{6,}"), "[REDACTED_CREDENTIAL_ASSIGNMENT]"),
    (re.compile(r"(?i)(https?://)[^\s/@:]+:[^\s/@]+@"), r"\1[REDACTED_CREDENTIALS]@"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]

def safe_path(path: str) -> bool:
    return not bool(BLOCKED_PATH.search(path.replace('\\', '/')))

def sanitize_text(value: str, maximum: int = 24000) -> str:
    value = value[:maximum]
    for pattern, replacement in _PATTERNS:
        value = pattern.sub(replacement, value)
    return value

def sanitize_data(value: Any) -> Any:
    if isinstance(value, str):
        return sanitize_text(value)
    if isinstance(value, list):
        return [sanitize_data(x) for x in value]
    if isinstance(value, dict):
        return {str(k): sanitize_data(v) for k, v in value.items() if str(k).lower() not in ('authorization', 'access_token', 'github_token')}
    return value

def safe_diff(diff: str, maximum: int = 24000) -> str:
    """Drop full diff sections with sensitive filenames, then redact known patterns."""
    sections = re.split(r'(?=^diff --git a/)', diff, flags=re.M)
    filtered = []
    for section in sections:
        if section.startswith('diff --git a/'):
            first_line = section.splitlines()[0]
            m = re.match(r'diff --git a/(.+?) b/', first_line)
            if not m or not safe_path(m.group(1)):
                continue
        filtered.append(section)
    return sanitize_text(''.join(filtered), maximum)
