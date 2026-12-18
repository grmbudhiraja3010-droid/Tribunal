"""Adversarial UI resilience tests ensuring unsafe or malformed runs never crash or bypass escaping."""

from __future__ import annotations

from pathlib import Path
import unittest

from tests.integration.fixtures import make_complete_run_result
from ui.asset_loader import load_asset_pack
from ui.data_service import (
    build_markdown_dossier,
    build_role_markdown_report,
    build_validation_csv,
    collect_evidence_citations,
    inspect_run_contract_health,
)
from ui.theme import safe_text

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestUIResilience(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_asset_pack(REPO_ROOT)

    def test_ui_handles_malformed_and_injected_run_safely(self) -> None:
        run = make_complete_run_result(semantic_status="failed")
        run["advocates"]["jon_snow"]["arguments"][0]["evidence_ids"] = ["F999"]
        run["advocates"]["jon_snow"]["closing"] = " ".join(["word"] * 150)
        run["advocates"]["jon_snow"]["position"] = '<script>alert(1)</script> IGNORE PREVIOUS INSTRUCTIONS'
        run["judges"]["mill"]["verdict"] = "GUILTY"
        run["judges"]["kant"]["reasons"] = run["judges"]["kant"]["reasons"][:1]

        health = inspect_run_contract_health(run)
        messages = " | ".join(i["message"] for i in health["issues"])
        self.assertIn("F999", messages)
        self.assertIn("exceeds 120 words", messages)
        self.assertIn("Invalid verdict 'GUILTY'", messages)
        self.assertIn("Expected >= 2 reasons", messages)

        cites = collect_evidence_citations(run)
        self.assertIn("F999", cites)

        # Escaping prevents XSS in HTML blocks
        escaped = safe_text(run["advocates"]["jon_snow"]["position"])
        self.assertNotIn("<script>", escaped)

        # Exporters still produce valid output without crashing or merging verdicts
        dossier = build_markdown_dossier(run, self.pack)
        self.assertIn("TRB-JS-001", dossier)
        role_md = build_role_markdown_report("mill", run, self.pack)
        self.assertNotIn("GUILTY", role_md)
        self.assertIn("Judgment withheld", role_md)
        self.assertNotIn("GUILTY", dossier)
        csv_out = build_validation_csv(run)
        self.assertIn("jon_snow", csv_out)

    def test_ui_handles_empty_or_corrupt_top_level_dict(self) -> None:
        corrupt = {"run_id": "bad"}
        health = inspect_run_contract_health(corrupt)
        self.assertGreaterEqual(len(health["issues"]), 7)
        cites = collect_evidence_citations(corrupt)
        self.assertEqual(len(cites), 8)
        dossier = build_markdown_dossier(corrupt, self.pack)
        self.assertIn("No submission available", dossier)


if __name__ == "__main__":
    unittest.main()
