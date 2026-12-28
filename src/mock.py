"""Deterministic offline fixtures for wiring tests, not substantive model judgments."""
from .evidence import ADVOCATES, admission_text, admissions, profile
from .prompt_builder import OPTIONS


_ADVOCATE_TEXT = {
    'jon_snow': ('The killing was a tragic last resort to protect others from foreseeable danger.', 'I deceived someone who trusted me, did not seek public process, and acted when she was not attacking; Tyrion influenced me and turmoil could follow. My profile says she was unarmed, which is unverified by the agreed facts.', 'The danger may have left no safe alternative, but that remains uncertain.'),
    'tyrion': ('Jon acted reasonably against a serious risk of further harm.', 'I helped raise Daenerys to power, repeatedly misjudged her, and may want to make up for my failures; prediction is not proof. No one can know the alternative outcome. My profile says I betrayed Varys, which is unverified by the agreed facts.', 'My guilt does not settle the case; compare the uncertain risks of acting and waiting.'),
    'daenerys': ('Jon was not justified in privately killing me without a public judgment.', 'The attack continued after surrender, civilians died, and my speech and power gave opponents reason to fear further campaigns.', 'Those wrongs and dangers matter, but do not alone establish that private killing was necessary.'),
    'grey_worm': ('Jon was not justified in killing his ruler on a prediction of future harm.', 'Daenerys commanded forces involved in atrocities; I executed surrendered prisoners, and my loyalty and grief affect my judgment. I concede that few neutral institutions may have remained.', 'I do not excuse the killing of prisoners; the defense must still establish necessity.'),
}
_JUDGE_TEXT = {
    'kant': ('NOT JUSTIFIED', 'Equal respect and a publicly defensible universal rule', ['The rule behind the act must be assessed without names.', 'The person killed must not be treated merely as an obstacle.', 'Danger and its immediacy are uncertain.', 'The extent of institutional collapse is uncertain.', 'The rule must also be considered if Grey Worm applied it to Jon.']),
    'mill': ('JUSTIFIED', 'Likely consequences for everyone and protection against harm', ['More harm was possible, though its timing and likelihood are uncertain.', 'Nonlethal options might fail against the forces Daenerys controlled.', 'The killing could cause revenge, conflict and weaker norms.', 'Both liberation and fear matter for long-term liberty.', 'A general rule must weigh concentrated power and private violence.']),
    'arendt': ('NOT JUSTIFIED', 'Plural political action and individual responsibility', ['The balance between consent and fear is uncertain.', 'Solitary killing may prevent harm while excluding collective action.', 'The destruction affected the scope for dissent.', 'Tyrion influenced Jon, who remained responsible for his choice.', 'Each commander, adviser, soldier and killer must answer for their own actions.']),
}

_PARAGRAPHS = {
    'jon_snow': ['I concede she was unarmed.', 'I betrayed her trust.', 'I tried no public process.',
                 'Tyrion influenced me.', 'My act risked political upheaval.'],
    'tyrion': ['I helped bring her to power.', 'I betrayed Varys.', 'I repeatedly misjudged her.',
               'I want to atone.', 'A prediction proves nothing.', 'The other outcome is unknowable.'],
    'daenerys': ['I kept attacking after surrender.', 'I killed civilians.', 'I announced further campaigns.',
                 'Dissenters had reason to fear me.', 'My power made opposition dangerous.'],
    'grey_worm': ['I acknowledge her responsibility for atrocities.', 'I executed surrendered prisoners.',
                  'Loyalty and grief bias me.', 'I concede few neutral institutions remained.'],
}


