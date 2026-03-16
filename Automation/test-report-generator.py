#!/usr/bin/env python3
"""
JARVIS Framework Test Report Generator

Generates comprehensive test execution reports in Markdown format
from test execution results and aggregated data.

Usage:
    python3 Automation/test-report-generator.py [--input INPUT_FILE] [--output OUTPUT_FILE] [--format FORMAT]

Author: JARVIS Framework Team
Date: January 08, 2026
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Any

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


class TestReportGenerator:
    """Generates test execution reports from results."""

    def __init__(self, input_file: Optional[str] = None):
        """Initialize test report generator.

        Args:
            input_file: Path to test results JSON file (optional)
        """
        self.input_file = Path(input_file) if input_file else None
        self.logger = JarvisLogger(context_name="TestReportGenerator")

    def load_results(self, input_file: Optional[str] = None) -> Dict[str, Any]:
        """Load test results from JSON file.

        Args:
            input_file: Path to results file (uses self.input_file if not provided)

        Returns:
            Test results dictionary
        """
        file_path = Path(input_file) if input_file else self.input_file

        if not file_path or not file_path.exists():
            raise FileNotFoundError(f"Test results file not found: {file_path}")

        with open(file_path, 'r') as f:
            data = json.load(f)

        self.logger.info("load_results", f"Loaded results from {file_path.name}")
        return data

    def generate_markdown_report(self, results: Dict[str, Any]) -> str:
        """Generate Markdown format test report.

        Args:
            results: Test results dictionary

        Returns:
            Markdown report string
        """
        report_lines = []

        # Header
        report_lines.append("# JARVIS Framework Test Execution Report")
        report_lines.append("")

        # Execution metadata
        execution = results.get("execution", {})
        if execution:
            start_time = execution.get("start_time", "")
            end_time = execution.get("end_time", "")
            exec_time = execution.get("execution_time", 0)

            if start_time:
                try:
                    start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                    report_lines.append(f"**Date**: {start_dt.strftime('%B %d, %Y')}")
                except:
                    report_lines.append(f"**Date**: {start_time}")

            if start_time and end_time:
                report_lines.append(f"**Execution Time**: {start_time} - {end_time}")

            if exec_time:
                report_lines.append(f"**Duration**: {exec_time:.2f} seconds ({exec_time/60:.2f} minutes)")

        report_lines.append("**Status**: ✅ COMPLETE")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

        # Executive Summary
        report_lines.append("## Executive Summary")
        report_lines.append("")

        # Calculate summary from phases or use provided summary
        if "summary" in results:
            summary = results["summary"]
        else:
            # Calculate from phases
            summary = self._calculate_summary_from_phases(results.get("phases", {}))

        total = summary.get("total", 0)
        passed = summary.get("passed", 0)
        failed = summary.get("failed", 0)
        skipped = summary.get("skipped", 0)
        partial = summary.get("partial", 0)

        executable = total - skipped
        pass_rate = (passed / executable * 100) if executable > 0 else 0

        report_lines.append("This report documents the comprehensive test execution of the JARVIS framework test suite.")
        report_lines.append("")
        report_lines.append("### Overall Results")
        report_lines.append("")
        report_lines.append(f"- **Total Tests**: {total}")
        report_lines.append(f"- **Passed**: {passed} ({passed/total*100:.1f}%)" if total > 0 else "- **Passed**: 0")
        report_lines.append(f"- **Failed**: {failed} ({failed/total*100:.1f}%)" if total > 0 else "- **Failed**: 0")
        report_lines.append(f"- **Skipped**: {skipped} ({skipped/total*100:.1f}%)" if total > 0 else "- **Skipped**: 0")
        if partial > 0:
            report_lines.append(f"- **Partial Pass**: {partial} ({partial/total*100:.1f}%)" if total > 0 else "- **Partial Pass**: 0")
        report_lines.append(f"- **Pass Rate (Executable)**: {pass_rate:.1f}% ({passed}/{executable} tests that could be executed)")
        report_lines.append("")

        # Key Findings
        report_lines.append("### Key Findings")
        report_lines.append("")

        if failed == 0 and pass_rate >= 90:
            report_lines.append("✅ **Strengths**:")
            report_lines.append("- All critical tests passed")
            report_lines.append("- High pass rate achieved")
            report_lines.append("- Framework functioning correctly")
        elif failed > 0:
            report_lines.append("⚠️ **Issues Found**:")
            report_lines.append(f"- {failed} test(s) failed")
            if skipped > 0:
                report_lines.append(f"- {skipped} test(s) skipped (may require configuration)")

        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

        # Phase Results
        if "phases" in results:
            report_lines.append("## Test Results Summary")
            report_lines.append("")
            report_lines.append("### Test Execution Matrix")
            report_lines.append("")
            report_lines.append("| Phase | Category | Tests | Passed | Partial | Skipped | Failed | Pass Rate |")
            report_lines.append("|-------|----------|-------|--------|---------|---------|--------|-----------|")

            for phase_id in sorted(results["phases"].keys()):
                phase = results["phases"][phase_id]
                phase_name = phase.get("phase_name", f"Phase {phase_id}")
                phase_summary = phase.get("summary", {})

                phase_total = phase_summary.get("total", 0)
                phase_passed = phase_summary.get("passed", 0)
                phase_failed = phase_summary.get("failed", 0)
                phase_skipped = phase_summary.get("skipped", 0)
                phase_partial = phase_summary.get("partial", 0)

                phase_executable = phase_total - phase_skipped
                phase_pass_rate = (phase_passed / phase_executable * 100) if phase_executable > 0 else 0

                report_lines.append(
                    f"| Phase {phase_id} | {phase_name} | {phase_total} | {phase_passed} | "
                    f"{phase_partial} | {phase_skipped} | {phase_failed} | {phase_pass_rate:.1f}% |"
                )

            report_lines.append("")
            report_lines.append("---")
            report_lines.append("")

        # Detailed Test Results
        if "tests" in results and results["tests"]:
            report_lines.append("## Detailed Test Results")
            report_lines.append("")

            # Group by phase
            tests_by_phase = {}
            for test in results["tests"]:
                test_id = test.get("test_id", "unknown")
                phase_id = test_id.split(".")[0] if "." in test_id else "unknown"

                if phase_id not in tests_by_phase:
                    tests_by_phase[phase_id] = []
                tests_by_phase[phase_id].append(test)

            for phase_id in sorted(tests_by_phase.keys()):
                phase_tests = tests_by_phase[phase_id]
                phase_name = results.get("phases", {}).get(phase_id, {}).get("phase_name", f"Phase {phase_id}")

                report_lines.append(f"### Phase {phase_id}: {phase_name}")
                report_lines.append("")

                for test in phase_tests:
                    test_id = test.get("test_id", "unknown")
                    test_name = test.get("test_name", f"Test {test_id}")
                    status = test.get("status", "UNKNOWN")
                    exec_time = test.get("execution_time", 0)
                    message = test.get("message", "")
                    issues = test.get("issues", [])

                    # Status emoji
                    status_emoji = {
                        "PASS": "✅",
                        "FAIL": "❌",
                        "SKIP": "⚠️",
                        "PARTIAL": "⚠️"
                    }.get(status, "❓")

                    report_lines.append(f"#### Test {test_id}: {test_name}")
                    report_lines.append(f"- **Status**: {status_emoji} {status}")
                    report_lines.append(f"- **Execution Time**: {exec_time:.2f} seconds")

                    if message:
                        report_lines.append(f"- **Result**: {message}")

                    if issues:
                        report_lines.append("- **Issues**:")
                        for issue in issues:
                            report_lines.append(f"  - {issue}")

                    if test.get("artifacts"):
                        report_lines.append("- **Artifacts**:")
                        for artifact in test["artifacts"]:
                            report_lines.append(f"  - `{artifact}`")

                    report_lines.append("")

        # Recommendations
        report_lines.append("## Recommendations")
        report_lines.append("")

        if failed > 0:
            report_lines.append("### Immediate Actions")
            report_lines.append("")
            report_lines.append("1. Review failed tests and address root causes")
            report_lines.append("2. Verify test environment configuration")
            report_lines.append("3. Check for external dependencies")
            report_lines.append("")

        if skipped > 0:
            report_lines.append("### Configuration Improvements")
            report_lines.append("")
            report_lines.append("1. Configure authentication for external tools (GitHub, Atlassian)")
            report_lines.append("2. Review test authentication setup guide")
            report_lines.append("3. Enable skipped tests after configuration")
            report_lines.append("")

        report_lines.append("### Next Steps")
        report_lines.append("")
        report_lines.append("1. Review test execution results")
        report_lines.append("2. Address any identified issues")
        report_lines.append("3. Re-run failed tests after fixes")
        report_lines.append("4. Update test cases as needed")
        report_lines.append("")

        # Footer
        report_lines.append("---")
        report_lines.append("")
        report_lines.append(f"**Report Generated**: {datetime.now().strftime('%B %d, %Y %H:%M:%S %Z')}")
        report_lines.append("**Test Execution Agent**: jarvis-framework-test-execution-agent")
        report_lines.append("**Status**: ✅ COMPLETE")

        return "\n".join(report_lines)

    def _calculate_summary_from_phases(self, phases: Dict[str, Dict]) -> Dict[str, int]:
        """Calculate summary from phase data.

        Args:
            phases: Dictionary of phase results

        Returns:
            Summary dictionary
        """
        summary = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "partial": 0
        }

        for phase_data in phases.values():
            phase_summary = phase_data.get("summary", {})
            summary["total"] += phase_summary.get("total", 0)
            summary["passed"] += phase_summary.get("passed", 0)
            summary["failed"] += phase_summary.get("failed", 0)
            summary["skipped"] += phase_summary.get("skipped", 0)
            summary["partial"] += phase_summary.get("partial", 0)

        return summary

    def save_report(self, report: str, output_file: Optional[str] = None) -> Path:
        """Save report to file.

        Args:
            report: Report content string
            output_file: Output file path (default: auto-generated)

        Returns:
            Path to saved report file
        """
        if output_file:
            output_path = Path(output_file)
        else:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            output_path = Path("test-reports") / f"test-execution-report-{timestamp}.md"

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            f.write(report)

        self.logger.info("save_report", f"Report saved to {output_path}")
        return output_path


def main():
    """Main entry point for test report generator."""
    parser = argparse.ArgumentParser(
        description="JARVIS Framework Test Report Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate report from latest results
  python3 Automation/test-report-generator.py --input test-reports/test-execution-results-20260108.json

  # Custom output file
  python3 Automation/test-report-generator.py --input results.json --output report.md
        """
    )

    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Input test results JSON file"
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Output report file (default: auto-generated in test-reports/)"
    )

    args = parser.parse_args()

    # Initialize generator
    generator = TestReportGenerator(input_file=args.input)

    # Load results
    try:
        results = generator.load_results()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Generate report
    report = generator.generate_markdown_report(results)

    # Save report
    output_path = generator.save_report(report, output_file=args.output)

    print("\nTest report generated successfully!")
    print(f"Report saved to: {output_path}\n")


if __name__ == "__main__":
    main()
