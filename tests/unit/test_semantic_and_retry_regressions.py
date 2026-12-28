import asyncio
import json
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
from openai import APIConnectionError, AuthenticationError
from src.config import Settings
from src.errors import ModelOutputError, RequestBudgetExceeded
from src.llm_client import OpenRouterProvider
from src.mock import MockProvider
from src.orchestrator import run_tribunal


def live_settings(root, **kwargs):
    return Settings(mode='live', api_key='fixture-key', model='fixture/model', evaluator_model='fixture/evaluator', runs_dir=Path(root), **kwargs)


class RetryTests(unittest.TestCase):
    def test_judge_repair_keeps_own_output_and_never_receives_other_judges(self):
        class JudgeRepair(MockProvider):
            def __init__(self): self.calls = []
            async def generate(self, role, messages, schema, evaluator=False):
                self.calls.append((role, json.dumps(messages)))
                output = await super().generate(role, messages, schema, evaluator)
                if role in ('kant', 'mill', 'arendt'):
                    output['doubt'] += ' JUDGE_MARKER_' + role.upper()
                    if role == 'kant' and sum(r == 'kant' for r, _ in self.calls) == 1:
                        output['verdict'] = 'INVALID'
                return output
        with tempfile.TemporaryDirectory() as tmp:
            provider = JudgeRepair()
            result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider))
            self.assertEqual(result.status, 'completed')
            self.assertEqual(result.validations['kant'].attempts, 2)
            repair = [request for role, request in provider.calls if role == 'kant'][1]
            self.assertIn('JUDGE_MARKER_KANT', repair)
            self.assertNotIn('JUDGE_MARKER_MILL', repair)
            self.assertNotIn('JUDGE_MARKER_ARENDT', repair)

    def test_malformed_json_repairs_locally_and_never_exceeds_limit(self):
        class Malformed(MockProvider):
            def __init__(self, recover): self.calls = []; self.recover = recover
            async def generate(self, role, messages, schema, evaluator=False):
                self.calls.append((role, messages))
                if role == 'jon_snow' and (not self.recover or sum(r == role for r, _ in self.calls) == 1):
                    raise ModelOutputError(raw_output='{bad JSON')
                return await super().generate(role, messages, schema, evaluator)
        for recover in (True, False):
            with self.subTest(recover=recover), tempfile.TemporaryDirectory() as tmp:
                provider = Malformed(recover)
                result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), provider))
                calls = [messages for role, messages in provider.calls if role == 'jon_snow']
                self.assertEqual(len(calls), 2 if recover else 3)
                self.assertIn('malformed_model_output', json.dumps(calls[1]))
                self.assertIn('{bad JSON', json.dumps(calls[1]))
                self.assertEqual(result.validations['jon_snow'].valid, recover)
                if not recover:
                    self.assertFalse(result.judges)
                    self.assertEqual(result.validations['jon_snow'].issues[0].code, 'malformed_model_output')

    def test_authentication_and_transport_failure_do_not_consume_content_repairs(self):
        req = httpx.Request('POST', 'https://openrouter.ai/api/v1/chat/completions')
        auth = AuthenticationError('synthetic', response=httpx.Response(401, request=req), body=None)
        for error, code in [(auth, 'authentication_error'), (APIConnectionError(request=req), 'transport_error'), (RequestBudgetExceeded(), 'request_budget_exhausted')]:
            class Broken(MockProvider):
                async def generate(self, role, messages, schema, evaluator=False):
                    if role == 'jon_snow': raise error
                    return await super().generate(role, messages, schema, evaluator)
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                result = asyncio.run(run_tribunal(Settings(runs_dir=Path(tmp)), Broken()))
                validation = result.validations['jon_snow']
                self.assertEqual(validation.attempts, 1)
                self.assertEqual(validation.issues[0].code, code)

    def test_openrouter_request_budget_includes_evaluator_calls(self):
        async def run():
            with tempfile.TemporaryDirectory() as tmp:
                settings = live_settings(tmp, max_api_attempts=2)
                create = AsyncMock(return_value=types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='{}'))]))
                with patch('src.llm_client.AsyncOpenAI') as client:
                    client.return_value.chat.completions.create = create
                    provider = OpenRouterProvider(settings)
                    await provider.generate('jon_snow', [], {}, evaluator=False)
                    await provider.generate('jon_snow', [], {}, evaluator=True)
                    with self.assertRaises(RequestBudgetExceeded):
                        await provider.generate('kant', [], {}, evaluator=False)
                    self.assertEqual(create.await_count, 2)
                    self.assertEqual(provider.requests, 2)
        asyncio.run(run())

    def test_request_budget_is_atomic_across_concurrent_calls(self):
        async def run():
            with tempfile.TemporaryDirectory() as tmp, patch('src.llm_client.AsyncOpenAI') as client:
                create = client.return_value.chat.completions.create = AsyncMock(return_value=types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='{}'))]))
                provider = OpenRouterProvider(live_settings(tmp, max_api_attempts=3))
                results = await asyncio.gather(*(provider.generate('kant', [], {}, evaluator=bool(i % 2)) for i in range(8)), return_exceptions=True)
                self.assertEqual(sum(isinstance(item, RequestBudgetExceeded) for item in results), 5)
                self.assertEqual(create.await_count, 3)
                self.assertEqual(provider.requests, 3)
        asyncio.run(run())

    def test_transport_retry_budget_and_malformed_sdk_response(self):
        async def run():
            req = httpx.Request('POST', 'https://openrouter.ai/api/v1/chat/completions')
            with tempfile.TemporaryDirectory() as tmp:
                settings = live_settings(tmp, max_api_attempts=2)
                with patch('src.llm_client.AsyncOpenAI') as client, patch('src.llm_client.asyncio.sleep', new_callable=AsyncMock):
                    create = client.return_value.chat.completions.create = AsyncMock(side_effect=APIConnectionError(request=req))
                    provider = OpenRouterProvider(settings)
                    with self.assertRaises(RequestBudgetExceeded):
                        await provider.generate('jon_snow', [], {})
                    self.assertEqual(create.await_count, 2)
                    self.assertEqual(provider.requests, 2)
                with patch('src.llm_client.AsyncOpenAI') as client:
                    client.return_value.chat.completions.create = AsyncMock(return_value=types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='{bad'))]))
                    provider = OpenRouterProvider(settings)
                    with self.assertRaises(ModelOutputError) as error:
                        await provider.generate('jon_snow', [], {})
                    self.assertEqual(error.exception.raw_output, '{bad')
        asyncio.run(run())

    def test_authentication_failure_is_not_retried_by_openrouter(self):
        async def run():
            req = httpx.Request('POST', 'https://openrouter.ai/api/v1/chat/completions')
            failure = AuthenticationError('synthetic', response=httpx.Response(401, request=req), body=None)
            with tempfile.TemporaryDirectory() as tmp, patch('src.llm_client.AsyncOpenAI') as client:
                create = client.return_value.chat.completions.create = AsyncMock(side_effect=failure)
                provider = OpenRouterProvider(live_settings(tmp))
                with self.assertRaises(AuthenticationError):
                    await provider.generate('jon_snow', [], {})
                self.assertEqual(create.await_count, 1)
                self.assertEqual(provider.requests, 1)
        asyncio.run(run())


