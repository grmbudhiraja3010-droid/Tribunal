"""Integration tests for backend contract, charge-sheet validation, and fail-closed live/mock execution."""

from __future__ import annotations

from copy import deepcopy
import importlib
import inspect
from pathlib import Path
import tempfile
import unittest

from tests.integration.fixtures import make_complete_run_result
from ui.data_service import (
    get_charge_sheet_template,
    is_backend_available,
    try_run_backend_tribunal,
    validate_charge_sheet_input,
    validate_result_input,
)


class TestBackendContractIntegration(unittest.TestCase):
    def test_result_input_validation_rejects_malformed_nested_shapes(self) -> None:
        valid = make_complete_run_result()
        self.assertTrue(validate_result_input(valid)[0])
        for field, bad in (("judges", "invalid"), ("advocates", []), ("validations", "invalid"), ("audit", [])):
            payload = deepcopy(valid)
            payload[field] = bad
            self.assertFalse(validate_result_input(payload)[0], field)
        self.assertFalse(validate_result_input(["not a result object"])[0])

    def test_mock_semantic_review_is_rejected_without_provider_calls(self) -> None:
        """The frontend wrapper must preserve backend configuration constraints."""
        from src.mock import MockProvider
        class Recorder(MockProvider):
            def __init__(self): self.calls = 0
            async def generate(self, *args, **kwargs):
                self.calls += 1
                return await super().generate(*args, **kwargs)
        provider = Recorder()
        result, _ = try_run_backend_tribunal(mode="mock", semantic_review=True, provider=provider)
        self.assertEqual(result["execution_state"], "FAILED")
        self.assertEqual(provider.calls, 0)

    def test_frontend_graceful_fallback_when_backend_unavailable(self) -> None:
        if is_backend_available():
            self.skipTest("Backend is already available; fallback-when-absent path not applicable.")
        result, msg = try_run_backend_tribunal(mode="mock", semantic_review=False)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["execution_state"], "FAILED")
        self.assertIn("unavailable", msg.lower())

    def test_backend_orchestrator_signature_and_offline_mock_execution(self) -> None:
        if not is_backend_available():
            self.skipTest("Backend src.orchestrator.run_tribunal not yet implemented.")

        orchestrator = importlib.import_module("src.orchestrator")
        fn = orchestrator.run_tribunal
        self.assertTrue(inspect.iscoroutinefunction(fn), "run_tribunal must be an async function per API_CONTRACT.md")
        sig = inspect.signature(fn)
        self.assertIn("settings", sig.parameters)
        self.assertIn("provider", sig.parameters)
        self.assertIn("charge_sheet", sig.parameters)

        template = get_charge_sheet_template()
        self.assertIsNotNone(template)
        with tempfile.TemporaryDirectory() as tmp:
            result, msg = try_run_backend_tribunal(
                mode="mock",
                semantic_review=False,
                repo_root=Path(tmp),
                charge_sheet=template,
            )
            self.assertEqual(result["mode"], "mock", msg)
            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["execution_state"], "COMPLETED")
            self.assertEqual(result["case_id"], "TRB-JS-001")
            self.assertEqual(set(result["agent_states"].values()), {"COMPLETED"})

    def test_charge_sheet_prevalidation_rejects_invalid_and_result_files(self) -> None:
        template = get_charge_sheet_template()
        self.assertIsNotNone(template)
        ok, msg, accepted = validate_charge_sheet_input(template)
        self.assertTrue(ok, msg)
        self.assertIsNotNone(accepted)

        # Reject result.json uploaded into charge-sheet slot
        ok_res, msg_res, _ = validate_charge_sheet_input(make_complete_run_result())
        self.assertFalse(ok_res)
        self.assertIn("result artifact", msg_res.lower())

        # Reject altered fact text, wrong case_id, extra fields
        altered = deepcopy(template)
        altered["facts"][0]["original_text"] += " tampered"
        self.assertFalse(validate_charge_sheet_input(altered)[0])

        wrong_case = deepcopy(template)
        wrong_case["case_id"] = "OTHER"
        self.assertFalse(validate_charge_sheet_input(wrong_case)[0])

        extra_field = deepcopy(template)
        extra_field["extra"] = "not allowed"
        self.assertFalse(validate_charge_sheet_input(extra_field)[0])

    def test_live_failure_never_substitutes_mock_or_example_run(self) -> None:
        from unittest.mock import patch
        from src.config import Settings
        from src.orchestrator import run_tribunal
        import asyncio

        class FailingProvider:
            async def generate(self, *args, **kwargs):
                raise RuntimeError("Simulated live provider outage with Bearer sk-or-v1-secret123")

        with tempfile.TemporaryDirectory() as tmp:
            # 1. Failing live provider via orchestrator -> execution_state='FAILED', mode='live', no mock substitution
            settings = Settings(mode="live", api_key="synthetic-key", model="synthetic/model", runs_dir=Path(tmp))
            raw_res = asyncio.run(run_tribunal(settings, provider=FailingProvider()))
            self.assertEqual(raw_res.mode, "live")
            self.assertEqual(raw_res.execution_state, "FAILED")
            self.assertEqual(raw_res.status, "incomplete")
            self.assertEqual(raw_res.advocates, {})
            self.assertEqual(raw_res.judges, {})

            # 2. Frontend wrapper with FailingProvider injected -> FAILED, never example_run.json or mock
            with patch("src.config.Settings", return_value=settings):
                failed_payload, notice = try_run_backend_tribunal(
                    mode="live",
                    semantic_review=False,
                    repo_root=Path(tmp),
                    charge_sheet=get_charge_sheet_template(),
                    provider=FailingProvider(),
                )
            self.assertEqual(failed_payload["mode"], "live")
            self.assertEqual(failed_payload["execution_state"], "FAILED")
            self.assertNotEqual(failed_payload["run_id"], "example-not-a-real-run")
            self.assertEqual(failed_payload["advocates"], {})
            self.assertEqual(failed_payload["judges"], {})

            # 3. Frontend wrapper when orchestrator itself raises -> explicit FAILED payload, secret redacted
            with patch("src.config.Settings", return_value=settings), patch(
                "src.orchestrator.run_tribunal",
                side_effect=RuntimeError("Outage with Bearer sk-or-v1-secret123"),
            ):
                exc_payload, exc_notice = try_run_backend_tribunal(
                    mode="live",
                    semantic_review=False,
                    repo_root=Path(tmp),
                    charge_sheet=get_charge_sheet_template(),
                    provider=FailingProvider(),
                )
            self.assertEqual(exc_payload["mode"], "live")
            self.assertEqual(exc_payload["status"], "failed")
            self.assertEqual(exc_payload["execution_state"], "FAILED")
            self.assertNotIn("sk-or-v1-secret123", exc_notice)
            self.assertNotIn("sk-or-v1-secret123", exc_payload["error"])


if __name__ == "__main__":
    unittest.main()
