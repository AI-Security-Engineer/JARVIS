"""
Base testing framework for JARVIS components.
"""

import unittest
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

from ..logging.logger import JarvisLogger
from ..error_control.handlers import ErrorHandler


class JarvisTestCase(unittest.TestCase):
    """Base test case for JARVIS components."""

    def setUp(self):
        """Set up test fixtures."""
        self.logger = JarvisLogger(context_name=f"test-{self.__class__.__name__}")
        self.error_handler = ErrorHandler(logger=self.logger)
        self.test_results = []

    def tearDown(self):
        """Clean up after test."""
        pass

    def log_test_result(self, test_name: str, passed: bool, message: str = "",
                       context: Dict[str, Any] = None):
        """Log test result."""
        result = {
            'test_name': test_name,
            'passed': passed,
            'message': message,
            'context': context or {},
            'timestamp': datetime.now().isoformat()
        }
        self.test_results.append(result)

        if passed:
            self.logger.info(test_name, f"Test passed: {message}", context)
        else:
            self.logger.error(test_name, f"Test failed: {message}", context)


class TestFramework:
    """Test framework for running and reporting tests."""

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else Path("test-reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = JarvisLogger(context_name="TestFramework")

    def run_tests(self, test_module, output_file: Optional[str] = None) -> Dict[str, Any]:
        """Run test suite and generate report."""
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(test_module)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)

        # Generate report
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_tests': result.testsRun,
            'successes': result.testsRun - len(result.failures) - len(result.errors),
            'failures': len(result.failures),
            'errors': len(result.errors),
            'skipped': len(result.skipped),
            'success_rate': round(
                (result.testsRun - len(result.failures) - len(result.errors)) /
                result.testsRun * 100, 2
            ) if result.testsRun > 0 else 0
        }

        if result.failures:
            report['failure_details'] = [
                {'test': str(f[0]), 'error': f[1]} for f in result.failures
            ]

        if result.errors:
            report['error_details'] = [
                {'test': str(e[0]), 'error': e[1]} for e in result.errors
            ]

        # Save report
        if output_file:
            report_path = self.output_dir / output_file
        else:
            report_path = self.output_dir / f"test-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"

        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        self.logger.info(
            "run_tests",
            f"Test suite complete. Success rate: {report['success_rate']}%",
            report
        )

        return report
