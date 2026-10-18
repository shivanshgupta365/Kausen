"""Strict, source-free Core evidence contract for the local Feed bridge."""
from __future__ import annotations
import hashlib
import json
import re
from .safety import safe_path

SCHEMA = 'kausen.evidence.v1'
KINDS = {'source_observation', 'verdict_candidate', 'forge_plan', 'forge_proof', 'atlas_relationship'}
LEVELS = {'observation', 'hypothesis'}
SHA = re.compile(r'^[0-9a-f]{40,64}$')

def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')

def validate_evidence(value: object) -> None:
    if not isinstance(value, dict) or value.get('schema') != SCHEMA:
        raise ValueError('Invalid Core evidence schema')
    if set(value) != {'schema','evidenceId','contentDigest','kind','level','producer','repository','sourceRefs','upstreamEvidenceIds','data','permission','sanitizationVersion'}:
        raise ValueError('Invalid Core evidence fields')
    if value.get('kind') not in KINDS or value.get('level') not in LEVELS:
        raise ValueError('Invalid Core evidence kind or level')
    if value['level'] != ('hypothesis' if value['kind'] in {'verdict_candidate','forge_plan'} else 'observation'):
        raise ValueError('Invalid Core evidence level')
    if value.get('producer') != 'kausen-cli@0.1.0':
        raise ValueError('Untrusted Core evidence producer')
    repo = value.get('repository')
    if not isinstance(repo, dict) or set(repo) != {'id','locator','baseSha','headSha'} or not isinstance(repo.get('id'), str) or not repo['id'] or not isinstance(repo.get('locator'), str) or not repo['locator']:
        raise ValueError('Missing Core repository')
    for field in ('baseSha', 'headSha'):
        if not isinstance(repo.get(field), str) or not SHA.fullmatch(repo[field]):
            raise ValueError('Invalid Core commit')
    refs = value.get('sourceRefs')
    if not isinstance(refs, list) or len(refs) > 100:
        raise ValueError('Invalid Core source references')
    for ref in refs:
        if not isinstance(ref, dict) or set(ref) != {'repoId','path','line','commitSha'} or ref.get('repoId') != repo['id'] or not isinstance(ref.get('path'), str) or not safe_path(ref['path']) or ref['path'].startswith('/') or '..' in ref['path'].split('/') or type(ref.get('line')) is not int or ref['line'] < 1 or ref.get('commitSha') not in (repo['baseSha'], repo['headSha']):
            raise ValueError('Invalid Core source reference')
    upstream = value.get('upstreamEvidenceIds')
    if not isinstance(upstream, list) or len(upstream)>100 or any(not isinstance(item, str) or not re.fullmatch(r'ke_[0-9a-f]{32}',item) for item in upstream):
        raise ValueError('Invalid Core upstream links')
    if not isinstance(value.get('data'), dict) or not isinstance(value.get('permission'), dict):
        raise ValueError('Missing Core data or permission')
    if set(value['permission']) != {'trainingAllowed','externalAllowed','basis'} or value['permission'].get('trainingAllowed') is not False or value['permission'].get('externalAllowed') is not False or value['permission'].get('basis') != 'explicit-local-analysis':
        raise ValueError('Core evidence must deny training and external delivery')
    if value.get('sanitizationVersion') != 'feed-basic-v1':
        raise ValueError('Unknown sanitization version')
    body = {key: item for key, item in value.items() if key not in ('evidenceId', 'contentDigest')}
    digest = hashlib.sha256(canonical(body)).hexdigest()
    if value.get('contentDigest') != digest or value.get('evidenceId') != 'ke_' + digest[:32]:
        raise ValueError('Core evidence digest mismatch')
