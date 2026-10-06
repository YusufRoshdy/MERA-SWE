"""Pinned Mini extension: visible checks and bounded connection recovery."""
import json
import os
from pathlib import Path
import re
import shlex
import time
import urllib.request
import urllib.error

from minisweagent.agents.interactive import InteractiveAgent, InteractiveAgentConfig
from minisweagent.exceptions import Submitted, TimeExceeded, LimitsExceeded
from litellm.exceptions import APIConnectionError, Timeout, InternalServerError, RateLimitError

MARKER = 'COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT'
PLAN = '/testbed/.mera-harness-verification.json'
NATIVE_TEST = re.compile(r'\b(go\s+test|gotestsum|pytest|phpunit|pest|unittest)\b')


class VerifiedConfig(InteractiveAgentConfig):
    max_verification_rounds: int = 4
    model_retry_attempts: int = 15
    connection_poll_seconds: int = 10


class VerifiedAgent(InteractiveAgent):
    def __init__(self, *args, config_class=VerifiedConfig, **kwargs):
        super().__init__(*args, config_class=config_class, **kwargs)
        os.environ['MSWEA_MODEL_RETRY_STOP_AFTER_ATTEMPT'] = str(self.config.model_retry_attempts)
        self.verification_rounds = []
        self.connection_events = []
        self.preflight = None
        self.dependency_setup = None
        self.final_plan_cleanup = None

    def run(self, task='', **kwargs):
        command = "python3 - <<'PY'\nimport json,pathlib,shutil\np=pathlib.Path('/testbed')\nprint(json.dumps({'manifests':[f for f in ['go.mod','composer.json','pyproject.toml','setup.py','requirements.txt','Makefile'] if (p/f).exists()], 'runners':{n:shutil.which(n) for n in ['go','composer','php','pytest','python','python3']}, 'vendor_phpunit':(p/'vendor/bin/phpunit').exists(),'vendor_autoload':(p/'vendor/autoload.php').exists()}))\nPY"
        self.preflight = self.env.execute({'command': command})
        self.dependency_setup = self.env.execute({'command': 'cat /logs/agent/dependency-setup.json'})
        facts = json.dumps({'tooling': self.preflight, 'declared_dependency_setup': self.dependency_setup}, ensure_ascii=False)
        outcome = super().run(task + '\n\nDEPENDENCY PREFLIGHT (observations, not test results):\n' + facts, **kwargs)
        self.final_plan_cleanup = self.env.execute({'command': 'rm -f ' + shlex.quote(PLAN)})
        self.save(self.config.output_path)
        return outcome

    def check_wait_limits(self):
        if self.config.wall_time_limit_seconds and time.time() - self._start_time >= self.config.wall_time_limit_seconds:
            raise TimeExceeded({'role': 'exit', 'content': 'Task time limit reached while recovering connection',
                                'extra': {'exit_status': 'TimeExceeded', 'submission': ''}})
        if (0 < self.config.cost_limit <= self.cost or 0 < self.config.step_limit <= self.n_calls):
            raise LimitsExceeded({'role': 'exit', 'content': 'LimitsExceeded',
                                  'extra': {'exit_status': 'LimitsExceeded', 'submission': ''}})

    def proxy_reachable(self):
        url = self.model.config.model_kwargs['api_base'].rstrip('/') + '/models'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=5):
                return True
        except urllib.error.HTTPError as exc:
            return exc.code < 500  # 401/405 prove transport works; no credential probe.
        except (OSError, urllib.error.URLError):
            return False

    def wait_for_connection(self):
        event = None
        while True:
            self.check_wait_limits()
            if self.proxy_reachable():
                if event is not None:
                    event['recovered_at'] = time.time()
                    self.save(self.config.output_path)
                return
            if event is None:
                event = {'kind': 'proxy_unreachable', 'started_at': time.time()}
                self.connection_events.append(event)
                self.save(self.config.output_path)
            time.sleep(self.config.connection_poll_seconds)

    def query(self):
        while True:
            self.wait_for_connection()
            try:
                return super().query()
            except (APIConnectionError, Timeout, InternalServerError, RateLimitError) as exc:
                # Continue the same agent, prompt, workspace and attempt after request retries.
                self.connection_events.append({'kind': 'transient_request_retries_exhausted',
                                               'error_type': type(exc).__name__, 'at': time.time()})
                self.save(self.config.output_path)
                self.check_wait_limits()
                time.sleep(self.config.connection_poll_seconds)

    @staticmethod
    def is_submission(command):
        try:
            return shlex.split(command) == ['echo', MARKER]
        except ValueError:
            return False

    @staticmethod
    def validate_plan(plan):
        if not isinstance(plan, dict):
            raise ValueError('Verification plan must be a JSON object.')
        requirements, commands = plan.get('requirements'), plan.get('commands')
        if not isinstance(requirements, list) or not requirements or not all(isinstance(x, str) and x.strip() for x in requirements):
            raise ValueError('List the issue requirements being verified.')
        if not isinstance(commands, list) or not 1 <= len(commands) <= 3:
            raise ValueError('Provide one to three focused real test commands.')
        for item in commands:
            if not isinstance(item, dict) or not isinstance(item.get('command'), str) or not item['command'].strip() or not isinstance(item.get('purpose'), str) or not item['purpose'].strip():
                raise ValueError('Every command needs command and purpose strings.')
            if MARKER in item['command']:
                raise ValueError('Verification commands cannot contain the submission marker.')
        if not any(NATIVE_TEST.search(item['command']) for item in commands):
            raise ValueError('Include the project native test runner. Syntax checks alone are insufficient.')
        return plan

    def review(self):
        record = {'round': len(self.verification_rounds) + 1, 'started_at': time.time(), 'checks': [], 'status': 'failed'}
        read = self.env.execute({'command': 'cat ' + shlex.quote(PLAN)})
        cleanup = self.env.execute({'command': 'rm -f ' + shlex.quote(PLAN)})
        record['checks'].append({'command': 'Remove harness verification plan', 'purpose': 'Keep auxiliary plan out of patch', **cleanup})
        try:
            if read['returncode'] != 0:
                raise ValueError('Write ' + PLAN + ' before submitting.')
            plan = self.validate_plan(json.loads(read['output']))
        except (ValueError, TypeError, KeyError) as exc:
            record['plan_error'] = str(exc)
            record['finished_at'] = time.time()
            self.verification_rounds.append(record)
            return record
        record['plan'] = plan
        checks = [{'command': 'cd /testbed && git diff --check', 'purpose': 'Patch whitespace validation'}] + plan['commands']
        for check in checks:
            remaining = self.config.wall_time_limit_seconds - int(time.time() - self._start_time)
            if self.config.wall_time_limit_seconds and remaining < 35:
                output = {'returncode': -1, 'output': '', 'exception_info': 'Insufficient remaining task time for verification'}
            else:
                timeout = min(300, remaining - 30) if self.config.wall_time_limit_seconds else 300
                output = self.env.execute({'command': check['command']}, timeout=timeout)
            record['checks'].append({**check, **output})
        record['status'] = 'passed' if all(x['returncode'] == 0 and not x.get('exception_info') for x in record['checks']) else 'failed'
        record['finished_at'] = time.time()
        self.verification_rounds.append(record)
        return record

    def execute_actions(self, message):
        actions = message.get('extra', {}).get('actions', [])
        if not any(MARKER in a.get('command', '') for a in actions):
            return super().execute_actions(message)
        if len(actions) != 1 or not self.is_submission(actions[0].get('command', '')):
            outputs = [{'returncode': 1, 'output': 'Submit using only echo ' + MARKER + ' in its own response.', 'exception_info': ''} for _ in actions]
            return self.add_messages(*self.model.format_observation_messages(message, outputs, self.get_template_vars()))
        review = self.review()
        visible = {**review, 'checks': [{**c, 'output': c.get('output', '')[:3500] + ('\n[... tail ...]\n' + c.get('output', '')[-3500:] if len(c.get('output', '')) > 7000 else '')} for c in review['checks']]}
        final = review['status'] == 'passed' or len(self.verification_rounds) >= self.config.max_verification_rounds
        feedback = json.dumps(visible, ensure_ascii=False)
        if not final:
            feedback += '\nVerification failed. Diagnose, repair implementation or documented setup, improve requirement coverage and rewrite the plan before submitting again. The plan was removed after reading. Up to three repair cycles are allowed in this same attempt. Do not use hidden tests or earlier solutions.'
        else:
            feedback += '\nVisible review is complete. The official verifier independently judges the final patch.'
        self.add_messages(*self.model.format_observation_messages(message, [{'returncode': 0 if final else 1, 'output': feedback, 'exception_info': ''}], self.get_template_vars()))
        if final:
            raise Submitted({'role': 'exit', 'content': 'Visible verification: ' + review['status'],
                             'extra': {'exit_status': 'Submitted', 'submission': 'Visible verification: ' + review['status'],
                                       'verification_status': review['status'], 'verification_rounds': len(self.verification_rounds)}})
        return self.messages[-1:]

    def serialize(self, *extra_dicts):
        return super().serialize({'info': {'dependency_preflight': self.preflight, 'dependency_setup': self.dependency_setup,
                                          'verification_rounds': self.verification_rounds, 'connection_events': self.connection_events,
                                          'final_plan_cleanup': self.final_plan_cleanup}}, *extra_dicts)

    def save(self, path, *extra_dicts):
        data = self.serialize(*extra_dicts)
        if path:
            path = Path(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            for target, value in [(path, data), (path.parent / 'visible-verification.json',
                                                {'preflight': self.preflight, 'rounds': self.verification_rounds})]:
                temporary = target.with_name(target.name + '.tmp')
                temporary.write_text(json.dumps(value, indent=2) + '\n')
                os.replace(temporary, target)
        return data
