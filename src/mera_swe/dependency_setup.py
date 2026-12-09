"""Declared Go/Composer setup before runtime network restrictions; retain blockers."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time
import urllib.request

project = Path('/testbed')
output = Path('/logs/agent')
output.mkdir(parents=True, exist_ok=True)
report = {'started_at': time.time(), 'phase': 'agent_installation', 'status': 'not_applicable'}
lock = project / 'composer.lock'
had_lock = lock.exists()
go_manifests = {project / name: (project / name).read_bytes() if (project / name).exists() else None
                for name in ('go.mod', 'go.sum')}
try:
    if (project / 'go.mod').exists() and shutil.which('go'):
        report['command'] = ['go', 'mod', 'download']
        with (output / 'dependency-setup.log').open('w') as log:
            process = subprocess.Popen(report['command'], cwd=project, stdout=log, stderr=subprocess.STDOUT,
                                       start_new_session=True)
            try:
                report['returncode'] = process.wait(timeout=300)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                raise
        report['status'] = 'installed' if report['returncode'] == 0 else 'blocked'
    if (project / 'composer.json').exists():
        report['status'] = 'blocked'
        if not shutil.which('php'):
            report['reason'] = 'PHP runtime unavailable'
        else:
            composer = shutil.which('composer')
            if composer:
                command = [composer]
            else:
                phar = Path('/tmp/mera-composer.phar')
                with urllib.request.urlopen('https://getcomposer.org/download/latest-stable/composer.phar', timeout=30) as response:
                    phar.write_bytes(response.read())
                command = ['php', str(phar)]
            command += ['install', '--no-interaction', '--prefer-dist', '--no-progress']
            report['command'] = command
            with (output / 'dependency-setup.log').open('w') as log:
                process = subprocess.Popen(command, cwd=project, stdout=log, stderr=subprocess.STDOUT,
                                           env={**os.environ, 'COMPOSER_ALLOW_SUPERUSER': '1'}, start_new_session=True)
                try:
                    report['returncode'] = process.wait(timeout=300)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    raise
            report['status'] = 'installed' if report['returncode'] == 0 else 'blocked'
            report['vendor_autoload'] = (project / 'vendor/autoload.php').exists()
            report['vendor_phpunit'] = (project / 'vendor/bin/phpunit').exists()
except Exception as exc:
    report['status'] = 'blocked'
    report['error_type'] = type(exc).__name__
finally:
    if go_manifests[project / 'go.mod'] is not None:
        for path, original in go_manifests.items():
            if original is not None:
                path.write_bytes(original)
            elif path.exists():
                path.unlink()
    if not had_lock and lock.exists():
        lock.unlink()
    report['finished_at'] = time.time()
    (output / 'dependency-setup.json').write_text(json.dumps(report, indent=2) + '\n')
