from __future__ import annotations
import json
import os
import sqlite3
from pathlib import Path
from typing import Iterable
from .events import validate_event
from .safety import sanitize_data
from .evidence import validate_evidence

def connect(path: str | Path) -> sqlite3.Connection:
    path = Path(path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.parent.name == '.kausen-feed':
        os.chmod(path.parent, 0o700)
    db = sqlite3.connect(str(path), timeout=20)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("CREATE TABLE IF NOT EXISTS events (event_id TEXT PRIMARY KEY, event_json TEXT NOT NULL, kind TEXT NOT NULL, source_type TEXT NOT NULL, approved INTEGER NOT NULL DEFAULT 0, linked_verification TEXT, approval_note TEXT, inserted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    db.execute("CREATE TABLE IF NOT EXISTS outbox (event_id TEXT PRIMARY KEY, event_json TEXT NOT NULL, sent INTEGER NOT NULL DEFAULT 0)")
    db.execute("CREATE TABLE IF NOT EXISTS consumer_receipts (consumer TEXT NOT NULL, event_id TEXT NOT NULL, content_digest TEXT NOT NULL, receipt_id TEXT NOT NULL, PRIMARY KEY(consumer,event_id))")
    db.execute("CREATE TABLE IF NOT EXISTS curation (event_id TEXT PRIMARY KEY, state TEXT NOT NULL, reason TEXT NOT NULL, training_eligible INTEGER NOT NULL DEFAULT 0)")
    db.commit()
    return db

def add_events(db: sqlite3.Connection, events: Iterable[dict], table: str = "events") -> tuple[int, int]:
    created, repeated = 0, 0
    def same_content(left: dict, right: dict) -> bool:
        return {k:v for k,v in left.items() if k not in ('observed_at','captured_at')} == {k:v for k,v in right.items() if k not in ('observed_at','captured_at')}
    with db:
        for event in events:
            validate_event(event)
            if sanitize_data(event) != event:
                raise ValueError("Event contains sensitive or oversized fields")
            evidence = event['payload'].get('evidence') if event['kind'] == 'core_evidence' else None
            if event['kind'] == 'core_evidence':
                validate_evidence(evidence)
                if event['source']['type'] != 'kausen_core' or event['source']['rights'] != 'metadata_only' or event['source']['native_id'] != evidence['evidenceId'] or event['source']['locator'] != evidence['repository']['locator'] or event['source'].get('training_opt_in') is not False:
                    raise ValueError('Core evidence source mismatch')
            serialized = json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
            if table == "events":
                prior = db.execute("SELECT event_json FROM events WHERE event_id=?", (event['event_id'],)).fetchone()
                if prior and not same_content(json.loads(prior[0]), event):
                    raise ValueError('Conflicting event ID')
                cur = db.execute("INSERT OR IGNORE INTO events(event_id,event_json,kind,source_type) VALUES (?,?,?,?)",
                                 (event['event_id'], serialized, event['kind'], event['source']['type']))
                if evidence:
                    import hashlib
                    digest = evidence['contentDigest']
                    receipt_id = 'kr_' + hashlib.sha256(('core:'+event['event_id']+':'+digest).encode()).hexdigest()[:32]
                    db.execute("INSERT OR IGNORE INTO consumer_receipts(consumer,event_id,content_digest,receipt_id) VALUES (?,?,?,?)",
                               ('core',event['event_id'],digest,receipt_id))
                    db.execute("INSERT OR IGNORE INTO curation(event_id,state,reason,training_eligible) VALUES (?,?,?,0)",
                               (event['event_id'],'quarantined','training_disabled_no_verified_outcome'))
            elif table == "outbox":
                prior = db.execute("SELECT event_json FROM outbox WHERE event_id=?", (event['event_id'],)).fetchone()
                if prior and not same_content(json.loads(prior[0]), event):
                    raise ValueError('Conflicting event ID')
                cur = db.execute("INSERT OR IGNORE INTO outbox(event_id,event_json) VALUES (?,?)",
                                 (event['event_id'], serialized))
            else:
                raise ValueError("Unknown table")
            created += int(cur.rowcount == 1)
            repeated += int(cur.rowcount != 1)
    return created, repeated

def pending(db: sqlite3.Connection, limit: int = 50) -> list[dict]:
    return [json.loads(row[0]) for row in db.execute("SELECT event_json FROM outbox WHERE sent=0 ORDER BY rowid LIMIT ?", (limit,))]

def mark_sent(db: sqlite3.Connection, ids: list[str]) -> None:
    with db:
        db.executemany("UPDATE outbox SET sent=1 WHERE event_id=?", ((i,) for i in ids))

def counts(db: sqlite3.Connection) -> dict:
    return {
        "stored_events": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
        "approved_events": db.execute("SELECT COUNT(*) FROM events WHERE approved=1").fetchone()[0],
        "pending_outbox": db.execute("SELECT COUNT(*) FROM outbox WHERE sent=0").fetchone()[0],
    }

def list_events(db: sqlite3.Connection, limit: int = 30):
    rows = db.execute("SELECT event_id,kind,source_type,approved,inserted_at FROM events ORDER BY inserted_at DESC, rowid DESC LIMIT ?", (limit,))
    return [dict(event_id=r[0], kind=r[1], source=r[2], approved=bool(r[3]), inserted_at=r[4]) for r in rows]

def approve(db: sqlite3.Connection, event_id: str, reason: str, verification_id: str | None) -> str:
    """Legacy approval is closed until Forge proof and current consent are enforceable."""
    raise ValueError('Training approval is disabled until verified proof and current consent are enforced')


def export_approved(db: sqlite3.Connection, target: str | Path) -> int:
    """No pre-existing approved flag may become an export while training is paused."""
    raise ValueError('Training export is disabled until verified proof and current consent are enforced')


def read_feed(db: sqlite3.Connection, *, after: int = 0, limit: int = 50,
              kind: str | None = None) -> dict:
    """Cursor-paginated feed for Kausen Core/Verdict/Atlas adapters.

    The cursor is a SQLite rowid; consumers persist it only after processing.
    All events remain unapproved observations unless explicitly curated.
    """
    if after < 0 or limit < 1 or limit > 100:
        raise ValueError("Invalid cursor/limit")
    params: list = [after]
    clause = "WHERE rowid > ?"
    if kind:
        clause += " AND kind = ?"
        params.append(kind)
    params.append(limit)
    rows = db.execute(
        f"SELECT rowid,event_json FROM events {clause} ORDER BY rowid ASC LIMIT ?", params
    ).fetchall()
    return {"events": [json.loads(row[1]) for row in rows],
            "next_cursor": rows[-1][0] if rows else after,
            "count": len(rows), "has_more": bool(rows and db.execute(
                "SELECT 1 FROM events WHERE rowid > ?" + (" AND kind = ?" if kind else "") + " LIMIT 1",
                ([rows[-1][0], kind] if kind else [rows[-1][0]])
            ).fetchone())}
