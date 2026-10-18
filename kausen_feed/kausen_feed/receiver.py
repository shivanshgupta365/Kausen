"""Loopback-only Kausen Feed receiver, contract POST /v1/ingest/events."""
from __future__ import annotations
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .storage import connect, add_events, counts, read_feed
from urllib.parse import urlsplit, parse_qs

MAX_BODY_BYTES = 4_000_000

class FeedHandler(BaseHTTPRequestHandler):
    db_path = './.kausen-feed/receiver.sqlite'
    token = None

    def _send(self, status: int, payload: dict):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self) -> bool:
        return not self.token or hmac.compare_digest(
            self.headers.get('Authorization', ''), f'Bearer {self.token}')

    def do_GET(self):
        route = urlsplit(self.path)
        if route.path == '/health':
            db = connect(self.db_path)
            try:
                self._send(200, {"ok": True, "service": "kausen-feed", **counts(db)})
            finally:
                db.close()
        elif route.path == '/v1/feed/events':
            if not self._authorized():
                return self._send(401, {"error": "Unauthorized"})
            try:
                params = parse_qs(route.query)
                after = int(params.get('after', ['0'])[0])
                limit = int(params.get('limit', ['50'])[0])
                kind = params.get('kind', [None])[0]
                db = connect(self.db_path)
                try:
                    result = read_feed(db, after=after, limit=limit, kind=kind)
                finally:
                    db.close()
                self._send(200, {"ok": True, **result})
            except (ValueError, TypeError):
                self._send(400, {"error": "Invalid feed query"})
        else:
            self._send(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != '/v1/ingest/events':
            return self._send(404, {"error": "Not found"})
        if not self._authorized():
            return self._send(401, {"error": "Unauthorized"})
        try:
            content_length = int(self.headers.get('Content-Length', '0'))
            if not 0 < content_length <= MAX_BODY_BYTES:
                return self._send(413, {"error": "Invalid batch size"})
            data = json.loads(self.rfile.read(content_length))
            if not isinstance(data, dict) or not isinstance(data.get('events'), list) or len(data['events']) > 50:
                return self._send(400, {"error": "Expected <= 50 events"})
            db = connect(self.db_path)
            try:
                inserted, duplicate = add_events(db, data['events'])
            finally:
                db.close()
            return self._send(200, {"ok": True, "inserted": inserted, "duplicates": duplicate, "received": len(data['events'])})
        except (ValueError, KeyError, TypeError):
            return self._send(400, {"error": "Invalid or unsafe event batch"})
        except Exception:
            return self._send(500, {"error": "Receiver failed; check local logs"})

def serve(host: str, port: int, db_path: str):
    if host not in ('127.0.0.1', 'localhost', '::1'):
        raise ValueError("Receiver only binds loopback in v0.3")
    FeedHandler.db_path = db_path
    FeedHandler.token = os.environ.get('KAUSEN_INGEST_TOKEN')
    server = ThreadingHTTPServer((host, port), FeedHandler)
    print(f"Kausen Feed listening at http://{host}:{port}; DB: {db_path}", flush=True)
    print("API endpoint: POST /v1/ingest/events; training disabled by default", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
