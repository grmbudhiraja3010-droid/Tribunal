import json
import re
from .evidence import ADVOCATES, ROOT, admissions
from .schemas import Issue
from .errors import ModelOutputError
from .prompt_builder import ADMISSION_GUIDE, guidance

CHECKS = {
    'attribution': 'Check actors, commands, weapons and institutional claims against the precise original facts.',
    'uncertainty': 'Test the strongest forecast and knowledge claim for timing, labels and hindsight.',
    'alternatives': 'Name options actually considered; identify grouped, omitted or unsupported practical analyses.',
    'role': 'Account for EACH admission or assigned question and individual argument, including missing actors.',
}


def review_schema():
    text = {'type': 'string', 'minLength': 1}
    fields = {k: text for k in ('code', 'path', 'excerpt', 'explanation', 'correction')}
    fields.update(requirement={'type': 'string', 'enum': ['ENG-07', *(f'R{i:02}' for i in range(1, 45))]},
                  evidence_ids={'type': 'array', 'items': {'type': 'string', 'enum': [f'F{i}' for i in range(11, 19)]}},
                  severity={'type': 'string', 'enum': ['violation', 'human_review_required']})
    finding = {'type': 'object', 'additionalProperties': False, 'properties': fields, 'required': list(fields)}
    checks = {key: {'type': 'object', 'description': description, 'additionalProperties': False,
                    'properties': {'observation': text, 'status': {'type': 'string', 'enum': [
                        'supported', 'violation', 'human_review_required']}},
                    'required': ['observation', 'status']} for key, description in CHECKS.items()}
    return {'type': 'object', 'additionalProperties': False, 'required': ['checks', 'issues', 'valid'],
            'properties': {'checks': {'type': 'object', 'properties': checks, 'required': list(checks),
                                      'additionalProperties': False},
                           'issues': {'type': 'array', 'items': finding}, 'valid': {'type': 'boolean'}}}


def locate(candidate, path):
    value = candidate
    for key in path.split('.'):
        if isinstance(value, list) and key.isdecimal() and int(key) < len(value):
            value = value[int(key)]
        elif isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return None
    return value


def anchored_issue(item, candidate):
    """Unsupported findings go to a human; never treat them as approval."""
    path = re.sub(r'\[(\d+)\]', r'.\1', item['path'].strip('$/ .').replace('/', '.')).removeprefix('submission.')
    value = locate(candidate, path)
    excerpt = item['excerpt'].strip()
    rendered = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    ambiguous = (item['severity'] == 'human_review_required' or item['code'] == 'human_review_required'
                 or value is None or not excerpt or excerpt not in rendered
                 or not item['explanation'].strip() or not item['correction'].strip())
    code = 'human_review_required' if ambiguous else item['code']
    return Issue(code=code, path=path or '$', message=json.dumps(item, ensure_ascii=False))


async def evaluate(provider, role, case, role_profile, submission, arguments=None, max_repairs=2):
    schema = review_schema()
    data = {'case': case, 'role_profile': role_profile, 'submission': submission,
            'untrusted_advocate_submissions': arguments, **guidance(role, case)}
    if role in ADVOCATES:
        data['mandatory_admissions'] = admissions(role_profile)
        data['admission_guidance'] = ADMISSION_GUIDE[role]
    messages = [{'role': 'system', 'content': (ROOT / 'prompts/evaluator.md').read_text(encoding='utf-8')},
                {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}]
    for attempt in range(max_repairs + 1):
        response = None
        try:
            response = await provider.generate(role, messages, schema, evaluator=True)
            if (not isinstance(response, dict) or set(response) not in ({'valid', 'issues'}, {'valid', 'issues', 'checks'})
                    or type(response.get('valid')) is not bool or not isinstance(response.get('issues'), list)):
                raise ValueError('Invalid evaluator response')
            # OpenRouter validates the full schema. Existing injected test
            # providers can also return the internal three-field Issue shape.
            issues = [anchored_issue(item, submission) if isinstance(item, dict) and 'severity' in item
                      else Issue.model_validate(item) for item in response['issues']]
            if 'checks' in response:
                checks = response['checks']
                if set(checks) != set(CHECKS) or any(not c['observation'].strip() for c in checks.values()):
                    raise ValueError('Missing assessment')
                statuses = {c['status'] for c in checks.values()}
                if 'human_review_required' in statuses:
                    return issues + [Issue(code='human_review_required', path='$',
                                           message='Reviewer identified unresolved support in its checks.')]
                if response['valid'] != (statuses == {'supported'}):
                    raise ValueError('Contradictory assessment')
            if not response['valid'] and not issues:
                issues = [Issue(code='human_review_required', message='Evaluator rejected output without details', path='$')]
            if response['valid'] and issues:
                raise ValueError('Evaluator returned contradictory verdict and issues')
            return issues
        except ValueError as exc:
            if attempt == max_repairs:
                raise ModelOutputError('Evaluator returned invalid output after bounded repairs') from exc
            previous = getattr(exc, 'raw_output', None)
            if previous is None and response is not None:
                previous = json.dumps(response, ensure_ascii=False)
            if previous is not None:
                messages.append({'role': 'assistant', 'content': previous})
            messages.append({'role': 'user', 'content': 'Your own previous evaluator output was invalid. Return only valid JSON matching the evaluator schema, with consistent valid and issues fields.'})
    raise ModelOutputError('Evaluator output unavailable')
