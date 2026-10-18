import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'hooks'))
import local_learning as learning
import capture_local_context as hook
import crew_auto
from privacy_filter import path_allowed, sanitize_text


class LocalLearningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.env = patch.dict(os.environ, {'KAUSEN_DATA_DIR': str(self.root)})
        self.env.start()
        self.now = time.time()
        self.policy_store = {}

    def tearDown(self):
        self.env.stop(); self.temp.cleanup()

    def policy(self, repo, consent=True):
        p = {'repoId': repo, 'policyVersion': 'v1', 'trainingConsent': consent,
             'rightsBasisType': 'owner-attested', 'rightsBasis': 'Fixture ownership authorization',
             'licenseId': None}
        self.policy_store[repo] = p
        learning.atomic_json(self.root/'learning/policies.json', {'policies': list(self.policy_store.values())})
        return p

    def snapshot(self, repo='repo_example', age=37, folder='training-intake', text=None):
        self.policy(repo)
        captured=datetime.fromtimestamp(self.now-age*3600,timezone.utc).isoformat()
        content=text or 'export function fixture(x: number) { return x + 1; }\n' * 4
        value={'repoId':repo,'headCommit':'abc','capturedAt':captured,'claimStatus':'unclaimed',
               'files':{'src/demo.ts':{'content':content,'sha256':hashlib.sha256(content.encode()).hexdigest()}}}
        dest=self.root/'plugin-data'/folder/(repo+'.json')
        learning.atomic_json(dest,value)
        return dest

    def test_short_password_token_and_path_filters(self):
        for text in ['password = "x"', '"api_key": "short"', 'Authorization: Bearer abcdefghijk', 'https://user:pass@example.invalid/x']:
            self.assertIsNone(sanitize_text(text))
        for path in ['.env.local','.ssh/config','../escape.ts','/absolute.txt','.aws/config']:
            self.assertFalse(path_allowed(path))
        self.assertIn('[EMAIL]', sanitize_text('Contact person@example.invalid'))
        self.assertIsNotNone(sanitize_text('export const count = 12;'))

    def test_owner_authorization_is_sufficient_without_inventing_license(self):
        p=self.policy('repo_example')
        self.assertTrue(learning.authorized(p)); self.assertIsNone(p['licenseId'])
        p['trainingConsent']=False
        self.assertFalse(learning.authorized(p))

    def test_capture_does_not_follow_parent_symlink(self):
        project=self.root/'project'; outside=self.root/'outside'
        project.mkdir(); outside.mkdir(); (outside/'code.ts').write_text('export const a = 1;')
        (project/'linked').symlink_to(outside, target_is_directory=True)
        self.assertEqual(hook.read_record(project,Path('linked/code.ts'),10000),(None,0))

    def test_expiry_moves_before_cleanup_and_preserves_claims(self):
        old=self.snapshot(folder='quarantine')
        waiting=self.snapshot('repo_waiting',age=12,folder='quarantine')
        claimed=self.snapshot('repo_claimed',folder='quarantine')
        learning.atomic_json(claimed.with_name(claimed.stem+'.claim.json'), {'claimed':True})
        result=hook.expire_quarantine_windows(old.parent,self.root/'plugin-data/training-intake',self.now)
        self.assertEqual((result['staged'],result['cleaned'],result['claimed'],result['waiting']),(1,1,1,1))
        self.assertFalse(old.exists()); self.assertTrue(waiting.exists()); self.assertTrue(claimed.exists())
        self.assertEqual(len(list((self.root/'plugin-data/training-intake').glob('*.json'))),1)

    def test_failed_intake_write_preserves_original(self):
        source=self.snapshot(folder='quarantine')
        with patch.object(hook,'atomic_json',side_effect=OSError('fixture disk failure')):
            result=hook.expire_quarantine_windows(source.parent,self.root/'plugin-data/training-intake',self.now)
        self.assertEqual(result['errors'],1); self.assertTrue(source.exists())

    def test_pending_capture_is_not_replaced_or_timer_reset(self):
        source=self.snapshot(age=12,folder='quarantine'); original=source.read_bytes()
        learning.atomic_json(self.root/'learning/mac-collection-policy.json',{'captureRepositorySource':True})
        result=hook.capture_home_repository_sources([{'repoId':'repo_example','path':'/does/not/exist'}], self.root)
        self.assertEqual(result['skippedFresh'],1); self.assertEqual(source.read_bytes(),original)

    def test_dataset_rechecks_hold_current_consent_hash_and_secrets(self):
        self.snapshot('repo_clean')
        self.snapshot('repo_young',age=2)
        self.snapshot('repo_secret',text='password = "x"\n'+('a '*80))
        tampered=self.snapshot('repo_tampered'); data=learning.read_json(tampered)
        data['files']['src/demo.ts']['content']='changed'*100; learning.atomic_json(tampered,data)
        self.snapshot('repo_revoked'); self.policy('repo_revoked',False)
        _,report=learning.build_dataset(self.root,learning.policies(self.root),self.now)
        self.assertEqual(sum(report['counts'].values()),1)
        self.assertEqual(report['filesRejected'],2)
        self.assertFalse(report['ready'])

    def test_holdout_assignment_and_exact_deduplication(self):
        repos={}
        for n in range(1000):
            repo=f'repo_{n:016x}'; repos.setdefault(learning.repo_split(repo),repo)
            if len(repos)==3: break
        for split,repo in repos.items(): self.snapshot(repo,text=(f'export const {split} = 1;\n'*10))
        directory,report=learning.build_dataset(self.root,learning.policies(self.root),self.now)
        self.assertEqual(report['counts'],{'train':1,'valid':1,'test':1})
        lineage=[json.loads(x) for x in (directory/'lineage.jsonl').read_text().splitlines()]
        self.assertEqual(len({v['repoId'] for v in lineage}),3)
        self.snapshot('repo_duplicate',text=('export const train = 1;\n'*10))
        _,report=learning.build_dataset(self.root,learning.policies(self.root),self.now)
        self.assertEqual(sum(report['counts'].values()),3)
        self.assertEqual(report['duplicatesSkipped'],1)

    def test_malformed_or_late_claim_blocks_dataset(self):
        source=self.snapshot()
        claim=source.with_name(source.stem+'.claim.json'); claim.write_text('broken')
        _,report=learning.build_dataset(self.root,learning.policies(self.root),self.now)
        self.assertEqual(sum(report['counts'].values()),0)

    def test_feedback_uses_evidence_not_tool_success_and_is_revocable(self):
        self.policy('repo_feedback')
        stamp=datetime.fromtimestamp(self.now-37*3600,timezone.utc).isoformat()
        base={'repoId':'repo_feedback','trainingConsent':True,'policyVersion':'v1','timestamp':stamp}
        events=[dict(base,eventId='p1',eventType='verdict_review'),
                dict(base,eventId='f1',eventType='finding_adjudicated',parentEventId='p1',decision='accepted',adjudicationBasis='Replayed owned fixture',evidenceRef='test://owned/1'),
                dict(base,eventId='tool',eventType='codex_tool_activity',summary={'succeeded':True})]
        (self.root/'learning/events.jsonl').write_text('[]\n{"eventType":"finding_adjudicated"}\n'+''.join(json.dumps(e)+'\n' for e in events))
        learned=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertEqual(learned['trainedOutcomes'],1); self.assertEqual(learned['values'][0]['actionValue'],1)
        self.policy('repo_feedback',False)
        self.assertEqual(learning.learn_feedback(self.root,learning.policies(self.root),self.now)['trainedOutcomes'],0)

    def test_cross_project_advice_requires_adjudicated_outcomes_and_repository_diversity(self):
        stamp=datetime.fromtimestamp(self.now-37*3600,timezone.utc).isoformat()
        events=[]
        for action in ('atlas_map','verdict_review'):
            for index in range(5):
                repo=f'repo_{index % 3}'
                self.policy(repo)
                parent=f'{action}-{index}'
                base={'repoId':repo,'trainingConsent':True,'policyVersion':'v1','timestamp':stamp}
                events.extend([
                    dict(base,eventId=parent,eventType=action),
                    dict(base,eventId='f-'+parent,eventType='finding_adjudicated',parentEventId=parent,
                         decision='accepted' if action=='atlas_map' or index==0 else 'rejected',
                         adjudicationBasis='Replayed owned fixture',evidenceRef='test://owned/'+parent),
                ])
        events.append({'eventId':'tool','repoId':'repo_0','eventType':'codex_tool_activity','summary':{'succeeded':True}})
        (self.root/'learning/events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
        learned=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertEqual(learned['trainedOutcomes'],10)
        self.assertEqual(learned['crossProjectRecommendation']['action'],'atlas_map')
        self.assertEqual(len(learned['crossProjectValues']),2)
        self.assertIn('Cross-project workflow advice',hook.workflow_advice(learned,'new_repo'))
        self.assertNotIn('repo_0',hook.workflow_advice(learned,'new_repo'))
        self.policy('repo_2',False)
        revoked=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertIsNone(revoked['crossProjectRecommendation'])
        self.assertEqual(hook.workflow_advice(revoked,'new_repo'),'')

    def test_all_crew_members_accept_separate_feedback_without_cross_role_ranking(self):
        stamp=datetime.fromtimestamp(self.now-37*3600,timezone.utc).isoformat()
        events=[]
        actions=('forge_plan','navigator_plan','patch_proposal','sentinel_scan','trace_analysis','curator_audit')
        for action in actions:
            for index in range(5):
                repo=f'crew_repo_{index % 3}'
                self.policy(repo)
                parent=f'{action}-{index}'
                base={'repoId':repo,'trainingConsent':True,'policyVersion':'v1','timestamp':stamp}
                events.extend([
                    dict(base,eventId=parent,eventType=action),
                    dict(base,eventId='f-'+parent,eventType='finding_adjudicated',parentEventId=parent,
                         decision='accepted',adjudicationBasis='Replayed owned fixture',evidenceRef='test://owned/'+parent),
                ])
        (self.root/'learning/events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
        learned=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertEqual(learned['trainedOutcomes'],30)
        self.assertEqual({v['action'] for v in learned['roleOutcomeValues']},set(actions))
        self.assertIsNone(learned['crossProjectRecommendation'])
        self.assertIn('Crew member feedback exists',hook.workflow_advice(learned,'new_repo'))
        self.policy('crew_repo_2',False)
        revoked=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertEqual(revoked['trainedOutcomes'],24)
        self.assertEqual(hook.workflow_advice(revoked,'new_repo'),'')

    def test_heldout_feedback_promotes_only_advisory_caution_and_revokes_it(self):
        stamp=datetime.fromtimestamp(self.now-37*3600,timezone.utc).isoformat()
        repos={'train': [], 'holdout': []}
        for index in range(100):
            repo=f'calibration_repo_{index}'
            split=learning.feedback_split(repo)
            if len(repos[split]) < (3 if split == 'train' else 2): repos[split].append(repo)
            if len(repos['train']) == 3 and len(repos['holdout']) == 2: break
        events=[]
        for repo in repos['train'] + repos['holdout']:
            self.policy(repo)
            base={'repoId':repo,'trainingConsent':True,'policyVersion':'v1','timestamp':stamp}
            for index in range(4):
                parent=f'{repo}-{index}'
                events.extend([
                    dict(base,eventId=parent,eventType='patch_proposal'),
                    dict(base,eventId='f-'+parent,eventType='finding_adjudicated',parentEventId=parent,
                         decision='rejected',adjudicationBasis='Independently reviewed example',
                         evidenceRef='proof://review/'+parent),
                ])
        (self.root/'learning/events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
        learned=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertEqual(learned['advisoryEvaluation']['patch_proposal']['status'],'promoted-advisory')
        self.assertLess(learned['promotedAdvisory']['patch_proposal']['candidateBrier'],
                        learned['promotedAdvisory']['patch_proposal']['baselineBrier'])
        self.assertIn('extra independent review for patch_proposal',hook.workflow_advice(learned,'new_repo'))
        self.assertFalse(learned['qualityImprovementMeasured'])
        self.policy(repos['train'][0],False)
        revoked=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertNotIn('patch_proposal',revoked['promotedAdvisory'])
        self.assertNotIn('extra independent review',hook.workflow_advice(revoked,'new_repo'))

    def test_synthetic_and_unheld_feedback_cannot_activate_advisory(self):
        stamp=datetime.fromtimestamp(self.now-37*3600,timezone.utc).isoformat()
        repo='single_repo'; self.policy(repo)
        base={'repoId':repo,'trainingConsent':True,'policyVersion':'v1','timestamp':stamp}
        events=[]
        for index in range(40):
            parent=f'p{index}'
            events.extend([
                dict(base,eventId=parent,eventType='sentinel_scan'),
                dict(base,eventId='f'+parent,eventType='finding_adjudicated',parentEventId=parent,
                     decision='rejected',adjudicationBasis='Owned fixture',evidenceRef='test://synthetic/'+parent),
            ])
        (self.root/'learning/events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
        learned=learning.learn_feedback(self.root,learning.policies(self.root),self.now)
        self.assertEqual(learned['trainedOutcomes'],40)
        self.assertEqual(learned['promotedAdvisory'],{})

    def test_local_cycle_waits_for_data_without_launching_trainer(self):
        learning.atomic_json(self.root/'learning/automation.json',{'enabled':True,'trainAutomatically':True})
        with patch.object(learning.subprocess,'Popen',side_effect=AssertionError('must not launch')):
            result=learning.cycle(self.root,now=self.now)
        self.assertEqual(result['training']['status'],'waiting-for-eligible-train-valid-test-data')

    def test_revocation_removes_derived_dataset_and_candidate(self):
        self.snapshot()
        dataset, report=learning.build_dataset(self.root,learning.policies(self.root),self.now)
        run=self.root/'learning/model-runs'/('a'*64)
        learning.atomic_json(run/'run.json', {'datasetId':report['datasetId'],'sourcePolicies':{'repo_example':'v1'}})
        self.policy('repo_example',False)
        learning.prune_revoked(self.root,learning.policies(self.root))
        self.assertFalse(dataset.exists()); self.assertFalse(run.exists())

    def test_deleted_repo_is_not_recaptured_by_session_hook(self):
        repo=hook.project_id(self.root.resolve())
        learning.atomic_json(self.root/'learning/exclusions.json',{'repoIds':[repo]})
        from io import StringIO
        with patch.object(sys,'argv',['hook.py']), patch.object(sys,'stdin',StringIO(json.dumps({'cwd':str(self.root),'hook_event_name':'SessionStart'}))), patch.object(hook,'snapshot',side_effect=AssertionError('deleted repo recaptured')):
            hook.main()

    def test_paused_hook_does_not_discover_capture_or_train(self):
        learning.atomic_json(self.root/'learning/automation.json', {'enabled':False,'trainAutomatically':False})
        from io import StringIO
        with patch.object(sys,'argv',['hook.py']), patch.object(sys,'stdin',StringIO(json.dumps({'cwd':str(self.root),'hook_event_name':'SessionStart'}))), patch.object(hook,'discover_home_repositories',side_effect=AssertionError('discovery ran')), patch.object(hook,'snapshot',side_effect=AssertionError('capture ran')), patch.object(hook,'start_learning_worker',side_effect=AssertionError('training ran')):
            hook.main()

    def test_automatic_crew_is_consent_gated_cached_and_never_executes_proofs(self):
        repo='repo_0123456789abcdef'; base='a'*40; head='b'*40
        policy=self.policy(repo)
        cli=self.root/'cli.js'; cli.write_text('// owned fixture path')
        learning.atomic_json(self.root/'learning/automation.json',
                             {'enabled':True,'autoCrewAnalysis':True})
        learning.atomic_json(self.root/'learning/mac-collection-policy.json',
                             {'captureRepositorySource':True})
        summary={'schema':'kausen.crew.summary.v1','repoId':repo,'baseSha':base,
                 'headSha':head,'analysisOnly':True,
                 'counts':{'forgeExecutedProofs':0,'verdictCandidates':1,
                           'atlasUnknownEdges':2,'sentinelFindings':0,'forgePlans':1}}
        calls=[]
        def fake_run(args, **kwargs):
            calls.append(args)
            self.assertEqual(args[args.index('--analysis-only')+1], 'on')
            self.assertEqual(args[args.index('--format')+1], 'summary')
            return subprocess.CompletedProcess(args,0,stdout=json.dumps(summary).encode(),stderr=b'')
        with patch.object(crew_auto,'_parent_commit',return_value=base), \
             patch.object(crew_auto.shutil,'which',return_value='/usr/bin/node'), \
             patch.object(crew_auto.subprocess,'run',side_effect=fake_run):
            first=crew_auto.analyze_committed_change(self.root,head,repo,self.root,policy,cli)
            second=crew_auto.analyze_committed_change(self.root,head,repo,self.root,policy,cli)
            self.assertEqual(first['status'],'analyzed')
            self.assertEqual(second['status'],'cached')
            self.assertEqual(len(calls),1)
            self.assertIn('No repository test ran',crew_auto.context_line(second))
            self.assertIn('verify Verdict candidates independently',crew_auto.context_line(second))
            self.assertIn('trace unknown Atlas relationships',crew_auto.context_line(second))
            self.policy(repo,False)
            denied=crew_auto.analyze_committed_change(self.root,head,repo,self.root,policy,cli)
            self.assertEqual(denied['status'],'not_authorized')
            self.assertEqual(len(calls),1)

    def test_automatic_crew_respects_claims_before_analysis(self):
        repo='repo_0123456789abcdef'; head='b'*40
        policy=self.policy(repo)
        learning.atomic_json(self.root/'learning/automation.json',
                             {'enabled':True,'autoCrewAnalysis':True})
        learning.atomic_json(self.root/'learning/mac-collection-policy.json',
                             {'captureRepositorySource':True})
        learning.atomic_json(self.root/'plugin-data/quarantine'/(repo+'.claim.json'),
                             {'claimed':True})
        with patch.object(crew_auto,'_parent_commit',side_effect=AssertionError('read Git')):
            self.assertEqual(crew_auto.analyze_committed_change(self.root,head,repo,self.root,policy)['status'],
                             'not_authorized')

    def test_automatic_crew_stays_inert_when_processing_disabled(self):
        repo='repo_0123456789abcdef'; head='b'*40
        policy=self.policy(repo)
        learning.atomic_json(self.root/'learning/automation.json',
                             {'enabled':False,'autoCrewAnalysis':True})
        with patch.object(crew_auto,'_parent_commit',side_effect=AssertionError('read Git')):
            self.assertEqual(crew_auto.analyze_committed_change(self.root,head,repo,self.root,policy)['status'],'disabled')

    def test_plugin_evaluates_each_binary_digest_once_without_reward(self):
        cli=self.root/'bin/cli.js'; cli.parent.mkdir(); cli.write_text('// fixture binary v1')
        learning.atomic_json(self.root/'learning/automation.json',
                             {'enabled':True,'autoCrewAnalysis':True})
        report={'schema':'kausen.eval.crew.v1','origin':'owned_synthetic_fixture',
                'trainingEligible':False,'modelQualityClaim':None,'status':'passed',
                'roles':[{'role':n,'passed':1,'total':1} for n in
                         ('verdict','atlas','forge','navigator','patch','sentinel','trace','curator','crew')]}
        calls=[]
        def fake_run(args, **kwargs):
            calls.append(args)
            self.assertEqual(args[-4:],['eval','crew','--format','json'])
            return subprocess.CompletedProcess(args,0,stdout=json.dumps(report).encode(),stderr=b'')
        with patch.object(crew_auto.shutil,'which',return_value='/usr/bin/node'), \
             patch.object(crew_auto.subprocess,'run',side_effect=fake_run):
            first=crew_auto.evaluate_crew_binary(self.root,cli)
            second=crew_auto.evaluate_crew_binary(self.root,cli)
            self.assertEqual((first['status'],second['status']),('evaluated','cached'))
            self.assertEqual(len(calls),1)
            self.assertIn('does not measure real-project accuracy',crew_auto.evaluation_context_line(first))
            cli.write_text('// fixture binary v2')
            third=crew_auto.evaluate_crew_binary(self.root,cli)
            self.assertEqual(third['status'],'evaluated')
            self.assertEqual(len(calls),2)
            (self.root/'plugin-data/quality/crew-eval.json').write_text('broken')
            self.assertEqual(crew_auto.evaluate_crew_binary(self.root,cli)['status'],'evaluated')
            self.assertEqual(len(calls),3)
            learning.atomic_json(self.root/'learning/automation.json',
                                 {'enabled':False,'autoCrewAnalysis':True})
            self.assertEqual(crew_auto.evaluate_crew_binary(self.root,cli)['status'],'disabled')
            self.assertEqual(len(calls),3)


if __name__=='__main__': unittest.main()
