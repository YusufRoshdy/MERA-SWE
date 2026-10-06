"""Pinned Mini installation and optional visible verification, on any checkout."""
import json
from pathlib import Path
import time

from harbor.agents.installed.mini_swe_agent import MiniSweAgent
from harbor.environments.docker.docker import DockerEnvironment

from .installer import INSTALL
from .recovery import recover

PACKAGE = Path(__file__).resolve().parent


class PinnedMiniSweAgent(MiniSweAgent):
    def __init__(self, *args, model_retry_attempts=15, **kwargs):
        self.request_retries = model_retry_attempts
        super().__init__(*args, **kwargs)

    async def exec_as_agent(self, environment, command, env=None, **kwargs):
        return await super().exec_as_agent(environment, command=command, env={
            **(env or {}), 'MSWEA_MODEL_RETRY_STOP_AFTER_ATTEMPT': str(self.request_retries),
            'PYTHON_DOTENV_DISABLED': '1'}, **kwargs)

    async def install(self, environment):
        events = []
        started = time.monotonic()
        report = {'revision': 'mera-swe-0.1', 'python': '3.12.11',
                  'mini_swe_agent': '2.4.6', 'litellm': '1.98.0',
                  'openai': '2.54.0', 'events': events, 'passed': False}
        try:
            await recover(lambda: self.ensure_system_dependencies(environment,
                ('curl', 'bash', 'build_tools', 'git', 'python3', 'python_pip')),
                events, 'system_packages')
            await environment.upload_file(PACKAGE / 'assets/agent-constraints.txt',
                                          '/tmp/mera-agent-constraints.txt')
            await recover(lambda: self.exec_as_agent(environment, command=INSTALL),
                          events, 'pinned_agent_install')
            report['passed'] = True
        finally:
            report['elapsed_seconds'] = time.monotonic() - started
            self.logs_dir.mkdir(parents=True, exist_ok=True)
            (self.logs_dir / 'provisioning-recovery.json').write_text(json.dumps(report, indent=2) + '\n')


class VerifiedMiniSweAgent(PinnedMiniSweAgent):
    async def install(self, environment):
        await super().install(environment)
        await environment.upload_file(PACKAGE / 'agent_verified.py', '/tmp/mera_verified_agent.py')
        await environment.upload_file(PACKAGE / 'dependency_setup.py', '/tmp/mera-dependency-setup.py')
        await self.exec_as_agent(environment, command=r'''set -e
export PATH="$HOME/.local/bin:$PATH"
tool_root=$(uv tool dir)
"$tool_root/mini-swe-agent/bin/python" -c 'import shutil,sysconfig; shutil.copyfile("/tmp/mera_verified_agent.py",sysconfig.get_paths()["purelib"]+"/mera_verified_agent.py"); import mera_verified_agent'
"$tool_root/mini-swe-agent/bin/python" /tmp/mera-dependency-setup.py
''')


class InfrastructureRecoveryPlugin:
    async def on_job_start(self, job):
        original_start = DockerEnvironment.start

        async def resilient_start(environment, force_build):
            events = []
            try:
                return await recover(lambda: original_start(environment, force_build), events, 'docker_start')
            finally:
                if events:
                    environment.logger.info('Docker provisioning retries: %s', len(events))

        DockerEnvironment.start = resilient_start

    async def on_job_end(self, job_result):
        pass
