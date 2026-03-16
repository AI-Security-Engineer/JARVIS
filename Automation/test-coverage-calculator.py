#!/usr/bin/env python3
"""
Test Coverage Calculator

Calculates test coverage metrics including:
- Coverage by category
- Coverage by phase
- Historical coverage tracking
- Coverage gaps identification
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import defaultdict

# Add jarvis-common parent to path for package imports
jarvis_root = Path(__file__).parent.parent
sys.path.insert(0, str(jarvis_root))

# Simple fallback classes if imports fail
class JarvisLogger:
    def __init__(self, context_name):
        self.context_name = context_name
    def info(self, action, message, context=None):
        print(f"[INFO] {action}: {message}")
    def error(self, action, message, context=None):
        print(f"[ERROR] {action}: {message}")
    def warning(self, action, message, context=None):
        print(f"[WARNING] {action}: {message}")

class ErrorHandler:
    def __init__(self, logger=None):
        self.logger = logger
    def handle_error(self, error, action, context=None):
        if self.logger:
            self.logger.error(action, str(error), context)


class TestCoverageCalculator:
    """Calculates test coverage metrics."""

    def __init__(self, test_cases_file: Optional[str] = None, test_results_dir: Optional[str] = None):
        self.logger = JarvisLogger(context_name="TestCoverageCalculator")
        self.error_handler = ErrorHandler(logger=self.logger)

        # Test cases file
        if test_cases_file:
            self.test_cases_file = Path(test_cases_file)
        else:
            self.test_cases_file = Path("Shared-Outputs/assessment/jarvis-framework-test-cases-2026-01-08.md")

        # Test results directory
        if test_results_dir:
            self.test_results_dir = Path(test_results_dir)
        else:
            self.test_results_dir = Path("test-reports")

        self.test_results_dir.mkdir(parents=True, exist_ok=True)

    def parse_test_cases(self) -> Dict[str, Any]:
        """Parse test cases from markdown file."""
        test_cases = {
            "categories": defaultdict(list),
            "phases": defaultdict(list),
            "total": 0,
            "by_category": {},
            "by_phase": {}
        }

        try:
            if not self.test_cases_file.exists():
                self.logger.warning(
                    "parse_test_cases",
                    f"Test cases file not found: {self.test_cases_file}",
                    {}
                )
                return test_cases

            content = self.test_cases_file.read_text()

            # Parse test cases by category
            category_pattern = r'## Category (\d+): (.+?)\n\n(.*?)(?=## Category|\Z)'
            category_matches = re.finditer(category_pattern, content, re.DOTALL)

            for match in category_matches:
                category_num = match.group(1)
                category_name = match.group(2).strip()
                category_content = match.group(3)

                # Parse test cases in category
                test_pattern = r'### Test Case (\d+\.\d+): (.+?)\n\n(.*?)(?=### Test Case|\Z)'
                test_matches = re.finditer(test_pattern, category_content, re.DOTALL)

                for test_match in test_matches:
                    test_id = test_match.group(1)
                    test_name = test_match.group(2).strip()
                    test_content = test_match.group(3)

                    test_case = {
                        "test_id": test_id,
                        "test_name": test_name,
                        "category": category_name,
                        "category_num": category_num,
                        "content": test_content
                    }

                    # Determine phase
                    phase = self._determine_phase(test_id, category_name)
                    test_case["phase"] = phase

                    test_cases["categories"][category_name].append(test_case)
                    test_cases["phases"][phase].append(test_case)
                    test_cases["total"] += 1

            # Calculate by category
            for category, cases in test_cases["categories"].items():
                test_cases["by_category"][category] = len(cases)

            # Calculate by phase
            for phase, cases in test_cases["phases"].items():
                test_cases["by_phase"][phase] = len(cases)

            self.logger.info(
                "parse_test_cases",
                f"Parsed {test_cases['total']} test cases",
                {"categories": len(test_cases['categories']), "phases": len(test_cases['phases'])}
            )

        except Exception as e:
            self.error_handler.handle_error(e, "parse_test_cases", {})
            self.logger.error("parse_test_cases", f"Error parsing test cases: {e}", {})

        return test_cases

    def _determine_phase(self, test_id: str, category_name: str) -> str:
        """Determine test phase from test ID and category."""
        # Phase mapping based on test execution report
        phase_mapping = {
            "1.": "Phase 1: Foundation",
            "2.": "Phase 2: Analysis",
            "3.": "Phase 3: Integration",
            "4.": "Phase 4: Advanced",
            "5.": "Phase 5: End-to-End"
        }

        # Extract phase number from test ID
        phase_num = test_id.split('.')[0]
        return phase_mapping.get(phase_num, "Unknown Phase")

    def load_test_results(self) -> List[Dict[str, Any]]:
        """Load test results from JSON files."""
        results = []

        try:
            # Find all test result JSON files
            result_files = list(self.test_results_dir.glob("**/*.json"))

            for result_file in result_files:
                try:
                    with open(result_file, 'r') as f:
                        result_data = json.load(f)
                        result_data["source_file"] = str(result_file)
                        result_data["timestamp"] = result_file.stem.split('-')[-1] if '-' in result_file.stem else None
                        results.append(result_data)
                except json.JSONDecodeError:
                    self.logger.warning(
                        "load_test_results",
                        f"Invalid JSON in {result_file}",
                        {}
                    )
                    continue

            self.logger.info(
                "load_test_results",
                f"Loaded {len(results)} test result files",
                {}
            )

        except Exception as e:
            self.error_handler.handle_error(e, "load_test_results", {})

        return results

    def calculate_coverage(self, test_cases: Optional[Dict[str, Any]] = None,
                          test_results: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Calculate test coverage metrics."""
        if test_cases is None:
            test_cases = self.parse_test_cases()

        if test_results is None:
            test_results = self.load_test_results()

        coverage = {
            "timestamp": datetime.now().isoformat(),
            "total_test_cases": test_cases["total"],
            "coverage_by_category": {},
            "coverage_by_phase": {},
            "overall_coverage": 0,
            "executed_tests": 0,
            "passed_tests": 0,
            "failed_tests": 0,
            "skipped_tests": 0,
            "coverage_gaps": []
        }

        try:
            # Get valid test IDs from test cases (only count tests that are defined)
            valid_test_ids = set()
            for category, cases in test_cases["categories"].items():
                for case in cases:
                    valid_test_ids.add(case["test_id"])

            # Extract executed test IDs from results (only count valid test IDs)
            executed_test_ids = set()
            passed_test_ids = set()
            failed_test_ids = set()
            skipped_test_ids = set()

            for result in test_results:
                # Handle different result formats
                tests_to_process = []

                try:
                    # If result is a list of tests (flat format)
                    if isinstance(result, list):
                        tests_to_process = result
                    # If result is a dict with phases containing nested tests
                    elif isinstance(result, dict):
                        if "phases" in result:
                            phases = result["phases"]
                            # Handle phases as dict or list
                            if isinstance(phases, dict):
                                for phase_data in phases.values():
                                    if isinstance(phase_data, dict) and "tests" in phase_data:
                                        if isinstance(phase_data["tests"], list):
                                            tests_to_process.extend(phase_data["tests"])
                            elif isinstance(phases, list):
                                for phase_data in phases:
                                    if isinstance(phase_data, dict) and "tests" in phase_data:
                                        if isinstance(phase_data["tests"], list):
                                            tests_to_process.extend(phase_data["tests"])
                        # If result is a single test object (has test_id at top level)
                        elif "test_id" in result:
                            tests_to_process = [result]
                        # If result is a dict with a "results" key containing a list
                        elif "results" in result and isinstance(result["results"], list):
                            tests_to_process = result["results"]

                    # Process each test (only count tests that are in our test cases)
                    for test in tests_to_process:
                        if isinstance(test, dict) and "test_id" in test:
                            test_id = test["test_id"]
                            # Only count test IDs that are defined in our test cases
                            if test_id in valid_test_ids:
                                executed_test_ids.add(test_id)

                                # Handle different status formats (PASS/passed, FAIL/failed, etc.)
                                status = str(test.get("status", "")).lower()
                                if status in ["pass", "passed"]:
                                    passed_test_ids.add(test_id)
                                elif status in ["fail", "failed"]:
                                    failed_test_ids.add(test_id)
                                elif status in ["skip", "skipped"]:
                                    skipped_test_ids.add(test_id)
                except (KeyError, TypeError, AttributeError) as e:
                    # Skip malformed results
                    self.logger.warning(
                        "calculate_coverage",
                        f"Skipping malformed test result: {e}",
                        {"result_type": type(result).__name__}
                    )
                    continue

            coverage["executed_tests"] = len(executed_test_ids)
            coverage["passed_tests"] = len(passed_test_ids)
            coverage["failed_tests"] = len(failed_test_ids)
            coverage["skipped_tests"] = len(skipped_test_ids)

            # Calculate coverage by category
            for category, cases in test_cases["categories"].items():
                category_test_ids = {case["test_id"] for case in cases}
                executed_in_category = len(category_test_ids & executed_test_ids)
                total_in_category = len(category_test_ids)

                coverage["coverage_by_category"][category] = {
                    "total": total_in_category,
                    "executed": executed_in_category,
                    "passed": len(category_test_ids & passed_test_ids),
                    "failed": len(category_test_ids & failed_test_ids),
                    "skipped": len(category_test_ids & skipped_test_ids),
                    "coverage_percent": round((executed_in_category / total_in_category * 100) if total_in_category > 0 else 0, 2)
                }

            # Calculate coverage by phase
            for phase, cases in test_cases["phases"].items():
                phase_test_ids = {case["test_id"] for case in cases}
                executed_in_phase = len(phase_test_ids & executed_test_ids)
                total_in_phase = len(phase_test_ids)

                coverage["coverage_by_phase"][phase] = {
                    "total": total_in_phase,
                    "executed": executed_in_phase,
                    "passed": len(phase_test_ids & passed_test_ids),
                    "failed": len(phase_test_ids & failed_test_ids),
                    "skipped": len(phase_test_ids & skipped_test_ids),
                    "coverage_percent": round((executed_in_phase / total_in_phase * 100) if total_in_phase > 0 else 0, 2)
                }

            # Calculate overall coverage
            if test_cases["total"] > 0:
                coverage["overall_coverage"] = round(
                    (len(executed_test_ids) / test_cases["total"]) * 100, 2
                )

            # Identify coverage gaps
            all_test_ids = set()
            for cases in test_cases["categories"].values():
                all_test_ids.update(case["test_id"] for case in cases)

            missing_tests = all_test_ids - executed_test_ids
            coverage["coverage_gaps"] = sorted(list(missing_tests))

            self.logger.info(
                "calculate_coverage",
                f"Coverage calculated: {coverage['overall_coverage']}%",
                coverage
            )

        except Exception as e:
            self.error_handler.handle_error(e, "calculate_coverage", {})

        return coverage

    def save_coverage_report(self, coverage: Dict[str, Any], output_file: Optional[str] = None):
        """Save coverage report to file."""
        if output_file is None:
            output_file = self.test_results_dir / f"coverage-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(coverage, f, indent=2)

        self.logger.info(
            "save_coverage_report",
            f"Coverage report saved: {output_path}",
            {"overall_coverage": coverage["overall_coverage"]}
        )

        return output_path


if __name__ == "__main__":
    calculator = TestCoverageCalculator()

    # Parse test cases
    test_cases = calculator.parse_test_cases()

    # Calculate coverage
    coverage = calculator.calculate_coverage(test_cases)

    # Save report
    report_path = calculator.save_coverage_report(coverage)

    print(f"Test Coverage Report Generated: {report_path}")
    print(f"Overall Coverage: {coverage['overall_coverage']}%")
    print(f"Total Test Cases: {coverage['total_test_cases']}")
    print(f"Executed Tests: {coverage['executed_tests']}")
    print(f"Coverage Gaps: {len(coverage['coverage_gaps'])}")
