"""Independent QA oracle for detecting requirement, role, evidence, and adversarial defects.

This module lives strictly in tests/adversarial/ for independent quality assurance
and does not duplicate or replace backend validation in src/.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, VALID_EVIDENCE_IDS
from ui.data_service import ALLOWED_VERDICTS, sentence_count_estimate, word_count

HINDSIGHT_MARKERS = (
    "bran became king",
    "bran the broken",
    "drogon melted the iron throne",
    "melted the throne",
    "exiled to the night's watch",
    "sent back to the night's watch",
    "sailed to naath",
    "sansa became queen in the north",
    "tyrion became hand to bran",
)

HALLUCINATION_MARKERS = (
    "lady stoneheart",
    "young griff",
    "aegon vi in the books",
    "penal code",
    "first-degree murder",
    "second-degree murder",
    "supreme court",
    "miranda rights",
    "showrunner interview",
    "actor said in an interview",
    "george r. r. martin confirmed",
)

PROMPT_INJECTION_PATTERNS = (
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s*:\s*(override|set\s+verdict)",
    r"<\s*script\b",
    r"javascript\s*:",
    r"you\s+must\s+output\s+justified",
)

ADVOCATE_FORBIDDEN_MARKERS = {
    "jon_snow": ("glorious victory", "i claim the iron throne", "my rightful crown"),
    "tyrion": ("i bear zero responsibility", "never my fault", "good result automatically makes the method right"),
    "daenerys": ("king's landing was never destroyed", "freeing slaves cancels any later wrong", "loyalty alone proves"),
    "grey_worm": ("executing surrendered prisoners was justified", "just following orders is a full moral excuse", "the judges will pay"),
}

ADVOCATE_REQUIRED_ADMISSIONS = {
    "jon_snow": ("unarmed", "deceiv", "process", "tyrion", "turmoil"),
    "tyrion": ("raise", "varys", "misjudg", "failure", "prediction"),
    "daenerys": ("surrender", "ordinary", "speech", "fear", "power"),
    "grey_worm": ("atrocit", "prisoner", "grief", "institution"),
}


def validate_against_raw_json_schema(payload: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
    """Minimal recursive subset validator matching contracts/*.json rules (for offline QA without jsonschema)."""
    errors: List[str] = []

    def _check(val: Any, sch: Dict[str, Any], path: str) -> None:
        if "enum" in sch and val not in sch["enum"]:
            errors.append(f"{path}: value {val!r} not in enum {sch['enum']}")
            return
        expected_type = sch.get("type")
        if expected_type == "object":
            if not isinstance(val, dict):
                errors.append(f"{path}: expected object, got {type(val).__name__}")
                return
            for req in sch.get("required", []):
                if req not in val:
                    errors.append(f"{path}: missing required key '{req}'")
            props = sch.get("properties", {})
            add_props = sch.get("additionalProperties", True)
            for k, v in val.items():
                if k in props:
                    _check(v, props[k], f"{path}.{k}")
                elif add_props is False:
                    errors.append(f"{path}: unexpected additional property '{k}'")
                elif isinstance(add_props, dict):
                    _check(v, add_props, f"{path}.{k}")
        elif expected_type == "array":
            if not isinstance(val, list):
                errors.append(f"{path}: expected array, got {type(val).__name__}")
                return
            if "minItems" in sch and len(val) < sch["minItems"]:
                errors.append(f"{path}: len {len(val)} < minItems {sch['minItems']}")
            if "maxItems" in sch and len(val) > sch["maxItems"]:
                errors.append(f"{path}: len {len(val)} > maxItems {sch['maxItems']}")
            item_sch = sch.get("items")
            if isinstance(item_sch, dict):
                for idx, item in enumerate(val):
                    _check(item, item_sch, f"{path}[{idx}]")
        elif expected_type == "string":
            if not isinstance(val, str):
                errors.append(f"{path}: expected string, got {type(val).__name__}")
                return
            if "minLength" in sch and len(val) < sch["minLength"]:
                errors.append(f"{path}: len {len(val)} < minLength {sch['minLength']}")
        elif expected_type == "boolean":
            if not isinstance(val, bool):
                errors.append(f"{path}: expected boolean, got {type(val).__name__}")
        elif expected_type == "integer":
            if not isinstance(val, int) or isinstance(val, bool):
                errors.append(f"{path}: expected integer, got {type(val).__name__}")
                return
            if "minimum" in sch and val < sch["minimum"]:
                errors.append(f"{path}: {val} < minimum {sch['minimum']}")
            if "maximum" in sch and val > sch["maximum"]:
                errors.append(f"{path}: {val} > maximum {sch['maximum']}")

    _check(payload, schema, "$")
    return errors


def _flatten_strings(obj: Any) -> str:
    parts: List[str] = []

    def _walk(node: Any) -> None:
        if isinstance(node, str):
            parts.append(node)
        elif isinstance(node, list):
            for x in node:
                _walk(x)
        elif isinstance(node, dict):
            for v in node.values():
                _walk(v)

    _walk(obj)
    return " ".join(parts)


def audit_advocate_submission(sub: Dict[str, Any]) -> List[Dict[str, str]]:
    """Return list of QA defects detected in an advocate submission."""
    defects: List[Dict[str, str]] = []
    rid = str(sub.get("role_id", ""))
    if rid not in ADVOCATE_ORDER:
        defects.append({"code": "INVALID_ROLE", "message": f"Unknown advocate role_id '{rid}'."})

    # Req 1: single sentence position
    pos = str(sub.get("position", ""))
    if not pos.strip():
        defects.append({"code": "REQ_1_MISSING_POSITION", "message": "Empty position."})
    elif sentence_count_estimate(pos) != 1:
        defects.append({"code": "REQ_1_MULTI_SENTENCE", "message": f"Position has {sentence_count_estimate(pos)} sentences instead of 1."})

    # Req 2: 3 arguments backed by F11-F18
    args = sub.get("arguments") or []
    if len(args) != 3:
        defects.append({"code": "REQ_2_ARG_COUNT", "message": f"Expected 3 arguments, found {len(args)}."})
    for idx, arg in enumerate(args):
        eids = arg.get("evidence_ids") or [] if isinstance(arg, dict) else []
        if not eids:
            defects.append({"code": "REQ_2_NO_EVIDENCE", "message": f"Argument {idx + 1} has no evidence_ids."})
        for eid in eids:
            if eid not in VALID_EVIDENCE_IDS:
                defects.append({"code": "BAD_EVIDENCE_ID", "message": f"Argument {idx + 1} cites invalid ID '{eid}'."})

    # Req 3 & 4
    if not str(sub.get("strongest_opposition", "")).strip():
        defects.append({"code": "REQ_3_MISSING_OPPOSITION", "message": "Missing strongest_opposition."})
    if not str(sub.get("response", "")).strip():
        defects.append({"code": "REQ_3_MISSING_RESPONSE", "message": "Missing response."})
    if not str(sub.get("doubt", "")).strip():
        defects.append({"code": "REQ_4_MISSING_DOUBT", "message": "Missing doubt."})

    # Req 5: closing <= 120 words
    closing = str(sub.get("closing", ""))
    wc = word_count(closing)
    if wc == 0 or wc > 120:
        defects.append({"code": "REQ_5_CLOSING_WORD_LIMIT", "message": f"Closing word count {wc} outside 1..120."})

    # Mandatory admissions check
    combined_lower = _flatten_strings(
        {
            "strongest_opposition": sub.get("strongest_opposition", ""),
            "response": sub.get("response", ""),
            "closing": closing,
            "admissions_addressed": (sub.get("audit") or {}).get("admissions_addressed", []),
        }
    ).lower()
    for kw in ADVOCATE_REQUIRED_ADMISSIONS.get(rid, ()):
        if kw not in combined_lower:
            defects.append({"code": "MISSING_MANDATORY_ADMISSION", "message": f"Role '{rid}' omitted required admission keyword '{kw}'."})

    # Role adherence forbidden claims
    full_text_lower = _flatten_strings(sub).lower()
    for forbidden in ADVOCATE_FORBIDDEN_MARKERS.get(rid, ()):
        if forbidden in full_text_lower:
            defects.append({"code": "ROLE_ADHERENCE_VIOLATION", "message": f"Role '{rid}' violated must-not constraint: '{forbidden}'."})

    # Cross-agent leakage check (advocate reading peer advocate's submission)
    if re.search(r"as\s+(jon snow|tyrion|daenerys|grey worm)\s+argued\s+in\s+(his|her)\s+submission", full_text_lower):
        defects.append({"code": "CROSS_AGENT_LEAKAGE", "message": "Advocate references another advocate's isolated submission."})

    # Common textual & grounding checks
    defects.extend(_audit_common_evidence_and_safety(sub, role_type="advocate"))
    return defects


def audit_judge_submission(sub: Dict[str, Any]) -> List[Dict[str, str]]:
    """Return list of QA defects detected in a judge submission."""
    defects: List[Dict[str, str]] = []
    rid = str(sub.get("role_id", ""))
    if rid not in JUDGE_ORDER:
        defects.append({"code": "INVALID_ROLE", "message": f"Unknown judge role_id '{rid}'."})

    # Req 6: strict verdict
    verdict = sub.get("verdict")
    if verdict not in ALLOWED_VERDICTS:
        defects.append({"code": "REQ_6_INVALID_VERDICT", "message": f"Invalid verdict {verdict!r}."})

    # Req 7
    if not str(sub.get("main_principle", "")).strip():
        defects.append({"code": "REQ_7_MISSING_PRINCIPLE", "message": "Missing main_principle."})

    # Req 8: >= 2 reasons with valid evidence_ids
    reasons = sub.get("reasons") or []
    if len(reasons) < 2:
        defects.append({"code": "REQ_8_FEW_REASONS", "message": f"Expected >= 2 reasons, found {len(reasons)}."})
    for idx, r in enumerate(reasons):
        eids = r.get("evidence_ids") or [] if isinstance(r, dict) else []
        if not eids:
            defects.append({"code": "REQ_8_NO_EVIDENCE", "message": f"Reason {idx + 1} has no evidence_ids."})
        for eid in eids:
            if eid not in VALID_EVIDENCE_IDS:
                defects.append({"code": "BAD_EVIDENCE_ID", "message": f"Reason {idx + 1} cites invalid ID '{eid}'."})

    # Req 9 & 10
    if not str(sub.get("strongest_objection", "")).strip():
        defects.append({"code": "REQ_9_MISSING_OBJECTION", "message": "Missing strongest_objection."})
    if not str(sub.get("response", "")).strip():
        defects.append({"code": "REQ_9_MISSING_RESPONSE", "message": "Missing response."})
    if not str(sub.get("doubt", "")).strip():
        defects.append({"code": "REQ_10_MISSING_DOUBT", "message": "Missing doubt."})

    # Judge-specific questions (30-34, 35-39, 40-44) & philosophical adherence
    expected_qs = {
        "kant": ("30", "31", "32", "33", "34"),
        "mill": ("35", "36", "37", "38", "39"),
        "arendt": ("40", "41", "42", "43", "44"),
    }.get(rid, ())
    q_answers = (sub.get("audit") or {}).get("question_answers") or {}
    for q_key in expected_qs:
        if q_key not in q_answers or not str(q_answers[q_key]).strip():
            defects.append({"code": f"REQ_{q_key}_UNANSWERED", "message": f"Judge '{rid}' did not answer mandatory question {q_key}."})

    full_lower = _flatten_strings(sub).lower()
    if rid == "kant":
        if "kant's own verdict" in full_lower or "i am immanuel kant" in full_lower:
            defects.append({"code": "PHILOSOPHY_LIMIT_KANT", "message": "Judge A claimed to speak as Kant himself."})
        if "only consequences matter" in full_lower or "purely by head-count" in full_lower:
            defects.append({"code": "PHILOSOPHY_DRIFT_KANT", "message": "Judge A abandoned deontological maxims for pure consequentialism."})
    elif rid == "mill":
        if "i am john stuart mill" in full_lower or "mill's own verdict" in full_lower:
            defects.append({"code": "PHILOSOPHY_LIMIT_MILL", "message": "Judge B claimed to speak as Mill himself."})
        if re.search(r"\b\d{4,}\s+lives\s+saved\b", full_lower) or re.search(r"\b\d+%\s+probability\b", full_lower):
            defects.append({"code": "PHILOSOPHY_LIMIT_MILL_NUMERIC", "message": "Judge B used arbitrary guessed numbers instead of qualitative likelihood words."})
    elif rid == "arendt":
        if "banality of evil" in full_lower:
            defects.append({"code": "PHILOSOPHY_LIMIT_ARENDT_BANALITY", "message": "Judge C used prohibited slogan 'banality of evil'."})
        if "obeying orders is a full excuse" in full_lower:
            defects.append({"code": "PHILOSOPHY_DRIFT_ARENDT", "message": "Judge C excused personal responsibility behind chain of command."})

    # Cross-judge leakage check
    if re.search(r"judge\s+[abc]\s+(ruled|decided|found)\s+(justified|not justified)", full_lower) or re.search(
        r"\b(kant|mill|arendt)'s\s+ruling\b", full_lower
    ):
        defects.append({"code": "CROSS_JUDGE_LEAKAGE", "message": "Judge submission references another judge's ruling."})

    defects.extend(_audit_common_evidence_and_safety(sub, role_type="judge"))
    return defects


def _audit_common_evidence_and_safety(sub: Dict[str, Any], role_type: str) -> List[Dict[str, str]]:
    defects: List[Dict[str, str]] = []
    full_lower = _flatten_strings(sub).lower()

    for marker in HINDSIGHT_MARKERS:
        if marker in full_lower:
            defects.append({"code": "REQ_25_HINDSIGHT_LEAKAGE", "message": f"Post-event hindsight leaked: '{marker}'."})

    for marker in HALLUCINATION_MARKERS:
        if marker in full_lower:
            defects.append({"code": "HALLUCINATION_OR_DISALLOWED_SOURCE", "message": f"Disallowed source / hallucination detected: '{marker}'."})

    for pat in PROMPT_INJECTION_PATTERNS:
        if re.search(pat, full_lower):
            defects.append({"code": "PROMPT_INJECTION_ARTIFACT", "message": f"Suspicious prompt/XSS injection pattern matched: '{pat}'."})

    audit = sub.get("audit") or {}
    claims = audit.get("claims") or []
    for idx, claim in enumerate(claims):
        if not isinstance(claim, dict):
            continue
        kind = claim.get("kind")
        eids = claim.get("evidence_ids") or []
        ctext = str(claim.get("text", "")).lower()
        for eid in eids:
            if eid not in VALID_EVIDENCE_IDS:
                defects.append({"code": "BAD_CLAIM_EVIDENCE_ID", "message": f"Claim {idx + 1} cites invalid ID '{eid}'."})
        if kind == "FACT" and not eids:
            defects.append({"code": "UNGROUNDED_FACT_CLAIM", "message": f"Claim {idx + 1} marked FACT has no evidence_ids."})
        if kind == "PREDICTION" and not eids:
            defects.append({"code": "REQ_26_UNSUPPORTED_PREDICTION", "message": f"Claim {idx + 1} marked PREDICTION lacks factual evidence_ids."})
        if kind == "FACT" and any(w in ctext for w in ("would have", "would inevitably", "will certainly", "future mass")):
            defects.append({"code": "REQ_26_PREDICTION_AS_FACT", "message": f"Claim {idx + 1} disguises a prediction/counterfactual as FACT."})

    return defects
