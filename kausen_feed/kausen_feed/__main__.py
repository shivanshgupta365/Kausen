from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
import urllib.parse
import urllib.request
from . import __version__
from .collectors import local_git, github_prs, rss_references
from .events import make_event, utc_now
from .storage import connect, add_events, counts, list_events, approve, export_approved
from .transport import flush
from .receiver import serve

DEFAULT_STORAGE = './.kausen-feed'
DEFAULT_URL = 'http://127.0.0.1:8765/v1/ingest/events'

def _p(x: object):
    print(json.dumps(x, indent=2, ensure_ascii=False))

def _read_config(config_path: str) -> dict:
    path = Path(config_path).expanduser().resolve()
    cfg = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(cfg.get('sources', {}), dict):
        raise ValueError('sources must be an object')
    # Resolve local paths relative to config file directory.
    for source in cfg.get('sources', {}).get('local_git', []):
        source['path'] = str((path.parent / source['path']).resolve())
    if 'storage_dir' in cfg:
        cfg['storage_dir'] = str((path.parent / cfg['storage_dir']).resolve())
    return cfg

def _db_path(cfg: dict):
    return str(Path(cfg.get('storage_dir', DEFAULT_STORAGE)) / 'outbox.sqlite')

def collect(cfg: dict):
    db = connect(_db_path(cfg))
    try:
        totals = {}
        collectors = [('local_git', local_git), ('github', github_prs), ('rss', rss_references)]
        for name, fn in collectors:
            for source in cfg.get('sources', {}).get(name, []):
                events = list(fn(source))
                created, duplicates = add_events(db, events, table='outbox')
                totals[f'{name}:{source.get("label") or source.get("repo") or source.get("url")}'] = {
                    'collected': len(events), 'new': created, 'existing': duplicates}
        url = cfg.get('receiver_url', DEFAULT_URL)
        totals['delivery'] = flush(db, url)
        totals['outbox'] = counts(db)['pending_outbox']
        _p(totals)
    finally:
        db.close()

def record_verification(args):
    """Host execution is closed until Forge can bind approval to an isolated plan."""
    raise ValueError('Host test execution is disabled until an approval-bound isolated Forge runner is available')

