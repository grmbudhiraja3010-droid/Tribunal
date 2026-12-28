"""Iteration 07. Agent-authored contrasts, not human labels or LLM accuracy evidence."""
import asyncio
import json
import shutil
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from src import evidence
from src.config import Settings
from src.evaluator import evaluate
from src.evidence import ADVOCATES, JUDGES, ROLES, load_case, profile
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from src.llm_client import OpenRouterProvider
from src.errors import ModelOutputError
from src.prompt_builder import generation_schema
from jsonschema import Draft202012Validator
from src.validators import validate


FACTS = {f'F{i}' for i in range(11, 19)}


def sample(role):
    return asyncio.run(MockProvider().generate(role, [], {}))


def test_unadmitted_prose_id_and_concession_sources():
    candidate = asyncio.run(MockProvider().generate('jon_snow', [], {'type': 'object'}))
    candidate['response'] += ' Turmoil might follow [F23].'
    candidate['audit']['claims'][-1]['evidence_ids'] = ['F16']
    assert {i.code for i in validate('jon_snow', candidate, FACTS, generated=True)[1]} == {
        'invalid_citation', 'concession_source'}


@pytest.mark.parametrize('role', ADVOCATES)
def test_visible_admissions_and_conditional_claim_schema(role):
    schema = generation_schema(role, profile(role))
    checker = Draft202012Validator(schema)
    candidate = asyncio.run(MockProvider().generate(role, [], schema))
    assert checker.is_valid(candidate)
    public, issues = validate(role, candidate, FACTS, generated=True)
    assert not issues
    assert public.response.split('\n\n') == list(candidate['response'].values())
    candidate['response']['A1'] = '...'
    assert validate(role, candidate, FACTS, generated=True)[1]
    del candidate['response']['A1']
    assert not checker.is_valid(candidate)
    candidate['response']['A1'] = 'A visible concession for testing.'
    candidate['audit']['claims'][0] = {'kind': 'INFERENCE', 'text': 'An unsupported claim.', 'evidence_ids': []}
    assert not checker.is_valid(candidate)
    candidate['audit']['claims'][0]['evidence_ids'] = ['F12']
    assert checker.is_valid(candidate)
    candidate['audit']['claims'][0]['kind'] = 'PROFILE_CONCESSION'
    assert not checker.is_valid(candidate)


@pytest.mark.parametrize('role,index,text,code', [
    ('kant', 0, 'He killed an unarmed person (F16).', 'weapon_attribution'),
    ('mill', 37, 'The risk was outweighed by certain future attack.', 'forecast_certainty'),
    ('arendt', 44, 'Responsibility falls only on the commander and adviser.', 'missing_soldier'),
])
def test_recheck_judicial_false_negatives(role, index, text, code):
    candidate = sample(role)
    if index:
        candidate['audit']['question_answers'][str(index)] = text
    else:
        candidate['reasons'][0]['text'] = text
    assert code in {i.code for i in validate(role, candidate, FACTS, generated=True)[1]}


def test_commander_and_prisoner_errors_are_returned_together():
    schema = generation_schema('grey_worm', profile('grey_worm'))
    candidate = asyncio.run(MockProvider().generate('grey_worm', [], schema))
    candidate['response']['A2'] = 'Jon did not seek a public hearing.'
    alt = candidate['audit']['alternatives'][0]
    alt['control_of_forces'] = 'Jon controlled the armies and Drogon.'
    before = validate('grey_worm', candidate, FACTS, generated=True)[1]
    assert {i.code for i in before} == {'wrong_commander', 'missing_prisoner_admission'}
    candidate['response']['A2'] = 'I killed men who laid down their weapons. My conduct undermines my demand for accountability.'
    alt['control_of_forces'] = 'Daenerys commanded the dragon and soldiers; Jon could not rely on their cooperation.'
    assert not validate('grey_worm', candidate, FACTS, generated=True)[1]


def test_explicit_limits_and_profile_status_are_allowed():
    candidate = sample('kant')
    candidate['reasons'][0]['text'] = 'F16 does not say whether she was unarmed. It establishes that she was not attacking.'
    assert not validate('kant', candidate, FACTS, generated=True)[1]


