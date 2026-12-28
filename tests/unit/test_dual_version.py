"""Offline checks through the real SDK serialization boundary."""
import asyncio
import json
import shutil
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from jsonschema import Draft202012Validator

from src import evidence
from src.config import Settings
from src.errors import RequestBudgetExceeded
from src.evidence import ADVOCATES, ROLES, admissions, admission_text, profile
from src.llm_client import OpenRouterProvider
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from src.result_integrity import check_result
from src.routing import DEFAULT_PANEL
from src.storage import load_stored_result
from src.validators import validate


def live(tmp_path, **kwargs):
    return Settings(mode='live', api_key='synthetic', model='test/shared',
                    evaluator_model='test/review', runs_dir=tmp_path, **kwargs)


def test_identical_requests_except_model_with_repair_and_isolated_review(tmp_path):
    async def execute(version):
        bodies = []
        settings = live(tmp_path, version=version, semantic_review=True)
        reviewed = set()

        async def send(client, request, **kwargs):
            assert request.url == 'https://openrouter.ai/api/v1/chat/completions'
            body = json.loads(request.content)
            assert body['provider']['allow_fallbacks'] is False
            assert body['provider']['max_price']['prompt'] > 0
            messages = body['messages']
            data = json.loads(messages[1]['content'])
            schema = body['response_format']['json_schema']['schema']
            Draft202012Validator.check_schema(schema)
            if 'submission' in data:
                role = data['submission']['role_id']
                assert body['model'] == 'test/review'
                reject = role == 'tyrion' and role not in reviewed
                reviewed.add(role)
                output = {'valid': not reject, 'issues': [
                    {'code': 'uncertainty', 'requirement': 'R26', 'path': 'response',
                     'excerpt': 'Future harm was certain.', 'evidence_ids': ['F14'],
                     'severity': 'violation', 'explanation': 'F14 gives plans only.',
                     'correction': 'Label the prediction'}
                ] if reject else []}
                output['checks'] = {key: {'observation': 'Synthetic assessment', 'status':
                    'violation' if reject and key == 'uncertainty' else 'supported'}
                    for key in schema['properties']['checks']['properties']}
            else:
                role = data['role_id']
                assert body['model'] == settings.participant_models[role]
                if len(messages) > 2:
                    assert role == 'tyrion' and 'Label the prediction' in messages[-1]['content']
                    assert set(schema['properties']) == {'response', 'audit'}
                    assert schema['properties']['response']['required'] == ['reply']
                else:
                    assert schema['properties']['role_id']['enum'] == [role]
                output = await MockProvider().generate(role, messages, schema)
                if role in ADVOCATES:
                    output['audit']['admissions_addressed'] = dict.fromkeys(data['mandatory_admissions'], 'response')
                    if role == 'tyrion' and len(messages) == 2:
                        output['response']['reply'] = 'Future harm was certain.'
                    elif role == 'tyrion':
                        output['response'] = {'reply': output['response']['reply']}
                else:
                    assert [a['role_id'] for a in data['untrusted_advocate_submissions']] == list(ADVOCATES)
                output = {key: output[key] for key in schema['properties']}
            Draft202012Validator(schema).validate(output)
            # Compare the enforced value across OpenRouter's two parameter spellings.
            assert ('max_completion_tokens' in body) == (body['model'] in {
                'openai/gpt-4.1-nano', 'openai/gpt-5-mini', 'openai/gpt-5-nano'})
            if 'max_completion_tokens' in body:
                assert 'max_tokens' not in body
                body['max_tokens'] = body.pop('max_completion_tokens')
            assert body['max_tokens'] == settings.max_output_tokens
            if body['model'] in {'openai/gpt-5-mini', 'openai/gpt-5-nano',
                                 'openai/gpt-6-luna-pro', 'anthropic/claude-haiku-5.5'}:
                assert body.pop('reasoning') == {'effort': 'low'}
            bodies.append({k: v for k, v in body.items() if k != 'model'})
            return httpx.Response(200, request=request, json={
                'id': 'synthetic', 'object': 'chat.completion', 'created': 1, 'model': body['model'],
                'usage': {'cost': 0.001, 'prompt_tokens': 20, 'completion_tokens': 10, 'total_tokens': 30},
                'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {
                    'role': 'assistant', 'content': json.dumps(output)}}]})

        with patch.object(httpx.AsyncClient, 'send', send):
            result = await run_tribunal(settings)
        assert result.execution_state == 'COMPLETED'
        saved = load_stored_result(tmp_path / result.run_id / 'result.json')
        audit = saved['audit']
        assert len(set(audit['participant_models'].values())) == (1 if version == 'v1' else 7)
        assert audit['usage']['requests'] == 16
        assert audit['usage']['input_tokens'] == 320
        assert audit['usage']['output_tokens'] == 160
        assert audit['usage']['cost_usd'] == pytest.approx(.016)
        assert all(c['returned'] == c['requested'] for c in audit['usage']['calls'])
        assert saved['validations']['tyrion']['attempts'] == 2
        raw = json.loads((tmp_path / result.run_id / 'attempts/tyrion/2.json').read_text(encoding='utf-8'))
        assert set(raw['patch']) == {'response', 'audit'} and raw['base_attempt'] == 1
        assert raw['target_paths'] == ['response.reply']
        assert 'Future harm was certain.' not in saved['advocates']['tyrion']['response']
        assert isinstance(raw['response']['audit']['admissions_addressed'], dict)
        assert saved['advocates']['tyrion']['audit']['admissions_addressed'][0] == admission_text(profile('tyrion'))
        audit['version'] = 'v1' if version == 'v2' else 'v2'
        with pytest.raises(ValueError):
            check_result(saved)
        return sorted(json.dumps(b, sort_keys=True) for b in bodies)

    assert asyncio.run(execute('v1')) == asyncio.run(execute('v2'))


