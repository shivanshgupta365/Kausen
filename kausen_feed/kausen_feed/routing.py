"""Deterministic, explicitly unverified product/topic hints. Not truth labels."""
from __future__ import annotations
import re

TOPICS = {
    'tests': r'\b(test|assert|coverage|ci|pytest|unittest|spec)\b',
    'security': r'\b(auth|credential|secret|cve|csrf|xss|vulnerab|security)\b',
    'dependencies': r'\b(dependenc|package\.json|lockfile|pyproject|requirements|upgrade)\b',
    'architecture': r'\b(schema|migrat|api|service|infra|kubernetes|terraform|database|contract)\b',
    'performance': r'\b(latency|benchmark|memory|performance|cache|throughput)\b',
    'bugs': r'\b(bug|fix|regress|crash|error|failure|race|deadlock)\b',
}

def infer_routing(kind: str, payload: dict) -> dict:
    if kind == 'rss_reference':
        return {'products': ['knowledge_reference'], 'topics': [],
                'basis': 'deterministic_heuristic_unverified'}
    text = ' '.join(str(payload.get(x,'')) for x in ('subject','title','description_excerpt','reason','outcome'))
    text += ' ' + ' '.join(str(v) for v in payload.get('files', [])[:100])
    topics = [name for name, pattern in TOPICS.items() if re.search(pattern, text, re.I)]
    products = []
    if kind in ('git_commit','github_pr','verification','engineering_feedback'):
        products.append('verdict')
    if kind in ('git_commit','github_pr') and any(x in topics for x in ('architecture','dependencies','performance')):
        products.append('atlas')
    if kind == 'engineering_feedback' and payload.get('product') == 'atlas':
        products = ['atlas']
    if kind == 'synthetic_demo':
        products = ['integration_test']
    return {'products': products, 'topics': topics,
            'basis': 'deterministic_heuristic_unverified'}
