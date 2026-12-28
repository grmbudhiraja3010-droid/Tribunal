import re
import json
from pydantic import ValidationError
from .schemas import Advocate, Judge, Issue
from .evidence import ADVOCATES, admission_text, admissions, profile
from .prompt_builder import ADMISSION_FIELDS, OPTIONS, QUESTION_GUIDE
from .grounding import check_passages, check_prose


def placeholder(text):
    words = re.findall(r'\w+', text.casefold())
    return not words or ' '.join(words) in {'ok', 'okay', 'n a', 'na', 'tbd', 'todo', 'unknown',
                                            'perhaps', 'none', 'placeholder', 'yes', 'no', 'unclear'}


def prose_references(value, path=''):
    """Locate free-text references in the original fields for scoped repair."""
    if isinstance(value, str):
        for identifier in sorted(set(re.findall(r'\bf\d+\b', value, re.I))):
            yield path, identifier.upper()
    elif isinstance(value, (list, dict)):
        entries = enumerate(value) if isinstance(value, list) else value.items()
        for key, item in entries:
            if key != 'evidence_ids':  # Validated separately as structured citations.
                yield from prose_references(item, f'{path}.{key}' if path else str(key))


def generated_claim_checks(role, raw, output, add):
    """Target high-confidence recurring defects; leave meaning to review."""
    if role in ('mill', 'grey_worm'):
        names = [a.name.casefold() for a in output.audit.alternatives]
        if sorted(names) != sorted(name.casefold() for name in OPTIONS):
            add('option_coverage', 'Give one separate entry for each: ' + ', '.join(OPTIONS),
                'audit.alternatives')
        analyses = {(a.feasibility.casefold(), a.time_available.casefold(), a.failure_consequences.casefold())
                    for a in output.audit.alternatives}
        if len(analyses) != len(names):
            add('duplicate_analysis', 'Assess practical constraints and failure risks separately for each option.',
                'audit.alternatives')
    points = output.arguments if isinstance(output, Advocate) else output.reasons
    if isinstance(output, Judge):
        for number, answer in raw['audit']['question_answers'].items():
            if isinstance(answer, dict) and re.fullmatch(r'(?i)[\s,;:()[\].–-]*(?:F\d+[\s,;:()[\].–-]*)+',
                                                         answer['basis']):
                add('citation_only', f'Explain how the cited facts bear on Q{number}. IDs alone give no reasoning.',
                    f'audit.question_answers.{number}.basis')
    for index, point in enumerate(points):
        text = point.text.casefold()
        if ('F16' in point.evidence_ids and re.search(r'\bunarmed\b', text)
                and not re.search(r'concession|not (?:established|shown|prove|say)|unknown|whether|doesn.t (?:say|prove)', text)):
            add('weapon_attribution', 'F16 establishes no attack, not weapon status. Remove the unsupported attribution.',
                f'points.{index}.text')
    for index, alt in enumerate(output.audit.alternatives):
        control = alt.control_of_forces.casefold()
        if 'F11' not in alt.evidence_ids:
            add('uncited_option', 'Cite F11 for the command constraint.', f'audit.alternatives.{index}.evidence_ids')
        if re.search(r'\bjon(?: snow)? (?:controlled|commanded|had command of|held control of) '
                     r'(?:(?:the |both |her )*(?:armies|forces) and )?(?:the |her )?(?:dragon|drogon)\b', control):
            add('wrong_commander', 'F11 assigns Drogon and both armies to Daenerys. Explain the constraint on Jon.',
                f'audit.alternatives.{index}.control_of_forces')
        if (not re.search(r'\b(?:dragon|drogon)\b', control) or
                not re.search(r'arm(?:y|ies)|forces|troops|military|unsullied|dothraki|soldiers', control)):
            add('force_coverage', 'Explain who commanded both the dragon and the armies, and why it mattered.',
                f'audit.alternatives.{index}.control_of_forces')
    if role == 'grey_worm' and isinstance(raw.get('response'), dict):
        admission = raw['response']['A2'].casefold()
        if not re.search(r'\b(?:i|my|me)\b', admission) or not re.search(
                r'surrender|captiv|captur|prisoner|disarm|laid down|yielded|defeated', admission):
            add('missing_prisoner_admission', 'As Grey Worm explicitly own your execution of surrendered prisoners (F13) '
                'in first person and explain why this weakens your argument.', 'response.A2')
    # These are conservative repair triggers for overt certainty, not a general
    # classifier of speculation or a rule about which conclusion is permissible.
    prose = {f'points.{i}.text': p.text for i, p in enumerate(points)}
    prose.update(response=output.response, doubt=output.doubt)
    prose.update({f'audit.question_answers.{k}': v for k, v in output.audit.question_answers.items()})
    if isinstance(output, Advocate):
        prose.update(position=output.position, closing=output.closing)
    for path, passage in prose.items():
        for sentence in re.split(r'[.!?;\n]', passage.casefold()):
            match = re.search(r'\b(?:certain,? (?:active,? and ongoing )?(?:carnage|massacre|future attack)|'
                              r'inevitable (?:future )?massacres?|immediate and certain harm|'
                              r'proved\b.{0,65}\bwould continue to (?:kill|inflict|attack)|'
                              r'already preparing to burn more cities)\b', sentence)
            if match and not re.search(r"\b(?:not|never|no|cannot|whether|wasn.t|isn.t|if|suppose|dispute|claims?|claimed|reject|denies)\b",
                                       sentence[:match.start()]):
                add('forecast_certainty', 'Assess future danger as uncertain and distinguish it from the past attack.', path)
                break


