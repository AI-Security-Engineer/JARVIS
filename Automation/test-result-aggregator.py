#!/usr/bin/env python3
"""
JARVIS Framework Test Result Aggregator

Aggregates test execution results from multiple runs, calculates metrics,
and prepares data for reporting.

Usage:
    python3 Automation/test-result-aggregator.py [--input INPUT_DIR] [--output OUTPUT_FILE]

Author: JARVIS Framework Team
Date: January 08, 2026
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add jarvis-common to path
sys.path.insert(0, str(Path(__file__).parent.parent / "jarvis-common"))

try:
    from jarvis_common.logging.logger import JarvisLogger
except ImportError:
    class JarvisLogger:
        def __init__(self, context_name: str):
            self.context_name = context_name
        def info(self, action: str, message: str, context: Dict = None):
            print(f"[INFO] {action}: {message}")


class TestResultAggregator:
    """Aggregates test execution results from multiple runs."""

    def __init__(self, input_dir: Optional[str] = None):
        """Initialize test result aggregator.

        Args:
            input_dir: Directory containing test result JSON files (default: test-reports/)
        """
        self.input_dir = Path(input_dir) if input_dir else Path("test-reports")
        self.logger = JarvisLogger(context_name="TestResultAggregator")

    def load_results(self, result_file: Optional[str] = None) -> List[Dict[str, Any]]:
        """Load test results from JSON file(s).

        Args:
            result_file: Specific result file to load (optional)

        Returns:
            List of test result dictionaries
        """
        results = []

        if result_file:
            # Load specific file
            result_path = Path(result_file)
            if not result_path.is_absolute():
                result_path = self.input_dir / result_path

            if result_path.exists():
                with open(result_path, 'r') as f:
                    data = json.load(f)
                    results.append(data)
            else:
                self.logger.info("load_results", f"Result file not found: {result_path}")
        else:
            # Load all result files
            for result_file in sorted(self.input_dir.glob("test-execution-results-*.json")):
                try:
                    with open(result_file, 'r') as f:
                        data = json.load(f)
                        results.append(data)
                    self.logger.info("load_results", f"Loaded results from {result_file.name}")
                except Exception as e:
                    self.logger.info("load_results", f"Error loading {result_file.name}: {str(e)}")

        return results

    def aggregate_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate test results from multiple runs.

        Args:
            results: List of test result dictionaries

        Returns:
            Aggregated results dictionary
        """
        if not results:
            return {
                "aggregation_time": datetime.now().isoformat(),
                "total_runs": 0,
                "summary": {},
                "phases": {},
                "tests": {},
                "trends": {}
            }

        aggregated = {
            "aggregation_time": datetime.now().isoformat(),
            "total_runs": len(results),
            "runs": [],
            "summary": {
                "total_tests": 0,
                "total_passed": 0,
                "total_failed": 0,
                "total_skipped": 0,
                "total_partial": 0,
                "average_pass_rate": 0.0,
                "average_execution_time": 0.0
            },
            "phases": {},
            "tests": {},
            "trends": {
                "pass_rate_over_time": [],
                "execution_time_over_time": []
            }
        }

        # Aggregate by run
        total_execution_time = 0.0
        total_pass_rate = 0.0

        for run_data in results:
            run_summary = {
                "timestamp": run_data.get("execution", {}).get("start_time", ""),
                "execution_time": run_data.get("execution", {}).get("execution_time", 0),
                "summary": {}
            }

            # Calculate run summary
            run_total = 0
            run_passed = 0
            run_failed = 0
            run_skipped = 0
            run_partial = 0

            # Aggregate from phases
            for phase_id, phase_data in run_data.get("phases", {}).items():
                phase_summary = phase_data.get("summary", {})
                run_total += phase_summary.get("total", 0)
                run_passed += phase_summary.get("passed", 0)
                run_failed += phase_summary.get("failed", 0)
                run_skipped += phase_summary.get("skipped", 0)
                run_partial += phase_summary.get("partial", 0)

                # Track phase-level aggregation
                if phase_id not in aggregated["phases"]:
                    aggregated["phases"][phase_id] = {
                        "phase_name": phase_data.get("phase_name", ""),
                        "runs": 0,
                        "total_tests": 0,
                        "total_passed": 0,
                        "total_failed": 0,
                        "total_skipped": 0,
                        "total_partial": 0,
                        "average_pass_rate": 0.0,
                        "average_execution_time": 0.0
                    }

                phase_agg = aggregated["phases"][phase_id]
                phase_agg["runs"] += 1
                phase_agg["total_tests"] += phase_summary.get("total", 0)
                phase_agg["total_passed"] += phase_summary.get("passed", 0)
                phase_agg["total_failed"] += phase_summary.get("failed", 0)
                phase_agg["total_skipped"] += phase_summary.get("skipped", 0)
                phase_agg["total_partial"] += phase_summary.get("partial", 0)
                phase_agg["average_execution_time"] += phase_data.get("execution_time", 0)

            run_summary["summary"] = {
                "total": run_total,
                "passed": run_passed,
                "failed": run_failed,
                "skipped": run_skipped,
                "partial": run_partial
            }

            # Calculate pass rate
            executable = run_total - run_skipped
            if executable > 0:
                run_pass_rate = (run_passed / executable) * 100
            else:
                run_pass_rate = 0.0

            run_summary["pass_rate"] = round(run_pass_rate, 2)
            aggregated["runs"].append(run_summary)

            # Update totals
            aggregated["summary"]["total_tests"] += run_total
            aggregated["summary"]["total_passed"] += run_passed
            aggregated["summary"]["total_failed"] += run_failed
            aggregated["summary"]["total_skipped"] += run_skipped
            aggregated["summary"]["total_partial"] += run_partial
            exec_time = run_data.get("execution", {}).get("execution_time", 0) or 0
            total_execution_time += exec_time
            total_pass_rate += run_pass_rate

            # Track trends
            aggregated["trends"]["pass_rate_over_time"].append({
                "timestamp": run_summary["timestamp"],
                "pass_rate": run_pass_rate
            })
            aggregated["trends"]["execution_time_over_time"].append({
                "timestamp": run_summary["timestamp"],
                "execution_time": exec_time
            })

        # Calculate averages
        if len(results) > 0:
            aggregated["summary"]["average_pass_rate"] = round(total_pass_rate / len(results), 2)
            aggregated["summary"]["average_execution_time"] = round(total_execution_time / len(results), 2)

        # Calculate phase averages
        for phase_id, phase_agg in aggregated["phases"].items():
            if phase_agg["runs"] > 0:
                executable = phase_agg["total_tests"] - phase_agg["total_skipped"]
                if executable > 0:
                    phase_agg["average_pass_rate"] = round(
                        (phase_agg["total_passed"] / executable) * 100, 2
                    )
                phase_agg["average_execution_time"] = round(
                    phase_agg["average_execution_time"] / phase_agg["runs"], 2
                )

        # Aggregate individual test results
        for run_data in results:
            for test_result in run_data.get("tests", []):
                test_id = test_result.get("test_id", "unknown")

                if test_id not in aggregated["tests"]:
                    aggregated["tests"][test_id] = {
                        "test_id": test_id,
                        "test_name": test_result.get("test_name", ""),
                        "runs": 0,
                        "passed": 0,
                        "failed": 0,
                        "skipped": 0,
                        "partial": 0,
                        "average_execution_time": 0.0,
                        "last_status": None,
                        "last_run": None
                    }

                test_agg = aggregated["tests"][test_id]
                test_agg["runs"] += 1

                status = test_result.get("status", "UNKNOWN")
                if status == "PASS":
                    test_agg["passed"] += 1
                elif status == "FAIL":
                    test_agg["failed"] += 1
                elif status == "SKIP":
                    test_agg["skipped"] += 1
                elif status == "PARTIAL":
                    test_agg["partial"] += 1

                test_agg["average_execution_time"] += test_result.get("execution_time", 0)
                test_agg["last_status"] = status
                test_agg["last_run"] = test_result.get("start_time", "")

        # Calculate test averages
        for test_id, test_agg in aggregated["tests"].items():
            if test_agg["runs"] > 0:
                test_agg["average_execution_time"] = round(
                    test_agg["average_execution_time"] / test_agg["runs"], 2
                )

        return aggregated

    def save_aggregated_results(self, aggregated: Dict[str, Any], output_file: Optional[str] = None) -> Path:
        """Save aggregated results to JSON file.

        Args:
            aggregated: Aggregated results dictionary
            output_file: Output filename (default: auto-generated)

        Returns:
            Path to saved file
        """
        if output_file:
            output_path = Path(output_file)
            if not output_path.is_absolute():
                output_path = self.input_dir / output_path
        else:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            output_path = self.input_dir / f"test-results-aggregated-{timestamp}.json"

        with open(output_path, 'w') as f:
            json.dump(aggregated, f, indent=2)

        self.logger.info("save_aggregated_results", f"Aggregated results saved to {output_path}")
        return output_path


