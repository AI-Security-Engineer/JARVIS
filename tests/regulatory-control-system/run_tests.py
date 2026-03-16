#!/usr/bin/env python3
"""
Test Runner for Regulatory Control System

Runs all tests and generates test report.

Author: JARVIS Framework
Date: 2026-01-14
"""

import unittest
import sys
from pathlib import Path
from datetime import datetime
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "Automation"))


def run_all_tests():
    """Run all regulatory control system tests."""
    # Discover and run tests
    loader = unittest.TestLoader()
    start_dir = Path(__file__).parent
    suite = loader.discover(start_dir, pattern='test_*.py')

    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Generate test report
    report = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'tests_run': result.testsRun,
        'failures': len(result.failures),
        'errors': len(result.errors),
        'skipped': len(result.skipped),
        'success': result.wasSuccessful(),
        'success_rate': ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100) if result.testsRun > 0 else 0
    }

    # Save report
    report_path = Path(__file__).parent.parent.parent / "test-reports" / "regulatory-control-system.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2))

    print(f"\n{'='*70}")
    print("Test Report Summary")
    print(f"{'='*70}")
    print(f"Tests Run: {report['tests_run']}")
    print(f"Failures: {report['failures']}")
    print(f"Errors: {report['errors']}")
    print(f"Skipped: {report['skipped']}")
    print(f"Success Rate: {report['success_rate']:.1f}%")
    print(f"Overall: {'✅ PASSED' if report['success'] else '❌ FAILED'}")
    print(f"{'='*70}")
    print(f"\nTest report saved to: {report_path}")

    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