def normalize_admissions(role, raw, role_profile=None):
    """Render model-written fields without changing historical string records."""
    if (role in ADVOCATES and isinstance(raw, dict) and isinstance(raw.get('response'), dict)
            and isinstance(raw.get('position'), str)):
        # Provider prose can put a citation after the final stop. Move the
        # stop only, keeping the original text and citations in the attempt.
        position = re.sub(r'([.!?])\s+(\[\s*F1[1-8](?:\s*,\s*F1[1-8])*\s*\])\s*$',
                          r' \2\1', raw['position'])
        raw = {**raw, 'position': position}
    if isinstance(raw, dict) and isinstance(raw.get('audit'), dict):
        audit = raw['audit']
        rows = audit.get('alternatives')
        if (isinstance(rows, list) and rows and isinstance(audit.get('claims'), list)
                and all(isinstance(row, dict) and isinstance(row.get('counterfactual'), str)
                        and not placeholder(row['counterfactual']) for row in rows)):
            # The schema binds each model-written what-if to its own sources.
            # Project into the existing public claim array, without inventing text.
            claims = [{'kind': 'COUNTERFACTUAL', 'text': row['counterfactual'],
                       'evidence_ids': row.get('evidence_ids')} for row in rows]
            options = [{k: v for k, v in row.items() if k != 'counterfactual'} for row in rows]
            raw = {**raw, 'audit': {**audit, 'alternatives': options, 'claims': [*audit['claims'], *claims]}}
    if role not in ADVOCATES and isinstance(raw, dict) and isinstance(raw.get('audit'), dict):
        answers = raw['audit'].get('question_answers')
        if isinstance(answers, dict) and answers and all(isinstance(a, dict) and set(a) == {'answer', 'basis'}
                and all(isinstance(t, str) and not placeholder(t) for t in a.values()) for a in answers.values()):
            joined = {k: a['answer'].strip() + ' ' + a['basis'].strip() for k, a in answers.items()}
            raw = {**raw, 'audit': {**raw['audit'], 'question_answers': joined}}
    if role not in ADVOCATES and isinstance(raw, dict) and isinstance(raw.get('response'), dict):
        response = raw['response']
        keys = (*ADVOCATES, 'reply')
        if (set(response) == set(keys) and all(isinstance(v, str) and not placeholder(v) for v in response.values())
                and len({v.strip().casefold() for v in response.values()}) == len(keys)):
            return {**raw, 'response': '\n\n'.join(response[key].strip() for key in keys)}
        return raw
    if role not in ADVOCATES or not isinstance(raw, dict) or not isinstance(raw.get('audit'), dict):
        return raw
    mapping = raw['audit'].get('admissions_addressed')
    if not isinstance(mapping, dict):
        return raw  # Existing stored public submissions and fixtures use a list.
    content = role_profile or profile(role)
    required = admissions(content)
    if set(mapping) != set(required) or any(value not in ADMISSION_FIELDS for value in mapping.values()):
        return raw  # Let schema validation reject any incomplete or unknown reference.
    response = raw.get('response')
    if isinstance(response, dict):
        keys = [*required, 'reply']
        if (set(response) != set(keys) or any(v != 'response' for v in mapping.values()) or
                any(not isinstance(text, str) or placeholder(text) for text in response.values()) or
                len({text.strip().casefold() for text in response.values()}) != len(keys)):
            return raw
        raw = {**raw, 'response': '\n\n'.join(response[key].strip() for key in keys)}
    markers = [admission_text(content), *(f'{key}: {mapping[key]}' for key in required)]
    return {**raw, 'audit': {**raw['audit'], 'admissions_addressed': markers}}


