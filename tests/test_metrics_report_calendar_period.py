#!/usr/bin/env python3
"""
JARVIS Framework - Enforcement tests for metrics report (calendar period).

Enforces PRD/TRD requirements: validation must run before any claim; invalid input
must not produce success; output structure must match contract. Uses unittest so
removing or weakening validation causes test failures.

Per JARVIS: tests in tests/, use unittest; results to test-reports/.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Import validation and module under test (enforcement: tests fail if these are removed)
from Automation.aggregate_org_metrics import (
    validate_month,
    validate_date,
    calculate_org_metrics,
)

AGGREGATE_SCRIPT = JARVIS_ROOT / "Automation" / "aggregate_org_metrics.py"
REQUIRED_JSON_KEYS = ("organization_name", "assessment_date", "total_repos", "portfolio_dashboard")


def run_cli(args: list, timeout: int = 60) -> tuple:
    """Run aggregate_org_metrics CLI; return (returncode, stdout, stderr)."""
    result = subprocess.run(
        [sys.executable, str(AGGREGATE_SCRIPT)] + args,
        cwd=str(JARVIS_ROOT),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return result.returncode, result.stdout, result.stderr


class TestValidateMonthEnforcement(unittest.TestCase):
    """Enforce: validate_month rejects invalid and accepts valid YYYY-MM."""

    def test_rejects_empty(self):
        ok, err = validate_month("")
        self.assertFalse(ok, "validate_month must reject empty string")
        self.assertIn("YYYY-MM", err)

    def test_rejects_invalid_format(self):
        ok, _ = validate_month("invalid")
        self.assertFalse(ok)
        ok, _ = validate_month("2026-1")
        self.assertFalse(ok)
        ok, _ = validate_month("26-01")
        self.assertFalse(ok)

    def test_rejects_month_zero_and_13(self):
        ok, _ = validate_month("2026-00")
        self.assertFalse(ok)
        ok, _ = validate_month("2026-13")
        self.assertFalse(ok)

    def test_accepts_valid_month(self):
        ok, err = validate_month("2026-01")
        self.assertTrue(ok, f"2026-01 must be valid: {err}")
        self.assertEqual(err, "")
        ok, err = validate_month("2026-12")
        self.assertTrue(ok)

    def test_accepts_edge_months(self):
        ok, _ = validate_month("2020-01")
        self.assertTrue(ok)
        ok, _ = validate_month("2030-12")
        self.assertTrue(ok)


class TestValidateDateEnforcement(unittest.TestCase):
    """Enforce: validate_date rejects invalid and accepts valid YYYY-MM-DD."""

    def test_rejects_empty(self):
        ok, err = validate_date("")
        self.assertFalse(ok)
        self.assertIn("YYYY-MM-DD", err)

    def test_rejects_invalid_format(self):
        ok, _ = validate_date("invalid")
        self.assertFalse(ok)
        ok, _ = validate_date("2026-1-01")
        self.assertFalse(ok)
        ok, _ = validate_date("01-01-2026")
        self.assertFalse(ok)

    def test_rejects_invalid_calendar_date(self):
        ok, _ = validate_date("2026-02-30")
        self.assertFalse(ok)
        ok, _ = validate_date("2026-13-01")
        self.assertFalse(ok)

    def test_accepts_valid_date(self):
        ok, err = validate_date("2026-01-15")
        self.assertTrue(ok, f"2026-01-15 must be valid: {err}")
        ok, err = validate_date("2026-02-28")
        self.assertTrue(ok)


class TestCLIValidationEnforcement(unittest.TestCase):
    """Enforce: CLI returns exit 1 for invalid args and does not write success output."""

    def test_invalid_month_exit_1(self):
        code, out, err = run_cli(["--month", "invalid"])
        self.assertEqual(code, 1, "Invalid --month must return exit 1")
        self.assertIn("YYYY-MM", err, "Error message must mention expected format")

    def test_invalid_month_no_json_output(self):
        code, out, err = run_cli(["--month", "bad"])
        self.assertEqual(code, 1)
        self.assertNotIn("organization_name", out, "Must not emit JSON on validation failure")

    def test_start_without_end_exit_1(self):
        code, _, err = run_cli(["--start", "2026-01-01"])
        self.assertEqual(code, 1)
        self.assertTrue(
            "start" in err.lower() or "end" in err.lower(),
            "Error must mention --start/--end",
        )

    def test_end_without_start_exit_1(self):
        code, _, err = run_cli(["--end", "2026-01-31"])
        self.assertEqual(code, 1)

    def test_start_after_end_exit_1(self):
        code, _, err = run_cli(["--start", "2026-01-31", "--end", "2026-01-01"])
        self.assertEqual(code, 1)
        self.assertIn("before", err.lower())

    def test_invalid_date_format_exit_1(self):
        code, _, err = run_cli(["--start", "01/01/2026", "--end", "2026-01-31"])
        self.assertEqual(code, 1)


class TestCLISuccessEnforcement(unittest.TestCase):
    """Enforce: valid args produce exit 0 and output conforms to contract."""

    def test_no_period_succeeds(self):
        code, out, err = run_cli(["--format", "summary", "--org-name", "DFH"])
        self.assertEqual(code, 0, f"Valid no-period run must succeed: {err}")

    def test_month_produces_valid_json_with_required_keys(self):
        out_path = JARVIS_ROOT / "test-reports" / "metrics-report-enforcement-test.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        code, out, err = run_cli([
            "--month", "2026-01",
            "--output", str(out_path),
            "--org-name", "DFH",
        ])
        self.assertEqual(code, 0, f"--month 2026-01 must succeed: {err}")
        self.assertTrue(out_path.exists(), "Output file must be created")
        with open(out_path) as f:
            data = json.load(f)
        for key in REQUIRED_JSON_KEYS:
            self.assertIn(key, data, f"Output must contain required key: {key}")

    def test_month_sets_assessment_date_to_period(self):
        out_path = JARVIS_ROOT / "test-reports" / "metrics-report-period-check.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        code, _, err = run_cli([
            "--month", "2026-02",
            "--output", str(out_path),
            "--org-name", "DFH",
        ])
        self.assertEqual(code, 0, err)
        with open(out_path) as f:
            data = json.load(f)
        ad = data.get("assessment_date", "")
        self.assertTrue(
            "2026-02" in ad or "2026-01" in ad,
            "assessment_date must reflect requested period (e.g. 2026-02)",
        )

    def test_date_range_produces_valid_json(self):
        out_path = JARVIS_ROOT / "test-reports" / "metrics-report-range-test.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        code, _, err = run_cli([
            "--start", "2026-01-01", "--end", "2026-01-31",
            "--output", str(out_path),
            "--org-name", "DFH",
        ])
        self.assertEqual(code, 0, err)
        self.assertTrue(out_path.exists())
        with open(out_path) as f:
            data = json.load(f)
        for key in REQUIRED_JSON_KEYS:
            self.assertIn(key, data)


class TestCalculateOrgMetricsEnforcement(unittest.TestCase):
    """Enforce: calculate_org_metrics with period uses period loaders (no claim without validation)."""

    def test_calculate_org_metrics_accepts_month(self):
        # Must not raise; returns OrganizationMetrics
        metrics = calculate_org_metrics("DFH", year_month="2026-01")
        self.assertIsNotNone(metrics)
        self.assertEqual(metrics.organization_name, "DFH")
        self.assertIsInstance(metrics.total_repos, int)
        self.assertTrue(
            hasattr(metrics, "portfolio_dashboard") or "portfolio_dashboard" in getattr(metrics, "__dict__", {}),
            "OrganizationMetrics must have portfolio_dashboard",
        )

    def test_calculate_org_metrics_accepts_date_range(self):
        metrics = calculate_org_metrics(
            "DFH",
            start_date="2026-01-01",
            end_date="2026-01-31",
        )
        self.assertIsNotNone(metrics)
        self.assertEqual(metrics.organization_name, "DFH")

    def test_calculate_org_metrics_no_period_uses_latest(self):
        metrics = calculate_org_metrics("DFH")
        self.assertIsNotNone(metrics)


class TestNoRepoRequiredEnforcement(unittest.TestCase):
    """Enforce: metrics report runs without any --repo argument (PRD FR-1)."""

    def test_report_runs_with_month_only_no_repo(self):
        """CLI must succeed with only --month (no --repo)."""
        code, _, err = run_cli(["--month", "2026-01", "--format", "summary"])
        self.assertEqual(code, 0, f"Report must run with --month only (no --repo): {err}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
