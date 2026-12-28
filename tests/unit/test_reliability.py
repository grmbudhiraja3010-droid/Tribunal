"""Phase 1B. Synthetic contrasts test checking and delivery, not LLM quality."""
import asyncio
import json
from collections import Counter

import pytest
from jsonschema import Draft202012Validator

from src.config import Settings
from src.evaluator import anchored_issue, review_schema, CHECKS, evaluate
from src.evidence import ADVOCATES, JUDGES, ROLES, accept_charge_sheet, evidence_map, profile
from src.mock import MockProvider
from src.orchestrator import run_tribunal
from src.prompt_builder import build, generation_schema, OPTIONS, TOPICS, QUESTION_GUIDE, guidance
from src.repair import repair_plan
from src.schemas import Issue
from src.storage import load_stored_result, read_json, save
from src.validators import validate


IDS = {f'F{i}' for i in range(11, 19)}


def candidate(role):
    schema = generation_schema(role, profile(role))
    return asyncio.run(MockProvider().generate(role, [], schema))


def test_evidence_map_and_discussion_are_linked_to_originals():
    case = accept_charge_sheet()
    facts = evidence_map(case)
    assert set(facts) == IDS
    for source in case['facts']:
        row = facts[source['evidence_id']]
        assert row['eligible'] and row['text'] == source['original_text'] and all(row.values())
    assert 'Daenerys' == facts['F11']['actor']
    assert 'weapon' in facts['F16']['does_not_establish']
    assert 'massacres' in facts['F14']['does_not_establish']
    topics = set()
    for role in ROLES:
        schema = generation_schema(role, profile(role))
        req = build(role, case, schema, [] if role in JUDGES else None)
        data = json.loads(req[1]['content'])
        assert data['case_record'] == case and set(data['evidence_limits']) == IDS
        topics.update(data['discussion_focus'])
        if role in JUDGES:
            assert set(guidance(role, case)['question_guide']) == set(candidate(role)['audit']['question_answers'])
            assert 'question_guide' not in data
    assert topics == set(TOPICS) and len(topics) == 6


@pytest.mark.parametrize('role', ['grey_worm', 'mill'])
def test_options_cannot_be_grouped_or_duplicated(role):
    x = candidate(role)
    assert [a['name'] for a in x['audit']['alternatives']] == list(OPTIONS)
    assert not validate(role, x, IDS, generated=True)[1]
    x['audit']['alternatives'][0] = x['audit']['alternatives'][1].copy()
    assert {'duplicate_analysis', 'option_coverage'} <= {i.code for i in validate(role, x, IDS, generated=True)[1]}
    x['audit']['alternatives'].pop()
    assert not Draft202012Validator(generation_schema(role, profile(role))).is_valid(x)


@pytest.mark.parametrize('role', JUDGES)
def test_engagement_survives_rendering(role):
    x = candidate(role)
    public, issues = validate(role, x, IDS, generated=True)
    assert not issues and public.response.split('\n\n') == list(x['response'].values())
    for k, item in x['audit']['question_answers'].items():
        assert public.audit.question_answers[k] == item['answer'] + ' ' + item['basis']
        assert QUESTION_GUIDE[int(k)] not in json.dumps(generation_schema(role, profile(role)), ensure_ascii=False)
    del x['response']['grey_worm']
    assert validate(role, x, IDS, generated=True)[1]


def test_arendt_cannot_copy_assignment_or_return_empty_answers():
    x = candidate('arendt')
    x['audit']['question_answers']['44']['basis'] = ''
    assert not Draft202012Validator(generation_schema('arendt', profile('arendt'))).is_valid(x)
    assert validate('arendt', x, IDS, generated=True)[1]
    x['audit']['question_answers'] = {str(n): QUESTION_GUIDE[n] for n in range(40, 45)}
    assert len([i for i in validate('arendt', x, IDS, generated=True)[1] if i.code == 'copied_question']) == 5


