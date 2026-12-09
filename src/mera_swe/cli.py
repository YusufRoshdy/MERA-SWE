"""Portable experiment launcher. One original model attempt per task."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tomllib
from urllib.parse import urlsplit

import yaml

from . import validation

ASSETS = Path(__file__).parent / 'assets'
TASK_COMMIT = 'a66dec902ecf72d614bd96a3fa0d4ded857ffef7'
PILOT = ['go-001', 'py-001', 'php-001']


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + '.partial')
    tmp.write_text(json.dumps(value, indent=2) + '\n')
    tmp.replace(path)


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fingerprint(directory):
    return {str(p.relative_to(directory)): sha256(p)
            for p in sorted(Path(directory).rglob('*')) if p.is_file()}


def workspace(value=None):
    root = Path(value or Path.cwd()).resolve()
    if not (root / 'upstream/SWE-MERA-CHALLENGE/dataset.toml').is_file():
        raise ValueError('Run from the repository root (or use --root). Initialize the task submodule first.')
    return root


def profile(path):
    value = yaml.safe_load(Path(path).read_text())
    if not isinstance(value, dict):
        raise ValueError('Profile must be a YAML mapping.')
    required = {'model', 'provider', 'verified', 'concurrency', 'reasoning_effort',
                'max_output_tokens', 'cost_limit_usd', 'agent_timeout_sec',
                'setup_timeout_sec', 'verifier_timeout_sec', 'model_retry_attempts'}
    allowed = required | {'verification_rounds', 'connection_poll_seconds', 'model_registry'}
    if required - value.keys() or value.keys() - allowed:
        raise ValueError('Profile contains missing or unknown fields.')
    if value['provider'] not in ('litellm', 'openai') or type(value['verified']) is not bool:
        raise ValueError('Provider must be litellm or openai; verified must be a boolean.')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]*', value['model']):
        raise ValueError('Use the exact model alias without a provider prefix.')
    if value['reasoning_effort'] != 'medium':
        raise ValueError('The submission validator currently supports medium reasoning only.')
    for key in ('concurrency', 'max_output_tokens', 'agent_timeout_sec', 'setup_timeout_sec',
                'verifier_timeout_sec', 'model_retry_attempts'):
        if type(value[key]) is not int or value[key] < 1:
            raise ValueError(f'{key} must be a positive integer.')
    if type(value['cost_limit_usd']) not in (int, float) or value['cost_limit_usd'] <= 0:
        raise ValueError('cost_limit_usd must be positive; accounting cannot be disabled.')
    if value['agent_timeout_sec'] != 3600 or value['verifier_timeout_sec'] != 3600:
        raise ValueError('Original benchmark runs retain the official 3600-second phase limits.')
    if value['verified']:
        for key in ('verification_rounds', 'connection_poll_seconds'):
            if type(value.get(key)) is not int or value[key] < 1:
                raise ValueError(f'{key} must be a positive integer for verified runs.')
    return value


def selected_tasks(root, full=False, names=None):
    task_root = root / 'upstream/SWE-MERA-CHALLENGE/tasks'
    public = {}
    for p in sorted(task_root.glob('*/task.toml')):
        data = tomllib.loads(p.read_text())
        if data.get('task', {}).get('name') != f'swemera/{p.parent.name}':
            raise ValueError('Unexpected task identity in the pinned dataset.')
        public[p.parent.name] = data
    selected = list(public) if full else list(names or PILOT)
    if len(set(selected)) != len(selected) or set(selected) - public.keys():
        raise ValueError('Task IDs must be unique exact IDs in the public dataset.')
    if full and len(selected) != 49:
        raise ValueError('A full submission requires all 49 public tasks.')
    for name in selected:
        if any(public[name].get(phase, {}).get('timeout_sec') != 3600
               for phase in ('agent', 'verifier')):
            raise ValueError('Pinned task timeout differs from the benchmark profile.')
    return selected


def validate_url(base):
    parsed = urlsplit(base)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path.rstrip('/') != '/v1'):
        raise ValueError('API base must be an HTTPS /v1 URL without credentials, query, or fragment.')
    return base.rstrip('/'), parsed.hostname


def credentials(root, config, check=True):
    from dotenv import dotenv_values
    from openai import OpenAI
    values = dotenv_values(root / '.env', interpolate=False)
    prefix = 'LITELLM' if config['provider'] == 'litellm' else 'OPENAI'
    key = os.environ.get(prefix + '_API_KEY') or values.get(prefix + '_API_KEY')
    base = os.environ.get(prefix + '_BASE_URL') or values.get(prefix + '_BASE_URL')
    if prefix == 'OPENAI' and not base:
        base = 'https://api.openai.com/v1'
    if not key or not base or key in ('YOUR_API_KEY', 'PUT_KEY_HERE'):
        raise ValueError(f'Set {prefix}_API_KEY and {prefix}_BASE_URL in .env or the process environment.')
    base, _ = validate_url(base)
    if check:
        try:
            with OpenAI(api_key=key, base_url=base, timeout=30, max_retries=0) as client:
                available = {item.id for item in client.models.list().data}
        except Exception as exc:
            raise ValueError('Model-list check failed: ' + type(exc).__name__) from None
        if config['model'] not in available:
            raise ValueError('Requested exact model alias was absent from the provider model list.')
    return key, base


def configuration(root, run, config, names, base):
    from harbor.models.job.config import JobConfig
    base, host = validate_url(base)
    registry_path = Path(config.get('model_registry') or ASSETS / 'model-registry.json')
    if not registry_path.is_absolute():
        registry_path = root / registry_path
    registry = json.loads(registry_path.read_text())
    aliases = (config['model'], 'openai/' + config['model'])
    if not any(alias in registry for alias in aliases):
        raise ValueError('Supply a model_registry JSON with price metadata for this model alias.')
    mini = yaml.safe_load((ASSETS / 'mini.yaml').read_text())
    mini['agent'].update(step_limit=0, wall_time_limit_seconds=3500)
    mini['environment']['timeout'] = 300
    mini['model'] = {'model_class': 'litellm_response', 'cost_tracking': 'default',
                     'model_kwargs': {'store': False, 'drop_params': False, 'api_base': base, 'timeout': 180}}
    if config['verified']:
        mini['agent']['agent_class'] = 'mera_verified_agent.VerifiedAgent'
        mini['agent']['instance_template'] = mini['agent']['instance_template'].replace(
            '<important>After this command, you cannot continue working on this task.</important>',
            'The verification gate decides whether to finish or continue repairs.')
        mini['agent']['instance_template'] += '\n\n' + (ASSETS / 'workflow.txt').read_text()
        mini['agent'].update(max_verification_rounds=config['verification_rounds'],
                             model_retry_attempts=config['model_retry_attempts'],
                             connection_poll_seconds=config['connection_poll_seconds'],
                             max_consecutive_format_errors=6)
    agent_class = 'VerifiedMiniSweAgent' if config['verified'] else 'PinnedMiniSweAgent'
    harbor = {
        'job_name': run.name, 'jobs_dir': str(run / 'jobs'), 'n_attempts': 1,
        'n_concurrent_trials': config['concurrency'], 'retry': {'max_retries': 0},
        'agents': [{'import_path': 'mera_swe.harness:' + agent_class,
                    'model_name': 'openai/' + config['model'],
                    'override_timeout_sec': config['agent_timeout_sec'],
                    'override_setup_timeout_sec': config['setup_timeout_sec'],
                    'extra_allowed_hosts': [host],
                    'kwargs': {'version': '2.4.6', 'reasoning_effort': config['reasoning_effort'],
                               'max_tokens': config['max_output_tokens'],
                               'cost_limit': str(config['cost_limit_usd']),
                               'model_retry_attempts': config['model_retry_attempts'],
                               'config_file': str(run / 'mini-config.yaml'),
                               'litellm_model_registry_file': str(run / 'model-registry.json')}}],
        'verifier': {'override_timeout_sec': config['verifier_timeout_sec']},
        'tasks': [{'path': str(root / 'upstream/SWE-MERA-CHALLENGE/tasks' / name)} for name in names],
    }
    JobConfig.model_validate(harbor)
    return harbor, mini, registry


def child_env(key, base):
    env = os.environ.copy()
    env.update(OPENAI_API_KEY=key, OPENAI_BASE_URL=base, OPENAI_API_BASE=base,
               PYTHON_DOTENV_DISABLED='1')
    for field in ('MSWEA_API_KEY', 'DOCKER_DEFAULT_PLATFORM', 'LITELLM_API_KEY'):
        env.pop(field, None)
    return env


def harbor_executable():
    path = Path(sys.executable).parent / 'harbor'
    if path.is_file():
        return str(path)
    found = shutil.which('harbor')
    if not found:
        raise ValueError('Harbor executable unavailable; run uv sync --locked.')
    return found


def check_task_pin(root):
    directory = root / 'upstream/SWE-MERA-CHALLENGE'
    commit = subprocess.check_output(['git', '-C', str(directory), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(directory), 'status', '--porcelain'], text=True).strip()
    if commit != TASK_COMMIT or dirty:
        raise ValueError('Task submodule must be clean at the recorded benchmark commit.')


def source_revision(root):
    commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=no'], text=True).strip()
    return {'git_commit': commit, 'tracked_changes_present': bool(dirty)}


def summarize(run):
    manifest = json.loads((run / 'manifest.json').read_text())
    job = run / 'jobs' / run.name
    rows = []
    for p in sorted(job.glob('*/result.json')):
        data = json.loads(p.read_text())
        reward = (data.get('verifier_result') or {}).get('rewards', {}).get('reward')
        error = (data.get('exception_info') or {}).get('exception_type')
        valid_reward = type(reward) in (int, float) and reward in (0, 1)
        rows.append({'task': data['task_name'].split('/')[-1], 'trial': p.parent.name,
                     'reward': reward, 'exception_type': error,
                     'evaluated': bool(data.get('finished_at') and error in (None, 'AgentTimeoutError')
                                       and valid_reward)})
    names = manifest['tasks']
    counts = Counter(row['task'] for row in rows)
    root_result = json.loads((job / 'result.json').read_text()) if (job / 'result.json').is_file() else {}
    complete = bool(root_result.get('finished_at') and set(counts) == set(names)
                    and all(count == 1 for count in counts.values()) and all(r['evaluated'] for r in rows))
    resolved = sum(row['evaluated'] and row['reward'] == 1 for row in rows)
    return {'expected_tasks': len(names), 'recorded_tasks': len(rows),
            'evaluated_tasks': sum(r['evaluated'] for r in rows), 'resolved': resolved,
            'evaluation_complete': complete, 'pass_at_1': resolved / len(names) if complete else None,
            'tasks': rows}


def contains_secret(directory, key):
    needle = key.encode()
    for p in Path(directory).rglob('*'):
        if p.is_file():
            with p.open('rb') as stream:
                tail = b''
                while chunk := stream.read(1024 * 1024):
                    data = tail + chunk
                    if needle in data:
                        return True
                    tail = data[-len(needle):]
    return False


def visible_evidence(job, config, expected):
    errors, rows = [], []
    for p in sorted(job.glob('*/agent/mini-swe-agent.trajectory.json')):
        info = json.loads(p.read_text()).get('info', {})
        actual = info.get('config', {})
        agent = actual.get('agent', {})
        if actual.get('agent_type') != 'mera_verified_agent.VerifiedAgent':
            errors.append(p.parent.parent.name + ': wrong verification agent')
        settings = {'max_verification_rounds': config['verification_rounds'],
                    'model_retry_attempts': config['model_retry_attempts'],
                    'connection_poll_seconds': config['connection_poll_seconds'],
                    'wall_time_limit_seconds': 3500, 'max_consecutive_format_errors': 6}
        if any(agent.get(k) != v for k, v in settings.items()):
            errors.append(p.parent.parent.name + ': verification settings mismatch')
        rounds = info.get('verification_rounds', [])
        report = p.parent / 'visible-verification.json'
        if not report.is_file() or json.loads(report.read_text()).get('rounds') != rounds:
            errors.append(p.parent.parent.name + ': missing or mismatched review evidence')
        if info.get('exit_status') == 'Submitted' and not rounds:
            errors.append(p.parent.parent.name + ': submitted without a review')
        rows.append({'trial': p.parent.parent.name, 'review_rounds': len(rounds)})
    return {'valid': not errors and len(rows) == expected, 'errors': errors, 'tasks': rows}


def finalize(root, run, key):
    manifest = json.loads((run / 'manifest.json').read_text())
    result = run / 'jobs' / run.name / 'result.json'
    if not result.is_file() or not json.loads(result.read_text()).get('finished_at'):
        raise ValueError('Original Harbor job is unfinished; finalization refused.')
    if contains_secret(run, key):
        raise ValueError('Credential detected in run artifacts; packaging refused. Evidence retained locally.')
    summary = summarize(run)
    write_json(run / 'summary.json', summary)
    manifest['status'] = 'complete' if summary['evaluation_complete'] else 'incomplete'
    if manifest['profile']['verified']:
        evidence = visible_evidence(run / 'jobs' / run.name, manifest['profile'], len(manifest['tasks']))
        write_json(run / 'visible-verification-summary.json', evidence)
        if not evidence['valid']:
            manifest['status'] = 'verification_evidence_failed'
    if manifest['full'] and manifest['status'] == 'complete':
        job = run / 'jobs' / run.name
        dataset = root / 'upstream/SWE-MERA-CHALLENGE/dataset.toml'
        report = validation.Validator(job, dataset, 'openai/' + manifest['profile']['model']).validate()
        write_json(run / 'job-validation.json', report)
        if report['valid']:
            archive = run / 'submission.zip'
            if not archive.exists():
                subprocess.run(['bash', str(root / 'upstream/SWE-MERA-CHALLENGE/scripts/create-submission.sh'),
                                str(job), str(archive)], check=True)
            report = validation.Validator(job, dataset, 'openai/' + manifest['profile']['model']).validate(archive)
            write_json(run / 'submission-validation.json', report)
            manifest['status'] = 'submission_ready' if report['valid'] else 'submission_validation_failed'
        else:
            manifest['status'] = 'job_validation_failed'
    write_json(run / 'manifest.json', manifest)
    print(json.dumps({'status': manifest['status'], **{k: v for k, v in summary.items() if k != 'tasks'}}, indent=2))
    return 0 if manifest['status'] in ('complete', 'submission_ready') else 2


def resume_audit(job):
    """Conservatively reject any infrastructure retry after possible agent queries."""
    cfg = json.loads((job / 'config.json').read_text())
    result = job / 'result.json'
    if not result.is_file() or not json.loads(result.read_text()).get('finished_at'):
        raise ValueError('Original job has not finished recording; automatic resume refused.')
    if cfg.get('n_attempts', 1) != 1 or cfg.get('retry', {}).get('max_retries', 0) != 0:
        raise ValueError('Recovery requires one original attempt and zero automatic task retries.')
    failed, retained = [], {}
    for trial in sorted(p for p in job.iterdir() if p.is_dir() and (p / 'config.json').is_file()):
        result = trial / 'result.json'
        if not result.is_file():
            raise ValueError('Incomplete trial has ambiguous model provenance; automatic resume refused.')
        data = json.loads(result.read_text())
        error = data.get('exception_info')
        reward = (data.get('verifier_result') or {}).get('rewards', {}).get('reward')
        graded_timeout = (error and error.get('exception_type') == 'AgentTimeoutError'
                         and data.get('finished_at') and type(reward) in (int, float)
                         and reward in (0, 1))
        if not error or graded_timeout:
            retained[trial.name] = fingerprint(trial)
            continue
        usage = data.get('agent_result') or {}
        if ((data.get('agent_execution') or {}).get('started_at')
                or any(usage.get(k) for k in ('n_input_tokens', 'n_output_tokens', 'cost_usd'))
                or any((trial / 'agent').glob('*trajectory*'))):
            raise ValueError('Failed trial may have queried the model; automatic retry refused: ' + trial.name)
        if error['exception_type'] not in ('RuntimeError', 'EnvironmentStartTimeoutError',
                                         'AgentSetupTimeoutError', 'NonZeroAgentExitCodeError'):
            raise ValueError('Unexpected failure class; automatic retry refused.')
        failed.append({'trial': trial.name, 'exception_type': error['exception_type']})
    if not failed:
        raise ValueError('No eligible pre-query provisioning failures to resume.')
    return {'failed': failed, 'retained_files': retained, 'job_config_sha256': sha256(job / 'config.json')}


def execute(root, run, config, key, base, command, audit=None):
    manifest = json.loads((run / 'manifest.json').read_text())
    manifest.update(status='running', launcher_pid=os.getpid())
    write_json(run / 'manifest.json', manifest)
    process = None
    try:
        with (run / 'console.log').open('a') as output:
            process = subprocess.Popen(command, cwd=root, env=child_env(key, base),
                                       stdout=output, stderr=subprocess.STDOUT)
            write_json(run / 'process.json', {'launcher_pid': os.getpid(), 'harbor_pid': process.pid})
            print(f'Harbor PID {process.pid}; artifacts: {run}', flush=True)
            code = process.wait()
    except KeyboardInterrupt:
        if process and process.poll() is None:
            process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=50)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        manifest['status'] = 'interrupted'
        write_json(run / 'manifest.json', manifest)
        return 130
    if audit:
        job = run / 'jobs' / run.name
        if sha256(job / 'config.json') != audit['job_config_sha256'] or any(
                fingerprint(job / name) != files for name, files in audit['retained_files'].items()):
            raise ValueError('Recovery altered retained completed trials or job configuration.')
    manifest['harbor_exit_code'] = code
    write_json(run / 'manifest.json', manifest)
    return finalize(root, run, key)


def main(argv=None):
    os.environ['PYTHON_DOTENV_DISABLED'] = '1'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, help='Repository root (default: current directory)')
    commands = parser.add_subparsers(dest='command', required=True)
    run_parser = commands.add_parser('run', help='Start a new pilot or full benchmark')
    run_parser.add_argument('--config', type=Path, default=Path('configs/luna-verified.yaml'))
    run_parser.add_argument('--run-id', required=True)
    selection = run_parser.add_mutually_exclusive_group()
    selection.add_argument('--full', action='store_true')
    selection.add_argument('--tasks', nargs='+')
    run_parser.add_argument('--concurrency', type=int)
    run_parser.add_argument('--dry-run', action='store_true', help='No credentials, writes, Docker, or API calls')
    doctor = commands.add_parser('doctor', help='Check pinned checkout and runtime; no model generation')
    doctor.add_argument('--config', type=Path, default=Path('configs/luna-verified.yaml'))
    doctor.add_argument('--offline', action='store_true', help='Skip Docker and provider network checks')
    for name in ('status', 'finalize', 'resume'):
        sub = commands.add_parser(name)
        sub.add_argument('run_id')
        if name == 'resume':
            sub.add_argument('--audit-only', action='store_true')
    validate = commands.add_parser('validate')
    validate.add_argument('job', type=Path)
    validate.add_argument('--zip', type=Path, dest='archive')
    validate.add_argument('--model', default='gpt-6-luna')
    args = parser.parse_args(argv)
    try:
        root = workspace(args.root)
        if args.command == 'validate':
            report = validation.Validator(args.job, root / 'upstream/SWE-MERA-CHALLENGE/dataset.toml',
                                           'openai/' + args.model).validate(args.archive)
            print(json.dumps(report, indent=2))
            return 0 if report['valid'] else 2
        if args.command in ('run', 'doctor'):
            path = args.config if args.config.is_absolute() else root / args.config
            config = profile(path)
            if args.command == 'doctor':
                check_task_pin(root)
                print('Pinned task checkout is clean.')
                for package, version in (('harbor', '0.22.0'), ('mini-swe-agent', '2.4.6'),
                                         ('litellm', '1.98.0'), ('openai', '2.54.0')):
                    if importlib.metadata.version(package) != version:
                        raise ValueError('Runtime version mismatch: ' + package)
                print('Pinned runtime versions match.')
                if not args.offline:
                    subprocess.run(['docker', 'info', '--format', 'Docker: {{.Architecture}}, {{.NCPU}} CPUs'], check=True)
                    from harbor.environments.docker.docker import DockerEnvironment
                    DockerEnvironment.preflight()
                    # This is Harbor 0.22.0's own daemon-kernel probe, pinned with the runtime.
                    if not DockerEnvironment._egress_control_kernel_support():
                        raise ValueError('Docker daemon kernel failed Harbor\'s network-policy support probe.')
                    credentials(root, config)
                    print('Docker network-policy probe and model-list check passed. No model generation requested.')
                return 0
            run_id = args.run_id
        else:
            run_id = args.run_id
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', run_id):
            raise ValueError('Run ID must be 1–64 lowercase letters, digits, underscores, or hyphens.')
        run = root / 'runs' / run_id
        if args.command == 'run':
            if args.concurrency is not None:
                if args.concurrency < 1:
                    raise ValueError('Concurrency must be positive.')
                config['concurrency'] = args.concurrency
            names = selected_tasks(root, args.full, args.tasks)
            if args.dry_run:
                harbor, mini, _ = configuration(root, run, config, names, 'https://provider.example/v1')
                print(json.dumps({'harbor': harbor, 'mini': mini, 'credentials_loaded': False}, indent=2))
                return 0
            if run.exists():
                raise ValueError('Run ID already exists; refusing to overwrite or repeat model attempts.')
            check_task_pin(root)
            key, base = credentials(root, config)
            harbor, mini, registry = configuration(root, run, config, names, base)
            run.mkdir(parents=True, exist_ok=False)
            write_json(run / 'harbor-config.json', harbor)
            (run / 'mini-config.yaml').write_text(yaml.safe_dump(mini, sort_keys=False))
            write_json(run / 'model-registry.json', registry)
            source = Path(__file__).parent
            manifest = {'run_id': run_id, 'created_at': now(), 'status': 'prepared', 'profile': config,
                        'full': args.full, 'tasks': names, 'task_commit': TASK_COMMIT,
                        'task_config_sha256': {name: sha256(root / 'upstream/SWE-MERA-CHALLENGE/tasks' / name / 'task.toml') for name in names},
                        'source_sha256': {str(p.relative_to(source)): sha256(p) for p in sorted(source.rglob('*'))
                                          if p.is_file() and '__pycache__' not in p.parts},
                        'uv_lock_sha256': sha256(root / 'uv.lock'),
                        'profile_file_sha256': sha256(path), 'source_revision': source_revision(root),
                        'policy': {'agent_attempts': 1, 'task_retries': 0, 'fresh_agent_per_task': True,
                                   'official_verifier_feedback_to_agent': False,
                                   'cost_note': 'Soft model-price estimates; actual provider billing is authoritative.'}}
            write_json(run / 'manifest.json', manifest)
            return execute(root, run, config, key, base, [harbor_executable(), 'run', '--config',
                str(run / 'harbor-config.json'), '--plugin', 'mera_swe.harness:InfrastructureRecoveryPlugin', '--yes'])
        manifest = json.loads((run / 'manifest.json').read_text())
        config = manifest['profile']
        if args.command == 'status':
            print(json.dumps({'status': manifest['status'], **summarize(run)}, indent=2))
            return 0
        if args.command == 'finalize':
            key, _ = credentials(root, config, check=False)
            return finalize(root, run, key)
        job = run / 'jobs' / run.name
        audit = resume_audit(job)
        if args.audit_only:
            print(json.dumps({'eligible_pre_query_failures': audit['failed'],
                              'retained_trials': len(audit['retained_files'])}, indent=2))
            return 0
        if (run / 'recovery').exists():
            raise ValueError('Recovery already recorded; refusing a second automatic replay.')
        key, base = credentials(root, config)
        recorded_base = yaml.safe_load((run / 'mini-config.yaml').read_text())['model']['model_kwargs']['api_base']
        if base != recorded_base:
            raise ValueError('Provider endpoint differs from the original run; resume refused.')
        check_task_pin(root)
        snapshot = run / 'recovery'
        snapshot.mkdir()
        shutil.copytree(job, snapshot / 'original-job')
        write_json(snapshot / 'audit.json', audit)
        command = [harbor_executable(), 'jobs', 'resume', '--job-path', str(job),
                   '--plugin', 'mera_swe.harness:InfrastructureRecoveryPlugin']
        for error in sorted({item['exception_type'] for item in audit['failed']}):
            command.extend(['--filter-error-type', error])
        return execute(root, run, config, key, base, command, audit)
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        # Only deliberately constructed ValueErrors contain text; raw SDK/process errors can include secrets.
        print(str(exc) if type(exc) is ValueError else type(exc).__name__, file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
