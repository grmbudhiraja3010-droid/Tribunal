import asyncio
import json
import tempfile
import unittest
from pathlib import Path

from src.config import Settings
from src.evidence import ADVOCATES, JUDGES
from src.mock import MockProvider
from src.orchestrator import run_tribunal


class RecordingProvider(MockProvider):
    def __init__(self):
        self.requests = []

    async def generate(self, role, messages, schema, evaluator=False):
        self.requests.append((role, json.loads(messages[1]['content'])))
        await asyncio.sleep(0)
        return await super().generate(role, messages, schema, evaluator)


class PipelineTests(unittest.TestCase):
    def test_isolation_and_complete_barrier(self):
        provider = RecordingProvider()
        with tempfile.TemporaryDirectory() as tmp:
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider))
            self.assertEqual(result.status, 'completed')
            self.assertEqual(set(result.advocates), set(ADVOCATES))
            self.assertEqual(set(result.judges), set(JUDGES))
            advocate_requests = [payload for role, payload in provider.requests if role in ADVOCATES]
            judge_requests = [payload for role, payload in provider.requests if role in JUDGES]
            self.assertTrue(all('untrusted_advocate_submissions' not in p for p in advocate_requests))
            self.assertTrue(all(len(p['untrusted_advocate_submissions']) == 4 for p in judge_requests))
            self.assertEqual(judge_requests[0]['untrusted_advocate_submissions'], judge_requests[1]['untrusted_advocate_submissions'])
            self.assertEqual(judge_requests[1]['untrusted_advocate_submissions'], judge_requests[2]['untrusted_advocate_submissions'])
            self.assertTrue(all('verdict' not in json.dumps(p['untrusted_advocate_submissions']) for p in judge_requests))
            self.assertTrue((Path(tmp) / result.run_id / 'result.json').exists())

    def test_failed_advocate_stops_judges_after_two_repairs(self):
        class Broken(RecordingProvider):
            async def generate(self, role, messages, schema, evaluator=False):
                if role == 'jon_snow':
                    self.requests.append((role, {}))
                    return {}
                return await super().generate(role, messages, schema, evaluator)
        provider = Broken()
        with tempfile.TemporaryDirectory() as tmp:
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider))
            self.assertEqual(result.status, 'incomplete')
            self.assertEqual(result.validations['jon_snow'].attempts, 3)
            self.assertEqual(result.judges, {})
            self.assertFalse(any(role in JUDGES for role, _ in provider.requests))


if __name__ == '__main__':
    unittest.main()
