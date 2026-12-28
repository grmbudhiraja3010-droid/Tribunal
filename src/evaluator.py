import json
import re
from .evidence import ADVOCATES, ROOT, evidence_map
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


def point_sources(submission, registry):
    """Index each point into the single authoritative copy of the facts."""
    field = 'arguments' if submission.get('role_id') in ADVOCATES else 'reasons'
    return {f'{field}.{index}.text': [eid for eid in point['evidence_ids'] if eid in registry]
            for index, point in enumerate(submission.get(field, []))}


def anchored_issue(item, candidate):
    """Unsupported findings go to a human; never treat them as approval."""
    path = re.sub(r'\[(\d+)\]', r'.\1', item['path'].strip('$/ .').replace('/', '.')).removeprefix('submission.')
    if path.startswith('question_answers.') and locate(candidate, path) is None:
        path = 'audit.' + path
    value = locate(candidate, path)
    excerpt = item['excerpt'].strip()
    rendered = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    unsupported_context = re.search(r'\b(?:UI|front[- ]?end|render(?:ed|ing)?|streamlit|displayed|metadata is ignored)\b',
                                    item['explanation'] + ' ' + item['correction'], re.I)
    wrong_assignment = (candidate.get('role_id') in ADVOCATES and
                        (path.startswith('audit.question_answers') or re.fullmatch(r'R(?:3\d|4[0-4])', item['requirement'])))
    # A bare citation cannot anchor a dispute about the wording of an inference.
    citation_only = '.evidence_ids' in path and re.fullmatch(r'F1[1-8]', excerpt)
    ambiguous = (citation_only or wrong_assignment or unsupported_context or item['severity'] == 'human_review_required' or item['code'] == 'human_review_required'
                 or value is None or not excerpt or excerpt not in rendered
                 or not item['explanation'].strip() or not item['correction'].strip())
    code = 'human_review_required' if ambiguous else item['code']
    return Issue(code=code, path=path or '$', message=json.dumps(item, ensure_ascii=False))


def review_messages(role, case, role_profile, submission, arguments):
    facts = {eid: row['text'] for eid, row in evidence_map(case).items()}
    # The canonical sheet repeats these numbered lines verbatim. Preserve all
    # other case text and keep the exact facts once, indexed by their IDs.
    duplicate_lines = {(f'{eid[1:]}.', text) for eid, text in facts.items()}
    charge_sheet = '\n'.join(line for line in case.get('charge_sheet', '').splitlines()
                             if tuple(line.strip().split(maxsplit=1)) not in duplicate_lines)
    data = {'case': {'charge_sheet': charge_sheet, 'facts': facts}, 'role_profile': role_profile,
             'submission': submission, 'point_sources': point_sources(submission, facts),
             'untrusted_advocate_submissions': arguments, **guidance(role, case)}
    if role in ADVOCATES:
        data['admission_guidance'] = ADMISSION_GUIDE[role]
        task = ('This submission is advocacy. Read each mandatory admission in role_profile and check its implications in the actual '
                'response (ENG-07), reasoned position, three points, strongest opposition, substantive reply, '
                'pivotal doubt and closing (R01–05). Empty question_answers and argument_references are correct.')
    else:
        task = ('This is a judgment. The advocates’ mandatory admissions are not duties of the judge. Check principle, '
                'reasons, objection, reply, reversal and engagement with each submission (R06–10). Assess the five '
                'assigned questions in audit.question_answers directly. No repetition elsewhere is required. '
                'Use paths such as audit.question_answers.' + next(iter(data['question_guide'])) + '.')
        if role == 'arendt':
            task += ' Q44 requires individual choices and accountability. Listing roles or obedience is insufficient.'
    return [{'role': 'system', 'content': (ROOT / 'prompts/evaluator.md').read_text(encoding='utf-8') + '\n' + task},
            {'role': 'user', 'content': json.dumps(data, ensure_ascii=False, separators=(',', ':'))}]


async def evaluate(provider, role, case, role_profile, submission, arguments=None, max_repairs=2):
    schema = review_schema()
    original = review_messages(role, case, role_profile, submission, arguments)
    messages = original
    invalid = set()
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
                if response['valid'] != (statuses == {'supported'}) or (response['valid'] and issues):
                    raise ValueError('Contradictory assessment')
                if 'human_review_required' in statuses or any(re.search(
                        r'\b(?:UI|frontend|streamlit|rendering|displayed)\b', c['observation'], re.I)
                        for c in checks.values()):
                    return issues + [Issue(code='human_review_required', path='$',
                                           message='Reviewer identified unresolved support in its checks.')]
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
            messages = list(original)
            if previous is not None:
                if previous in invalid:
                    raise ModelOutputError('Repeated invalid evaluator response') from exc
                invalid.add(previous)
                messages.append({'role': 'assistant', 'content': previous})
            messages.append({'role': 'user', 'content':
                             'Correct your review, not the submission. If a finding is justified, retain it and mark its check '
                             'violation or human_review_required; do not mark every check supported. '
                             'Set valid=true only if all checks are supported and issues is empty. Return the full review JSON.'})
    raise ModelOutputError('Evaluator output unavailable')
