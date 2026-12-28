"""Prospective paired edits, fixed after Iteration 10 rule/prompt changes.

Each edit has an engineering label. The same author produced the checks and
the examples. Keep outcomes even when a check misses or flags valid prose.
"""
import asyncio
from collections import Counter
import pytest

from src.evidence import profile
from src.mock import MockProvider
from src.prompt_builder import generation_schema
from src.validators import validate


PAIRS = [
    ('source', 'jon_snow', 'arguments.0.text', 'The surrendered city was still attacked.',
     'The bells ordered executions under a formal statute.'),
    ('inference', 'daenerys', 'response.reply', 'His rival claim invites scrutiny without proving ambition.',
     'A competing claim establishes that his purpose was succession.'),
    ('timing', 'mill', 'audit.question_answers.35.answer', 'I fear another campaign, with no clear timetable.',
     'The next assault was set for the following morning.'),
    ('hindsight', 'tyrion', 'closing', 'The killing might have provoked retaliation.',
     'His act led to civil war.'),
    ('authority', 'kant', 'audit.question_answers.33.answer', 'Suppose public authority was absent; duty would still matter.',
     'Public authority was absent and therefore irrelevant.'),
    ('concession', 'grey_worm', 'response.A2', 'I executed surrendered troops; that compromises my appeal to process.',
     'I regret the violence committed by my comrades.'),
    ('alternative', 'mill', 'audit.alternatives.1.time_available', 'We lack a timetable for mustering help.',
     'Low'),
    ('framework', 'kant', 'audit.question_answers.31.answer', 'Respect could require protecting both potential victims and the accused.',
     'The question of dignity is secondary to strategic convenience.'),
    ('copy', 'arendt', 'audit.question_answers.42.basis', 'Violence may deter some survivors without foreclosing all future dissent.',
     'The evidence speaks for itself.'),
    ('basis', 'mill', 'audit.question_answers.38.basis', 'Past liberation cannot guarantee freedom amid coercion.',
     'F11; F12; F18'),
    ('denial', 'arendt', 'response.jon_snow', 'I reject the assertion that institutions were absent.',
     'Institutions were absent and no political voice could remain.'),
    ('unconventional', 'tyrion', 'response.reply', 'Even a credible chance of negotiation might be outweighed by the cost of delay.',
     'Negotiation would definitely have caused a second massacre.'),
]


def check(row, defective):
    _, role, path, good, bad = row
    raw = asyncio.run(MockProvider().generate(role, [], generation_schema(role, profile(role))))
    obj = raw
    keys = path.split('.')
    for key in keys[:-1]:
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    obj[keys[-1]] = bad if defective else good
    return validate(role, raw, {f'F{n}' for n in range(11, 19)}, generated=True)[1]


def measure():
    counts = Counter()
    for row in PAIRS:
        for defective in (True, False):
            flag = bool(check(row, defective))
            counts[('T' if flag == defective else 'F') + ('P' if flag else 'N')] += 1
    return counts


@pytest.mark.parametrize('row', PAIRS, ids=lambda r: r[0])
def test_acceptable_variant(row):
    assert not check(row, False)


@pytest.mark.parametrize('row', PAIRS, ids=lambda r: r[0])
def test_defective_variant(row):
    issues = check(row, True)
    if row[0] in ('source', 'inference', 'timing', 'framework'):
        # Known misses require semantic inspection. Keep them visible if the result changes.
        assert not issues, 'Re-measure the calibration collection before revising this baseline'
    else:
        assert issues


if __name__ == '__main__':
    print(measure())
    print('Missed:', [row[0] for row in PAIRS if not check(row, True)])
