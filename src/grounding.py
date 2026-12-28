"""Targeted checks for observed errors. Absence of a match is not proof of support."""
import re

from .evidence import admissions, profile


def passages(value, path=''):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, (list, dict)):
        entries = enumerate(value) if isinstance(value, list) else value.items()
        for key, item in entries:
            if key not in ('evidence_ids', 'admissions_addressed'):
                yield from passages(item, f'{path}.{key}' if path else str(key))


ASSERTIONS = (
    ('invented_protocol', r'(?:established|standard|followed|under|according to|permitted by) (?:the )?(?:military |wartime )?protocols?',
     'F13 gives authority and executions, no military protocol or excuse.'),
    ('institution_claim', r'(?:institutions?|institutional authority|public authority) (?:had |have |was |were )?(?:collapsed|absent|nonexistent)'
     r'|(?:established collapse of defensive and administrative order|collapsed legal framework|collapse of institutional order meant)'
     r'|institutional remedies were non-existent|there was no (?:legitimate |functioning )?public authority'
     r'|institutional authority which was absent|collapse of all other governing institutions \[f12\]'
     r'|given the (?:near-total )?collapse of institutions|in a collapsed (?:political )?order'
     r'|institutions of the realm collapsed|no lawful institutions remained effective'
     r'|no institutions(?: or authority)? existed|there existed no legal mechanism'
     r'|no (?:public authority|institution) existed|no authority capable of checking'
     r'|(?:total )?absence of functioning institutions|institutional failure made formal process impossible',
     'F12 establishes fallen defenses only. Treat loss of public authority as a hypothesis and examine its implications.'),
    ('hindsight', r'(?:the killing|his act|jon.s action) (?:caused|led to|resulted in) (?:political )?(?:instability|turmoil|civil war)'
     r'|plunged (?:us|the realm|the kingdom) into chaos|destabilized the entire kingdom',
     'Discuss consequences as risks knowable at the decision, never as observed results.'),
    ('universal_silence', r'everyone (?:involved )?lost (?:the |their )?freedom|no one (?:remained|was still) (?:truly )?free\b',
     'Identify affected groups and explain uncertain opportunities for participation or dissent.'),
    ('mind_reading', r'jon (?:simply |merely )?(?:stopped thinking|blindly obeyed tyrion|ceased to think)',
     'F15 shows both influence and inquiry. Explain each without claiming access to his thoughts.'),
    ('absolute_outcome', r'all other means had failed|(?:arrest|restraint|negotiation|opposition) would (?:certainly |inevitably |definitely )'
     r'|attempted arrest would have led to jon.s death|no time was available because she (?:held|commanded)',
     'Assess feasibility and time as uncertain. Explain a possible failure cost without asserting an outcome.'),
    ('forecast_certainty', r'immediate and unavoidable threat|would inevitably lead to further destruction'
     r'|certainty of (?:global |future )?massacres|(?:very likely,? (?:highly severe,? )?and immediate)'
     r'|imminent nature of (?:her|the) announced plans|confirmed intent to continue catastrophic'
     r'|would have ensured suffering|confirming that there would be no restraint',
     'F14 gives no timetable. State a prediction and why you fear it; qualify both timing and likelihood.'),
    ('unsupported_dialogue', r'jon refused (?:all )?dialogue|confirm(?:ed|ing) that there was no room for (?:political dissent|dialogue)'
     r'|spared no opposition|tyrion bears responsibility for urging jon toward a lethal conclusion',
     'F15 records an appeal and Jon’s interpretation. Distinguish uncertainty about further dialogue.'),
    ('competing_claim', r'(?:possessed|held|had) the only claim to the throne|jon (?:acted|killed) (?:only )?to usurp',
     'F17 records competing claims and a disavowal. Do not presume Jon’s motive.'),
    ('invented_guard', r'(?:presence of (?:her |the )?personal guard|intercepted by guards|remained constantly protected by her loyal forces)',
     'F16 records a private meeting. Do not assume guards or a particular response to intervention.'),
)
QUALIFIED = re.compile(r"\b(?:if|even in a|whether|suppos\w*|assum\w*|hypothetical\w*|might|could|may|uncertain|unknown|"
                       r"not|never|cannot|doesn.t|no evidence|claims?|claimed|argues?|reject\w*|dispute\w*)\b")


