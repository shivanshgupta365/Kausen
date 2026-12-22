"""Run the legacy MLX helper only for currently authorized, held local data."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
from local_learning import authorized, policies, read_json, has_claim
from quarantine_policy import hold_elapsed


def require_held_dataset(root, dataset, now):
    """Direct invocation must not bypass the worker's consent and age gates."""
    config = read_json(root / 'learning/automation.json', {})
    if (config.get('enabled') is not True or config.get('trainAutomatically') is not True
            or config.get('trainingMode') == 'from-scratch-only'):
        raise PermissionError('Legacy adapter training is not authorized by current policy')
    if dataset.is_symlink() or dataset.resolve().parent != (root / 'learning/datasets').resolve():
        raise PermissionError('Use a curated local dataset')
    manifest = read_json(dataset / 'manifest.json', {})
    lineage = [json.loads(line) for line in (dataset / 'lineage.jsonl').read_text().splitlines() if line]
    if not lineage or not manifest.get('ready'):
        raise PermissionError('Dataset is not ready or has no lineage')
    current = policies(root)
    for row in lineage:
        consent = current.get(row.get('repoId'))
        if not authorized(consent) or consent.get('policyVersion') != row.get('policyVersion'):
            raise PermissionError('Source consent or rights changed')
        name = row.get('sourceSnapshot')
        if not isinstance(name, str) or Path(name).name != name:
            raise PermissionError('Invalid source snapshot reference')
        source = root / 'plugin-data/training-intake' / name
        if source.is_symlink() or not source.is_file() or has_claim(source):
            raise PermissionError('Source is absent or claimed')
        snapshot = read_json(source)
        if (snapshot.get('repoId') != row.get('repoId') or snapshot.get('claimStatus') != 'unclaimed'
                or not hold_elapsed(snapshot.get('capturedAt'), now=now)):
            raise PermissionError('Source has not completed the 36-hour hold or is invalid')
    for split in ('train', 'valid', 'test'):
        expected = manifest.get('fileSha256', {}).get(split)
        if hashlib.sha256((dataset / (split + '.jsonl')).read_bytes()).hexdigest() != expected:
            raise PermissionError('Dataset changed after validation')


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--data', type=Path, required=True)
    args, _ = parser.parse_known_args()
    root = Path(os.environ.get('KAUSEN_DATA_DIR', str(Path.home() / '.kausen')))
    require_held_dataset(root, args.data, time.time())
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    os.environ['DO_NOT_TRACK'] = '1'
    import mlx.core as mx
    mx.set_memory_limit(3 * 1024 ** 3)
    mx.set_cache_limit(256 * 1024 ** 2)
    mx.set_wired_limit(2 * 1024 ** 3)
    from mlx_lm.lora import main as train
    train()


if __name__ == '__main__':
    main()
