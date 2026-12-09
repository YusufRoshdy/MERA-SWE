import json
from pathlib import Path
from unittest.mock import patch

import pytest

from mera_swe import cli

ROOT = Path(__file__).resolve().parents[1]


def test_full_dry_run_never_reads_credentials_or_starts_process(capsys):
    with patch.object(cli, 'credentials', side_effect=AssertionError('credentials read')), \
         patch.object(cli.subprocess, 'Popen', side_effect=AssertionError('process started')):
        assert cli.main(['--root', str(ROOT), 'run', '--config', 'configs/luna-verified.yaml',
                         '--run-id', 'test-only-dry-run', '--full', '--dry-run']) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data['harbor']['tasks']) == 49
    assert data['harbor']['n_attempts'] == 1
    assert data['harbor']['retry']['max_retries'] == 0
    assert data['harbor']['n_concurrent_trials'] == 8
    assert data['mini']['agent']['max_verification_rounds'] == 4
    assert data['credentials_loaded'] is False
    assert not (ROOT / 'runs/test-only-dry-run').exists()


def test_model_without_price_metadata_is_rejected():
    config = cli.profile(ROOT / 'configs/luna-baseline.yaml')
    config['model'] = 'unpriced-model'
    with pytest.raises(ValueError, match='price metadata'):
        cli.configuration(ROOT, ROOT / 'runs/unpriced', config, ['go-001'], 'https://api.example/v1')


@pytest.mark.parametrize('url', ['http://api.example/v1', 'https://key@api.example/v1',
                                'https://api.example/v1?key=secret', 'https://api.example/wrong'])
def test_api_urls_cannot_embed_credentials(url):
    with pytest.raises(ValueError, match='without credentials'):
        cli.validate_url(url)


def test_duplicate_task_ids_rejected():
    with pytest.raises(ValueError, match='unique'):
        cli.selected_tasks(ROOT, names=['go-001', 'go-001'])


def trial(job, name, **fields):
    path = job / name
    path.mkdir()
    (path / 'config.json').write_text('{}')
    (path / 'result.json').write_text(json.dumps(fields))
    return path


def test_recovery_preserves_completed_attempts_and_audits_only_setup(tmp_path):
    (tmp_path / 'config.json').write_text(json.dumps({'n_attempts': 1, 'retry': {'max_retries': 0}}))
    (tmp_path / 'result.json').write_text(json.dumps({'finished_at': '2026-10-06T00:00:00Z'}))
    complete = trial(tmp_path, 'done', finished_at='2026-10-06T00:00:00Z', verifier_result={'rewards': {'reward': 0}})
    trial(tmp_path, 'setup', exception_info={'exception_type': 'AgentSetupTimeoutError'})
    audit = cli.resume_audit(tmp_path)
    assert audit['failed'] == [{'trial': 'setup', 'exception_type': 'AgentSetupTimeoutError'}]
    assert audit['retained_files']['done'] == cli.fingerprint(complete)


@pytest.mark.parametrize('field', ['started_at', 'usage', 'trajectory'])
def test_recovery_refuses_any_evidence_of_model_execution(tmp_path, field):
    (tmp_path / 'config.json').write_text('{}')
    (tmp_path / 'result.json').write_text(json.dumps({'finished_at': '2026-10-06T00:00:00Z'}))
    fields = {'exception_info': {'exception_type': 'RuntimeError'}}
    if field == 'started_at':
        fields['agent_execution'] = {'started_at': '2026-10-06T00:00:00Z'}
    if field == 'usage':
        fields['agent_result'] = {'n_input_tokens': 1}
    path = trial(tmp_path, 'ambiguous', **fields)
    if field == 'trajectory':
        (path / 'agent').mkdir()
        (path / 'agent/trajectory.json').write_text('{}')
    with pytest.raises(ValueError, match='may have queried'):
        cli.resume_audit(tmp_path)


def test_incomplete_run_has_no_score(tmp_path):
    run = tmp_path / 'example'
    job = run / 'jobs/example'
    job.mkdir(parents=True)
    (run / 'manifest.json').write_text(json.dumps({'tasks': ['go-001', 'php-003']}))
    (job / 'result.json').write_text(json.dumps({'finished_at': '2026-10-06T00:00:00Z'}))
    trial(job, 'go', task_name='swemera/go-001', finished_at='2026-10-06T00:00:00Z',
          verifier_result={'rewards': {'reward': 1}})
    trial(job, 'php', task_name='swemera/php-003', finished_at='2026-10-06T00:00:00Z',
          exception_info={'exception_type': 'VerifierTimeoutError'})
    summary = cli.summarize(run)
    assert summary['resolved'] == 1
    assert summary['evaluation_complete'] is False
    assert summary['pass_at_1'] is None


def test_bounded_agent_timeout_with_completed_grading_is_retained(tmp_path):
    run = tmp_path / 'bounded'
    job = run / 'jobs/bounded'
    job.mkdir(parents=True)
    (run / 'manifest.json').write_text(json.dumps({'tasks': ['go-001']}))
    (job / 'config.json').write_text('{}')
    (job / 'result.json').write_text(json.dumps({'finished_at': '2026-10-06T00:00:00Z'}))
    completed = trial(job, 'bounded-agent', task_name='swemera/go-001',
                      finished_at='2026-10-06T00:00:00Z', agent_execution={'started_at': '2026-10-05T23:00:00Z'},
                      exception_info={'exception_type': 'AgentTimeoutError'},
                      verifier_result={'rewards': {'reward': 0}})
    summary = cli.summarize(run)
    assert summary['evaluation_complete'] is True
    assert summary['pass_at_1'] == 0
    trial(job, 'setup', exception_info={'exception_type': 'AgentSetupTimeoutError'})
    audit = cli.resume_audit(job)
    assert audit['retained_files'][completed.name] == cli.fingerprint(completed)
    assert len(audit['failed']) == 1
