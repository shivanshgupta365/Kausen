"""Owned synthetic MLX integration fixture; requires the configured local runtime/model.
Run from the Kausen project: python3 plugins/kausen-codex/tests/smoke_training.py
Uses isolated verification state, never the actual source corpus.
"""
import hashlib
import json
from pathlib import Path
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'hooks'))
import local_learning as learning

project = Path(__file__).resolve().parents[3]
live = project / '.kausen-local'
state = live / 'verification' / 'pipeline-smoke-v2'
config = learning.read_json(live / 'learning/automation.json')
config.update(enabled=True, trainAutomatically=True, trainer={'iterations': 2})
learning.atomic_json(state / 'learning/automation.json', config)
repos = {}
for number in range(1000):
    repo = f'repo_{number:016x}'
    repos.setdefault(learning.repo_split(repo), repo)
    if len(repos) == 3: break
stamp = datetime.fromtimestamp(time.time() - 37 * 3600, timezone.utc).isoformat()
policies = []
for split, repo in repos.items():
    policies.append({'repoId': repo, 'policyVersion': 'owned-fixture-v1',
                     'trainingConsent': True, 'rightsBasisType': 'owner-attested',
                     'rightsBasis': 'Generated Kausen fixture code owned for this test', 'licenseId': None})
    files = {}
    for number in range(40 if split == 'train' else 12):
        text = (f'export function {split}Case{number}(input: number): number {{\n'
                f'  const increment = {number + 1};\n  return input + increment;\n}}\n')
        files[f'src/case{number}.ts'] = {'content': text, 'sha256': hashlib.sha256(text.encode()).hexdigest()}
    learning.atomic_json(state / 'plugin-data/training-intake' / (repo + '.json'),
                         {'repoId': repo, 'capturedAt': stamp, 'claimStatus': 'unclaimed', 'files': files})
learning.atomic_json(state / 'learning/policies.json', {'policies': policies})
result = learning.cycle(state)
print(json.dumps({'status': result['status'], 'counts': result.get('dataset', {}).get('counts'),
                  'training': result.get('training')}, indent=2))
assert result['training']['status'] == 'evaluated-candidate', result
assert result['training']['promotion'] == 'candidate-only'
assert result['training']['engineeringQualityVerified'] is False
