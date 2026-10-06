"""Test actual visible-check failures/repairs, dependency setup and reconnection."""
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
os.environ['PYTHON_DOTENV_DISABLED'] = '1'
from mera_swe.agent_verified import MARKER, PLAN, VerifiedAgent, APIConnectionError
from minisweagent.exceptions import Submitted, TimeExceeded, LimitsExceeded
from litellm.exceptions import AuthenticationError


class Model:
    def get_template_vars(self):
        return {}

    def format_observation_messages(self, message, outputs, variables):
        return [{'type': 'function_call_output', 'call_id': action['tool_call_id'], 'output': json.dumps(output)}
                for action, output in zip(message['extra']['actions'], outputs, strict=True)]

    def serialize(self):
        return {}


class Environment:
    def __init__(self, directory):
        self.directory, self.calls = directory, []
        self.plan = {'requirements': ['result() returns requested value'],
                     'commands': [{'command': 'cd /testbed && python3 -m unittest discover -v', 'purpose': 'Exercise actual implementation'}]}

    def execute(self, action, **kwargs):
        command = action['command']
        self.calls.append((command, kwargs))
        if command == 'cat ' + PLAN:
            return {'returncode': 0, 'output': json.dumps(self.plan)}
        command = command.replace('/testbed', str(self.directory))
        completed = subprocess.run(command, shell=True, capture_output=True, text=True,
                                   timeout=kwargs.get('timeout', 300),
                                   env={**os.environ, 'PATH': os.environ['PATH']})
        return {'returncode': completed.returncode, 'output': completed.stdout + completed.stderr}

    def get_template_vars(self):
        return {}

    def serialize(self):
        return {}


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='mera-gate-')
        self.directory = Path(self.temp.name)
        subprocess.run([shutil.which('git'), 'init', '-q', str(self.directory)], check=True)
        (self.directory / 'feature.py').write_text('def result():\n    return 0\n')
        (self.directory / 'test_feature.py').write_text('import unittest\nfrom feature import result\nclass Checks(unittest.TestCase):\n def test_result(self): self.assertEqual(result(), 7)\n')
        self.env = Environment(self.directory)
        self.agent = VerifiedAgent(Model(), self.env, system_template='Test', instance_template='{{task}}',
                                   mode='yolo', confirm_exit=False, wall_time_limit_seconds=3500,
                                   max_consecutive_format_errors=6)

    def tearDown(self):
        self.temp.cleanup()

    def submit(self, command=None):
        return self.agent.execute_actions({'extra': {'actions': [{'command': command or 'echo ' + MARKER, 'tool_call_id': 'call_gate'}]}})

    def test_failed_real_test_blocks_then_repaired_code_submits(self):
        self.submit()
        self.assertEqual(self.agent.verification_rounds[-1]['status'], 'failed')
        self.assertIn('AssertionError', self.agent.messages[-1]['output'])
        self.assertEqual(self.agent.messages[-1]['call_id'], 'call_gate')
        (self.directory / 'feature.py').write_text('def result():\n    return 7  # repaired\n')
        with self.assertRaises(Submitted):
            self.submit()
        self.assertEqual([r['status'] for r in self.agent.verification_rounds], ['failed', 'passed'])
        self.assertEqual(self.env.calls[-1][1]['timeout'], 300)

    def test_syntax_only_plan_is_rejected(self):
        self.env.plan['commands'][0]['command'] = 'python3 -m py_compile feature.py'
        self.submit()
        self.assertIn('native test runner', self.agent.verification_rounds[-1]['plan_error'])
        self.assertEqual(len(self.env.calls), 2)

    def test_three_repairs_then_submit_best_failing_patch(self):
        for _ in range(3):
            self.submit()
        with self.assertRaises(Submitted) as caught:
            self.submit()
        self.assertEqual(caught.exception.messages[0]['extra']['verification_status'], 'failed')
        self.assertEqual(len(self.agent.verification_rounds), 4)

    def test_combined_marker_cannot_bypass_gate(self):
        self.submit('true; echo ' + MARKER)
        self.assertFalse(self.env.calls)

    def test_plan_is_removed_before_patch_checks(self):
        plan = self.directory / Path(PLAN).name
        plan.write_text(json.dumps(self.env.plan))
        self.submit()
        self.assertFalse(plan.exists())

    def test_deadline_records_unperformed_checks_as_failed(self):
        self.agent._start_time = time.time() - 3480
        self.submit()
        self.assertEqual(self.agent.verification_rounds[-1]['status'], 'failed')
        self.assertIn('Insufficient', self.agent.verification_rounds[-1]['checks'][1]['exception_info'])

    def test_report_matches_native_and_checkpoint_is_atomic(self):
        self.submit()
        output = self.directory / 'logs/mini-swe-agent.trajectory.json'
        self.agent.save(output)
        native = json.loads(output.read_text())
        report = json.loads((output.parent / 'visible-verification.json').read_text())
        self.assertEqual(native['info']['verification_rounds'], report['rounds'])
        self.assertFalse(list(output.parent.glob('*.tmp')))
        self.assertEqual(native['info']['config']['agent']['model_retry_attempts'], 15)

    def test_offline_connection_recovers_without_new_attempt_or_api_charge(self):
        self.agent.proxy_reachable = Mock(side_effect=[False, False, True])
        with patch('mera_swe.agent_verified.time.sleep'):
            self.agent.wait_for_connection()
        self.assertEqual(len(self.agent.connection_events), 1)
        self.assertIn('recovered_at', self.agent.connection_events[0])
        self.assertEqual(self.agent.n_calls, 0)

    def test_connection_wait_respects_task_deadline(self):
        self.agent._start_time = time.time() - 3501
        self.agent.proxy_reachable = Mock(return_value=False)
        with self.assertRaises(TimeExceeded):
            self.agent.wait_for_connection()
        self.agent.proxy_reachable.assert_not_called()

    def test_exhausted_transient_request_retries_continue_same_agent(self):
        self.agent.proxy_reachable = Mock(return_value=True)
        response = {'role': 'assistant', 'content': 'Recovered', 'extra': {}}
        self.agent.model.query = Mock(side_effect=[APIConnectionError(message='synthetic', model='gpt-6-luna', llm_provider='openai'), response])
        with patch('mera_swe.agent_verified.time.sleep'):
            self.assertEqual(self.agent.query(), response)
        self.assertEqual(self.agent.model.query.call_count, 2)
        self.assertEqual(self.agent.messages, [response])
        self.assertEqual(self.agent.connection_events[0]['error_type'], 'APIConnectionError')

    def test_permanent_authentication_error_is_not_retried(self):
        self.agent.proxy_reachable = Mock(return_value=True)
        self.agent.model.query = Mock(side_effect=AuthenticationError(message='synthetic', model='gpt-6-luna', llm_provider='openai'))
        with self.assertRaises(AuthenticationError):
            self.agent.query()
        self.assertEqual(self.agent.model.query.call_count, 1)


