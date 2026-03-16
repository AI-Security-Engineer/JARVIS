#!/usr/bin/env python3
"""
Test Suite for Compliance Metrics Engine

Tests compliance scoring, coverage calculation, and audit readiness.

Author: JARVIS Framework
Date: 2026-01-14
"""

import unittest
import tempfile
import shutil
import json
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "Automation"))

from compliance_metrics import ComplianceMetricsEngine
from control_orchestration_engine import ControlOrchestrationEngine


class TestComplianceMetrics(unittest.TestCase):
    """Test cases for Compliance Metrics Engine."""

    def setUp(self):
        """Set up test environment."""
        self.test_dir = tempfile.mkdtemp()
        self.test_controls_path = Path(self.test_dir) / "controls.json"
        self.test_db_path = Path(self.test_dir) / "ecr.db"

        # Initialize ECR database
        from init_ecr_database import initialize_ecr_database
        initialize_ecr_database(self.test_db_path)

        # Create empty controls file
        self.test_controls_path.write_text(json.dumps([]))

        # Initialize engines
        self.control_engine = ControlOrchestrationEngine(controls_path=self.test_controls_path)
        self.metrics_engine = ComplianceMetricsEngine()

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)

    def test_calculate_control_coverage(self):
        """Test control coverage calculation."""
        # Register controls with evidence
        for i in range(5):
            self.control_engine.register_control(
                control_id=f"TEST-COV-{i:03d}",
                framework="NIST-CSF-2.0",
                category="GV.OC",
                assertion=f"Test control {i}",
                validation_methods=[{
                    "tool_name": "test_tool",
                    "parameters": {},
                    "expected_result": {"value": True}
                }],
                frequency="daily",
                evidence_outputs=["config"]
            )

        # Validate some controls to add evidence
        for i in range(3):
            self.control_engine.validate_control(f"TEST-COV-{i:03d}", force=True)

        # Calculate coverage
        coverage, counts = self.metrics_engine.calculate_control_coverage()

        self.assertEqual(counts['total'], 5)
        self.assertEqual(counts['with_evidence'], 3)
        self.assertEqual(coverage, 60.0)  # 3/5 = 60%

    def test_calculate_compliance_score(self):
        """Test compliance score calculation."""
        # Register controls
        for i in range(10):
            self.control_engine.register_control(
                control_id=f"TEST-SCORE-{i:03d}",
                framework="NIST-CSF-2.0",
                category="GV.OC",
                assertion=f"Test control {i}",
                validation_methods=[{
                    "tool_name": "test_tool",
                    "parameters": {},
                    "expected_result": {"value": True}
                }],
                frequency="daily",
                evidence_outputs=["config"]
            )

        # Validate all controls
        for i in range(10):
            self.control_engine.validate_control(f"TEST-SCORE-{i:03d}", force=True)

        # Calculate compliance score
        score = self.metrics_engine.calculate_compliance_score()

        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 100.0)

    def test_generate_compliance_report(self):
        """Test compliance report generation."""
        # Register and validate some controls
        for i in range(5):
            self.control_engine.register_control(
                control_id=f"TEST-REPORT-{i:03d}",
                framework="NIST-CSF-2.0",
                category="GV.OC",
                assertion=f"Test control {i}",
                validation_methods=[{
                    "tool_name": "test_tool",
                    "parameters": {},
                    "expected_result": {"value": True}
                }],
                frequency="daily",
                evidence_outputs=["config"]
            )
            self.control_engine.validate_control(f"TEST-REPORT-{i:03d}", force=True)

        # Generate report
        report = self.metrics_engine.generate_compliance_report()

        self.assertIn('report_date', report)
        self.assertIn('audit_ready', report)
        self.assertIn('summary', report)
        self.assertIn('controls', report)
        self.assertIn('evidence', report)
        self.assertIn('audit_requirements', report)

    def test_calculate_compliance_by_framework(self):
        """Test framework-specific compliance calculation."""
        # Register controls for different frameworks
        frameworks = ["NIST-CSF-2.0", "FFIEC", "PCI-DSS-4.0"]

        for framework in frameworks:
            for i in range(3):
                self.control_engine.register_control(
                    control_id=f"TEST-{framework}-{i:03d}",
                    framework=framework,
                    category="GV.OC",
                    assertion=f"Test control {i}",
                    validation_methods=[{
                        "tool_name": "test_tool",
                        "parameters": {},
                        "expected_result": {"value": True}
                    }],
                    frequency="daily",
                    evidence_outputs=["config"]
                )

        # Calculate by framework
        by_framework = self.metrics_engine.calculate_compliance_by_framework()

        self.assertEqual(len(by_framework), 3)
        for framework in frameworks:
            self.assertIn(framework, by_framework)
            self.assertEqual(by_framework[framework]['total_controls'], 3)


if __name__ == '__main__':
    unittest.main(verbosity=2)