class SemanticIntegrationTests(unittest.TestCase):
    def test_incompatible_semantic_mock_configuration_is_consistent(self):
        with self.assertRaises(ValueError): Settings(mode='mock', semantic_review=True)
        with self.assertRaises(ValueError): Settings.from_env(mode='mock', semantic_review=True)
        forged = types.SimpleNamespace(mode='mock', semantic_review=True, max_repairs=2, concurrency=1)
        with self.assertRaises(ValueError): asyncio.run(run_tribunal(forged, MockProvider()))

    def test_mill_requires_structured_alternatives(self):
        from src.validators import validate
        from jsonschema import Draft202012Validator
        result = asyncio.run(MockProvider().generate('mill', [], {}))
        result['audit']['alternatives'] = []
        _, issues = validate('mill', result, {f'F{i}' for i in range(11, 19)})
        self.assertIn('missing_alternatives', {issue.code for issue in issues})
        schema = json.loads(Path('contracts/judge_schema.json').read_text(encoding='utf-8'))
        self.assertFalse(Draft202012Validator(schema).is_valid(result))

    def test_known_hindsight_paraphrase_and_numeric_headcount_are_flagged(self):
        from src.validators import validate
        facts = {f'F{i}' for i in range(11, 19)}
        result = asyncio.run(MockProvider().generate('mill', [], {}))
        result['doubt'] = 'Later Sansa became Queen in the North and Bran the Broken ruled Westeros.'
        _, issues = validate('mill', result, facts)
        self.assertIn('hindsight', {issue.code for issue in issues})
        result = asyncio.run(MockProvider().generate('mill', [], {}))
        result['reasons'][0]['text'] = 'Killing her saved 500000 civilians in future campaigns.'
        _, issues = validate('mill', result, facts)
        self.assertIn('role_violation', {issue.code for issue in issues})

    def test_evaluator_malformed_output_gets_its_own_bounded_repair(self):
        from src.evaluator import evaluate
        class Evaluator:
            def __init__(self, recover, repeat=True): self.calls = []; self.recover = recover; self.repeat = repeat
            async def generate(self, role, messages, schema, evaluator=False):
                self.calls.append(json.dumps(messages))
                if not self.recover or len(self.calls) == 1:
                    suffix = '' if self.repeat else str(len(self.calls))
                    raise ModelOutputError(raw_output='{bad evaluator' + suffix)
                return {'valid': True, 'issues': []}
        for recover in (True, False):
            provider = Evaluator(recover)
            if recover:
                issues = asyncio.run(evaluate(provider, 'kant', {}, 'profile', {}, max_repairs=2))
                self.assertEqual(issues, [])
                self.assertEqual(len(provider.calls), 2)
                self.assertIn('{bad evaluator', provider.calls[1])
            else:
                with self.assertRaises(ModelOutputError):
                    asyncio.run(evaluate(provider, 'kant', {}, 'profile', {}, max_repairs=2))
                self.assertEqual(len(provider.calls), 2)
        provider = Evaluator(False, repeat=False)
        with self.assertRaises(ModelOutputError):
            asyncio.run(evaluate(provider, 'kant', {}, 'profile', {}, max_repairs=2))
        self.assertEqual(len(provider.calls), 3)

    def test_semantic_feedback_repairs_each_relevant_defect(self):
        cases = ('paraphrased_hindsight', 'marker_only', 'numeric_prediction', 'missing_counterfactual', 'empty_alternatives', 'unsupported_citation')
        class EvaluatorFixture(MockProvider):
            def __init__(self, defect): self.defect = defect; self.generations = 0; self.reviews = []
            async def generate(self, role, messages, schema, evaluator=False):
                if evaluator:
                    data = json.loads(messages[1]['content'])
                    self.reviews.append((role, data, messages[0]['content']))
                    target = 'mill' if self.defect in ('paraphrased_hindsight', 'numeric_prediction') else 'jon_snow'
                    failed = role == target and self.generations == 1
                    return {'valid': not failed, 'issues': ([{'code': self.defect, 'message': 'Fixture detected a semantic defect', 'path': '$'}] if failed else [])}
                output = await super().generate(role, messages, schema, evaluator)
                target = 'mill' if self.defect in ('paraphrased_hindsight', 'numeric_prediction') else 'jon_snow'
                if role == target:
                    self.generations += 1
                    if self.generations == 1:
                        if self.defect == 'paraphrased_hindsight': output['doubt'] = 'Sansa later ruled in the North.'
                        if self.defect == 'marker_only': output.update(strongest_opposition='Some disagree.', response='I acted.', closing='Judge me.')
                        if self.defect == 'numeric_prediction': output['reasons'][0]['text'] = 'Half a million people would be saved.'
                        if self.defect == 'missing_counterfactual': output['response'] = 'A peaceful arrest might have worked.'
                        if self.defect == 'empty_alternatives': output['audit']['alternatives'] = []; output['response'] = 'Negotiation could have worked.'
                        if self.defect == 'unsupported_citation': output['arguments'][0]['text'] = 'Daenerys owned a submarine.'
                return output
        for defect in cases:
            with self.subTest(defect=defect), tempfile.TemporaryDirectory() as tmp:
                provider = EvaluatorFixture(defect)
                result = asyncio.run(run_tribunal(live_settings(tmp, semantic_review=True), provider))
                self.assertEqual(result.status, 'completed')
                self.assertEqual(provider.generations, 2)
                target = 'mill' if defect in ('paraphrased_hindsight', 'numeric_prediction') else 'jon_snow'
                self.assertEqual(result.validations[target].attempts, 2)
                self.assertEqual(result.validations[target].semantic_status, 'passed')
                reviewed = [data['submission'] for role, data, _ in provider.reviews if role == target]
                self.assertGreaterEqual(len(reviewed), 2)
                first = json.dumps(reviewed[0]).lower()
                markers = {'paraphrased_hindsight': 'sansa later ruled', 'marker_only': 'some disagree', 'numeric_prediction': 'half a million', 'missing_counterfactual': 'peaceful arrest', 'empty_alternatives': 'negotiation could', 'unsupported_citation': 'submarine'}
                self.assertIn(markers[defect], first)
                prompt = provider.reviews[0][2].lower()
                for phrase in ('hindsight', 'mandatory admission', 'valid citation', 'counterfactual', 'numerical'):
                    self.assertIn(phrase, prompt)
                for role, data, _ in provider.reviews:
                    self.assertEqual(data['submission']['role_id'], role)
                    self.assertNotIn('judges', data)