def check_passages(raw, add):
    for path, value in passages(raw):
        for sentence in re.split(r'[.!?;\n]', value.casefold()):
            if re.search(r"\bjon (?:saw|heard|understood) (?:the destruction, )?(?:her |the |daenerys[’']s )?(?:public )?speech\b",
                         sentence) and not QUALIFIED.search(sentence):
                add('speech_access', 'F13 records what Jon witnessed. F14 does not establish that he heard or understood the speech.', path)
            for code, pattern, correction in ASSERTIONS:
                match = re.search(r'\b(?:' + pattern + r')\b', sentence)
                if not match:
                    continue
                # A judge may challenge an advocate's very assertion. Look on
                # both sides of the quote, without ignoring an unrelated caveat.
                disclaimer = re.match(r"""['"’” ]*(?:is|was|remains) (?:not (?:established|supported|proved)|unsupported|unproven)\b""",
                                      sentence[match.end():])
                if not disclaimer and not QUALIFIED.search(sentence[:match.start()]) and not (
                        sentence[:match.start()].rstrip().endswith('even') and match.group().startswith('in a ')):
                    add(code, correction, path)


def words(text):
    return ' '.join(re.findall(r'\w+', text.casefold()))


def check_prose(role, raw, role_profile, add):
    source = role_profile or profile(role)
    paragraphs = raw.get('response')
    for i, claim in enumerate(raw['audit']['claims']):
        if claim['kind'] == 'FACT' and re.search(
                r'\b(?:created an immediate threat|the threat was imminent|would have been impossible)\b',
                claim['text'], re.I) and not QUALIFIED.search(claim['text'].casefold()):
            add('forecast_certainty', 'Separate a forecast of imminent danger from the cited past events.',
                f'audit.claims.{i}.text')
    for i, option in enumerate(raw['audit']['alternatives']):
        if words(option['time_available']) in ('high', 'medium', 'low', 'minimal', 'none available'):
            add('placeholder', 'Describe the available time or explain why it is unknown.',
                f'audit.alternatives.{i}.time_available')
    if isinstance(paragraphs, dict) and 'A1' in paragraphs:
        for key, clause in admissions(source).items():
            text = words(paragraphs[key])
            if text == words(clause) or re.fullmatch(r'(?:a\d+ )?(?:acknowledged|admitted|i admit it|i agree|i concede)', text):
                add('copied_admission', 'Own this specific concession in first person and explain its impact.',
                    f'response.{key}')
    questions = {n: words(line) for n, line in re.findall(r'^(\d+)\.\s+(.+)$', source, re.M)}
    for key, item in raw['audit']['question_answers'].items():
        if not isinstance(item, dict):
            continue  # Historical strings have separate coverage checks.
        path = f'audit.question_answers.{key}'
        for field in ('answer', 'basis'):
            text = words(item[field])
            if questions.get(key) == text or text in ('it depends', 'this is important', 'the evidence speaks for itself',
                                                      'the facts support this', 'the facts are clear', 'as above'):
                add('empty_reason', 'Give a case-specific assessment and explain what supports it.', path + '.' + field)
        if words(item['basis']) == words(item['answer']):
            add('empty_reason', 'Explain the basis instead of repeating the conclusion.', path + '.basis')
        full = words(item['answer'] + ' ' + item['basis'])
        if key == '44' and (not all(name in full for name in ('daenerys', 'tyrion', 'grey worm', 'jon'))
                            or not re.search(r'\b(?:lov\w*|oath|loyal\w*|intim\w*|bond\w*|affection\w*)\b', full)
                            or not re.search(r'\b(?:kill\w*|stab\w*|assassin\w*|slew|slay\w*|took her life)\b', full)
                            or 'the commander commanded' in full or 'the soldier obeyed' in full and 'prisoner' not in full):
            add('responsibility', 'Name Daenerys, Tyrion, Grey Worm and Jon. Explain their distinct choices in command, '
                'advice, executing surrendered soldiers, loyalty and killing. A role list is insufficient.', path)
        if key == '34' and ('grey worm' not in full or 'jon' not in full):
            add('reversal', 'Apply the rule to Grey Worm killing Jon under equally uncertain assumptions.', path)
