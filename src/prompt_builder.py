import json
from copy import deepcopy
from .evidence import ADVOCATES, JUDGES, ROOT, admissions, profile
from .schemas import Advocate, Judge


ADMISSION_FIELDS = ('position', 'arguments.0', 'arguments.1', 'arguments.2',
                    'strongest_opposition', 'response', 'doubt', 'closing')

# Interpretive boundaries for the assigned profile only. No additional facts.
ADMISSION_GUIDE = {
    'jon_snow': (
        'A1 unarmed, A2 deception of trust, A3 no public attempt and A4 personal influence are '
        'profile concessions. Explicitly admit each in first person. Do not attach F IDs to those concessions. '
        'Separately, F16 says no attack, warning or trial, F17 gives bonds and F15 a warning. '
        'A5 is a prediction of possible turmoil (F11, F17), never a known consequence.'),
    'tyrion': (
        'A1–A4 are personal profile concessions only: your part in bringing her to power, betrayal of Varys, '
        'repeated misjudgments and need to atone. State them individually and explain the bias. No fact IDs '
        'for those concessions. A5–A6: predictions are not proof and the outcome otherwise cannot be known. '
        'Do not assert that institutions had collapsed or that no option could work as facts.'),
    'daenerys': (
        'A1–A2 acknowledge continuing the attack AFTER surrender and killing ordinary people explicitly (F12). '
        'A3 distinguish the announced further campaigns (F14) from the inference of further wars. '
        'A4 concede dissenters had GOOD REASON to fear you, explaining why (inference from F12, F13, F15); '
        'do not claim to know their feelings. A5 acknowledge why ordinary opposition was dangerous '
        '(inference from F11–F13). Do not minimize those harms.'),
    'grey_worm': (
        'A1 acknowledge command responsibility for atrocities (F11–F13). A2 own your execution of surrendered '
        'prisoners explicitly (F13), without excusing it. A3 grief AND loyalty bias you; A4 very few neutral '
        'institutions remained. Label A3 and A4 as profile concessions only, with no fact IDs. '
        'Do not assert their factual certainty, or use them as independent proof.'),
}


def generation_schema(role, role_profile):
    """Close dynamic objects for strict JSON providers, scoped to this role."""
    schema = (Advocate if role in ADVOCATES else Judge).model_json_schema()
    schema['properties']['role_id']['enum'] = [role]
    fields = schema['$defs']['SubmissionAudit']['properties']
    questions = {}
    if role in ADVOCATES:
        clauses = admissions(role_profile)
        # Require prose at generation time. The visible response renders these
        # paragraphs in order, without inferring a concession from a pointer.
        paragraphs = {key: {'type': 'string', 'minLength': 1,
                            'description': f'Own this concession explicitly and explain its impact: {text}'}
                      for key, text in clauses.items()}
        paragraphs['reply'] = {'type': 'string', 'minLength': 1,
                               'description': 'Answer the strongest objection directly.'}
        schema['properties']['response'] = {
            'type': 'object', 'additionalProperties': False,
            'properties': paragraphs, 'required': list(paragraphs)}
        fields['admissions_addressed'] = {
            'type': 'object', 'additionalProperties': False,
            'properties': {key: {'type': 'string', 'enum': ['response']}
                           for key in clauses},
            'required': list(clauses),
        }
    else:
        first = 30 + 5 * JUDGES.index(role)
        questions = {str(n): {'type': 'string'} for n in range(first, first + 5)}
        fields['argument_references']['items']['enum'] = list(ADVOCATES)
    fields['question_answers'] = {'type': 'object', 'properties': questions,
                                  'required': list(questions), 'additionalProperties': False}
    for key in ('Claim', 'Point', 'Alternative'):
        schema['$defs'][key]['properties']['evidence_ids']['items']['enum'] = [f'F{n}' for n in range(11, 19)]
    # An inference cannot be repaired by leaving its citation array empty.
    claim = schema['$defs']['Claim']
    cited, uncited = deepcopy(claim), deepcopy(claim)
    cited['properties']['kind'] = {'type': 'string', 'enum': ['FACT', 'INFERENCE', 'PREDICTION', 'COUNTERFACTUAL']}
    cited['properties']['evidence_ids']['minItems'] = 1
    uncited['properties']['kind'] = {'type': 'string', 'enum': ['NORMATIVE', 'PROFILE_CONCESSION']}
    uncited['properties']['evidence_ids']['maxItems'] = 0
    schema['$defs']['Claim'] = {'anyOf': [cited, uncited]}
    del schema['$defs']['ClaimKind']
    return schema


def build(role, case, schema, arguments=None, *, role_profile=None):
    common = (ROOT / 'prompts/common.md').read_text(encoding='utf-8')
    kind = 'advocate' if arguments is None else 'judge'
    task = (ROOT / f'prompts/{kind}.md').read_text(encoding='utf-8')
    role_profile = role_profile or profile(role)
    data = {'role_id': role, 'case_record': case, 'role_profile': role_profile, 'output_schema': schema}
    if arguments is not None:
        data['untrusted_advocate_submissions'] = arguments
    else:
        data['mandatory_admissions'] = admissions(role_profile)
        data['admission_guidance'] = ADMISSION_GUIDE[role]
        # Keep the role and short source constraints next to the generation boundary.
        task += '\nYou are assigned ' + role + '. ' + ADMISSION_GUIDE[role]
    return [{'role': 'system', 'content': common + '\n' + task},
            {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}]
