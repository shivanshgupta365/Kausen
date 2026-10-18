"""One-shot local Core to Feed intake. No collector, listener or network use."""
from __future__ import annotations
import argparse
import json
import sys
import sqlite3
from pathlib import Path
from urllib.parse import quote
from .storage import add_events, connect
from .events import make_event

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', required=True)
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    try:
        if args.audit:
            target = Path(args.db).expanduser().resolve()
            if not target.is_file():
                print(json.dumps({'schema':'kausen.curator.audit.v1','stored':0,'quarantined':0,'eligible':0,'reasons':[],'exportEnabled':False}))
                return 0
            db = sqlite3.connect('file:' + quote(str(target), safe='/') + '?mode=ro', uri=True)
            try:
                stored = db.execute('SELECT COUNT(*) FROM events').fetchone()[0]
                quarantined = db.execute("SELECT COUNT(*) FROM curation WHERE state='quarantined'").fetchone()[0]
                eligible = db.execute('SELECT COUNT(*) FROM curation WHERE training_eligible=1').fetchone()[0]
                reasons = [{'reason':r,'count':n} for r,n in db.execute('SELECT reason,COUNT(*) FROM curation GROUP BY reason ORDER BY reason')]
            finally: db.close()
            print(json.dumps({'schema':'kausen.curator.audit.v1','stored':stored,'quarantined':quarantined,'eligible':eligible,'reasons':reasons,'exportEnabled':False}))
            return 0
        raw = sys.stdin.buffer.read(4_000_001)
        if len(raw) > 4_000_000:
            raise ValueError('Batch exceeds limit')
        batch = json.loads(raw)
        supplied = batch.get('events') if isinstance(batch, dict) else None
        if not isinstance(supplied, list) or not 0 < len(supplied) <= 50:
            raise ValueError('Expected 1 to 50 events')
        events = []
        for item in supplied:
            if not isinstance(item, dict) or item.get('schema_version') != 'kausen.feed.event.v1' or item.get('kind') != 'core_evidence' or not isinstance(item.get('source'), dict) or not isinstance(item.get('payload'), dict):
                raise ValueError('Invalid Core envelope')
            source = item['source']
            if source.get('type') != 'kausen_core' or source.get('rights') != 'metadata_only' or source.get('training_opt_in') is not False:
                raise ValueError('Invalid Core source')
            events.append(make_event(kind='core_evidence', source_kind='kausen_core', locator=source['locator'], native_id=source['native_id'], payload=item['payload'], rights='metadata_only'))
        db = connect(args.db)
        try:
            inserted, duplicates = add_events(db, events)
            receipts = []
            for event in events:
                row = db.execute('SELECT r.receipt_id,c.state,c.reason,c.training_eligible FROM consumer_receipts r JOIN curation c USING(event_id) WHERE r.consumer=? AND r.event_id=?', ('core', event['event_id'])).fetchone()
                if not row:
                    raise ValueError('Missing Core receipt')
                receipts.append({'eventId':event['event_id'],'receiptId':row[0], 'curation':{'state':row[1], 'reason':row[2], 'trainingEligible':bool(row[3])}})
        finally:
            db.close()
        print(json.dumps({'schema':'kausen.feed.receipt.v1','inserted':inserted,'duplicates':duplicates,'receipts':receipts}, separators=(',',':')))
        return 0
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        print('Local Feed intake rejected the batch', file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
