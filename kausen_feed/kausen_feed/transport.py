from __future__ import annotations
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from .storage import pending, mark_sent

def flush(db, url: str) -> dict:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme == 'http' and parsed.hostname not in ('localhost', '127.0.0.1', '::1'):
        raise ValueError('Refusing to send engineering data to a non-loopback plaintext HTTP endpoint')
    if parsed.scheme not in ('http', 'https'):
        raise ValueError('Ingest URL must use http (loopback only) or https')
    sent = 0
    while True:
        events = pending(db, 50)
        if not events:
            break
        headers = {'Content-Type': 'application/json', 'User-Agent': 'KausenFeed/0.3'}
        token = os.environ.get('KAUSEN_INGEST_TOKEN')
        if token:
            headers['Authorization'] = f'Bearer {token}'
        body = json.dumps({'events': events}, ensure_ascii=False).encode('utf-8')
        request = urllib.request.Request(url, data=body, headers=headers, method='POST')
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                result = json.load(response)
                if not result.get('ok') or result.get('received') != len(events):
                    raise RuntimeError('Receiver did not acknowledge the entire batch')
        except (urllib.error.URLError, TimeoutError) as exc:
            return {'sent': sent, 'pending': sum(1 for _ in db.execute('SELECT event_id FROM outbox WHERE sent=0')),
                    'warning': f'Receiver unavailable; events remain in local outbox ({str(exc)[:120]})'}
        mark_sent(db, [event['event_id'] for event in events])
        sent += len(events)
    return {'sent': sent, 'pending': 0}
