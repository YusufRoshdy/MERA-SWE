"""Grade a privately transferred saved-patch bundle without calling a model.

Run from a configured team checkout:
uv run --locked python scripts/replay_saved_patch.py --bundle artifacts/php-003 --run-id server-grade-001
"""
import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re

# Set this before importing Harbor or SDK dependencies. A grading replay needs no credentials.
os.environ['PYTHON_DOTENV_DISABLED'] = '1'
for field in list(os.environ):
    if any(word in field for word in ('API_KEY', 'API_BASE', 'BASE_URL', 'TOKEN', 'SECRET', 'PASSWORD')):
        os.environ.pop(field, None)

from harbor.models.trial.config import TrialConfig
from harbor.trial.trial import Trial


def fingerprint(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob('*')) if p.is_file()}


async def run(args):
    bundle = args.bundle.resolve()
    receipt = json.loads((bundle / 'transfer-manifest.json').read_text())
    source = bundle / 'source-trial'
    task = bundle / 'task'
    if fingerprint(source) != receipt['source_trial_files']:
        raise ValueError('Transferred source trial hashes differ; replay refused.')
    if fingerprint(task) != receipt['replay_task_files']:
        raise ValueError('Transferred verifier hashes differ; replay refused.')
    output = bundle / 'grading-results' / args.run_id
    output.mkdir(parents=True, exist_ok=False)
    source_result = json.loads((source / 'result.json').read_text())
    source_config = json.loads((source / 'config.json').read_text())
    config = TrialConfig.model_validate({
        'task': {'path': str(task)}, 'trial_name': args.run_id,
        'trials_dir': str(output / 'trials'), 'agent': source_config['agent'],
        'source_trial': {'action': 'regrade', 'type': 'local',
                         'trial_id': source_result['id'], 'path': str(source)},
        'environment': {'type': 'docker'},
        'verifier': {'override_timeout_sec': args.verifier_timeout},
    })
    (output / 'config.json').write_text(config.model_dump_json(indent=2) + '\n')
    (output / 'provenance.json').write_text(json.dumps({
        'created_at': datetime.now(timezone.utc).isoformat(),
        'transfer_manifest_sha256': hashlib.sha256((bundle / 'transfer-manifest.json').read_bytes()).hexdigest(),
        'source_trial_id': source_result['id'], 'additional_model_calls': 0,
        'original_verifier_timeout_sec': 3600, 'replay_verifier_timeout_sec': args.verifier_timeout,
        'note': 'Grader-only replay with separate-container adapter; original trial remains unchanged.',
    }, indent=2) + '\n')
    trial = await Trial.create(config)
    result = await trial.run()
    summary = {
        'finished_at': datetime.now(timezone.utc).isoformat(),
        'source_unchanged': fingerprint(source) == receipt['source_trial_files'],
        'exception_type': result.exception_info.exception_type if result.exception_info else None,
        'rewards': result.verifier_result.rewards if result.verifier_result else None,
        'additional_model_calls': 0, 'verifier_timeout_sec': args.verifier_timeout,
    }
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))
    return 0 if summary['source_unchanged'] and not result.exception_info else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--run-id', required=True)
    parser.add_argument('--verifier-timeout', type=int, default=3600)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', args.run_id) or args.verifier_timeout < 1:
        parser.error('Use a unique safe run ID and positive grading timeout.')
    try:
        return asyncio.run(run(args))
    except Exception as exc:
        # Never print raw dependency exceptions or embedded source/model configuration.
        print('Grading replay failed: ' + type(exc).__name__)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