@pytest.mark.parametrize('role', ROLES)
def test_each_proposed_action_keeps_its_own_generated_claim(role):
    x = candidate(role)
    public, issues = validate(role, x, IDS, generated=True)
    assert not issues and Draft202012Validator(generation_schema(role, profile(role))).is_valid(x)
    claims = [c for c in public.audit.claims if c.kind.value == 'COUNTERFACTUAL']
    rows = x['audit']['alternatives']
    assert [(c.text, c.evidence_ids) for c in claims] == [(a['counterfactual'], a['evidence_ids']) for a in rows]
    assert all('counterfactual' not in row.model_dump() for row in public.audit.alternatives)
    rows[0]['counterfactual'] = '...'
    assert validate(role, x, IDS, generated=True)[1]


def test_id_lists_are_not_case_reasons():
    x = candidate('arendt')
    x['audit']['question_answers']['44']['basis'] = 'F11, F12, F15'
    problems = validate('arendt', x, IDS, generated=True)[1]
    assert [i.path for i in problems] == ['audit.question_answers.44.basis']
    _, plan = repair_plan('arendt', x, problems, generation_schema('arendt', profile('arendt')), accept_charge_sheet())
    assert plan['findings'][0]['requirement'] == 'R44'
    assert plan['replace_only'] == ['audit']


@pytest.mark.parametrize('phrase,reject', [
    ('I had to stop inevitable massacres.', True),
    ('I do not claim inevitable massacres.', False),
    ('Jon claimed inevitable massacres, but F14 supplies no timetable.', False),
    ('If there were inevitable massacres my judgment might change.', False),
])
def test_forecast_position_and_attributed_counterargument(phrase, reject):
    x = candidate('jon_snow')
    x['position'] = phrase
    problems = validate('jon_snow', x, IDS, generated=True)[1]
    assert bool(problems) == reject
    if reject:
        assert problems[0].path == 'position'


def test_unanchored_and_ambiguous_findings_refer_instead_of_rewriting():
    finding = dict(code='attribution', path='$.submission.reasons[0].text', requirement='R29',
                   excerpt='F16 proves she was unarmed', evidence_ids=['F16'], severity='violation',
                   explanation='F16 is silent about weapons.', correction='State only the absence of attack.')
    checker = Draft202012Validator(review_schema())
    checks = {k: {'observation': 'Synthetic check', 'status': 'violation'} for k in CHECKS}
    assert checker.is_valid({'valid': False, 'issues': [finding], 'checks': checks})
    for k in finding:
        assert not checker.is_valid({'valid': False, 'checks': checks,
                                     'issues': [{a: b for a, b in finding.items() if a != k}]})
    x = candidate('kant')
    assert anchored_issue(finding, x).code == 'human_review_required'
    x['reasons'][0]['text'] = finding['excerpt']
    assert anchored_issue({**finding, 'severity': 'human_review_required'}, x).code == 'human_review_required'
    issue = anchored_issue(finding, x)
    schema, plan = repair_plan('kant', x, [issue], generation_schema('kant', profile('kant')), accept_charge_sheet())
    assert set(schema['properties']) == {'reasons', 'audit'} and 'verdict' in plan['preserve']
    assert plan['findings'][0]['facts']['F16'] == evidence_map(accept_charge_sheet())['F16']['text']


def test_ambiguous_review_of_judicial_repair_stops_without_substituting_a_verdict():
    checks = {k: {'observation': 'Synthetic observation', 'status': 'supported'} for k in CHECKS}
    checks['role']['status'] = 'human_review_required'
    item = dict(code='R06', requirement='R06', path='response', excerpt='Paraphrase ...',
                severity='human_review_required', evidence_ids=[], explanation='Insufficiently clear.',
                correction='Inspect the candidate.')

    class Review:
        async def generate(self, role, messages, schema, evaluator=False):
            assert role == 'arendt' and evaluator
            return {'checks': checks, 'issues': [item], 'valid': False}

    public, issues = validate('arendt', candidate('arendt'), IDS, generated=True)
    assert not issues
    issues = asyncio.run(evaluate(Review(), 'arendt', accept_charge_sheet(), profile('arendt'),
                                  public.model_dump(mode='json')))
    assert {i.code for i in issues} == {'human_review_required'}


