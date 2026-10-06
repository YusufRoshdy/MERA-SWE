import json
from pathlib import Path
import subprocess
import sys


def test_corrupt_grading_transfer_refused_before_docker_or_model_execution(tmp_path):
    (tmp_path / 'source-trial').mkdir()
    (tmp_path / 'source-trial/result.json').write_text('{}')
    (tmp_path / 'transfer-manifest.json').write_text(json.dumps({
        'source_trial_files': {'result.json': 'incorrect-checksum'}, 'replay_task_files': {}}))
    script = Path(__file__).resolve().parents[1] / 'scripts/replay_saved_patch.py'
    result = subprocess.run([sys.executable, str(script), '--bundle', str(tmp_path),
                             '--run-id', 'corrupt-transfer'], capture_output=True, text=True)
    assert result.returncode == 2
    assert 'ValueError' in result.stdout
    assert not (tmp_path / 'grading-results').exists()
