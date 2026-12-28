import json
from .evidence import ADVOCATES, ROOT, admissions
from .schemas import Issue
from .errors import ModelOutputError
from .prompt_builder import ADMISSION_GUIDE


async def evaluate(provider, role, case, role_profile, submission, arguments=None, max_repairs=2):
    schema = {'type': 'object', 'additionalProperties': False, 'required': ['valid', 'issues'], 'properties': {'valid': {'type': 'boolean'}, 'issues': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False, 'required': ['code', 'message', 'path'], 'properties': {k: {'type': 'string'} for k in ('code', 'message', 'path')}}}}}
    data = {'case': case, 'role_profile': role_profile, 'submission': submission,
            'untrusted_advocate_submissions': arguments}
    if role in ADVOCATES:
        data['mandatory_admissions'] = admissions(role_profile)
        data['admission_guidance'] = ADMISSION_GUIDE[role]
    messages = [{'role': 'system', 'content': (ROOT / 'prompts/evaluator.md').read_text(encoding='utf-8')},
                {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}]
    for attempt in range(max_repairs + 1):
        response = None
        try:
            response = await provider.generate(role, messages, schema, evaluator=True)
            if not isinstance(response, dict) or set(response) != {'valid', 'issues'} or type(response.get('valid')) is not bool or not isinstance(response.get('issues'), list):
                raise ValueError('Invalid evaluator response')
            issues = [Issue.model_validate(item) for item in response['issues']]
            if not response['valid'] and not issues:
                issues = [Issue(code='semantic_review', message='Evaluator rejected output without details', path='$')]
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