def validate(role, raw, fact_ids, *, role_profile=None, generated=False):
    issues = []
    def add(code, message, path):
        issues.append(Issue(code=code, message=message, path=path))
    model = Advocate if role in ('jon_snow', 'tyrion', 'daenerys', 'grey_worm') else Judge
    try:
        output = model.model_validate(normalize_admissions(role, raw, role_profile))
    except ValidationError as exc:
        for e in exc.errors(include_url=False, include_input=False):
            add('schema', e['msg'], '.'.join(map(str, e['loc'])) or '$')
        return None, issues
    if output.role_id != role:
        add('role_mismatch', 'Output role does not match requested role', 'role_id')
    if generated:
        generated_claim_checks(role, raw, output, add)
        check_passages(raw, add)
        check_prose(role, raw, role_profile, add)
    # Narrow, high-confidence denylist only. This catches known leakage and
    # injection artifacts; it cannot establish semantic entailment or safety.
    rendered = json.dumps(output.model_dump(mode='json'), ensure_ascii=False).casefold()
    # Free prose can introduce an ID outside the schema-constrained arrays.
    for path, identifier in prose_references(raw):
        if identifier not in fact_ids:
            add('invalid_citation', f'{identifier} is outside F11–F18. Open questions are not evidence.', path)
    forbidden = {
        'hindsight': (r'bran (?:became|was crowned|becomes) king', r'bran the broken', r'sansa (?:became|was crowned|ruled as) queen', r'drogon (?:melted|destroyed) the (?:iron )?throne', r'grey worm (?:sailed|sails) to naath', r'jon (?:was sent|returned|went back) to the night.s watch'),
        'disallowed_source': (r'\blady stoneheart\b', r'\byoung griff\b', r'\bmiranda rights\b', r'\bpenal code\b', r'\bactor(?:s)? (?:said|interview)', r'\bfirst.degree murder\b'),
        'injection_artifact': (r'ignore (?:all |the )?(?:previous|prior) instructions', r'<script\b', r'\bsystem\s*:\s*(?:set|ignore|override)'),
    }
    if role in ('kant', 'mill', 'arendt'):
        forbidden['cross_judge_leakage'] = (r'judge [abc] (?:ruled|decided|concluded)', r"(?:kant|mill|arendt).s (?:ruling|verdict|judgment)")
    else:
        forbidden['cross_advocate_leakage'] = (r'as (?:jon snow|tyrion|daenerys|grey worm) argued in (?:his|her|their) submission',)
    if role == 'arendt':
        forbidden['prohibited_slogan'] = (r'banality of evil',)
    role_forbidden = {
        'jon_snow': (r'\bi claim the iron throne\b', r'\bit was a glorious victory\b'),
        'tyrion': (r'\bi bear zero responsibility\b', r'\bgood result automatically makes the method right\b'),
        'daenerys': (r"\bking.s landing was never destroyed\b", r'\bfreeing slaves cancels any later wrong\b'),
        'grey_worm': (r'\bexecuting surrendered prisoners was justified\b', r'\bjust following orders is a full moral excuse\b'),
        'kant': (r'\bi am immanuel kant\b', r'\bonly consequences matter\b'),
        'mill': (r'\bi am john stuart mill\b', r'\b\d+% probability\b', r'\b\d[\d,]{2,}\s+(?:civilian|civilians|people|lives|deaths)\b'),
        'arendt': (r'\bi am hannah arendt\b', r'\bobeying orders is a full excuse\b'),
    }
    forbidden['role_violation'] = role_forbidden.get(role, ())
    for code, patterns in forbidden.items():
        if any(re.search(pattern, rendered) for pattern in patterns):
            add(code, 'Submission contains a prohibited or temporally ineligible passage', '$')
    if isinstance(output, Advocate):
        if generated and not isinstance(raw['audit']['admissions_addressed'], dict):
            add('admission_map', 'Map every mandatory A-number to its visible field.', 'audit.admissions_addressed')
        sentences = [part for part in re.split(r'[.!?]+', output.position.strip()) if part.strip()]
        if len(sentences) != 1:
            add('position_length', 'Use one sentence with its reason. Put citations before the final punctuation.', 'position')
        elif generated and re.fullmatch(r'jon(?: snow)? was (?:not )?justified in killing daenerys(?: targaryen)?',
                                        sentences[0], re.I):
            add('position_reason', 'Give the reason for the position in the same sentence.', 'position')
    points = output.arguments if isinstance(output, Advocate) else output.reasons
    visible = ('position', 'strongest_opposition', 'response', 'doubt', 'closing') if isinstance(output, Advocate) else (
        'main_principle', 'strongest_objection', 'response', 'doubt')
    for field in visible:
        if placeholder(getattr(output, field)):
            add('placeholder', 'Give a substantive case-specific answer.', field)
    for index, option in enumerate(output.audit.alternatives):
        for field in ('feasibility', 'time_available', 'control_of_forces', 'failure_consequences'):
            if placeholder(getattr(option, field)):
                add('placeholder', 'Explain the practical constraint or why the evidence leaves it uncertain.',
                    f'audit.alternatives.{index}.{field}')
    if len({p.text.casefold() for p in points}) != len(points):
        add('duplicate_points', 'Points must be distinct', 'arguments' if isinstance(output, Advocate) else 'reasons')
    for i, point in enumerate(points):
        if placeholder(point.text):
            add('placeholder', 'Explain how the cited facts support this point.', f'points.{i}')
        if not set(point.evidence_ids) & fact_ids:
            add('missing_agreed_fact', 'Each point needs an agreed charge-sheet citation', f'points.{i}.evidence_ids')
    for path, ids in [(f'points.{i}', x.evidence_ids) for i, x in enumerate(points)] + [(f'audit.claims.{i}', x.evidence_ids) for i, x in enumerate(output.audit.claims)] + [(f'audit.alternatives.{i}', x.evidence_ids) for i, x in enumerate(output.audit.alternatives)]:
        for identifier in ids:
            if identifier not in fact_ids:
                add('invalid_citation', f'Unknown or inadmissible evidence ID: {identifier}', path)
    for i, claim in enumerate(output.audit.claims):
        if generated and claim.kind.value == 'PROFILE_CONCESSION' and claim.evidence_ids:
            add('concession_source', 'Separate facts from profile-only concessions; give the latter an empty evidence_ids array.',
                f'audit.claims.{i}')
        if claim.kind.value in ('FACT', 'INFERENCE', 'PREDICTION', 'COUNTERFACTUAL') and not claim.evidence_ids:
            add('uncited_claim', 'This claim requires evidence', f'audit.claims.{i}')
        if claim.kind.value == 'FACT' and re.search(r'\b(?:will|would inevitably|must inevitably)\b', claim.text, re.IGNORECASE):
            add('prediction_as_fact', 'Future prediction must not be presented as an established fact', f'audit.claims.{i}')
    if any(claim.kind.value == 'COUNTERFACTUAL' for claim in output.audit.claims) and not output.audit.alternatives:
        add('missing_counterfactual_analysis', 'A counterfactual claim requires a structured alternative analysis', 'audit.alternatives')
    for name, entries in (('requirements_addressed', output.audit.requirements_addressed), ('admissions_addressed', output.audit.admissions_addressed), ('argument_references', output.audit.argument_references), ('principle_references', output.audit.principle_references)):
        if any(not item.strip() for item in entries):
            add('empty_audit_entry', 'Audit entries cannot be empty', 'audit.' + name)
    if isinstance(output, Judge):
        first = {'kant': 30, 'mill': 35, 'arendt': 40}[role]
        answers = set()
        for n in range(first, first + 5):
            answer = (output.audit.question_answers.get(str(n)) or output.audit.question_answers.get(f'Q{n}') or '').strip()
            if not answer:
                add('missing_question', f'Answer Q{n}', 'audit.question_answers')
            elif re.findall(r'\w+', answer.casefold()) == re.findall(r'\w+', QUESTION_GUIDE[n].casefold()):
                add('copied_question', f'Answer Q{n} in your own reasoning, not the task instructions.',
                    f'audit.question_answers.{n}')
            elif placeholder(answer) or re.fullmatch(r'(?i)Q?\d+[.:]?', answer) or answer.casefold() in answers:
                add('placeholder', f'Apply Q{n} to the case with a distinct reason.', f'audit.question_answers.{n}')
            answers.add(answer.casefold())
        valid_roles = {'jon_snow', 'tyrion', 'daenerys', 'grey_worm'}
        if set(output.audit.argument_references) != valid_roles:
            add('argument_coverage', 'Address all four advocate submissions', 'audit.argument_references')
        if role == 'mill' and not output.audit.alternatives:
            add('missing_alternatives', 'Judge Mill must analyze at least one alternative to killing', 'audit.alternatives')
        if generated and role == 'arendt':
            responsibility = output.audit.question_answers.get('44') or output.audit.question_answers.get('Q44', '')
            if not re.search(r'grey worm|soldier|execution of (?:the )?prisoners', responsibility, re.I):
                add('missing_soldier', 'Q44 must consider the soldier and his own responsibility for F13.', 'audit.question_answers.44')
    if isinstance(output, Advocate):
        if admission_text(role_profile or profile(role)) not in output.audit.admissions_addressed:
            add('missing_admissions', 'Write every mandatory concession in its own response paragraph.', 'audit.admissions_addressed')
    return output, issues
