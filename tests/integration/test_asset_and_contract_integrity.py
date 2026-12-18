"""Integration tests for assets/original_asset_pack.md and contracts/*.json."""

from __future__ import annotations

from pathlib import Path
import unittest

from ui.asset_loader import (
    ADVOCATE_ORDER,
    JUDGE_ORDER,
    VALID_EVIDENCE_IDS,
    load_asset_pack,
)
from ui.data_service import load_contracts, load_example_run

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestAssetAndContractIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_asset_pack(REPO_ROOT)
        cls.contracts = load_contracts(REPO_ROOT)
        cls.example_run = load_example_run(REPO_ROOT)

    def test_all_44_requirements_parsed(self) -> None:
        self.assertEqual(set(self.pack.requirements.keys()), set(range(1, 45)))
        self.assertEqual(len(self.pack.advocate_requirements), 5)
        self.assertEqual(len(self.pack.judge_requirements), 5)
        self.assertEqual(len(self.pack.facts), 8)
        self.assertEqual(len(self.pack.open_questions), 6)
        self.assertEqual(len(self.pack.evidence_rules), 5)

    def test_agreed_facts_f11_to_f18(self) -> None:
        self.assertEqual(tuple(sorted(self.pack.facts.keys())), VALID_EVIDENCE_IDS)
        self.assertIn("Drogon", self.pack.facts["F11"])
        self.assertIn("bells", self.pack.facts["F12"])
        self.assertIn("Grey Worm", self.pack.facts["F13"])
        self.assertIn("liberation", self.pack.facts["F14"])
        self.assertIn("Tyrion", self.pack.facts["F15"])
        self.assertIn("not attacking", self.pack.facts["F16"])
        self.assertIn("sworn loyalty", self.pack.facts["F17"])
        self.assertIn("Army of the Dead", self.pack.facts["F18"])

    def test_advocate_profiles_complete(self) -> None:
        self.assertEqual(set(self.pack.advocate_profiles.keys()), set(ADVOCATE_ORDER))
        for rid in ADVOCATE_ORDER:
            prof = self.pack.advocate_profiles[rid]
            for required_field in ("Task", "Background", "Values", "Must admit", "Tone", "Must not"):
                self.assertIn(required_field, prof.fields, f"{rid} missing {required_field}")
                self.assertTrue(prof.fields[required_field])

    def test_judge_profiles_complete(self) -> None:
        self.assertEqual(set(self.pack.judge_profiles.keys()), set(JUDGE_ORDER))
        expected_q_nums = {
            "kant": list(range(30, 35)),
            "mill": list(range(35, 40)),
            "arendt": list(range(40, 45)),
        }
        for rid in JUDGE_ORDER:
            prof = self.pack.judge_profiles[rid]
            self.assertEqual(len(prof.books), 3, f"{rid} should cite 3 books")
            self.assertEqual([q.number for q in prof.questions], expected_q_nums[rid])
            self.assertTrue(prof.main_focus)
            self.assertTrue(prof.limits)
            self.assertTrue(prof.what_matters_most)

    def test_contracts_and_example_run_shape(self) -> None:
        for key in ("run_id", "mode", "status", "case_id", "advocates", "judges", "validations", "error", "audit"):
            self.assertIn(key, self.example_run)
        self.assertEqual(self.example_run["case_id"], "TRB-JS-001")
        self.assertEqual(self.example_run["status"], "incomplete")
        self.assertEqual(self.contracts["advocate"]["properties"]["role_id"]["enum"], list(ADVOCATE_ORDER))
        self.assertEqual(self.contracts["judge"]["properties"]["role_id"]["enum"], list(JUDGE_ORDER))
        self.assertEqual(
            self.contracts["judge"]["properties"]["verdict"]["enum"],
            ["JUSTIFIED", "NOT JUSTIFIED"],
        )
        self.assertEqual(
            self.contracts["validation"]["properties"]["semantic_status"]["enum"],
            ["not_run", "passed", "failed", "error"],
        )
        self.assertEqual(self.contracts["validation"]["properties"]["attempts"]["maximum"], 3)


if __name__ == "__main__":
    unittest.main()
