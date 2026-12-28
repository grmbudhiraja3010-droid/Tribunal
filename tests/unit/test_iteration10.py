"""Offline review probes and safety invariants. No external calls."""
import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from src.config import Settings
from src.errors import RequestBudgetExceeded
from src.evaluator import evaluate, point_sources
from src.evidence import ADVOCATES, JUDGES, ROLES, accept_charge_sheet, evidence_map, profile
from src.llm_client import OpenRouterProvider
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from src.prompt_builder import build, generation_schema
from src.storage import load_stored_result
from src.validators import validate


@pytest.mark.parametrize('role', ROLES)
def test_point_sources_and_limits_are_role_scoped(role):
    case = accept_charge_sheet()
    schema = generation_schema(role, profile(role))
    args = [] if role in JUDGES else None
    messages = build(role, case, schema, args)
    data = json.loads(messages[1]['content'])
    assert data['role_profile'] == profile(role)
    assert 'instruction to kill' in data['evidence_limits']['F15']
    assert 'ambition' in data['evidence_limits']['F17']
    assert 'hearing' in data['evidence_limits']['F14']
    assert 'public authority' in data['evidence_limits']['F12']
    assert 'Drogon' in schema['$defs']['Alternative']['properties']['control_of_forces']['description']
    raw = asyncio.run(MockProvider().generate(role, messages, schema))
    submission = validate(role, raw, {f'F{n}' for n in range(11, 19)}, generated=True)[0].model_dump(mode='json')
    field = 'arguments' if role in ADVOCATES else 'reasons'
    submission[field][0]['evidence_ids'] = ['F17']
    facts = {eid: row['text'] for eid, row in evidence_map(case).items()}
    sources = point_sources(submission, facts)
    assert {eid: facts[eid] for eid in sources[field + '.0.text']} == {'F17': case['facts'][6]['original_text']}
    assert len(sources) == len(submission[field])

    class Reviewer:
        async def generate(self, assigned, messages, schema, evaluator=False):
            data = json.loads(messages[1]['content'])
            assert evaluator and assigned == role and data['point_sources'] == sources
            assert data['case']['facts'] == facts and data['submission'] == submission
            assert all(text not in data['case']['charge_sheet'] for text in facts.values())
            assert all(line in data['case']['charge_sheet'].splitlines()
                       for line in case['charge_sheet'].splitlines()
                       if not any(text in line for text in facts.values()))
            assert data['untrusted_advocate_submissions'] == args
            assert ('question_guide' in data) == (role in JUDGES)
            return {'valid': False, 'issues': [dict(code='unsupported', path=field + '.0.text',
                    requirement='R29', excerpt=submission[field][0]['text'], explanation='Test objection.',
                    evidence_ids=['F17'], severity='violation', correction='Check premise.')]}
    issues = asyncio.run(evaluate(Reviewer(), role, case, profile(role), submission, args))
    assert [i.code for i in issues] == ['unsupported']


@pytest.mark.parametrize('receipt', [
    None, {'cost': .001, 'completion_tokens': 2}, {'cost': .001, 'prompt_tokens': 11},
    {'cost': .07, 'prompt_tokens': 11, 'completion_tokens': 2},
])
def test_provider_receipt_hold_blocks_subsequent_work(receipt):
    async def run():
        with patch('src.llm_client.AsyncOpenAI') as client:
            create = client.return_value.chat.completions.create = AsyncMock(return_value=SimpleNamespace(
                model='test/panel', usage=SimpleNamespace(**receipt) if receipt else None,
                choices=[SimpleNamespace(message=SimpleNamespace(content='{}'))]))
            provider = OpenRouterProvider(Settings(mode='live', model='test/panel', api_key='fixture'))
            for _ in range(2):
                with pytest.raises(RequestBudgetExceeded):
                    await provider.generate('jon_snow', [], {'type': 'object'})
            assert create.await_count == 1 and provider.billing_blocked
            assert provider.usage_summary()['reported_plus_reserved_usd'] > 0
    asyncio.run(run())


def test_progress_and_history_do_not_disclose_content(tmp_path):
    states = []
    result = asyncio.run(run_tribunal(Settings(runs_dir=tmp_path), progress=states.append))
    assert all(set(s) == set(ROLES) for s in states)
    assert set(states[-1].values()) == {'COMPLETED'}
    for state in states:
        if any(state[r] == 'RUNNING' for r in JUDGES):
            assert all(state[r] == 'COMPLETED' for r in ADVOCATES)
    assert load_stored_result(tmp_path / result.run_id / 'result.json')['audit']['attempt_history'] == {
        r: [] for r in ROLES}