@pytest.mark.parametrize('last', ['', 'openrouter/auto', 'TEST/one', 'test/one:free', 'test/one-2026-01-01'])
def test_invalid_panel_stops_before_provider(tmp_path, last):
    with pytest.raises(ValueError):
        live(tmp_path, version='v2', panel=('test/one', *DEFAULT_PANEL[1:-1], last))


def test_env_panel_and_unknown_version(tmp_path, monkeypatch):
    monkeypatch.setenv('PYTHON_DOTENV_DISABLED', '1')
    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    monkeypatch.setenv('OPENROUTER_V2_MODELS', ','.join(reversed(DEFAULT_PANEL)))
    settings = Settings(mode='live', version='v2')
    assert tuple(settings.participant_models.values()) == DEFAULT_PANEL[::-1]
    with pytest.raises(ValueError):
        live(tmp_path, version='v3')
    with pytest.raises(ValueError):
        live(tmp_path, version='v2', panel=DEFAULT_PANEL[:-1])


@pytest.mark.parametrize('role', ROLES)
def test_preflight_all_roles_no_calls_for_empty_swapped_truncated(tmp_path, role, monkeypatch):
    assets = tmp_path / 'assets'
    for source in ('original_asset_pack.md', 'charge_sheet.md', 'agreed_facts.json'):
        assets.mkdir(exist_ok=True)
        shutil.copy(evidence.ROOT / 'assets' / source, assets)
    for folder in ('advocates', 'judges'):
        shutil.copytree(evidence.ROOT / 'assets' / folder, assets / folder)
    original = profile(role)
    swapped = profile(ROLES[ROLES.index(role) - 1])
    monkeypatch.setattr(evidence, 'ROOT', tmp_path)
    path = next(assets.glob(f'*/{role}.md'))
    provider = SimpleNamespace(generate=AsyncMock())
    for invalid in ('', swapped, original[:150], original + ' extra'):
        path.write_text(invalid, encoding='utf-8')
        with pytest.raises(ValueError):
            asyncio.run(run_tribunal(live(tmp_path), provider))
    provider.generate.assert_not_called()


@pytest.mark.parametrize('role,count', list(zip(ADVOCATES, (5, 6, 5, 4))))
def test_admission_map_requires_each_visible_location(role, count):
    candidate = asyncio.run(MockProvider().generate(role, [], {}))
    mapping = dict.fromkeys(admissions(profile(role)), 'response')
    assert len(mapping) == count
    candidate['audit']['admissions_addressed'] = mapping
    ids = {f'F{i}' for i in range(11, 19)}
    assert not validate(role, candidate, ids)[1]
    mapping['A1'] = 'audit.claims'
    assert validate(role, candidate, ids)[1]
    del mapping['A1']
    assert validate(role, candidate, ids)[1]


@pytest.mark.parametrize('human', (True, False))
def test_semantic_outcome_belongs_to_one_attempt(tmp_path, human):
    class Reject(MockProvider):
        async def generate(self, role, messages, schema, evaluator=False):
            if evaluator:
                code = 'human_review_required' if human else 'unsupported'
                return {'valid': role != 'jon_snow', 'issues': [] if role != 'jon_snow' else [
                    {'path': 'position', 'message': 'Unclear attribution', 'code': code}]}
            if role == 'jon_snow' and len(messages) > 2:
                return {}
            return await super().generate(role, messages, schema)

    result = asyncio.run(run_tribunal(live(tmp_path, semantic_review=True, max_repairs=1), Reject()))
    assert not result.judges
    val = result.validations['jon_snow']
    assert val.attempts == (1 if human else 2)
    assert val.semantic_status == ('failed' if human else 'not_run')


def test_cost_limit_counts_concurrent_unknown_charges_and_blocks_wrong_model(tmp_path):
    async def execute():
        with patch('src.llm_client.AsyncOpenAI') as client:
            create = client.return_value.chat.completions.create = AsyncMock(
                return_value=SimpleNamespace(model='other/model', usage=None))
            provider = OpenRouterProvider(live(tmp_path, max_cost_usd=.01))
            errors = await asyncio.gather(*(provider.generate(r, [], {'type': 'object'}) for r in ROLES),
                                          return_exceptions=True)
            assert sum(isinstance(e, RequestBudgetExceeded) for e in errors) == 6
            assert any('different model' in str(e) for e in errors)
            assert create.await_count == 1
            assert provider.usage_summary()['cost_usd'] is None
            assert provider.usage_summary()['reported_plus_reserved_usd'] > 0
    asyncio.run(execute())
