from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from .safety import sanitize_data
from .routing import infer_routing

SCHEMA_VERSION = "kausen.feed.event.v1"
RIGHTS = {"owned", "explicit_permission", "open_license_reviewed", "metadata_only", "reference_only"}

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def make_event(*, kind: str, source_kind: str, locator: str, native_id: str,
               payload: dict[str, Any], rights: str, training_opt_in: bool = False,
               license_id: str = "unknown", observed_at: str = "", evidence_level: str = "observation") -> dict[str, Any]:
    if rights not in RIGHTS:
        raise ValueError(f"Unknown rights type: {rights}")
    digest = hashlib.sha256(json.dumps([SCHEMA_VERSION, kind, source_kind, locator, native_id],
                                   ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()
    return {
        "schema_version": SCHEMA_VERSION,
        "event_id": "kf_" + digest[:32],
        "kind": kind,
        "source": {"type": source_kind, "locator": locator, "native_id": native_id,
                   "rights": rights, "license": license_id, "training_opt_in": bool(training_opt_in)},
        "observed_at": observed_at or utc_now(),
        "captured_at": utc_now(),
        "evidence_level": evidence_level,
        "payload": sanitize_data(payload),
        "routing": infer_routing(kind, payload),
        "governance": {"training_eligible": False, "curation_state": "quarantined",
                       "reason": "Collection does not establish correctness or training permission"},
    }

def validate_event(e: dict[str, Any]) -> None:
    if not isinstance(e, dict):
        raise ValueError("Event must be an object")
    if e.get("schema_version") != SCHEMA_VERSION or not str(e.get("event_id", "")).startswith("kf_"):
        raise ValueError("Invalid event schema/id")
    source = e.get("source")
    if not isinstance(source, dict) or source.get("rights") not in RIGHTS:
        raise ValueError("Missing rights declaration")
    if not isinstance(e.get("governance"), dict) or e["governance"].get("training_eligible") is not False:
        raise ValueError("Collector events must not declare training eligibility")
    if not isinstance(e.get("payload"), dict):
        raise ValueError("payload must be an object")
    for name in ("kind",):
        if not isinstance(e.get(name), str) or not e[name] or len(e[name]) > 80:
            raise ValueError("Invalid event kind")
    for name in ("type", "locator", "native_id"):
        if not isinstance(source.get(name), str) or not source[name] or len(source[name]) > 4096:
            raise ValueError("Invalid source field")
    if type(source.get('training_opt_in')) is not bool:
        raise ValueError('Invalid training permission flag')
    expected = hashlib.sha256(json.dumps([SCHEMA_VERSION, e["kind"], source["type"], source["locator"], source["native_id"]],
                                        ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()[:32]
    if e["event_id"] != 'kf_' + expected:
        raise ValueError("Event ID does not match source identity")
    def bounded(value: Any, depth: int = 0) -> None:
        if depth > 16:
            raise ValueError("Event nesting exceeds limit")
        if isinstance(value, dict):
            if len(value) > 1000: raise ValueError("Event object exceeds limit")
            for key, item in value.items():
                if not isinstance(key, str): raise ValueError("Event keys must be strings")
                bounded(item, depth + 1)
        elif isinstance(value, list):
            if len(value) > 1000: raise ValueError("Event list exceeds limit")
            for item in value: bounded(item, depth + 1)
        elif not isinstance(value, (str, int, float, bool, type(None))):
            raise ValueError("Unsupported event value")
    bounded(e)
    if len(json.dumps(e, ensure_ascii=False).encode()) > 120_000:
        raise ValueError("Event exceeds 120KB cap")
