#!/usr/bin/env python3
"""
Test Suite for Control Orchestration Engine

Tests control validation, drift detection, and compliance state management.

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

from control_orchestration_engine import (
    ControlOrchestrationEngine,
    ComplianceState
)


class TestControlOrchestration(unittest.TestCase):
    """Test cases for Control Orchestration Engine."""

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

        self.engine = ControlOrchestrationEngine(controls_path=self.test_controls_path)

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)

    def test_register_control(self):
        """Test control registration."""
        result = self.engine.register_control(
            control_id="TEST-CTRL-001",
            framework="NIST-CSF-2.0",
            category="GV.OC",
            assertion="Test control assertion",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {"key": "value"},
                "expected_result": {"value": True}
            }],
            frequency="daily",
            evidence_outputs=["config"]
        )

        self.assertTrue(result)

        # Verify control was registered
        control = self.engine.get_control("TEST-CTRL-001")
        self.assertIsNotNone(control)
        self.assertEqual(control.control_id, "TEST-CTRL-001")
        self.assertEqual(control.framework, "NIST-CSF-2.0")

    def test_get_control(self):
        """Test control retrieval."""
        # Register control
        self.engine.register_control(
            control_id="TEST-CTRL-002",
            framework="NIST-CSF-2.0",
            category="PR.PS",
            assertion="Test control",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {},
                "expected_result": {"value": True}
            }],
            frequency="weekly",
            evidence_outputs=["log"]
        )

        # Get control
        control = self.engine.get_control("TEST-CTRL-002")

        self.assertIsNotNone(control)
        self.assertEqual(control.control_id, "TEST-CTRL-002")
        self.assertEqual(control.category, "PR.PS")

    def test_validate_control(self):
        """Test control validation."""
        # Register control
        self.engine.register_control(
            control_id="TEST-CTRL-003",
            framework="NIST-CSF-2.0",
            category="DE.CM",
            assertion="Test control",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {},
                "expected_result": {"value": True}
            }],
            frequency="daily",
            evidence_outputs=["config"]
        )

        # Validate control
        result = self.engine.validate_control(
            control_id="TEST-CTRL-003",
            validated_by="test_user",
            force=True
        )

        self.assertTrue(result['success'])
        self.assertIn('compliance_state', result)
        self.assertIn('evidence_ids', result)

    def test_drift_detection(self):
        """Test compliance drift detection."""
        # Register control
        self.engine.register_control(
            control_id="TEST-CTRL-004",
            framework="NIST-CSF-2.0",
            category="RS.MA",
            assertion="Test control",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {},
                "expected_result": {"value": True}
            }],
            frequency="daily",
            evidence_outputs=["config"]
        )

        # First validation (will set state to compliant)
        self.engine.validate_control("TEST-CTRL-004", force=True)

        # Get control and manually change state to simulate drift
        control = self.engine.get_control("TEST-CTRL-004")
        control.compliance_state = ComplianceState.NON_COMPLIANT.value
        self.engine._save_controls()

        # Second validation (should detect drift)
        self.engine.validate_control("TEST-CTRL-004", force=True)

        # Check if drift was detected
        control = self.engine.get_control("TEST-CTRL-004")
        self.assertTrue(control.drift_detected)
        self.assertIsNotNone(control.drift_timestamp)

    def test_get_control_state(self):
        """Test control state retrieval."""
        # Register control
        self.engine.register_control(
            control_id="TEST-CTRL-005",
            framework="NIST-CSF-2.0",
            category="RC.RP",
            assertion="Test control",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {},
                "expected_result": {"value": True}
            }],
            frequency="monthly",
            evidence_outputs=["report"]
        )

        # Get control state
        state = self.engine.get_control_state("TEST-CTRL-005")

        self.assertIsNotNone(state)
        self.assertEqual(state['control_id'], "TEST-CTRL-005")
        self.assertIn('compliance_state', state)
        self.assertIn('evidence_count', state)

    def test_get_controls_due_for_validation(self):
        """Test getting controls due for validation."""
        # Register control with past next_validation
        self.engine.register_control(
            control_id="TEST-CTRL-006",
            framework="NIST-CSF-2.0",
            category="GV.OC",
            assertion="Test control",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {},
                "expected_result": {"value": True}
            }],
            frequency="daily",
            evidence_outputs=["config"]
        )

        # Manually set next_validation to past date
        control = self.engine.get_control("TEST-CTRL-006")
        control.next_validation = "2020-01-01T00:00:00Z"
        self.engine._save_controls()

        # Get due controls
        due_controls = self.engine.get_controls_due_for_validation()

        self.assertGreater(len(due_controls), 0)
        self.assertEqual(due_controls[0].control_id, "TEST-CTRL-006")


class TestControlOrchestrationIntegration(unittest.TestCase):
    """Integration tests for Control Orchestration Engine."""

    def setUp(self):
        """Set up test environment."""
        self.test_dir = tempfile.mkdtemp()
        self.test_controls_path = Path(self.test_dir) / "controls.json"
        self.test_db_path = Path(self.test_dir) / "ecr.db"

        from init_ecr_database import initialize_ecr_database
        initialize_ecr_database(self.test_db_path)

        self.test_controls_path.write_text(json.dumps([]))
        self.engine = ControlOrchestrationEngine(controls_path=self.test_controls_path)

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)

    def test_end_to_end_validation_workflow(self):
        """Test complete validation workflow."""
        # Register control
        self.engine.register_control(
            control_id="TEST-E2E-001",
            framework="NIST-CSF-2.0",
            category="GV.OC",
            assertion="End-to-end test control",
            validation_methods=[{
                "tool_name": "test_tool",
                "parameters": {"test": True},
                "expected_result": {"value": True}
            }],
            frequency="daily",
            evidence_outputs=["config", "log"]
        )

        # Validate control
        result = self.engine.validate_control(
            control_id="TEST-E2E-001",
            validated_by="test_user",
            force=True
        )

        # Verify validation result
        self.assertTrue(result['success'])
        self.assertIn('compliance_state', result)
        self.assertIn('evidence_ids', result)

        # Verify control state
        state = self.engine.get_control_state("TEST-E2E-001")
        self.assertIsNotNone(state['last_validation'])
        self.assertIsNotNone(state['next_validation'])

        # Verify evidence was collected
        self.assertGreater(state['evidence_count'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
