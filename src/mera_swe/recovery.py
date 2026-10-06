"""Retry transient provisioning operations within Harbor setup deadlines."""
import asyncio
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from harbor.agents.installed.mini_swe_agent import MiniSweAgent
from harbor.environments.docker.docker import DockerEnvironment

LITELLM_VERSION = '1.98.0'
OPENAI_VERSION = '2.54.0'
TRANSIENT = ('no such host', 'could not resolve', 'failed to lookup', 'dns error',
             'temporary failure in name resolution', 'operation timed out',
             'connection timed out', 'connection reset', 'connection refused',
             'network is unreachable', 'tls handshake timeout', 'unexpected eof',
             'error sending request', 'failed to download', 'failed to fetch',
             '502 bad gateway', '503 service unavailable', '504 gateway timeout')


def transient(exc):
    return any(fragment in str(exc).lower() for fragment in TRANSIENT)


async def recover(operation, events, phase, *, attempts=30, delay=15):
    for attempt in range(1, attempts + 1):
        try:
            return await operation()
        except Exception as exc:
            if not transient(exc) or attempt == attempts:
                raise
            # Store types/timing only: exception strings can contain secrets.
            events.append({'phase': phase, 'attempt': attempt,
                           'error_type': type(exc).__name__,
                           'time': datetime.now(timezone.utc).isoformat()})
            await asyncio.sleep(delay)
