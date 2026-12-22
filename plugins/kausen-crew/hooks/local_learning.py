"""Local dataset preparation, bounded MLX candidate training and feedback value learning.
No uploads, shell execution, generated rewards, or automatic adapter promotion.
"""
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import uuid
from datetime import datetime, timezone
from privacy_filter import FILTER_VERSION, path_allowed, sanitize_text
from quarantine_policy import HOLD_SECONDS, hold_elapsed

ROLE_ACTIONS = ('atlas_map', 'verdict_review', 'forge_plan', 'navigator_plan',
                'patch_proposal', 'sentinel_scan', 'trace_analysis', 'curator_audit')
MIN_CALIBRATION_TRAIN = 12
MIN_CALIBRATION_HOLDOUT = 6
MAX_SAMPLES = 4096
MAX_PER_REPO = 128
CHUNK_SIZE = 2048


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def epoch(value):
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return parsed.timestamp() if parsed.tzinfo else float('inf')
    except (ValueError, TypeError, AttributeError):
        return float('inf')


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        return default


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        with temp.open('x', encoding='utf-8') as stream:
            temp.chmod(0o600)
            json.dump(value, stream, ensure_ascii=True, indent=2)
            stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
        os.replace(temp, path)
        directory_fd = os.open(str(path.parent), os.O_RDONLY)
        try: os.fsync(directory_fd)
        finally: os.close(directory_fd)
    finally:
        temp.unlink(missing_ok=True)


def has_claim(path):
    try:
        claim = read_json(path.with_name(path.stem + '.claim.json'))
        return claim is not None and (not isinstance(claim, dict) or claim.get('claimed') is not False)
    except (OSError, ValueError):
        return True


def policies(root):
    store = read_json(root / 'learning/policies.json', {'policies': []})
    excluded = set(read_json(root / 'learning/exclusions.json', {'repoIds': []}).get('repoIds', []))
    return {p['repoId']: p for p in store['policies'] if p['repoId'] not in excluded}


def authorized(policy):
    return bool(policy and policy.get('trainingConsent') is True and policy.get('rightsBasis')
                and (policy.get('rightsBasisType') == 'owner-attested' or policy.get('licenseId')))


def repo_split(repo_id):
    bucket = int(hashlib.sha256(repo_id.encode()).hexdigest()[:8], 16) % 10
    return 'test' if bucket == 0 else 'valid' if bucket == 1 else 'train'


def feedback_split(repo_id):
    """Keep every outcome from one repository on one side of evaluation."""
    bucket = int(hashlib.sha256(('crew-feedback:' + repo_id).encode()).hexdigest()[:8], 16) % 4
    return 'holdout' if bucket == 0 else 'train'


def evaluate_role_feedback(samples):
    """Promote only a held-out improvement in advisory acceptance calibration.

    This predicts human adjudications; it does not validate finding correctness,
    execute project code, alter role rules, or update model weights.
    """
    promoted, evaluations = {}, {}
    for action in ROLE_ACTIONS:
        eligible = [row for row in samples if row['action'] == action and not row.get('synthetic')]
        train = [row for row in eligible if feedback_split(row['repoId']) == 'train']
        held = [row for row in eligible if feedback_split(row['repoId']) == 'holdout']
        train_repos = len({row['repoId'] for row in train})
        held_repos = len({row['repoId'] for row in held})
        report = {'trainCount': len(train), 'holdoutCount': len(held),
                  'trainRepositoryCount': train_repos, 'holdoutRepositoryCount': held_repos,
                  'status': 'insufficient-independent-feedback'}
        if len(train) >= MIN_CALIBRATION_TRAIN and len(held) >= MIN_CALIBRATION_HOLDOUT and train_repos >= 3 and held_repos >= 2:
            probability = (sum(row['reward'] for row in train) + 1) / (len(train) + 2)
            candidate = sum((row['reward'] - probability) ** 2 for row in held) / len(held)
            baseline = sum((row['reward'] - 0.5) ** 2 for row in held) / len(held)
            report.update({'candidateBrier': candidate, 'baselineBrier': baseline,
                           'status': 'promoted-advisory' if candidate + 0.02 < baseline else 'heldout-gate-not-met'})
            if report['status'] == 'promoted-advisory':
                promoted[action] = {'acceptedProbability': probability, 'candidateBrier': candidate,
                                    'baselineBrier': baseline, 'trainCount': len(train),
                                    'holdoutCount': len(held), 'sourceRepositoryCount': train_repos + held_repos,
                                    'scope': 'human-adjudication-calibration-only'}
        evaluations[action] = report
    return promoted, evaluations


