import json
from .evidence import ADVOCATES, JUDGES, ROOT, admissions, profile
from .schemas import Advocate, Judge


ADMISSION_FIELDS = ('position', 'arguments.0', 'arguments.1', 'arguments.2',
                    'strongest_opposition', 'response', 'doubt', 'closing')


def generation_schema(role, role_profile):
    """Close dynamic objects for strict JSON providers, scoped to this role."""
    schema = (Advocate if role in ADVOCATES else Judge).model_json_schema()
    schema['properties']['role_id']['enum'] = [role]
    fields = schema['$defs']['SubmissionAudit']['properties']
    questions = {}
    if role in ADVOCATES:
        clauses = admissions(role_profile)
        fields['admissions_addressed'] = {
            'type': 'object', 'additionalProperties': False,
            'properties': {key: {'type': 'string', 'enum': list(ADMISSION_FIELDS)}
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
    return [{'role': 'system', 'content': common + '\n' + task},
            {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}]