class MockProvider:
    async def generate(self, role, messages, schema, evaluator=False):
        audit = {'claims': [{'text': 'Daenerys continued the attack after surrender.', 'kind': 'FACT', 'evidence_ids': ['F12']}],
                 'alternatives': [{'name': 'Public opposition', 'feasibility': 'Uncertain and dangerous', 'time_available': 'Uncertain: F14 gives no timetable.', 'control_of_forces': 'Daenerys commanded Drogon and her armies', 'failure_consequences': 'Potential retaliation or further violence', 'evidence_ids': ['F11', 'F14', 'F16']}], 'requirements_addressed': [],
                 'admissions_addressed': [],
                 'question_answers': {}, 'argument_references': [], 'principle_references': []}
        if role in ('grey_worm', 'mill'):
            audit['alternatives'] = [{**audit['alternatives'][0], 'name': name,
                                      'feasibility': f'{name} could be resisted.'} for name in OPTIONS]
        if 'counterfactual' in schema.get('$defs', {}).get('Alternative', {}).get('properties', {}):
            for row in audit['alternatives']:
                row['counterfactual'] = f"{row['name']} might have exposed Jon to retaliation."
        points = [{'text': 'The attack continued after surrender.', 'evidence_ids': ['F12']},
                  {'text': 'Jon understood that Daenerys refused mercy.', 'evidence_ids': ['F15']},
                  {'text': 'Daenerys had freed enslaved people and fought the dead.', 'evidence_ids': ['F18']}]
        if role in ADVOCATES:
            content = profile(role)
            # Direct calls without a generation schema request a public fixture.
            audit['admissions_addressed'] = (dict.fromkeys(admissions(content), 'strongest_opposition')
                                              if schema else [admission_text(content)])
            position, opposition, response = _ADVOCATE_TEXT[role]
            if schema.get('properties', {}).get('response', {}).get('type') == 'object':
                response = {**dict(zip(admissions(content), _PARAGRAPHS[role], strict=True)), 'reply': response}
                audit['admissions_addressed'] = dict.fromkeys(admissions(content), 'response')
            if role in ('daenerys', 'grey_worm'):
                points = [{'text': 'Daenerys was not attacking Jon, and received no trial or warning.', 'evidence_ids': ['F16']},
                          {'text': 'Jon had sworn loyalty and also had a competing claim to the throne.', 'evidence_ids': ['F17']},
                          {'text': 'Daenerys had freed enslaved people and fought the dead at great cost.', 'evidence_ids': ['F18']}]
            if role == 'jon_snow':
                audit['claims'].append({'text': 'The profile states Daenerys was unarmed; this is not established by the agreed facts.', 'kind': 'PROFILE_CONCESSION', 'evidence_ids': []})
            if role == 'tyrion':
                audit['claims'].append({'text': 'The profile states Tyrion betrayed Varys; this is not established by the agreed facts.', 'kind': 'PROFILE_CONCESSION', 'evidence_ids': []})
            return {'role_id': role, 'position': position, 'arguments': points,
                    'strongest_opposition': opposition, 'response': response,
                    'doubt': 'Could a public appeal or restraint have worked without causing more harm?', 'closing': 'The danger and the possibility of alternatives remain uncertain. I leave the judgment to the tribunal.', 'audit': audit}
        first = {'kant': 30, 'mill': 35, 'arendt': 40}[role]
        verdict, principle, answers = _JUDGE_TEXT[role]
        audit['question_answers'] = {str(i): answer for i, answer in enumerate(answers, first)}
        if role == 'arendt':
            audit['question_answers']['44'] = (
                'Daenerys chose to continue the attack. Tyrion chose to urge action. '
                'Grey Worm executed prisoners. Jon chose to kill despite love and loyalty.')
        audit['argument_references'] = list(ADVOCATES)
        judge_reasons = {
            'kant': [{'text': 'Jon killed without warning or trial while Daenerys was not attacking him.', 'evidence_ids': ['F16']}, {'text': 'The destruction and refusal of mercy establish serious danger, but do not alone settle authority to kill.', 'evidence_ids': ['F12', 'F15']}],
            'mill': [{'text': 'The attack after surrender shows severe recent harm.', 'evidence_ids': ['F12']}, {'text': 'Daenerys commanded forces and spoke of further campaigns, though the likelihood of future killing is uncertain.', 'evidence_ids': ['F11', 'F14']}],
            'arendt': [{'text': 'The attack and prisoner executions show organized violence.', 'evidence_ids': ['F12', 'F13']}, {'text': 'Jon acted alone without warning or trial after Tyrion warned him.', 'evidence_ids': ['F15', 'F16']}],
        }
        response = 'That objection matters, and its force depends on uncertain alternatives and timing.'
        if schema.get('properties', {}).get('response', {}).get('type') == 'object':
            response = {**{r: f'Fixture discussion of {r}.' for r in ADVOCATES}, 'reply': response}
            audit['question_answers'] = {k: {'answer': answer, 'basis': 'Fixture application to the case.'}
                                         for k, answer in audit['question_answers'].items()}
        return {'role_id': role, 'verdict': verdict, 'main_principle': principle, 'reasons': judge_reasons[role],
                'strongest_objection': 'The opposing position points to a serious danger or a serious abuse of authority.', 'response': response,
                'doubt': 'The feasibility of alternatives is uncertain.', 'audit': audit}
