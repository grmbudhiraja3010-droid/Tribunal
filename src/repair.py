"""Build scoped requests from diagnostic data, without writing any role prose."""
import json
import re
from copy import deepcopy

from .evaluator import locate


def repair_path(previous, path, message):
    """Translate public findings back to the corresponding generation fields."""
    path = path.replace('points.', 'arguments.' if 'arguments' in previous else 'reasons.')
    if path == 'response' and isinstance(previous.get('response'), dict):
        try:
            detail = json.loads(message)
        except ValueError:
            detail = {}
        quote = detail.get('excerpt') if isinstance(detail, dict) else None
        matches = [k for k, v in previous['response'].items() if quote and quote in v]
        if len(matches) == 1:
            return 'response.' + matches[0]
    # Public counterfactual claims are appended when alternatives are rendered.
    match = re.fullmatch(r'audit\.claims\.(\d+)(?:\.(text|evidence_ids(?:\.\d+)?))?', path)
    if match:
        index = int(match[1]) - len(previous['audit']['claims'])
        if 0 <= index < len(previous['audit']['alternatives']):
            field = match[2] if match[2] and match[2] != 'text' else 'counterfactual'
            return f'audit.alternatives.{index}.{field}'
    return path


def reconstruct(previous, patch, targets=None):
    """Preserve legacy merges; for scoped repairs apply only the diagnosed paths."""
    if targets is not None:
        result = deepcopy(previous)
        for path in targets:
            keys = path.split('.')
            dest, source = result, patch
            for i, key in enumerate(keys):
                if isinstance(dest, list):
                    if not key.isdecimal() or not isinstance(source, list) or len(dest) != len(source):
                        raise ValueError('Array shape changed in scoped repair')
                    key = int(key)
                    if key >= len(dest):
                        raise ValueError('Unknown array item in repair')
                    if keys[i-1] == 'alternatives' and dest[key]['name'] != source[key]['name']:
                        raise ValueError('Alternative moved in scoped repair')
                elif not isinstance(dest, dict) or key not in dest or not isinstance(source, dict) or key not in source:
                    raise ValueError('Unknown or missing repair field')
                if i == len(keys) - 1:
                    dest[key] = source[key]
                else:
                    dest, source = dest[key], source[key]
        return result
    if not isinstance(patch, dict):
        return patch
    if not isinstance(previous, dict) or not patch.keys() <= previous.keys():
        raise ValueError('Unexpected field in repair')
    return {**previous, **{key: reconstruct(previous[key], value) for key, value in patch.items()}}


def subset(schema, names):
    fields = {key: field for key, field in schema['properties'].items() if key in names}
    return {**schema, 'properties': fields, 'required': list(fields)}


def repair_plan(role, previous, issues, schema, case):
    fields = schema['properties']
    targets = set()
    findings = []
    facts = {fact['evidence_id']: fact['original_text'] for fact in case['facts']}
    for issue in issues:
        path = repair_path(previous, issue.path, issue.message)
        root = path.split('.')[0]
        if root in fields:
            targets.add(root)
        else:
            targets.update(fields)
        try:
            detail = json.loads(issue.message)
        except ValueError:
            detail = {}
        if not isinstance(detail, dict):
            detail = {}
        value = locate(previous, path)
        requirement = {
            'position': 'R01', 'arguments': 'R02', 'strongest_opposition': 'R03',
            'doubt': 'R04' if 'arguments' in fields else 'R10', 'closing': 'R05',
            'reasons': 'R08', 'main_principle': 'R07', 'strongest_objection': 'R09',
        }.get(root, 'ENG-07')
        if path.startswith('audit.question_answers.'):
            requirement = 'R' + path.split('.')[2].lstrip('Q')
        if 'alternatives' in path:
            requirement = 'R27'
        excerpt = detail.get('excerpt') or (value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))[:320]
        ids = set(detail.get('evidence_ids', [])) | set(re.findall(r'\bF1[1-8]\b', excerpt))
        if requirement == 'R27':
            ids.add('F11')
        if issue.code in ('missing_prisoner_admission', 'missing_soldier'):
            ids.add('F13')
        if issue.code == 'weapon_attribution':
            ids.add('F16')
        if issue.code == 'speech_access':
            ids.update(('F13', 'F14'))
            requirement = 'R14'
        if issue.code == 'unsupported_dialogue':
            ids.add('F15')
            requirement = 'R15'
        if issue.code == 'competing_claim':
            ids.add('F17')
            requirement = 'R17'
        if issue.code == 'invented_guard':
            ids.add('F16')
            requirement = 'R29'
        if issue.code in ('institution_claim', 'invented_protocol', 'universal_silence', 'mind_reading',
                          'hindsight', 'absolute_outcome', 'responsibility', 'uncited_option'):
            requirement, sources = {
                'institution_claim': ('R21', ['F12', 'F16']),
                'invented_protocol': ('R29', ['F13']),
                'universal_silence': ('R42', ['F12', 'F16']),
                'mind_reading': ('R43', ['F15']),
                'hindsight': ('R25', ['F16']),
                'absolute_outcome': ('R27', ['F11', 'F14']),
                'responsibility': ('R44', ['F11', 'F13', 'F15', 'F16', 'F17']),
                'uncited_option': ('R27', ['F11']),
            }[issue.code]
            ids.update(sources)
        if issue.code == 'forecast_certainty':
            ids.update(('F12', 'F14'))
            requirement = 'R26'
        if issue.code == 'invalid_citation':
            requirement = 'R29'
            if isinstance(value, str):
                match = re.search(r'\bF\d+\b', issue.message)
                if match and (offset := value.upper().find(match.group())) >= 0:
                    excerpt = value[max(0, offset - 100):offset + 100]
        findings.append({'code': issue.code, 'path': path, 'requirement': detail.get('requirement', requirement),
                         'excerpt': excerpt, 'facts': {i: facts[i] for i in sorted(ids & facts.keys())},
                         'explanation': detail.get('explanation', issue.message),
                         'correction': detail.get('correction', issue.message)})
    # Include linked claims for consistency. A patch never changes role,
    # verdict or unrelated arguments unless that field was itself challenged.
    targets.add('audit')
    selected = [key for key in fields if key in targets]
    plan = {'role': role, 'findings': findings, 'preserve': [key for key in fields if key not in targets]}
    if len(selected) == len(fields):
        return schema, plan
    patch = subset(schema, selected)
    paths = [f['path'].split('.') for f in findings]
    # A question correction used to regenerate the entire audit, including
    # unrelated answers. Request the affected numbered pairs together.
    if all(len(p) >= 2 and p[0] == 'audit' for p in paths):
        audit = schema['$defs']['SubmissionAudit']
        changes = {p[1] for p in paths}
        if changes <= audit['properties'].keys():
            narrowed = subset(audit, changes)
            if 'question_answers' in changes:
                questions = audit['properties']['question_answers']
                numbers = {p[2] if len(p) > 2 else '' for p in paths if p[1] == 'question_answers'}
                if numbers <= questions['properties'].keys():
                    narrowed['properties']['question_answers'] = subset(questions, numbers)
            patch['$defs'] = {**schema['$defs'], 'SubmissionAudit': narrowed}
    if 'response' in selected and all(len(p) > 1 for p in paths if p[0] == 'response'):
        names = {p[1] for p in paths if p[0] == 'response'}
        if names and names <= fields['response']['properties'].keys():
            patch['properties']['response'] = subset(fields['response'], names)
    plan['target_paths'] = [f['path'] for f in findings]
    plan['replace_only'] = selected
    return patch, plan