def test_hosted_configuration_ignores_dotenv(monkeypatch):
    monkeypatch.setenv('TRIBUNAL_HOSTED', '1')
    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    monkeypatch.setenv('OPENROUTER_MODEL', 'test/panel')
    with patch('dotenv.load_dotenv') as loader:
        Settings.from_env('live')
        loader.assert_not_called()
    with pytest.raises(ValueError):
        Settings(mode='live', api_key='synthetic', model='test/panel',
                 base_url='https://openrouter.ai/elsewhere')


def test_duplicate_model_fields_are_malformed():
    from src.errors import ModelOutputError
    async def run():
        with patch('src.llm_client.AsyncOpenAI') as client:
            client.return_value.chat.completions.create = AsyncMock(return_value=SimpleNamespace(
                model='test/panel', usage=SimpleNamespace(cost=.001, completion_tokens=11, prompt_tokens=20),
                choices=[SimpleNamespace(message=SimpleNamespace(content='{"x":1,"x":2}'))]))
            provider = OpenRouterProvider(Settings(mode='live', model='test/panel', api_key='fixture'))
            with pytest.raises(ModelOutputError, match='duplicate') as caught:
                await provider.generate('jon_snow', [], {'type':'object'})
            assert caught.value.raw_output == '{"x":1,"x":2}'
            assert provider.requests == 1 and not provider.billing_blocked
    asyncio.run(run())


@pytest.mark.parametrize('case_name', ['supported', 'anchored', 'unanchored', 'contradictory', 'review_corrected'])
def test_review_disposition_and_correction_stop(case_name, tmp_path):
    """Replay the V1.1 contradiction pattern without storing any real submission."""
    from src.evaluator import CHECKS

    class Script(MockProvider):
        reviews = 0

        async def generate(self, role, messages, schema, evaluator=False):
            if not evaluator:
                return await super().generate(role, messages, schema)
            if role != 'grey_worm':
                return {'valid': True, 'issues': []}
            self.reviews += 1
            data = json.loads(messages[1]['content'])
            assert data['untrusted_advocate_submissions'] is None
            point = data['submission']['arguments'][2]['text']
            issue = dict(code='attribution', requirement='R17', path='arguments[2].text',
                         excerpt='Absent excerpt.' if case_name == 'unanchored' else point,
                         evidence_ids=['F17'], severity='violation',
                         explanation='Synthetic attribution dispute.', correction='Reassess the inference.')
            checks = {key: dict(status='supported', observation='Scripted observation.') for key in CHECKS}
            if case_name in ('anchored', 'unanchored') or (case_name == 'review_corrected' and self.reviews == 2):
                checks['attribution']['status'] = 'violation'
            ok = case_name == 'supported'
            return dict(valid=ok, issues=[] if ok else [issue], checks=checks)

    settings = Settings(mode='live', api_key='fixture', model='fixture/panel',
                        evaluator_model='fixture/reviewer', runs_dir=tmp_path, semantic_review=True)
    provider = Script()
    result = asyncio.run(run_tribunal(settings, provider))
    rec = result.validations['grey_worm']
    assert rec.semantic_status == {
        'supported': 'passed', 'anchored': 'not_run',
        'unanchored': 'failed', 'contradictory': 'error', 'review_corrected': 'not_run',
    }[case_name]
    if case_name == 'unanchored':
        assert rec.issues[0].code == 'human_review_required'
    if case_name == 'contradictory':
        assert rec.issues[0].code == 'semantic_error'
        assert 'Review unavailable for Grey Worm' in result.error
    if case_name in ('anchored', 'review_corrected'):
        # The fixture returns the original rejected candidate on its content repair.
        assert rec.issues[0].code == 'unchanged_repair' and rec.attempts == 2
        assert result.audit['attempt_history']['grey_worm'][0]['review'] == 'failed'
    else:
        assert rec.attempts == 1
    assert provider.reviews == (2 if case_name in ('contradictory', 'review_corrected') else 1)
    if case_name == 'supported':
        assert result.execution_state == 'COMPLETED'
    else:
        assert set(result.advocates) == set(ADVOCATES) - {'grey_worm'}
        assert not result.judges and all(result.agent_states[r] == 'SKIPPED' for r in JUDGES)
    load_stored_result(tmp_path / result.run_id / 'result.json')