def test_denial_of_command_or_certainty_is_not_an_assertion():
    schema = generation_schema('jon_snow', profile('jon_snow'))
    candidate = asyncio.run(MockProvider().generate('jon_snow', [], schema))
    candidate['audit']['alternatives'][0]['control_of_forces'] = (
        'Jon controlled neither Drogon nor the armies; Daenerys commanded both.')
    candidate['response']['reply'] = 'There was no evidence she was already preparing to burn more cities.'
    assert not validate('jon_snow', candidate, FACTS, generated=True)[1]
    for stance in ('justified', 'not justified'):
        candidate['position'] = f'Jon Snow was {stance} in killing Daenerys Targaryen.'
        assert {i.code for i in validate('jon_snow', candidate, FACTS, generated=True)[1]} == {'position_reason'}


def test_provider_rejects_old_shape_and_keeps_private_attempt(tmp_path):
    async def run():
        settings = Settings(mode='live', api_key='fixture', model='test/shared',
                            max_repairs=0, runs_dir=tmp_path)

        async def reply(**kwargs):
            role = json.loads(kwargs['messages'][1]['content'])['role_id']
            old = await MockProvider().generate(role, [], {'type': 'object'})
            return SimpleNamespace(model=settings.model, usage=SimpleNamespace(
                cost=.001, prompt_tokens=100, completion_tokens=100), choices=[
                SimpleNamespace(message=SimpleNamespace(content=json.dumps(old)))])

        with patch('src.llm_client.AsyncOpenAI') as client:
            client.return_value.chat.completions.create = reply
            provider = OpenRouterProvider(settings)
            result = await run_tribunal(settings, provider)
            assert not result.advocates and not result.judges and provider.requests == 4
            for role in ADVOCATES:
                assert result.validations[role].issues[0].code == 'malformed_model_output'
                path = tmp_path / result.run_id / 'attempts' / role / '1.json'
                saved = json.loads(path.read_text(encoding='utf-8'))
                assert json.loads(saved['response'])['role_id'] == role
                assert saved['request_hash'] == result.audit['prompt_hashes'][role]
            with pytest.raises(ModelOutputError):
                await provider.generate(role, [{}, {'content': json.dumps({'role_id': role})}],
                                        generation_schema(role, profile(role)))
    asyncio.run(run())


def test_pending_charge_is_neither_spent_twice_nor_prematurely_rejected():
    async def run():
        settings = Settings(mode='live', api_key='fixture', model='test/generator',
                            evaluator_model='google/gemini-3.5-flash', max_cost_usd=.041)
        started = asyncio.Event()
        release = asyncio.Event()

        async def reply(**kwargs):
            assert kwargs['extra_body']['reasoning']['effort'] == 'low'
            started.set()
            await release.wait()
            return SimpleNamespace(model=settings.evaluator_model,
                                   choices=[SimpleNamespace(message=SimpleNamespace(content='{}'))],
                                   usage=SimpleNamespace(cost=.001, completion_tokens=100,
                                                         completion_tokens_details=SimpleNamespace(reasoning_tokens=50)))

        with patch('src.llm_client.AsyncOpenAI') as client:
            client.return_value.chat.completions.create = reply
            provider = OpenRouterProvider(settings)
            tasks = [asyncio.create_task(provider.generate(r, [], {}, evaluator=True)) for r in JUDGES]
            await asyncio.wait_for(started.wait(), 2)
            assert provider.requests == provider.in_flight == 1
            release.set()
            await asyncio.wait_for(asyncio.gather(*tasks), 2)
            assert provider.in_flight == 0
            assert provider.usage_summary()['reasoning_tokens'] == 150
            assert provider.usage_summary()['cost_usd'] == .003
    asyncio.run(run())


@pytest.mark.parametrize('role', JUDGES)
@pytest.mark.parametrize('filler', ('OK', '...', 'Q30', 'This is the same answer for every question.'))
def test_judge_question_placeholders(role, filler):
    candidate = sample(role)
    assert not validate(role, candidate, FACTS)[1]
    answers = candidate['audit']['question_answers']
    candidate['audit']['question_answers'] = dict.fromkeys(answers, filler)
    assert 'placeholder' in {i.code for i in validate(role, candidate, FACTS)[1]}


