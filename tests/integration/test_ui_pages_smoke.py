"""Actual Streamlit AppTest and page smoke tests against the updated Session 4 backend."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import types
import unittest

from tests.integration.fixtures import (
    make_complete_run_result,
    make_failed_advocate_run_result,
    make_partial_judge_failure_run_result,
)
from ui.asset_loader import load_asset_pack
from ui.data_service import get_charge_sheet_template, load_example_run, make_failed_run_payload

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestUIPagesSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_asset_pack(REPO_ROOT)

    def test_streamlit_apptest_actual_navigation_and_mock_run(self) -> None:
        """Exercise the real Streamlit runtime via streamlit.testing.v1.AppTest."""
        from streamlit.testing.v1 import AppTest

        at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
        at.run()
        self.assertFalse(at.exception, f"Initial AppTest raised: {at.exception}")

        # Execute a fresh offline mock run through the primary case action
        run_btn = next(b for b in at.button if b.label == "Explore offline demonstration")
        run_btn.click()
        at.run()
        self.assertFalse(at.exception, f"Run Tribunal raised: {at.exception}")
        self.assertEqual(at.session_state["run_data"]["mode"], "mock")
        self.assertEqual(at.session_state["run_data"]["execution_state"], "COMPLETED")
        self.assertEqual(len(at.session_state["run_data"]["judges"]), 3)

        # All seven original functions are grouped into four sections.
        page_options = list(next(r for r in at.radio if r.label == "Navigation").options)
        self.assertEqual(page_options, ["The case", "Arguments", "Judgments", "Evaluation and audit"])
        for page_name in page_options:
            nav_radio = next(r for r in at.radio if r.label == "Navigation")
            nav_radio.set_value(page_name)
            at.run()
            self.assertFalse(at.exception, f"Page '{page_name}' raised: {at.exception}")
            if page_name != "The case":
                self.assertFalse(any(r.label == "Charge sheet" for r in at.radio))
            if page_name == "Judgments":
                # Verify all 3 judges render simultaneously side by side (no tabs)
                self.assertEqual(len(at.tabs), 0)
                rendered_html = "\n".join(m.value for m in at.markdown)
                self.assertIn("Judge A", rendered_html)
                self.assertIn("Judge B", rendered_html)
                self.assertIn("Judge C", rendered_html)
                self.assertIn("VERDICT: JUSTIFIED", rendered_html)
                self.assertIn("VERDICT: NOT JUSTIFIED", rendered_html)

        # The demonstration requires a valid sheet when upload is selected.
        next(b for b in at.button if b.label == "Start New Tribunal").click().run()
        self.assertEqual(at.radio(key="tribunal_page").value, "The case")
        input_radio = next(r for r in at.radio if r.label == "Charge sheet")
        input_radio.set_value("Upload a charge sheet")
        at.run()
        self.assertFalse(at.exception)
        run_btn_disabled = next(b for b in at.button if b.label == "Explore offline demonstration")
        self.assertTrue(run_btn_disabled.disabled)

        # Switch to Example Schema illustration via button (inspection only)
        ex_btn = next(b for b in at.button if "Example Schema" in b.label)
        ex_btn.click()
        at.run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["run_data"]["run_id"], "example-not-a-real-run")

    def test_all_seven_pages_render_across_failure_and_partial_states(self) -> None:
        """Verify explicit FAILED, PARTIAL_FAILURE, and completed states across all 7 renderers."""
        from streamlit.testing.v1 import AppTest

        states = [
            load_example_run(REPO_ROOT),
            make_complete_run_result(semantic_status="passed"),
            make_failed_advocate_run_result(),
            make_partial_judge_failure_run_result(),
            make_failed_run_payload("live", "Simulated live failure; no mock substitution."),
        ]
        states[2]["execution_state"] = "FAILED"
        states[3]["execution_state"] = "PARTIAL_FAILURE"

        for payload in states:
            at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
            at.session_state["run_data"] = payload
            at.session_state["run_source_label"] = payload["run_id"]
            at.run()
            self.assertFalse(at.exception)
            nav_radio = next(r for r in at.radio if r.label == "Navigation")
            for page_name in ("The case", "Arguments", "Judgments", "Evaluation and audit"):
                nav_radio = next(r for r in at.radio if r.label == "Navigation")
                nav_radio.set_value(page_name)
                at.run()
                self.assertFalse(at.exception, f"State {payload['run_id']} failed on {page_name}: {at.exception}")

    @staticmethod
    def _inconsistent_saved_result():
        payload = make_complete_run_result()
        payload["status"] = "incomplete"
        payload["execution_state"] = "PARTIAL_FAILURE"
        payload["agent_states"] = {"kant": "FAILED"}
        payload["validations"]["kant"]["valid"] = False
        payload["validations"]["kant"]["semantic_status"] = "failed"
        payload["judges"]["kant"]["verdict"] = "NOT JUSTIFIED"
        payload["judges"]["mill"]["verdict"] = "JUSTIFIED"
        payload["judges"]["arendt"]["verdict"] = "JUSTIFIED"
        return payload

    def test_failed_judge_with_inconsistent_saved_output_is_flagged(self) -> None:
        from ui.data_service import inspect_run_contract_health
        health = inspect_run_contract_health(self._inconsistent_saved_result())
        self.assertTrue(any("judges.kant" in issue["path"] for issue in health["issues"]),
                        "The contract check must flag a judgment attached to a failed judge.")

    def test_failed_judge_is_omitted_from_display_and_exports(self) -> None:
        from ui.data_service import build_markdown_dossier, build_role_markdown_report, result_for_display
        payload = self._inconsistent_saved_result()
        snapshot = result_for_display(payload)
        self.assertNotIn("kant", snapshot["judges"])
        self.assertIn("kant", payload["judges"], "Display filtering must not mutate the original audit record.")
        self.assertEqual(set(snapshot["judges"]), {"mill", "arendt"})
        self.assertNotIn("NOT JUSTIFIED", build_role_markdown_report("kant", payload, self.pack))
        self.assertNotIn("NOT JUSTIFIED", build_markdown_dossier(payload, self.pack))

    def test_failed_judge_with_inconsistent_saved_output_shows_no_verdict(self) -> None:
        """An untrusted saved result must not turn a failed agent into a ruling."""
        from streamlit.testing.v1 import AppTest
        payload = self._inconsistent_saved_result()
        at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
        at.session_state["run_data"] = payload
        at.session_state["run_source_label"] = "Inconsistent saved run fixture"
        at.run()
        next(r for r in at.radio if r.label == "Navigation").set_value("Judgments")
        at.run()
        self.assertFalse(at.exception)
        verdicts = [m.value for m in at.markdown if "VERDICT:" in m.value and "verdict-seal" in m.value]
        self.assertFalse(any("VERDICT: NOT JUSTIFIED" in value for value in verdicts),
                         "A failed judge's verdict must not be rendered.")
        self.assertTrue(any("FAILED" in m.value for m in at.markdown))

    def test_unverified_uploaded_result_is_not_presented_as_verified_live_execution(self) -> None:
        """An uploaded JSON file can assert any mode and is not proof of origin."""
        from streamlit.testing.v1 import AppTest
        payload = make_complete_run_result()
        payload.update(mode="live", status="completed", execution_state="COMPLETED")
        payload["audit"]["model"] = "example-model"
        at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
        at.session_state["run_data"] = payload
        at.session_state["run_source_label"] = "Inspected Result: unverified.json"
        at.run()
        self.assertFalse(at.exception)
        messages = "\n".join(str(item.value) for item in at.success)
        self.assertNotIn("Results come from live model execution", messages)

    def test_uploaded_results_are_labeled_unverified_in_all_modes(self) -> None:
        from streamlit.testing.v1 import AppTest
        for mode in ("mock", "live"):
            with self.subTest(mode=mode):
                payload = make_complete_run_result()
                payload.update(mode=mode, status="completed", execution_state="COMPLETED")
                at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
                at.session_state["run_data"] = payload
                at.session_state["run_source_label"] = "Inspected Result: unverified.json"
                at.run()
                self.assertFalse(at.exception)
                self.assertTrue(any("UNVERIFIED RESULT FILE" in str(item.value) for item in at.info))
                self.assertFalse(any("deterministic offline wiring fixtures" in str(item.value) for item in at.warning))

    def test_unverified_result_provenance_carries_into_report_preview(self) -> None:
        from streamlit.testing.v1 import AppTest
        payload = make_complete_run_result()
        payload.update(mode="live", status="completed", execution_state="COMPLETED")
        at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
        at.session_state["run_data"] = payload
        at.session_state["run_source_label"] = "Inspected Result: unverified.json"
        at.run()
        next(r for r in at.radio if r.label == "Navigation").set_value("Evaluation and audit")
        at.run()
        self.assertFalse(at.exception)
        self.assertTrue(any("UNVERIFIED SOURCE" in str(item.value) for item in at.markdown))

    def test_unverified_mock_claim_is_not_presented_as_proven_fixture_in_exports(self) -> None:
        from ui.data_service import build_markdown_dossier, build_role_markdown_report
        payload = make_complete_run_result()
        payload["mode"] = "mock"
        self.assertNotIn("OFFLINE MOCK FIXTURE", build_markdown_dossier(payload, self.pack, unverified=True))
        self.assertNotIn("OFFLINE MOCK FIXTURE", build_role_markdown_report("kant", payload, self.pack, unverified=True))

    def test_malformed_inspected_result_fails_safely_without_crashing(self) -> None:
        """Syntactically valid JSON can still have an invalid result shape."""
        from streamlit.testing.v1 import AppTest
        payload = {"run_id": "bad", "mode": "mock", "status": "incomplete", "case_id": "TRB-JS-001",
                   "advocates": {}, "judges": "invalid", "validations": {}, "audit": {}, "error": "Untrusted result"}
        at = AppTest.from_file(str(REPO_ROOT / "app.py"), default_timeout=20)
        at.session_state["run_data"] = payload
        at.session_state["run_source_label"] = "Inspected Result: invalid.json"
        at.run()
        self.assertFalse(at.exception, "The app must reject or safely display malformed inspected results.")


if __name__ == "__main__":
    unittest.main()
