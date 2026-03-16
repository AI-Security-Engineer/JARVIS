#!/usr/bin/env python3
"""
JARVIS Framework - Test runner for metrics report (calendar period).

Runs the enforcement test suite in tests/test_metrics_report_calendar_period.py.
Requirements and validation rules are enforced by unittest assertions; a failed
assertion fails the run (exit 1). Do not state a rule without enforcement.

Usage:
  python3 Automation/test-metrics-report-calendar-period.py
  python3 -m pytest tests/test_metrics_report_calendar_period.py -v
  python3 -m unittest tests.test_metrics_report_calendar_period -v
"""

import sys
import unittest
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def main() -> int:
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName("tests.test_metrics_report_calendar_period")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