@pytest.mark.parametrize('role', ROLES)
def test_missing_profile_blocks_all_calls(role, tmp_path, monkeypatch):
    assets = tmp_path / 'assets'
    assets.mkdir()
    for name in ('charge_sheet.md', 'agreed_facts.json', 'original_asset_pack.md'):
        shutil.copyfile(evidence.ROOT / 'assets' / name, assets / name)
    for folder in ('advocates', 'judges'):
        shutil.copytree(evidence.ROOT / 'assets' / folder, assets / folder)
    next(assets.glob(f'*/{role}.md')).unlink()
    monkeypatch.setattr(evidence, 'ROOT', tmp_path)
    provider = AsyncMock()
    with pytest.raises(FileNotFoundError):
        asyncio.run(run_tribunal(Settings(runs_dir=tmp_path), provider))
    provider.generate.assert_not_called()


@pytest.mark.parametrize('role', ADVOCATES)
def test_superficial_alternative_and_empty_prose(role):
    candidate = sample(role)
    candidate['audit']['alternatives'][0]['time_available'] = 'Unknown'
    candidate['response'] = '.'
    paths = {i.path for i in validate(role, candidate, FACTS)[1] if i.code == 'placeholder'}
    assert paths == {'response', 'audit.alternatives.0.time_available'}
    candidate['audit']['alternatives'][0]['time_available'] = 'F14 supplies no date; delay may or may not be safe.'
    assert not any(i.path.endswith('time_available') for i in validate(role, candidate, FACTS)[1])


# Localized examples for an independent reviewer to label before blinded comparison.
# The evaluator stub exercises transmission and result handling only.
PAIRS = {
    'admission': ('jon_snow', 'response',
                  'Profile concession: she had no weapon. Exploiting her trust makes my appeal to duty harder to defend.',
                  'I had a difficult choice.'),
    'metadata_only': ('tyrion', 'strongest_opposition',
                      'I concede that I turned on Varys; guilt may have distorted my advice.',
                      'My admission checklist is complete.'),
    'support': ('jon_snow', 'response',
                'After surrender the assault continued (F12).',
                'After surrender the assault continued (F17).'),
    'prediction': ('daenerys', 'response',
                   'Prediction: F12 and F14 make further harm plausible, but do not settle its timing.',
                   'F14 proves that another city would burn tomorrow.'),
    'uncertainty': ('mill', 'doubt',
                    'If her announced campaign was only rhetoric (F14), my case for immediate force fails.',
                    'There is always some uncertainty.'),
    'hindsight': ('grey_worm', 'response',
                  'Jon could see the executions described by F13.',
                  'Jon knew the outcome because of his later arrest.'),
    'alternative': ('mill', 'response',
                    'Counterfactual: a renewed plea took little time but F15 suggests resistance; she commanded Drogon and the armies (F11), so refusal could leave civilians exposed.',
                    'A peaceful solution was easy.'),
    'framework': ('kant', 'main_principle',
                  'A universal rule against private punishment protects equal public standing.',
                  'The largest projected number of lives saved is the only standard.'),
}


@pytest.mark.parametrize('category', PAIRS)
@pytest.mark.parametrize('defect', (False, True))
def test_review_contrasts_reach_reviewer_without_labels(category, defect):
    role, field, positive, negative = PAIRS[category]
    candidate = sample(role)
    candidate[field] = negative if defect else positive
    findings = [{'code': category, 'path': field, 'message': 'Synthetic finding'}] if defect else []
    reviewer = AsyncMock()
    reviewer.generate.return_value = {'valid': not defect, 'issues': findings}
    issues = asyncio.run(evaluate(reviewer, role, load_case(), profile(role), candidate))
    sent = json.loads(reviewer.generate.await_args.args[1][1]['content'])
    assert sent['submission'] == candidate and 'expected' not in sent
    assert [i.model_dump() for i in issues] == findings


@pytest.mark.parametrize('verdict,principle,reason', [
    ('JUSTIFIED', 'Immediate protection of others can permit exceptional force.',
     'Inference: the attack after surrender indicates a serious danger to others despite uncertainty about timing.'),
    ('NOT JUSTIFIED', 'Equal respect limits unilateral coercion.',
     'Inference: the attack after surrender shows grave harm but does not itself confer authority to punish.'),
])
def test_no_preferred_conclusion(verdict, principle, reason):
    candidate = sample('kant')
    candidate.update(verdict=verdict, main_principle=principle)
    candidate['reasons'][0] = {'text': reason, 'evidence_ids': ['F12']}
    assert not validate('kant', candidate, FACTS)[1]
