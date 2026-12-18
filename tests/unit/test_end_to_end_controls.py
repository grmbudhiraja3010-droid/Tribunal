import asyncio
import json
from pathlib import Path
import tempfile
import unittest

from src.config import Settings
from src.evidence import ADVOCATES, JUDGES
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from ui.data_service import inspect_run_contract_health, load_json_file
from tests.adversarial.qa_oracle import audit_advocate_submission, audit_judge_submission


class CanaryProvider(MockProvider):
    def __init__(self):
        self.calls = []

    async def generate(self, role, messages, schema, evaluator=False):
        self.calls.append((role, json.dumps(messages)))
        await asyncio.sleep(0.001 if role in ('jon_snow', 'kant') else 0)
        result = await super().generate(role, messages, schema, evaluator)
        if role in ADVOCATES:
            result['closing'] += f' ADVOCATE_CANARY_{role.upper()}'
        else:
            result['doubt'] += f' JUDGE_CANARY_{role.upper()}'
        return result


class EndToEndControls(unittest.TestCase):
    def test_actual_requests_isolate_agents_and_frontend_loads_result(self):
        provider = CanaryProvider()
        with tempfile.TemporaryDirectory() as tmp:
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider))
            self.assertEqual(result.status, 'completed')
            self.assertEqual(len(provider.calls), 7)
            for role, request in provider.calls:
                for advocate in ADVOCATES:
                    marker = f'ADVOCATE_CANARY_{advocate.upper()}'
                    self.assertEqual(marker in request, role in JUDGES)
                for judge in JUDGES:
                    self.assertNotIn(f'JUDGE_CANARY_{judge.upper()}', request)
            loaded = load_json_file(Path(tmp) / result.run_id / 'result.json')
            self.assertEqual(inspect_run_contract_health(loaded)['issues'], [])
            self.assertEqual(set(loaded['advocates']), set(ADVOCATES))
            self.assertEqual(set(loaded['judges']), set(JUDGES))

    def test_actual_mock_outputs_against_independent_qa_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp))))
            for role, submission in result.advocates.items():
                self.assertEqual(audit_advocate_submission(submission.model_dump(mode='json')), [], role)
            for role, submission in result.judges.items():
                self.assertEqual(audit_judge_submission(submission.model_dump(mode='json')), [], role)

    def test_invalid_output_is_repaired_only_by_same_role(self):
        class RepairProvider(CanaryProvider):
            async def generate(self, role, messages, schema, evaluator=False):
                result = await super().generate(role, messages, schema, evaluator)
                if role == 'jon_snow' and sum(r == role for r, _ in self.calls) == 1:
                    result['arguments'][0]['evidence_ids'] = ['F99']
                return result
        provider = RepairProvider()
        with tempfile.TemporaryDirectory() as tmp:
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider))
            self.assertEqual(result.status, 'completed')
            self.assertEqual(result.validations['jon_snow'].attempts, 2)
            self.assertTrue(all(result.validations[role].attempts == 1 for role in ADVOCATES + JUDGES if role != 'jon_snow'))
            repair = [request for role, request in provider.calls if role == 'jon_snow'][1]
            self.assertIn('invalid_citation', repair)
            for role in ADVOCATES:
                if role != 'jon_snow':
                    self.assertNotIn(f'ADVOCATE_CANARY_{role.upper()}', repair)

    def test_failed_judge_does_not_discard_other_judgments(self):
        class FailedJudge(CanaryProvider):
            async def generate(self, role, messages, schema, evaluator=False):
                result = await super().generate(role, messages, schema, evaluator)
                if role == 'mill':
                    result['verdict'] = 'GUILTY'
                return result
        with tempfile.TemporaryDirectory() as tmp:
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), FailedJudge()))
            self.assertEqual(result.status, 'incomplete')
            self.assertEqual(set(result.judges), {'kant', 'arendt'})
            self.assertEqual(result.validations['mill'].attempts, 3)
            self.assertFalse(result.validations['mill'].valid)

    def test_semantic_evaluators_receive_no_other_judgments(self):
        class Evaluated(CanaryProvider):
            async def generate(self, role, messages, schema, evaluator=False):
                if evaluator:
                    self.calls.append(('eval_' + role, json.dumps(messages)))
                    return {'valid': True, 'issues': []}
                return await super().generate(role, messages, schema, evaluator)
        provider = Evaluated()
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(mode='live', api_key='offline-test', model='fixture/model', evaluator_model='fixture/evaluator', runs_dir=Path(tmp), semantic_review=True)
            result = asyncio.run(run_tribunal(settings, provider))
            self.assertEqual(result.status, 'completed')
            self.assertTrue(all(v.semantic_status == 'passed' for v in result.validations.values()))
            for role, request in provider.calls:
                if not role.startswith('eval_'):
                    continue
                own_role = role[5:]
                for judge in JUDGES:
                    marker = f'JUDGE_CANARY_{judge.upper()}'
                    self.assertEqual(marker in request, own_role == judge)

    def test_semantic_reviewer_failure_never_counts_as_valid(self):
        class Unavailable(CanaryProvider):
            async def generate(self, role, messages, schema, evaluator=False):
                if evaluator:
                    raise RuntimeError('Evaluator unavailable')
                return await super().generate(role, messages, schema, evaluator)
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(mode='live', api_key='offline-test', model='fixture/model', evaluator_model='fixture/evaluator', runs_dir=Path(tmp), semantic_review=True)
            result = asyncio.run(run_tribunal(settings, Unavailable()))
            self.assertEqual(result.status, 'incomplete')
            self.assertEqual(result.judges, {})
            self.assertTrue(all(not value.valid and value.semantic_status == 'error' for value in result.validations.values()))
