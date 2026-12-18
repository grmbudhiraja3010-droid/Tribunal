"""Integration tests for ui.data_service, ui.theme, report exports, and UI pages."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
import py_compile
import tempfile
import unittest

from tests.integration.fixtures import (
    make_complete_run_result,
    make_failed_advocate_run_result,
    make_partial_judge_failure_run_result,
)
from ui.asset_loader import ADVOCATE_ORDER, JUDGE_ORDER, load_asset_pack
from ui.data_service import (
    build_markdown_dossier,
    build_role_markdown_report,
    build_validation_csv,
    collect_evidence_citations,
    discover_run_audit_artifacts,
    discover_run_files,
    inspect_run_contract_health,
    load_example_run,
    word_count,
)
from ui.theme import get_judicial_css, render_judicial_table_html, safe_text

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestUIDataAndReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_asset_pack(REPO_ROOT)

    def test_example_run_health_and_exports(self) -> None:
        ex = load_example_run(REPO_ROOT)
        health = inspect_run_contract_health(ex)
        self.assertEqual(health["issues"], [])
        self.assertEqual(health["advocates_present"], [])
        self.assertEqual(health["judges_present"], [])

        dossier = build_markdown_dossier(ex, self.pack)
        self.assertIn("TRB-JS-001", dossier)
        self.assertIn("Verdicts remain apart and are never merged", dossier)
        self.assertNotIn("FINAL VERDICT", dossier.upper())

        csv_text = build_validation_csv(ex)
        rows = list(csv.reader(io.StringIO(csv_text)))
        self.assertEqual(rows[0][0], "role_id")
        self.assertEqual(rows[1][4], "EMPTY_RUN")

    def test_complete_run_health_citations_and_no_aggregate_verdict(self) -> None:
        run = make_complete_run_result(semantic_status="passed")
        health = inspect_run_contract_health(run)
        self.assertEqual(health["issues"], [])
        self.assertEqual(health["advocates_present"], list(ADVOCATE_ORDER))
        self.assertEqual(health["judges_present"], list(JUDGE_ORDER))

        cites = collect_evidence_citations(run)
        for fid in ("F11", "F12", "F13", "F14", "F15", "F16", "F17", "F18"):
            self.assertGreaterEqual(len(cites[fid]), 1, f"Expected citations for {fid}")

        dossier = build_markdown_dossier(run, self.pack)
        for rid in ADVOCATE_ORDER + JUDGE_ORDER:
            self.assertIn(rid, dossier)
        self.assertNotIn("AGGREGATE VERDICT", dossier.upper())
        self.assertNotIn("MAJORITY VERDICT", dossier.upper())

        for rid in ADVOCATE_ORDER + JUDGE_ORDER:
            role_md = build_role_markdown_report(rid, run, self.pack)
            self.assertIn(rid, role_md)

    def test_failed_advocate_blocks_all_judges_and_partial_judge_preserves_others(self) -> None:
        adv_fail = make_failed_advocate_run_result()
        health_adv = inspect_run_contract_health(adv_fail)
        self.assertEqual(health_adv["issues"], [])
        self.assertEqual(health_adv["judges_present"], [])

        # If judges WERE present despite failed advocate, contract health must flag it
        bad_adv_fail = make_failed_advocate_run_result()
        bad_adv_fail["judges"]["kant"] = make_complete_run_result()["judges"]["kant"]
        bad_health = inspect_run_contract_health(bad_adv_fail)
        self.assertTrue(any("judgments are present despite a failed advocate" in i["message"] for i in bad_health["issues"]))

        partial = make_partial_judge_failure_run_result()
        health_partial = inspect_run_contract_health(partial)
        self.assertEqual(health_partial["issues"], [])
        self.assertEqual(health_partial["judges_present"], ["kant", "arendt"])
        self.assertEqual(health_partial["not_run_semantic_roles"], list(ADVOCATE_ORDER) + list(JUDGE_ORDER))

    def test_run_discovery_and_audit_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            run_dir = tmp_root / "runs" / "run-2026-01"
            run_dir.mkdir(parents=True)
            (run_dir / "result.json").write_text(json.dumps(make_complete_run_result()), encoding="utf-8")
            (run_dir / "kant_audit.json").write_text(json.dumps({"role_id": "kant", "attempts": 1}), encoding="utf-8")
            (run_dir / "events.log").write_text("attempt=1 valid=true\n", encoding="utf-8")

            found = discover_run_files(tmp_root)
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0].parent.name, "run-2026-01")

            artifacts = discover_run_audit_artifacts("run-2026-01", tmp_root)
            names = [a["name"] for a in artifacts]
            self.assertIn("kant_audit.json", names)
            self.assertIn("events.log", names)

    def test_theme_colors_and_xss_escaping(self) -> None:
        css = get_judicial_css()
        self.assertIn("#0F1E36", css)  # Navy blue
        self.assertIn("#FAF7F0", css)  # Ivory
        self.assertIn("#B59449", css)  # Muted gold

        escaped = safe_text('<script>alert("xss")</script>')
        self.assertNotIn("<script>", escaped)
        self.assertIn("&lt;script&gt;", escaped)

        tbl = render_judicial_table_html(["Role", "Status"], [["kant", "<bad>"]])
        self.assertIn("judicial-table", tbl)
        self.assertIn("&lt;bad&gt;", tbl)

    def test_mock_dossier_contains_offline_fixture_disclaimer(self) -> None:
        run = make_complete_run_result(semantic_status="not_run")
        run["audit"]["model"] = "offline-fixture"
        dossier = build_markdown_dossier(run, self.pack)
        self.assertIn("OFFLINE MOCK FIXTURE NOTICE", dossier)
        role_md = build_role_markdown_report("kant", run, self.pack)
        self.assertIn("OFFLINE MOCK FIXTURE", role_md)

    def test_word_count_utility(self) -> None:
        self.assertEqual(word_count(""), 0)
        self.assertEqual(word_count("one two   three\nfour"), 4)

    def test_all_ui_python_files_compile_cleanly(self) -> None:
        targets = [REPO_ROOT / "app.py"] + sorted((REPO_ROOT / "ui").rglob("*.py"))
        for path in targets:
            py_compile.compile(str(path), doraise=True)


if __name__ == "__main__":
    unittest.main()
