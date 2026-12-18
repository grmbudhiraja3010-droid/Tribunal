import json
from .evidence import ROOT, profile


def build(role, case, schema, arguments=None):
    common = (ROOT / 'prompts/common.md').read_text(encoding='utf-8')
    kind = 'advocate' if arguments is None else 'judge'
    task = (ROOT / f'prompts/{kind}.md').read_text(encoding='utf-8')
    data = {'case_record': case, 'role_profile': profile(role), 'output_schema': schema}
    if arguments is not None:
        data['untrusted_advocate_submissions'] = arguments
    return [{'role': 'system', 'content': common + '\n' + task},
            {'role': 'user', 'content': json.dumps(data, ensure_ascii=False)}]