def build_dataset(root, current_policies, now):
    rows = {'train': [], 'valid': [], 'test': []}
    lineage, seen, per_repo = [], set(), {}
    stats = {'snapshotsEligible': 0, 'filesRejected': 0, 'duplicatesSkipped': 0}
    intake = root / 'plugin-data/training-intake'
    # Latest snapshot per repo; historical copies never silently replace fresh evidence.
    snapshots = {}
    for source in sorted(intake.glob('repo_*.json')):
        if source.name.endswith('.claim.json') or source.is_symlink():
            continue
        if source.stat().st_size > 100 * 1024 * 1024:
            continue
        item = read_json(source)
        repo = item.get('repoId')
        prior = snapshots.get(repo)
        if prior is None or epoch(item.get('capturedAt')) > epoch(prior[1].get('capturedAt')):
            snapshots[repo] = (source, item)
    for repo in sorted(snapshots):
        source, item = snapshots[repo]
        policy = current_policies.get(repo)
        if not authorized(policy) or has_claim(source) or item.get('claimStatus') != 'unclaimed':
            continue
        if not hold_elapsed(item.get('capturedAt'), now=now):
            continue
        stats['snapshotsEligible'] += 1
        split = repo_split(repo)
        for relative, record in sorted(item.get('files', {}).items()):
            if not path_allowed(relative) or not isinstance(record, dict):
                stats['filesRejected'] += 1; continue
            text = record.get('content')
            if not isinstance(text, str) or len(text.encode('utf-8')) > 1024 * 1024:
                stats['filesRejected'] += 1; continue
            original_hash = hashlib.sha256(text.encode()).hexdigest()
            if original_hash != record.get('sha256'):
                stats['filesRejected'] += 1; continue
            clean = sanitize_text(text)
            if clean is None:
                stats['filesRejected'] += 1; continue
            for offset in range(0, min(len(clean), CHUNK_SIZE * 4), CHUNK_SIZE):
                if len(lineage) >= MAX_SAMPLES or per_repo.get(repo, 0) >= MAX_PER_REPO:
                    break
                chunk = clean[offset:offset + CHUNK_SIZE].strip()
                if len(chunk) < 64:
                    continue
                digest = hashlib.sha256(chunk.encode()).hexdigest()
                if digest in seen:
                    stats['duplicatesSkipped'] += 1; continue
                seen.add(digest)
                per_repo[repo] = per_repo.get(repo, 0) + 1
                rows[split].append({'text': chunk})
                lineage.append({'rowId': digest, 'repoId': repo, 'split': split,
                                'path': relative, 'sourceSha256': original_hash,
                                'capturedAt': item['capturedAt'], 'headCommit': item.get('headCommit'),
                                'contentOrigin': 'working-tree-snapshot', 'offset': offset, 'sourceSnapshot': source.name,
                                'policyVersion': policy['policyVersion'],
                                'rightsBasisType': policy.get('rightsBasisType', 'recorded-license'),
                                'licenseId': policy.get('licenseId'), 'filterVersion': FILTER_VERSION})
    fingerprint = hashlib.sha256(json.dumps(lineage, sort_keys=True).encode()).hexdigest()
    dataset = root / 'learning/datasets' / fingerprint
    counts = {k: len(v) for k, v in rows.items()}
    manifest = {'schemaVersion': 1, 'datasetId': fingerprint, 'counts': counts, **stats,
                'filterVersion': FILTER_VERSION, 'format': 'text-language-modeling',
                'splitPolicy': 'stable-repository-hash; exact-content-deduplication',
                'ready': counts['train'] >= 32 and counts['valid'] >= 8 and counts['test'] >= 8,
                'modelQualityClaim': None, 'networkUpload': False,
                'fileSha256': {k: hashlib.sha256(''.join(json.dumps(row, ensure_ascii=True) + '\n' for row in v).encode()).hexdigest() for k, v in rows.items()}}
    if not dataset.exists():
        temp = dataset.parent / ('.build-' + uuid.uuid4().hex)
        temp.mkdir(mode=0o700, parents=True)
        try:
            for split, values in list(rows.items()) + [('lineage', lineage)]:
                with (temp / (split + '.jsonl')).open('w') as stream:
                    os.chmod(stream.name, 0o600)
                    for value in values:
                        stream.write(json.dumps(value, ensure_ascii=True) + '\n')
            atomic_json(temp / 'manifest.json', manifest)
            temp.rename(dataset)
        finally:
            if temp.exists(): shutil.rmtree(temp)
    atomic_json(root / 'learning/dataset-current.json', manifest)
    return dataset, manifest


