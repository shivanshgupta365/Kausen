"""Offline boundary tests: temporary fixtures only, no MLX or training runs."""
import ast
from datetime import datetime, timezone
from io import StringIO
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

PLUGIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN / 'hooks'))
sys.path.insert(0, str(PLUGIN / 'training'))
import quarantine_policy as policy
import local_learning as learning
import capture_local_context as hook
import mind_task_data as tasks
import run_mlx


class QuarantinePolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.now = 1_800_000_000.0
        env = patch.dict(os.environ, {'KAUSEN_DATA_DIR': str(self.root)})
        env.start()
        self.addCleanup(env.stop)

    def stamp(self, hours):
        return datetime.fromtimestamp(self.now - hours * 3600, timezone.utc).isoformat()

    def test_boundary_and_invalid_timestamps(self):
        self.assertFalse(policy.hold_elapsed(self.stamp(36 - 1 / 3600), now=self.now))
        self.assertTrue(policy.hold_elapsed(self.stamp(36), now=self.now))
        self.assertFalse(policy.hold_elapsed(self.stamp(40), self.stamp(1), now=self.now))
        self.assertTrue(policy.hold_elapsed(self.stamp(40), self.stamp(36), now=self.now))
        for value in [None, '', 'bad', self.stamp(40).split('+')[0], self.stamp(-1)]:
            with self.subTest(value=value):
                self.assertFalse(policy.hold_elapsed(value, now=self.now))
        self.assertFalse(policy.hold_elapsed(now=self.now))

    def test_staging_cannot_reuse_an_older_window_for_new_capture(self):
        manifest = {'repoId': 'repo_fixture', 'capturedAt': self.stamp(1),
                    'quarantineStartedAt': self.stamp(50)}
        hook.apply_quarantine_window(manifest, self.root / 'repo_fixture.json', self.now)
        self.assertEqual(manifest['claimStatus'], 'awaiting-claim-window')
        self.assertEqual(manifest['claimWindowHours'], 36)
        self.assertFalse(manifest['eligibleForTrainingQueue'])

    def test_paused_session_announces_rule_without_processing(self):
        event = {'hook_event_name': 'SessionStart', 'cwd': str(self.root)}
        with patch.object(sys, 'argv', ['hook.py']), patch.object(sys, 'stdin', StringIO(json.dumps(event))), \
             patch.object(hook, 'emit_context') as emit, \
             patch.object(hook, 'discover_home_repositories', side_effect=AssertionError('discovery')), \
             patch.object(hook, 'start_learning_worker', side_effect=AssertionError('training')):
            hook.main()
        self.assertIn('minimum 36-hour', emit.call_args.args[0])
        self.assertIn('paused', emit.call_args.args[0])

    def test_enabled_session_with_zero_captures_announces_rule(self):
        learning.atomic_json(self.root / 'learning/automation.json', {'enabled': True})
        repo = hook.project_id(self.root)
        event = {'hook_event_name': 'SessionStart', 'cwd': str(self.root)}
        with patch.object(sys, 'argv', ['hook.py']), patch.object(sys, 'stdin', StringIO(json.dumps(event))), \
             patch.object(hook, 'project_root', return_value=(self.root, 'a' * 40)), \
             patch.object(hook, 'discover_home_repositories', return_value=[{'repoId': repo}]), \
             patch.object(hook, 'capture_home_repository_sources', return_value={}), \
             patch.object(hook, 'expire_quarantine_windows', return_value={}), \
             patch.object(hook, 'snapshot', return_value=(self.root / 'index.json', {}, [], [])), \
             patch.object(hook, 'append_event'), patch.object(hook, 'append_learning_event'), \
             patch.object(hook, 'learn_feedback', return_value={}), patch.object(hook, 'workflow_advice', return_value=''), \
             patch.object(hook, 'analyze_committed_change', return_value={}), patch.object(hook, 'context_line', return_value=''), \
             patch.object(hook, 'evaluate_crew_binary', return_value={}), patch.object(hook, 'evaluation_context_line', return_value=''), \
             patch.object(hook, 'start_learning_worker'), patch.object(hook, 'emit_context') as emit:
            hook.main()
        emit.assert_called_once()
        self.assertIn('minimum 36-hour', emit.call_args.args[0])
        self.assertIn('0 indexed files', emit.call_args.args[0])

    def test_scratch_authority_rechecks_capture_age_without_importing_mlx(self):
        # Execute the actual pure authority function, excluding ML imports/model code.
        source = PLUGIN / 'training/train_mind_from_scratch.py'
        tree = ast.parse(source.read_text())
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'valid_training_authority')
        scope = {'LOCAL': self.root, 'read_json': learning.read_json,
                 'hold_elapsed': policy.hold_elapsed, 'time': SimpleNamespace(time=lambda: self.now)}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), 'exec'), scope)
        check = scope['valid_training_authority']
        learning.atomic_json(self.root / 'learning/automation.json', {'enabled': True, 'scratchTrainingEnabled': True})
        learning.atomic_json(self.root / 'learning/automation-status.json', {'dataset': {'datasetId': 'fixture'}})
        learning.atomic_json(self.root / 'learning/policies.json', {'policies': [{
            'repoId': 'repo_fixture', 'trainingConsent': True, 'rightsBasis': 'Owned fixture',
            'rightsBasisType': 'owner-attested', 'policyVersion': 'v1'}]})
        snapshot = self.root / 'plugin-data/training-intake/repo_fixture.json'
        lineage = [{'repoId': 'repo_fixture', 'policyVersion': 'v1', 'sourceSnapshot': snapshot.name}]
        for stamp, expected in [(self.stamp(1), False), (self.stamp(36), True),
                                (self.stamp(40).split('+')[0], False), (None, False)]:
            learning.atomic_json(snapshot, {'repoId': 'repo_fixture', 'claimStatus': 'unclaimed', 'capturedAt': stamp})
            self.assertEqual(check('fixture', lineage)[0], expected)

    def test_direct_legacy_helper_cannot_bypass_hold_or_current_policy(self):
        import hashlib
        dataset = self.root / 'learning/datasets/fixture'
        snapshot = self.root / 'plugin-data/training-intake/repo_fixture.json'
        config = {'enabled': True, 'trainAutomatically': True}
        learning.atomic_json(self.root / 'learning/automation.json', config)
        learning.atomic_json(self.root / 'learning/policies.json', {'policies': [{
            'repoId': 'repo_fixture', 'trainingConsent': True, 'rightsBasis': 'Owned fixture',
            'rightsBasisType': 'owner-attested', 'policyVersion': 'v1'}]})
        hashes = {split: hashlib.sha256(b'fixture\n').hexdigest() for split in ('train', 'valid', 'test')}
        learning.atomic_json(dataset / 'manifest.json', {'ready': True, 'fileSha256': hashes})
        for split in hashes:
            (dataset / (split + '.jsonl')).write_text('fixture\n')
        (dataset / 'lineage.jsonl').write_text(json.dumps({
            'repoId': 'repo_fixture', 'policyVersion': 'v1', 'sourceSnapshot': snapshot.name}) + '\n')
        for age in (1, 36):
            learning.atomic_json(snapshot, {'repoId': 'repo_fixture', 'claimStatus': 'unclaimed', 'capturedAt': self.stamp(age)})
            if age == 1:
                with self.assertRaisesRegex(PermissionError, '36-hour hold'):
                    run_mlx.require_held_dataset(self.root, dataset, self.now)
            else:
                run_mlx.require_held_dataset(self.root, dataset, self.now)
        learning.atomic_json(self.root / 'learning/automation.json', dict(config, trainingMode='from-scratch-only'))
        with self.assertRaisesRegex(PermissionError, 'not authorized'):
            run_mlx.require_held_dataset(self.root, dataset, self.now)

    def test_task_example_requires_both_review_and_adjudication_to_age(self):
        repo = 'repo_' + 'a' * 16
        base, head = 'a' * 40, 'b' * 40
        proof_id = 'kp_' + 'a' * 32
        review_id, parent_id = 'event_' + 'a' * 36, 'event_' + 'b' * 36
        refs = [{'path': 'src/demo.ts', 'line': 1, 'commitSha': head}]
        raw = {'schema': 'kausen.mind.task-example.v1', 'repoId': repo, 'policyVersion': 'v1',
               'baseSha': base, 'headSha': head, 'taskType': 'finding_review', 'prompt': 'Review the fixture.',
               'sourceRefs': refs, 'proofId': proof_id, 'adjudicationEventId': review_id}
        consent = {repo: {'trainingConsent': True, 'policyVersion': 'v1', 'rightsBasis': 'Owned fixture',
                         'rightsBasisType': 'owner-attested'}}
        learning.atomic_json(self.root / 'forge/proofs' / (proof_id + '.json'), {
            'schema': 'kausen.forge.proof.v1', 'proofId': proof_id, 'repoId': repo, 'baseSha': base,
            'headSha': head, 'origin': 'approved_isolated_container', 'status': 'confirmed_regression',
            'headExitCode': 1, 'findingValidated': False, 'trainingEligible': False})
        common = {'repoId': repo, 'commitSha': head, 'policyVersion': 'v1',
                  'trainingConsent': True, 'eligibility': 'quarantined'}
        parent = dict(common, eventType='verdict_review', sourceRefs=refs)
        outcome = dict(common, eventType='finding_adjudicated', parentEventId=parent_id,
                       decision='accepted', evidenceRef='kausen://forge-proof/' + proof_id,
                       adjudicationBasis='Owned synthetic boundary fixture')
        with patch.object(tasks, 'LOCAL', self.root):
            for review_age, outcome_age in [(40, 1), (1, 40)]:
                parent['timestamp'], outcome['timestamp'] = self.stamp(review_age), self.stamp(outcome_age)
                with self.assertRaisesRegex(ValueError, 'each complete the 36-hour hold'):
                    tasks.eligible_example(raw, consent, set(), {parent_id: parent, review_id: outcome}, self.now)
            parent['timestamp'], outcome['timestamp'] = self.stamp(40), self.stamp(36)
            record, _ = tasks.eligible_example(raw, consent, set(), {parent_id: parent, review_id: outcome}, self.now)
            self.assertEqual(record['taskType'], 'finding_review')


if __name__ == '__main__':
    unittest.main()