def main():
    """Main entry point for test result aggregator."""
    parser = argparse.ArgumentParser(
        description="JARVIS Framework Test Result Aggregator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Aggregate all results in test-reports/
  python3 Automation/test-result-aggregator.py

  # Aggregate specific result file
  python3 Automation/test-result-aggregator.py --input test-reports/ --file test-execution-results-20260108.json

  # Custom output file
  python3 Automation/test-result-aggregator.py --output aggregated-results.json
        """
    )

    parser.add_argument(
        "--input",
        type=str,
        default="test-reports",
        help="Input directory containing test result files (default: test-reports)"
    )

    parser.add_argument(
        "--file",
        type=str,
        help="Specific result file to aggregate (optional)"
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Output file for aggregated results (default: auto-generated)"
    )

    args = parser.parse_args()

    # Initialize aggregator
    aggregator = TestResultAggregator(input_dir=args.input)

    # Load results
    results = aggregator.load_results(result_file=args.file)

    if not results:
        print("No test results found to aggregate")
        sys.exit(1)

    # Aggregate results
    aggregated = aggregator.aggregate_results(results)

    # Save aggregated results
    output_path = aggregator.save_aggregated_results(aggregated, output_file=args.output)

    # Print summary
    print(f"\n{'='*60}")
    print("Test Results Aggregation Complete")
    print(f"{'='*60}")
    print(f"Total Runs: {aggregated['total_runs']}")
    print(f"Total Tests: {aggregated['summary']['total_tests']}")
    print(f"Total Passed: {aggregated['summary']['total_passed']}")
    print(f"Total Failed: {aggregated['summary']['total_failed']}")
    print(f"Total Skipped: {aggregated['summary']['total_skipped']}")
    print(f"Average Pass Rate: {aggregated['summary']['average_pass_rate']}%")
    print(f"Average Execution Time: {aggregated['summary']['average_execution_time']:.2f} seconds")
    print(f"{'='*60}\n")
    print(f"Aggregated results saved to: {output_path}\n")


if __name__ == "__main__":
    main()