class DependencySetupTests(unittest.TestCase):
    def run_setup(self, code, existing_lock=False, go=False):
        with tempfile.TemporaryDirectory(prefix='mera-deps-') as temp:
            directory = Path(temp)
            project, logs, binaries = [directory / name for name in ('project', 'logs', 'bin')]
            for p in (project, logs, binaries):
                p.mkdir()
            if go:
                (project / 'go.mod').write_text('module original\n')
                program = 'from pathlib import Path\np=Path.cwd(); (p/"go.mod").write_text("changed"); (p/"go.sum").write_text("generated")\n'
                binary = binaries / 'go'
            else:
                (project / 'composer.json').write_text('{"require":{}}')
                if existing_lock:
                    (project / 'composer.lock').write_text('original lock')
                program = 'from pathlib import Path\np=Path.cwd(); (p/"vendor").mkdir(); (p/"vendor/autoload.php").touch()\nif not (p/"composer.lock").exists(): (p/"composer.lock").write_text("generated")\n'
                binary = binaries / 'composer'
            binary.write_text('#!/bin/sh\nexec ' + shlex.quote(sys.executable) + " - <<'PY'\n" + program + f'raise SystemExit({code})\nPY\n')
            binary.chmod(0o700)
            php = binaries / 'php'
            php.write_text('#!/bin/sh\nexit 0\n')
            php.chmod(0o700)
            source = (ROOT / 'src/mera_swe/dependency_setup.py').read_text()
            source = source.replace("Path('/testbed')", f'Path({str(project)!r})').replace("Path('/logs/agent')", f'Path({str(logs)!r})')
            script = directory / 'setup.py'
            script.write_text(source)
            subprocess.run([sys.executable, str(script)], check=True, env={**os.environ, 'PATH': str(binaries) + ':' + os.environ['PATH']})
            report = json.loads((logs / 'dependency-setup.json').read_text())
            return report, {p.name: p.read_text() for p in project.iterdir() if p.is_file()}

    def test_composer_success_without_adding_lock_to_patch(self):
        report, files = self.run_setup(0)
        self.assertEqual(report['status'], 'installed')
        self.assertTrue(report['vendor_autoload'])
        self.assertNotIn('composer.lock', files)

    def test_existing_lock_is_preserved(self):
        report, files = self.run_setup(0, existing_lock=True)
        self.assertEqual(files['composer.lock'], 'original lock')

    def test_dependency_failure_is_recorded_without_aborting_setup(self):
        report, _ = self.run_setup(7)
        self.assertEqual(report['status'], 'blocked')
        self.assertEqual(report['returncode'], 7)

    def test_go_dependencies_are_prefetched_without_manifest_changes(self):
        report, files = self.run_setup(0, go=True)
        self.assertEqual(report['status'], 'installed')
        self.assertEqual(files['go.mod'], 'module original\n')
        self.assertNotIn('go.sum', files)


if __name__ == '__main__':
    unittest.main()
