import asyncio
import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import AsyncMock

from mera_swe import recovery as plugin


class RecoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_dns_failure_recovers_same_operation(self):
        operation = AsyncMock(side_effect=[RuntimeError('lookup auth.docker.io: no such host'), 42])
        events = []
        self.assertEqual(await plugin.recover(operation, events, 'build', delay=0), 42)
        self.assertEqual(operation.await_count, 2)
        self.assertEqual(len(events), 1)
        self.assertNotIn('no such host', str(events))

    async def test_permanent_failure_not_retried(self):
        operation = AsyncMock(side_effect=RuntimeError('invalid Dockerfile'))
        with self.assertRaises(RuntimeError):
            await plugin.recover(operation, [], 'build', delay=0)
        self.assertEqual(operation.await_count, 1)

    async def test_outer_setup_cancellation_not_swallowed(self):
        operation = AsyncMock(side_effect=asyncio.CancelledError())
        with self.assertRaises(asyncio.CancelledError):
            await plugin.recover(operation, [], 'build', delay=0)
        self.assertEqual(operation.await_count, 1)


if __name__ == '__main__':
    unittest.main()