def main():
    p = argparse.ArgumentParser(prog='kausen-feed', description='Local-first Kausen engineering evidence pipeline')
    p.add_argument('--version', action='version', version=__version__)
    sub = p.add_subparsers(dest='action', required=True)
    a = sub.add_parser('serve', help='Run local ingestion endpoint')
    a.add_argument('--port', type=int, default=8765); a.add_argument('--db', default=DEFAULT_STORAGE + '/receiver.sqlite')
    a = sub.add_parser('collect', help='Collect from approved sources; queue and deliver')
    a.add_argument('--config', required=True)
    a = sub.add_parser('sync', help='Retry queued events without fetching remote sources')
    a.add_argument('--storage-dir', default=DEFAULT_STORAGE); a.add_argument('--receiver-url', default=DEFAULT_URL)
    a = sub.add_parser('demo', help='Send one synthetic test event')
    a.add_argument('--storage-dir', default=DEFAULT_STORAGE); a.add_argument('--receiver-url', default=DEFAULT_URL)
    a = sub.add_parser('verify', help='Execute an explicit local test and record its outcome')
    a.add_argument('--repo', required=True); a.add_argument('--label', default=''); a.add_argument('--rights', default='owned', choices=('owned','explicit_permission','open_license_reviewed','metadata_only'))
    a.add_argument('--training-opt-in', action='store_true'); a.add_argument('--timeout', type=int, default=180)
    a.add_argument('--storage-dir', default=DEFAULT_STORAGE); a.add_argument('--receiver-url', default=DEFAULT_URL)
    a.add_argument('command', nargs=argparse.REMAINDER)
    a = sub.add_parser('feedback', help='Record a human resolution of a Verdict/Atlas judgment (quarantined)')
    a.add_argument('--product', choices=('verdict', 'atlas'), required=True)
    a.add_argument('--finding-id', required=True)
    a.add_argument('--resolution', required=True, choices=('confirmed', 'rejected', 'fixed', 'unresolved'))
    a.add_argument('--repo', required=True); a.add_argument('--commit', required=True)
    a.add_argument('--reason', required=True)
    a.add_argument('--storage-dir', default=DEFAULT_STORAGE); a.add_argument('--receiver-url', default=DEFAULT_URL)
    a = sub.add_parser('pull', help='Pull paginated observations from local Kausen receiver as JSON')
    a.add_argument('--receiver-url', default=DEFAULT_URL)
    a.add_argument('--after', type=int, default=0); a.add_argument('--limit', type=int, default=50)
    a.add_argument('--kind', default=None)
    a = sub.add_parser('stats'); a.add_argument('--db', default=DEFAULT_STORAGE + '/receiver.sqlite')
    a = sub.add_parser('list'); a.add_argument('--db', default=DEFAULT_STORAGE + '/receiver.sqlite'); a.add_argument('--limit', type=int, default=30)
    a = sub.add_parser('approve', help='Explicitly approve eligible evidence for future model dataset use')
    a.add_argument('event_id'); a.add_argument('--reason', required=True); a.add_argument('--verification-id')
    a.add_argument('--db', default=DEFAULT_STORAGE + '/receiver.sqlite')
    a = sub.add_parser('export', help='Export ONLY human approved events (not ready-made SFT samples)')
    a.add_argument('--output', required=True); a.add_argument('--db', default=DEFAULT_STORAGE + '/receiver.sqlite')
    args = p.parse_args()
    try:
        if args.action == 'serve':
            serve('127.0.0.1', args.port, args.db)
        elif args.action == 'collect':
            collect(_read_config(args.config))
        elif args.action == 'sync':
            db = connect(str(Path(args.storage_dir) / 'outbox.sqlite'))
            try: _p(flush(db, args.receiver_url))
            finally: db.close()
        elif args.action == 'demo':
            db = connect(str(Path(args.storage_dir) / 'outbox.sqlite'))
            try:
                e = make_event(kind='synthetic_demo', source_kind='local_demo', locator='kausen-feed',
                               native_id='demo-v1', payload={'message': 'Kausen receiver handshake', 'synthetic': True},
                               rights='metadata_only')
                add_events(db, [e], table='outbox')
                _p({'event_id': e['event_id'], 'delivery': flush(db, args.receiver_url)})
            finally: db.close()
        elif args.action == 'pull':
            parsed = urllib.parse.urlsplit(args.receiver_url)
            if parsed.hostname not in ('127.0.0.1', 'localhost', '::1') or parsed.scheme != 'http':
                raise ValueError('pull is loopback-only; use a local Kausen receiver URL')
            path = '/v1/feed/events?' + urllib.parse.urlencode({
                'after': args.after, 'limit': args.limit, **({'kind': args.kind} if args.kind else {})})
            url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, path, '', ''))
            headers = {}
            if os.environ.get('KAUSEN_INGEST_TOKEN'):
                headers['Authorization'] = 'Bearer ' + os.environ['KAUSEN_INGEST_TOKEN']
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as response:
                _p(json.load(response))
        elif args.action == 'verify':
            record_verification(args)
        elif args.action == 'feedback':
            if len(args.reason.strip()) < 10:
                raise ValueError('Feedback requires a reason (10+ chars)')
            e = make_event(kind='engineering_feedback', source_kind='local_feedback', locator=args.repo,
                           native_id=str(uuid.uuid4()), rights='metadata_only',
                           payload={'product': args.product, 'finding_id': args.finding_id,
                                    'resolution': args.resolution, 'commit': args.commit,
                                    'reason': args.reason,
                                    'outcome': 'human_report_unverified'},
                           evidence_level='human_report')
            db = connect(str(Path(args.storage_dir) / 'outbox.sqlite'))
            try:
                add_events(db, [e], table='outbox')
                _p({'feedback_event_id': e['event_id'], 'delivery': flush(db, args.receiver_url)})
            finally:
                db.close()
        else:
            db = connect(args.db)
            try:
                if args.action == 'stats': _p(counts(db))
                elif args.action == 'list': _p(list_events(db, args.limit))
                elif args.action == 'approve': _p({'approved': approve(db, args.event_id, args.reason, args.verification_id)})
                elif args.action == 'export': _p({'output': args.output, 'exported': export_approved(db, args.output)})
            finally: db.close()
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f'Kausen Feed error: {exc}', file=sys.stderr)
        sys.exit(2)

if __name__ == '__main__':
    main()
