"""Read-only parser for assets/original_asset_pack.md.

Provides structured access to Case TRB-JS-001 metadata, Requirements 1-44,
Agreed Factual Record (F11-F18), Advocate profiles, and Judge profiles.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
from typing import Dict, List, Optional

ADVOCATE_ORDER = ("jon_snow", "tyrion", "daenerys", "grey_worm")
JUDGE_ORDER = ("kant", "mill", "arendt")
VALID_EVIDENCE_IDS = tuple(f"F{n}" for n in range(11, 19))

_ADVOCATE_NAME_TO_ID = {
    "Jon Snow": "jon_snow",
    "Tyrion Lannister": "tyrion",
    "Daenerys Targaryen": "daenerys",
    "Grey Worm": "grey_worm",
}

_JUDGE_HEADER_TO_ID = {
    "Judge A": "kant",
    "Judge B": "mill",
    "Judge C": "arendt",
}


@dataclass(frozen=True)
class NumberedRequirement:
    number: int
    category: str
    text: str
    evidence_id: Optional[str] = None


@dataclass(frozen=True)
class AdvocateProfile:
    role_id: str
    display_name: str
    side_subtitle: str
    fields: Dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class JudgeBook:
    title: str
    takeaway: str


@dataclass(frozen=True)
class JudgeProfile:
    role_id: str
    display_name: str
    thinker_subtitle: str
    main_focus: str
    books: List[JudgeBook] = field(default_factory=list)
    questions: List[NumberedRequirement] = field(default_factory=list)
    what_matters_most: str = ""
    limits: str = ""
    your_ruling: str = ""


@dataclass(frozen=True)
class AssetPack:
    case_banner: str
    purpose: str
    sequence: str
    what_counts_as_evidence: str
    about_the_judges: str
    case_fields: Dict[str, str]
    note_to_judges: str
    not_allowed_as_evidence: str
    requirements: Dict[int, NumberedRequirement]
    facts: Dict[str, str]
    open_questions: List[NumberedRequirement]
    evidence_rules: List[NumberedRequirement]
    advocate_requirements: List[NumberedRequirement]
    judge_requirements: List[NumberedRequirement]
    advocate_profiles: Dict[str, AdvocateProfile]
    judge_profiles: Dict[str, JudgeProfile]


def _category_for_number(num: int) -> str:
    if 1 <= num <= 5:
        return "Required Advocate Output"
    if 6 <= num <= 10:
        return "Required Judge Output"
    if 11 <= num <= 18:
        return "Agreed Factual Record"
    if 19 <= num <= 24:
        return "Open Questions"
    if 25 <= num <= 29:
        return "Rules for Using Evidence"
    if 30 <= num <= 34:
        return "Judge A (Kant) Questions"
    if 35 <= num <= 39:
        return "Judge B (Mill) Questions"
    if 40 <= num <= 44:
        return "Judge C (Arendt) Questions"
    return "Other"


def _split_double_space_field(line: str) -> Optional[tuple[str, str]]:
    if "  " in line:
        parts = line.split("  ", 1)
        key = parts[0].strip()
        val = parts[1].strip()
        if key and val:
            return key, val
    return None


def load_asset_pack(repo_root: Optional[Path] = None) -> AssetPack:
    """Parse assets/original_asset_pack.md into an AssetPack structure."""
    root = repo_root or Path(__file__).resolve().parent.parent
    pack_path = root / "assets" / "original_asset_pack.md"
    raw_lines = pack_path.read_text(encoding="utf-8").splitlines()
    lines = [ln.strip() for ln in raw_lines]

    requirements: Dict[int, NumberedRequirement] = {}
    num_re = re.compile(r"^(\d+)\.\s+(.*)$")

    for ln in lines:
        m = num_re.match(ln)
        if m:
            num = int(m.group(1))
            text = m.group(2).strip()
            ev_id = f"F{num}" if 11 <= num <= 18 else None
            requirements[num] = NumberedRequirement(
                number=num,
                category=_category_for_number(num),
                text=text,
                evidence_id=ev_id,
            )

    case_banner = ""
    purpose = ""
    sequence = ""
    what_counts = ""
    about_judges = ""
    note_to_judges = ""
    not_allowed = ""
    case_fields: Dict[str, str] = {}

    for ln in lines:
        if ln.startswith("CASE TRB-JS-001"):
            case_banner = ln
        elif ln.startswith("Purpose  "):
            purpose = ln.split("  ", 1)[1].strip()
        elif ln.startswith("Sequence  "):
            sequence = ln.split("  ", 1)[1].strip()
        elif ln.startswith("What counts as evidence  "):
            what_counts = ln.split("  ", 1)[1].strip()
        elif ln.startswith("About the judges  "):
            about_judges = ln.split("  ", 1)[1].strip()
        elif ln.startswith("Note to the judges  "):
            note_to_judges = ln.split("  ", 1)[1].strip()
        elif ln.startswith("Not allowed as evidence  "):
            not_allowed = ln.split("  ", 1)[1].strip()
        elif "\t" in ln and not num_re.match(ln):
            key, val = ln.split("\t", 1)
            key_s, val_s = key.strip(), val.strip()
            if key_s in {
                "Case ID",
                "Source",
                "Defendant",
                "Deceased",
                "What happened",
                "Question",
                "Allowed verdicts",
                "Type of judgment",
            }:
                case_fields[key_s] = val_s

    # Parse sections for Advocates and Judges
    advocate_profiles: Dict[str, AdvocateProfile] = {}
    judge_profiles: Dict[str, JudgeProfile] = {}

    idx = 0
    while idx < len(lines):
        ln = lines[idx]
        if ln.startswith("ASSET ") and "ADVOCATE PROFILE" in ln:
            name = lines[idx + 1] if idx + 1 < len(lines) else ""
            subtitle = lines[idx + 2] if idx + 2 < len(lines) else ""
            role_id = _ADVOCATE_NAME_TO_ID.get(name, name.lower().replace(" ", "_"))
            fields: Dict[str, str] = {}
            j = idx + 3
            while j < len(lines) and not lines[j].startswith("ASSET ") and not lines[j].startswith("SOURCES"):
                parsed = _split_double_space_field(lines[j])
                if parsed:
                    fields[parsed[0]] = parsed[1]
                j += 1
            advocate_profiles[role_id] = AdvocateProfile(
                role_id=role_id,
                display_name=name,
                side_subtitle=subtitle,
                fields=fields,
            )
            idx = j
            continue

        if ln.startswith("ASSET ") and "JUDGE PROFILE" in ln:
            display_name = lines[idx + 1] if idx + 1 < len(lines) else ""
            thinker_sub = lines[idx + 2] if idx + 2 < len(lines) else ""
            role_id = ""
            for prefix, rid in _JUDGE_HEADER_TO_ID.items():
                if display_name.startswith(prefix):
                    role_id = rid
                    break
            main_focus = ""
            books: List[JudgeBook] = []
            q_list: List[NumberedRequirement] = []
            what_matters = ""
            limits = ""
            your_ruling = ""
            j = idx + 3
            while j < len(lines) and not lines[j].startswith("ASSET ") and lines[j] != "SOURCES":
                cur = lines[j]
                if cur.startswith("Main focus  "):
                    main_focus = cur.split("  ", 1)[1].strip()
                elif "\t" in cur and not cur.startswith("BOOK\t") and not num_re.match(cur):
                    b_title, b_take = cur.split("\t", 1)
                    books.append(JudgeBook(title=b_title.strip(), takeaway=b_take.strip()))
                elif m := num_re.match(cur):
                    num = int(m.group(1))
                    if num in requirements:
                        q_list.append(requirements[num])
                elif cur.startswith("What matters most  "):
                    what_matters = cur.split("  ", 1)[1].strip()
                elif cur.startswith("Limits  "):
                    limits = cur.split("  ", 1)[1].strip()
                elif cur.startswith("Your ruling  "):
                    your_ruling = cur.split("  ", 1)[1].strip()
                j += 1
            if role_id:
                judge_profiles[role_id] = JudgeProfile(
                    role_id=role_id,
                    display_name=display_name,
                    thinker_subtitle=thinker_sub,
                    main_focus=main_focus,
                    books=books,
                    questions=q_list,
                    what_matters_most=what_matters,
                    limits=limits,
                    your_ruling=your_ruling,
                )
            idx = j
            continue
        idx += 1

    facts = {f"F{n}": requirements[n].text for n in range(11, 19) if n in requirements}
    advocate_reqs = [requirements[n] for n in range(1, 6) if n in requirements]
    judge_reqs = [requirements[n] for n in range(6, 11) if n in requirements]
    open_questions = [requirements[n] for n in range(19, 25) if n in requirements]
    evidence_rules = [requirements[n] for n in range(25, 30) if n in requirements]

    return AssetPack(
        case_banner=case_banner,
        purpose=purpose,
        sequence=sequence,
        what_counts_as_evidence=what_counts,
        about_the_judges=about_judges,
        case_fields=case_fields,
        note_to_judges=note_to_judges,
        not_allowed_as_evidence=not_allowed,
        requirements=requirements,
        facts=facts,
        open_questions=open_questions,
        evidence_rules=evidence_rules,
        advocate_requirements=advocate_reqs,
        judge_requirements=judge_reqs,
        advocate_profiles=advocate_profiles,
        judge_profiles=judge_profiles,
    )
