import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer

from kausen_feed.events import make_event, validate_event
from kausen_feed.routing import infer_routing
from kausen_feed.safety import safe_path, safe_diff, sanitize_text
from kausen_feed.storage import connect, add_events, approve, export_approved, counts, pending, mark_sent, read_feed
from kausen_feed.transport import flush
from kausen_feed.collectors import local_git, github_prs, rss_references
from kausen_feed.receiver import FeedHandler

class KausenTests(unittest.TestCase):
    def test_sensitive_paths_and_content(self):
        self.assertFalse(safe_path('config/.env.production'))
        self.assertFalse(safe_path('services/private.pem'))
        self.assertTrue(safe_path('src/api/server.py'))
        token = 'ghp_' + 'A' * 35
        self.assertNotIn(token, sanitize_text('key=' + token))
        diff = ('diff --git a/.env b/.env\n+SECRET=abcdeABCDE\n'
                'diff --git a/src/app.py b/src/app.py\n+x = 1\n')
        safe = safe_diff(diff)
        self.assertNotIn('SECRET=', safe)
        self.assertIn('src/app.py', safe)

    def test_event_fingerprint_and_training_disabled(self):
        e = make_event(kind='github_pr', source_kind='github', locator='repo', native_id='42',
                       payload={'message': 'test'}, rights='metadata_only')
        e2 = make_event(kind='github_pr', source_kind='github', locator='repo', native_id='42',
                        payload={'message': 'changed'}, rights='metadata_only')
        self.assertEqual(e['event_id'], e2['event_id'])
        validate_event(e)
        e['governance']['training_eligible'] = True
        with self.assertRaises(ValueError): validate_event(e)

    def test_receiver_storage_rejects_raw_secrets_conflicts_and_partial_batches(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = connect(Path(tmp) / 'receiver.sqlite')
            try:
                clean = make_event(kind='synthetic_demo', source_kind='local_demo', locator='fixture', native_id='1', payload={'message':'clean'}, rights='metadata_only')
                raw_secret = json.loads(json.dumps(clean))
                raw_secret['payload']['message'] = 'ghp_' + 'A' * 35
                with self.assertRaises(ValueError): add_events(db, [raw_secret])
                self.assertEqual(counts(db)['stored_events'], 0)
                conflict = json.loads(json.dumps(clean))
                conflict['payload']['message'] = 'different'
                with self.assertRaisesRegex(ValueError, 'Conflicting'):
                    add_events(db, [clean, conflict])
                self.assertEqual(counts(db)['stored_events'], 0)
                self.assertEqual(add_events(db, [clean]), (1, 0))
                self.assertEqual(add_events(db, [clean]), (0, 1))
                tampered = json.loads(json.dumps(clean))
                tampered['event_id'] = 'kf_' + '0' * 32
                with self.assertRaises(ValueError): add_events(db, [tampered])
            finally: db.close()

    def test_http_intake_rejects_raw_secret_without_echoing_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            FeedHandler.db_path = str(Path(tmp) / 'receiver.sqlite')
            FeedHandler.token = None
            server = ThreadingHTTPServer(('127.0.0.1', 0), FeedHandler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                event = make_event(kind='synthetic_demo',source_kind='local_demo',locator='fixture',native_id='secret',payload={},rights='metadata_only')
                token = 'ghp_' + 'A' * 35
                event['payload']['raw'] = token
                body = json.dumps({'events':[event]}).encode()
                request = urllib.request.Request(f'http://127.0.0.1:{server.server_port}/v1/ingest/events',data=body,headers={'Content-Type':'application/json'})
                with self.assertRaises(urllib.error.HTTPError) as exc:
                    urllib.request.urlopen(request)
                self.assertEqual(exc.exception.code,400)
                self.assertNotIn(token,exc.exception.read().decode())
                db=connect(FeedHandler.db_path)
                try: self.assertEqual(counts(db)['stored_events'],0)
                finally: db.close()
            finally:
                server.shutdown();server.server_close();thread.join(timeout=2)

    def test_nesting_limit_and_forged_verification_cannot_enable_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = connect(Path(tmp) / 'receiver.sqlite')
            try:
                nested = make_event(kind='synthetic_demo', source_kind='local_demo', locator='fixture', native_id='deep', payload={}, rights='metadata_only')
                value = 'end'
                for _ in range(20): value = {'inner': value}
                nested['payload']['deep'] = value
                with self.assertRaisesRegex(ValueError, 'nesting'): add_events(db, [nested])
                forged = make_event(kind='verification', source_kind='local_test', locator='/owned/repo', native_id='fake',
                                    payload={'exit_code':0,'dirty_worktree':False},rights='owned',training_opt_in=True)
                add_events(db,[forged])
                with self.assertRaisesRegex(ValueError,'disabled'):
                    approve(db,forged['event_id'],'Manually reviewed test',None)
                with self.assertRaisesRegex(ValueError,'disabled'):
                    export_approved(db,Path(tmp)/'export.jsonl')
            finally: db.close()

    def test_outbox_receiver_and_idempotent_delivery(self):
        with tempfile.TemporaryDirectory() as tmp:
            FeedHandler.db_path = str(Path(tmp) / 'inbox.sqlite')
            FeedHandler.token = None
            server = ThreadingHTTPServer(('127.0.0.1', 0), FeedHandler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                e = make_event(kind='synthetic_demo', source_kind='local_demo', locator='test', native_id='1', payload={}, rights='metadata_only')
                db = connect(Path(tmp) / 'outbox.sqlite')
                try:
                    add_events(db, [e], table='outbox')
                    url = f'http://127.0.0.1:{server.server_port}/v1/ingest/events'
                    self.assertEqual(flush(db, url)['sent'], 1)
                    self.assertEqual(flush(db, url)['sent'], 0)
                finally: db.close()
                with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}/health') as resp:
                    status = json.load(resp)
                self.assertEqual(status['stored_events'], 1)
            finally:
                server.shutdown(); server.server_close(); thread.join(timeout=2)

    def test_training_approval_and_export_remain_disabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = connect(Path(tmp) / 'events.sqlite')
            try:
                commit = make_event(kind='git_commit', source_kind='local_git', locator='/owned/repo', native_id='abc',
                                    payload={'commit': 'abc', 'patch_excerpt': 'x'}, rights='owned', training_opt_in=True)
                passed = make_event(kind='verification', source_kind='local_test', locator='/owned/repo', native_id='run1',
                                    payload={'commit': 'abc', 'exit_code': 0, 'dirty_worktree': False},
                                    rights='owned', training_opt_in=True)
                unverified = make_event(kind='github_pr', source_kind='github', locator='https://github.com/u/r', native_id='1',
                                        payload={'merged': True}, rights='metadata_only')
                add_events(db, [commit, passed, unverified])
                with self.assertRaises(ValueError): approve(db, commit['event_id'], 'Reviewed with tests', None)
                with self.assertRaisesRegex(ValueError, 'disabled'):
                    approve(db, commit['event_id'], 'Reviewed all changes, explicit permission', passed['event_id'])
                with self.assertRaises(ValueError): approve(db, unverified['event_id'], 'Reviewed for training', None)
                output = Path(tmp) / 'approved.jsonl'
                with self.assertRaisesRegex(ValueError, 'disabled'):
                    export_approved(db, output)
                self.assertFalse(output.exists())
            finally: db.close()


    def test_feed_cursor_and_routing_hints(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = connect(Path(tmp) / 'receiver.sqlite')
            try:
                events = [make_event(kind='git_commit', source_kind='local_git', locator='/demo', native_id=str(i),
                                     payload={'subject': 'Fix API schema regression'}, rights='owned') for i in range(3)]
                add_events(db, events)
                first = read_feed(db, after=0, limit=2)
                self.assertEqual(first['count'], 2)
                self.assertTrue(first['has_more'])
                second = read_feed(db, after=first['next_cursor'], limit=2)
                self.assertEqual(second['count'], 1)
                self.assertFalse(second['has_more'])
                self.assertIn('atlas', first['events'][0]['routing']['products'])
                self.assertIn('verdict', first['events'][0]['routing']['products'])
                self.assertFalse(first['events'][0]['governance']['training_eligible'])
            finally:
                db.close()

    def test_authenticated_feed_endpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            FeedHandler.db_path = str(Path(tmp) / 'receiver.sqlite')
            FeedHandler.token = 'testtoken'
            server = ThreadingHTTPServer(('127.0.0.1', 0), FeedHandler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                e = make_event(kind='synthetic_demo', source_kind='local_demo', locator='test',
                               native_id='endpoint', payload={'message': 'hello'}, rights='metadata_only')
                db = connect(FeedHandler.db_path)
                try: add_events(db, [e])
                finally: db.close()
                url = f'http://127.0.0.1:{server.server_port}/v1/feed/events?after=0&limit=10'
                with self.assertRaises(urllib.error.HTTPError) as exc:
                    urllib.request.urlopen(url)
                self.assertEqual(exc.exception.code, 401)
                request = urllib.request.Request(url, headers={'Authorization':'Bearer testtoken'})
                with urllib.request.urlopen(request) as response:
                    out = json.load(response)
                self.assertEqual(out['count'], 1)
                self.assertEqual(out['events'][0]['event_id'], e['event_id'])
            finally:
                server.shutdown(); server.server_close(); thread.join(timeout=2)
                FeedHandler.token = None

    def test_local_git_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / 'repo '; repo.mkdir()
            cmds = [['git', 'init', '-q'], ['git','config','user.email','test@example.com'],
                    ['git','config','user.name','Test']]
            for cmd in cmds: subprocess.run(cmd, cwd=repo, check=True, capture_output=True)
            (repo / 'hello.py').write_text('print("hello")\n')
            (repo / '.env').write_text('PASSWORD=notreal-secret\n')
            subprocess.run(['git','add','.'], cwd=repo, check=True, capture_output=True)
            subprocess.run(['git','commit','-m','initial'], cwd=repo, check=True, capture_output=True)
            events = list(local_git({'path': str(repo), 'rights':'owned', 'include_patches':True, 'max_commits':3}))
            self.assertEqual(len(events), 1)
            patch = events[0]['payload']['patch_excerpt']
            self.assertIn('hello.py', patch)
            self.assertNotIn('notreal-secret', patch)
            self.assertNotIn('.env', patch)
            self.assertEqual(events[0]['payload']['outcome'], 'commit_exists_not_verified')
            self.assertEqual(events[0]['source']['locator'], str(repo.resolve()))


    def test_github_pr_metadata_only_never_includes_patch(self):
        pr = {"number": 7, "merged_at": "2026-10-13T08:00:00Z", "updated_at": "2026-10-13T08:00:00Z",
              "html_url": "https://github.com/acme/app/pull/7", "title": "Fix regression", "body": "Fixes race",
              "base": {"sha": "base"}, "head": {"sha": "head"}}
        files = [{"filename": "src/api.py", "status": "modified", "additions": 3, "deletions": 1,
                  "patch": "SECRET=do-not-ingest"}]
        with patch('kausen_feed.collectors._http_json', side_effect=[[pr], files]):
            events = list(github_prs({"repo":"acme/app", "rights":"metadata_only", "include_patches":True,
                                      "max_pulls":10, "since_days": 365}))
        self.assertEqual(len(events), 1)
        self.assertNotIn('patch_excerpt', events[0]['payload'])
        self.assertEqual(events[0]['payload']['outcome'], 'merged_not_verified')
        self.assertFalse(events[0]['governance']['training_eligible'])

    def test_rss_collects_titles_not_bodies(self):
        import io
        feed = b'''<rss><channel><item><title>Release</title><link>https://example.com/post</link><guid>1</guid><description>Copyright article text not collected</description></item></channel></rss>'''
        with patch('kausen_feed.collectors.urllib.request.urlopen', return_value=io.BytesIO(feed)):
            events = list(rss_references({"url": "https://example.com/feed.xml"}))
        self.assertEqual(len(events), 1)
        self.assertIn('title', events[0]['payload'])
        self.assertNotIn('Copyright article text', json.dumps(events))
        self.assertEqual(events[0]['source']['rights'], 'reference_only')

if __name__ == '__main__': unittest.main()
