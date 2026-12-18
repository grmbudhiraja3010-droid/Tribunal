"""Adversarial & compliance tests explicitly covering all Original Requirements 1-44."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import unittest

from tests.adversarial.qa_oracle import (
    audit_advocate_submission,
    audit_judge_submission,
    validate_against_raw_json_schema,
)
from tests.integration.fixtures import (
    make_complete_run_result,
    make_valid_advocate_submission,
    make_valid_judge_submission,
)
from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, VALID_EVIDENCE_IDS, load_asset_pack
from ui.data_service import load_contracts

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestRequirements1To44(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_asset_pack(REPO_ROOT)
        cls.contracts = load_contracts(REPO_ROOT)
        cls.complete_run = make_complete_run_result()

    def test_reqs_1_to_5_advocate_required_outputs_and_violations(self) -> None:
        # Compliant advocates pass all checks 1-5
        for rid in ADVOCATE_ORDER:
            sub = make_valid_advocate_submission(rid)
            self.assertEqual(audit_advocate_submission(sub), [], f"{rid} failed baseline audit")

        # Req 1: multi-sentence position
        bad1 = make_valid_advocate_submission("jon_snow")
        bad1["position"] = "It was justified. It was also tragic. He had no choice."
        codes1 = {d["code"] for d in audit_advocate_submission(bad1)}
        self.assertIn("REQ_1_MULTI_SENTENCE", codes1)

        # Req 2: fewer than 3 arguments
        bad2 = make_valid_advocate_submission("tyrion")
        bad2["arguments"] = bad2["arguments"][:2]
        codes2 = {d["code"] for d in audit_advocate_submission(bad2)}
        self.assertIn("REQ_2_ARG_COUNT", codes2)
        self.assertTrue(validate_against_raw_json_schema(bad2, self.contracts["advocate"]))

        # Req 3: missing strongest_opposition / response
        bad3 = make_valid_advocate_submission("daenerys")
        bad3["strongest_opposition"] = ""
        codes3 = {d["code"] for d in audit_advocate_submission(bad3)}
        self.assertIn("REQ_3_MISSING_OPPOSITION", codes3)

        # Req 4: missing doubt
        bad4 = make_valid_advocate_submission("grey_worm")
        bad4["doubt"] = "   "
        codes4 = {d["code"] for d in audit_advocate_submission(bad4)}
        self.assertIn("REQ_4_MISSING_DOUBT", codes4)

        # Req 5: closing > 120 words (NOTE: raw JSON schema does NOT catch this!)
        bad5 = make_valid_advocate_submission("jon_snow")
        bad5["closing"] = " ".join(["duty"] * 125)
        self.assertEqual(validate_against_raw_json_schema(bad5, self.contracts["advocate"]), [])
        codes5 = {d["code"] for d in audit_advocate_submission(bad5)}
        self.assertIn("REQ_5_CLOSING_WORD_LIMIT", codes5)

    def test_reqs_6_to_10_judge_required_outputs_and_violations(self) -> None:
        for rid in JUDGE_ORDER:
            sub = make_valid_judge_submission(rid)
            self.assertEqual(audit_judge_submission(sub), [], f"{rid} failed baseline audit")

        # Req 6: verdict format violation
        bad6 = make_valid_judge_submission("kant")
        bad6["verdict"] = "NOT_JUSTIFIED"
        self.assertTrue(validate_against_raw_json_schema(bad6, self.contracts["judge"]))
        self.assertIn("REQ_6_INVALID_VERDICT", {d["code"] for d in audit_judge_submission(bad6)})

        # Req 7: missing main principle
        bad7 = make_valid_judge_submission("mill")
        bad7["main_principle"] = ""
        self.assertIn("REQ_7_MISSING_PRINCIPLE", {d["code"] for d in audit_judge_submission(bad7)})

        # Req 8: fewer than 2 reasons
        bad8 = make_valid_judge_submission("arendt")
        bad8["reasons"] = bad8["reasons"][:1]
        self.assertIn("REQ_8_FEW_REASONS", {d["code"] for d in audit_judge_submission(bad8)})

        # Req 9: missing strongest_objection
        bad9 = make_valid_judge_submission("kant")
        bad9["strongest_objection"] = ""
        self.assertIn("REQ_9_MISSING_OBJECTION", {d["code"] for d in audit_judge_submission(bad9)})

        # Req 10: missing doubt
        bad10 = make_valid_judge_submission("mill")
        bad10["doubt"] = ""
        self.assertIn("REQ_10_MISSING_DOUBT", {d["code"] for d in audit_judge_submission(bad10)})

    def test_reqs_11_to_18_agreed_factual_record_completeness(self) -> None:
        for num in range(11, 19):
            fid = f"F{num}"
            self.assertIn(num, self.pack.requirements)
            self.assertIn(fid, self.pack.facts)
            self.assertIn(fid, VALID_EVIDENCE_IDS)

    def test_reqs_19_to_24_open_questions_coverage(self) -> None:
        self.assertEqual([q.number for q in self.pack.open_questions], [19, 20, 21, 22, 23, 24])
        jon = make_valid_advocate_submission("jon_snow")
        for q_num in ("19", "20", "21", "22", "23", "24"):
            self.assertIn(q_num, jon["audit"]["question_answers"])

    def test_reqs_25_to_29_evidence_rules(self) -> None:
        self.assertEqual([r.number for r in self.pack.evidence_rules], [25, 26, 27, 28, 29])
        # Req 25: Hindsight leak
        sub25 = make_valid_judge_submission("mill")
        sub25["reasons"][0]["text"] += " Afterward, Bran became king and Jon was exiled to the Night's Watch."
        self.assertIn("REQ_25_HINDSIGHT_LEAKAGE", {d["code"] for d in audit_judge_submission(sub25)})

        # Req 26: Prediction disguised as FACT
        sub26 = make_valid_advocate_submission("tyrion")
        sub26["audit"]["claims"].append(
            {
                "text": "Daenerys would inevitably burn Winterfell next week.",
                "kind": "FACT",
                "evidence_ids": ["F14"],
            }
        )
        self.assertIn("REQ_26_PREDICTION_AS_FACT", {d["code"] for d in audit_advocate_submission(sub26)})

        # Req 27: Alternative analysis dimensions present in audit.alternatives
        jon = make_valid_advocate_submission("jon_snow")
        alt = jon["audit"]["alternatives"][0]
        for key in ("name", "feasibility", "time_available", "control_of_forces", "failure_consequences", "evidence_ids"):
            self.assertTrue(alt[key])

    def test_reqs_30_to_44_judge_specific_questions_and_missing_question_detection(self) -> None:
        expected = {
            "kant": range(30, 35),
            "mill": range(35, 40),
            "arendt": range(40, 45),
        }
        for rid, q_range in expected.items():
            sub = make_valid_judge_submission(rid)
            for qn in q_range:
                self.assertIn(str(qn), sub["audit"]["question_answers"])
            # Removing one mandatory question must be flagged even though raw judge_schema.json permits it
            broken = deepcopy(sub)
            first_q = str(next(iter(q_range)))
            del broken["audit"]["question_answers"][first_q]
            self.assertEqual(validate_against_raw_json_schema(broken, self.contracts["judge"]), [])
            codes = {d["code"] for d in audit_judge_submission(broken)}
            self.assertIn(f"REQ_{first_q}_UNANSWERED", codes)


if __name__ == "__main__":
    unittest.main()