def test_local_problem_references_and_historical_misses():
    x = candidate('daenerys')
    x['audit']['alternatives'][0]['control_of_forces'] = 'She commanded decisive military assets.'
    x['position'] = 'Jon Snow was not justified in killing Daenerys Targaryen.'
    issues = validate('daenerys', x, IDS, generated=True)[1]
    assert {i.code for i in issues} == {'force_coverage', 'position_reason'}
    _, plan = repair_plan('daenerys', x, issues, generation_schema('daenerys', profile('daenerys')), accept_charge_sheet())
    assert set(plan['replace_only']) == {'position', 'audit'}
    assert {i['requirement'] for i in plan['findings']} == {'R27', 'R01'}


def test_question_mistaken_for_fact_is_localized_in_original_paragraph():
    x = candidate('daenerys')
    x['response']['reply'] += ' This possibility is proved by F20.'
    issues = validate('daenerys', x, IDS, generated=True)[1]
    assert [i.path for i in issues] == ['response.reply']
    _, plan = repair_plan('daenerys', x, issues, generation_schema('daenerys', profile('daenerys')), accept_charge_sheet())
    assert plan['replace_only'] == ['response', 'audit']
    assert 'F20' in plan['findings'][0]['excerpt'] and plan['findings'][0]['requirement'] == 'R29'


def test_duplicate_malformed_live_content_stops_early(tmp_path):
    from src.errors import ModelOutputError

    class Malformed:
        supports_field_repairs = True

        async def generate(self, role, messages, schema, evaluator=False):
            raise ModelOutputError(raw_output='{"truncated":')

    result = asyncio.run(run_tribunal(Settings(runs_dir=tmp_path), Malformed()))
    assert all(result.validations[r].attempts == 2 for r in ADVOCATES)
    assert not result.judges
    load_stored_result(tmp_path / result.run_id / 'result.json')


@pytest.mark.parametrize('unchanged', [True, False])
def test_patch_history_and_duplicate_review_barrier(tmp_path, unchanged):
    reviews = Counter()

    class Provider(MockProvider):
        supports_field_repairs = True

        async def generate(self, role, messages, schema, evaluator=False):
            if evaluator:
                reviews[role] += 1
                reject = role == 'jon_snow' and reviews[role] == 1
                return {'valid': not reject, 'issues': [Issue(code='reason', path='position',
                        message='Explain the position').model_dump()] if reject else []}
            # A patch draws its selected fields from a full candidate, including
            # the original role-specific admission map in the audit.
            output = await super().generate(role, messages, generation_schema(role, profile(role)))
            if role == 'jon_snow' and len(messages) > 2:
                assert set(schema['properties']) == {'position', 'audit'}
                if not unchanged:
                    output['position'] = 'I acted to defend people because I feared a repeat of F12.'
                return {k: output[k] for k in schema['properties']}
            return output

    settings = Settings(mode='live', api_key='fixture', model='test/shared', evaluator_model='test/eval',
                        runs_dir=tmp_path, semantic_review=True)
    result = asyncio.run(run_tribunal(settings, Provider()))
    path = tmp_path / result.run_id
    load_stored_result(path / 'result.json')
    assert reviews['jon_snow'] == (1 if unchanged else 2)
    assert bool(result.judges) != unchanged
    assert result.validations['jon_snow'].attempts == 2
    record = path / 'attempts/jon_snow/2.json'
    item = read_json(record)
    item['patch']['position'] = 'Altered.'
    save(record, item)
    with pytest.raises(ValueError):
        load_stored_result(path / 'result.json')