def learn_feedback(root, current_policies, now):
    log = root / 'learning/events.jsonl'
    events = []
    if log.exists():
        for line in log.read_text().splitlines():
            try:
                event = json.loads(line)
                if isinstance(event, dict): events.append(event)
            except ValueError: continue
    indexed = {e['eventId']: e for e in events if isinstance(e.get('eventId'), str)}
    latest = {}
    for event in events:
        if event.get('eventType') == 'finding_adjudicated' and isinstance(event.get('eventId'), str):
            latest[event.get('parentEventId')] = event
    blocked_repos = set()
    for folder in ['quarantine', 'training-intake']:
        for source in (root / 'plugin-data' / folder).glob('repo_*.json'):
            if not source.name.endswith('.claim.json') and has_claim(source):
                item = read_json(source, {})
                blocked_repos.add(item.get('repoId'))
    samples, values, global_values = [], {}, {}
    for parent_id, outcome in sorted(latest.items()):
        parent = indexed.get(parent_id, {})
        repo = parent.get('repoId'); policy = current_policies.get(repo)
        action = parent.get('eventType')
        if repo in blocked_repos or not authorized(policy) or action not in ROLE_ACTIONS or outcome.get('repoId') != repo:
            continue
        if (any(e.get('trainingConsent') is not True or e.get('policyVersion') != policy.get('policyVersion')
                for e in [parent, outcome])
                or not hold_elapsed(parent.get('timestamp'), outcome.get('timestamp'), now=now)):
            continue
        if (outcome.get('decision') not in ('accepted', 'rejected')
                or not isinstance(outcome.get('evidenceRef'), str) or not outcome['evidenceRef']
                or not isinstance(outcome.get('adjudicationBasis'), str) or not outcome['adjudicationBasis']):
            continue
        if sanitize_text(outcome['evidenceRef']) is None or sanitize_text(outcome['adjudicationBasis']) is None:
            continue
        reward = 1 if outcome['decision'] == 'accepted' else 0
        samples.append({'repoId': repo, 'action': action, 'reward': reward,
                        'synthetic': outcome['evidenceRef'].startswith('test://'),
                        'parentEventId': parent_id, 'feedbackEventId': outcome['eventId'],
                        'policyVersion': policy['policyVersion']})
        key = repo + ':' + action
        value = values.setdefault(key, {'repoId': repo, 'action': action, 'count': 0, 'sumReward': 0})
        value['count'] += 1; value['sumReward'] += reward
        aggregate = global_values.setdefault(action, {'action': action, 'count': 0, 'sumReward': 0, 'sourceRepoIds': set()})
        aggregate['count'] += 1; aggregate['sumReward'] += reward; aggregate['sourceRepoIds'].add(repo)
    for value in values.values():
        value['actionValue'] = value['sumReward'] / value['count']
    cross_project = []
    for action, value in sorted(global_values.items()):
        cross_project.append({'action': action, 'count': value['count'], 'sourceRepositoryCount': len(value['sourceRepoIds']),
                              'actionValue': value['sumReward'] / value['count']})
    # Only Atlas and Verdict have a shared workflow-choice interpretation. Other
    # role outcomes are calibrated independently; never rank safety gates against them.
    comparable = [value for value in cross_project if value['action'] in ('atlas_map', 'verdict_review')
                  and value['count'] >= 5 and value['sourceRepositoryCount'] >= 3]
    recommendation = None
    if len(comparable) == 2:
        ranked = sorted(comparable, key=lambda value: (-value['actionValue'], value['action']))
        if ranked[0]['actionValue'] > ranked[1]['actionValue']:
            recommendation = {'action': ranked[0]['action'], 'comparedWith': ranked[1]['action'],
                              'basis': 'explicit-outcome-sample-mean', 'minimumOutcomesPerAction': 5,
                              'minimumRepositoriesPerAction': 3}
    promoted, evaluations = evaluate_role_feedback(samples)
    state = {'schemaVersion': 1, 'method': 'one-step-bandit-sample-mean', 'trainedOutcomes': len(samples),
             'status': 'trained' if samples else 'waiting-for-evidence-backed-feedback',
             'values': list(values.values()), 'crossProjectValues': cross_project,
             'roleOutcomeValues': [value for value in cross_project if value['action'] in ROLE_ACTIONS],
             'advisoryEvaluation': evaluations, 'promotedAdvisory': promoted,
             'crossProjectRecommendation': recommendation, 'sourceEvents': samples,
             'scope': 'advisory-workflow-selection; no language-model weight update',
             'qualityImprovementMeasured': False,
             'humanFeedbackPredictionImprovedOnHoldout': bool(promoted)}
    atomic_json(root / 'learning/feedback-policy.json', state)
    return state


