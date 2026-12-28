"""Build scoped requests from diagnostic data, without writing any role prose."""
import json
import re

from .evaluator import locate


def repair_plan(role, previous, issues, schema, case):
    fields = schema['properties']
    targets = set()
    findings = []
    facts = {fact['evidence_id']: fact['original_text'] for fact in case['facts']}
    for issue in issues:
        path = issue.path.replace('points.', 'arguments.' if 'arguments' in fields else 'reasons.')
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
        if issue.code == 'missing_prisoner_admission':
            ids.add('F13')
        if issue.code == 'weapon_attribution':
            ids.add('F16')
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
    patch = {**schema, 'properties': {key: fields[key] for key in selected}, 'required': selected}
    plan['replace_only'] = selected
    return patch, plan