def prune_revoked(root, current):
    invalid = set()
    for dataset in (root / 'learning/datasets').glob('*'):
        if not dataset.is_dir() or dataset.is_symlink() or not re.fullmatch('[0-9a-f]{64}', dataset.name):
            continue
        lineage = [json.loads(line) for line in (dataset / 'lineage.jsonl').read_text().splitlines()]
        if any(not authorized(current.get(row['repoId'])) or current[row['repoId']].get('policyVersion') != row['policyVersion']
               or has_claim(root / 'plugin-data/training-intake' / row['sourceSnapshot']) for row in lineage):
            invalid.add(dataset.name)
            shutil.rmtree(dataset)
    for run in (root / 'learning/model-runs').glob('*'):
        if not run.is_dir() or run.is_symlink() or not re.fullmatch('[0-9a-f]{64}', run.name): continue
        record = read_json(run / 'run.json', {})
        sources = record.get('sourcePolicies', {})
        if record.get('datasetId') in invalid or any(not authorized(current.get(repo)) or current[repo].get('policyVersion') != version for repo, version in sources.items()):
            shutil.rmtree(run)


def training_environment():
    env = dict(os.environ)
    env.update({'HF_HUB_OFFLINE': '1', 'HF_HUB_DISABLE_TELEMETRY': '1', 'DO_NOT_TRACK': '1',
                'WANDB_DISABLED': 'true', 'TOKENIZERS_PARALLELISM': 'false', 'PYTHONUNBUFFERED': '1'})
    return env


def fit_candidate(root, config, dataset, manifest, current_policies, now):
    if not config.get('trainAutomatically'):
        return {'status': 'training-disabled'}
    if not manifest['ready']:
        return {'status': 'waiting-for-eligible-train-valid-test-data'}
    python = Path(config['python']); model = Path(config['modelPath'])
    if not python.is_file() or not (model / 'kausen-base-lineage.json').is_file():
        return {'status': 'runtime-or-base-model-missing'}
    if shutil.disk_usage(root).free < 3 * 1024 ** 3:
        return {'status': 'waiting-for-disk-headroom'}
    signature = hashlib.sha256(json.dumps({'dataset': manifest['datasetId'], 'model': read_json(model / 'kausen-base-lineage.json'), 'settings': config['trainer']}, sort_keys=True).encode()).hexdigest()
    run = root / 'learning/model-runs' / signature
    if (run / 'run.json').exists():
        return read_json(run / 'run.json')
    for previous in (root / 'learning/model-runs').glob('*/run.json'):
        record = read_json(previous, {})
        if now < epoch(record.get('startedAt')) + 24 * 3600:
            return {'status': 'waiting-for-24-hour-training-cooldown'}
    run.mkdir(mode=0o700, parents=True, exist_ok=True)
    lineage = [json.loads(line) for line in (dataset / 'lineage.jsonl').read_text().splitlines()]
    source_policies = {row['repoId']: row['policyVersion'] for row in lineage}
    source_snapshots = set(row['sourceSnapshot'] for row in lineage)
    result = {'sourcePolicies': source_policies, 'runId': signature, 'datasetId': manifest['datasetId'], 'status': 'running',
              'startedAt': now_iso(), 'baseModel': read_json(model / 'kausen-base-lineage.json'),
              'method': 'QLoRA-text-language-modeling', 'promotion': 'candidate-only',
              'config': config['trainer'], 'networkUpload': False}
    atomic_json(run / 'run.json', result)
    wrapper = Path(__file__).with_name('run_mlx.py')
    base_args = [str(python), str(wrapper), '--model', str(model), '--data', str(dataset),
                 '--batch-size', '1', '--max-seq-length', '256', '--seed', '42']
    def authorized_now():
        fresh = policies(root)
        live_config = read_json(root / 'learning/automation.json', {})
        return live_config.get('enabled') is True and live_config.get('trainAutomatically') is True and all(authorized(fresh.get(repo)) and fresh[repo].get('policyVersion') == version for repo, version in source_policies.items()) and all(
            (root / 'plugin-data/training-intake' / name).exists()
            and not has_claim(root / 'plugin-data/training-intake' / name)
            and hold_elapsed(read_json(root / 'plugin-data/training-intake' / name, {}).get('capturedAt'), now=time.time())
            for name in source_snapshots)
    def invoke(name, args):
        log = run / (name + '.log')
        with log.open('w') as stream:
            log.chmod(0o600)
            if not authorized_now(): raise PermissionError('Consent changed')
            for split, expected in manifest['fileSha256'].items():
                if hashlib.sha256((dataset / (split + '.jsonl')).read_bytes()).hexdigest() != expected:
                    raise ValueError('Dataset changed after validation')
            process = subprocess.Popen(base_args + args, stdout=stream, stderr=subprocess.STDOUT,
                                       env=training_environment(), cwd=run)
            deadline = time.monotonic() + 900
            try:
                while process.poll() is None:
                    if not authorized_now(): raise PermissionError('Consent changed')
                    if time.monotonic() >= deadline: raise subprocess.TimeoutExpired(base_args, 900)
                    time.sleep(1)
                if process.returncode != 0: raise subprocess.CalledProcessError(process.returncode, base_args)
            finally:
                if process.poll() is None:
                    process.terminate()
                    try: process.wait(timeout=5)
                    except subprocess.TimeoutExpired: process.kill(); process.wait()
        return log.read_text(errors='replace')
    def loss(text):
        matches = re.findall(r'Test loss\s+([\d.eE+-]+)', text)
        if not matches or not math.isfinite(float(matches[-1])): raise ValueError('Missing finite evaluation loss')
        return float(matches[-1])
    try:
        result['baselineLoss'] = loss(invoke('baseline', ['--test', '--test-batches', '8', '--adapter-path', '']))
        invoke('train', ['--train', '--iters', str(config['trainer']['iterations']), '--num-layers', '4',
                         '--learning-rate', '0.00001', '--steps-per-report', '5', '--steps-per-eval', '10',
                         '--val-batches', '4', '--save-every', '30', '--adapter-path', str(run / 'adapter')])
        result['candidateLoss'] = loss(invoke('candidate', ['--test', '--test-batches', '8', '--adapter-path', str(run / 'adapter')]))
        result['status'] = 'evaluated-candidate'
        result['heldoutLossImproved'] = result['candidateLoss'] < result['baselineLoss']
        result['engineeringQualityVerified'] = False
        result['adapterSha256'] = hashlib.sha256((run / 'adapter/adapters.safetensors').read_bytes()).hexdigest()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        result['status'] = 'failed'
        result['errorType'] = type(error).__name__
    # Recheck consent after a potentially long job. Discard derived weights after revocation.
    if not authorized_now():
        shutil.rmtree(run, ignore_errors=True)
        return {'status': 'discarded-after-consent-change'}
    result['finishedAt'] = now_iso()
    atomic_json(run / 'run.json', result)
    return result


def cycle(root, train=True, now=None):
    root = Path(root).resolve(); now = time.time() if now is None else now
    config = read_json(root / 'learning/automation.json', {})
    if config.get('enabled') is not True:
        return {'status': 'disabled'}
    lock_path = root / 'learning/pipeline.lock'
    lock_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with lock_path.open('a') as lock:
        lock_path.chmod(0o600)
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: return {'status': 'already-running'}
        try:
            current = policies(root)
            prune_revoked(root, current)
            dataset, manifest = build_dataset(root, current, now)
            feedback = learn_feedback(root, current, now)
            training = fit_candidate(root, config, dataset, manifest, current, now) if train else {'status': 'preparation-only'}
            result = {'schemaVersion': 1, 'updatedAt': now_iso(), 'status': 'enabled',
                      'dataset': manifest, 'feedback': {'status': feedback['status'], 'trainedOutcomes': feedback['trainedOutcomes']},
                      'training': training, 'destination': 'local-only'}
            atomic_json(root / 'learning/automation-status.json', result)
            return result
        except Exception as error:
            result = {'status': 'failed', 'errorType': type(error).__name__, 'updatedAt': now_iso()}
            atomic_json(root / 'learning/automation-status.json', result)
            return result
