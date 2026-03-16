#!/usr/bin/env python3
"""
Test Suite for Evidence Control Registry

Tests CRUD operations, validation workflows, and evidence traceability.

Author: JARVIS Framework
Date: 2026-01-14
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "Automation"))

from evidence_control_registry import (
    EvidenceControlRegistry,
    ValidationStatus,
    CollectionMethod,
    Framework,
    EvidenceType
)


class TestEvidenceControlRegistry(unittest.TestCase):
    """Test cases for Evidence Control Registry."""

    def setUp(self):
        """Set up test database."""
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = Path(self.test_dir) / "test_ecr.db"

        # Initialize test database
        from init_ecr_database import initialize_ecr_database
        initialize_ecr_database(self.test_db_path)

        self.ecr = EvidenceControlRegistry(db_path=self.test_db_path)

    def tearDown(self):
        """Clean up test database."""
        shutil.rmtree(self.test_dir)

    def test_register_evidence(self):
        """Test evidence registration."""
        evidence_id = self.ecr.register_evidence(
            control_id="TEST-001",
            framework=Framework.NIST_CSF_2_0.value,
            evidence_type=EvidenceType.CONFIG.value,
            source_system="GitHub",
            collection_method=CollectionMethod.MANUAL.value,
            retention_period=365,
            collected_by="test_user"
        )

        self.assertIsNotNone(evidence_id)
        self.assertEqual(len(evidence_id), 36)  # UUID length

    def test_get_evidence(self):
        """Test evidence retrieval."""
        # Register evidence
        evidence_id = self.ecr.register_evidence(
            control_id="TEST-002",
            framework=Framework.NIST_CSF_2_0.value,
            evidence_type=EvidenceType.LOG.value,
            source_system="SIEM",
            collection_method=CollectionMethod.AUTOMATED.value,
            retention_period=365
        )

        # Retrieve evidence
        evidence = self.ecr.get_evidence(evidence_id)

        self.assertIsNotNone(evidence)
        self.assertEqual(evidence['control_id'], "TEST-002")
        self.assertEqual(evidence['framework'], Framework.NIST_CSF_2_0.value)
        self.assertEqual(evidence['evidence_type'], EvidenceType.LOG.value)

    def test_query_evidence_by_control(self):
        """Test evidence query by control ID."""
        # Register multiple evidence records
        for i in range(3):
            self.ecr.register_evidence(
                control_id="TEST-003",
                framework=Framework.NIST_CSF_2_0.value,
                evidence_type=EvidenceType.CONFIG.value,
                source_system=f"System-{i}",
                collection_method=CollectionMethod.MCP.value,
                retention_period=365
            )

        # Query evidence
        evidence_list = self.ecr.query_evidence(control_id="TEST-003")

        self.assertEqual(len(evidence_list), 3)
        for evidence in evidence_list:
            self.assertEqual(evidence['control_id'], "TEST-003")

    def test_validate_evidence(self):
        """Test evidence validation."""
        # Register evidence
        evidence_id = self.ecr.register_evidence(
            control_id="TEST-004",
            framework=Framework.NIST_CSF_2_0.value,
            evidence_type=EvidenceType.REPORT.value,
            source_system="Scanner",
            collection_method=CollectionMethod.AUTOMATED.value,
            retention_period=365
        )

        # Validate evidence
        result = self.ecr.validate_evidence(
            evidence_id=evidence_id,
            validated_by="test_validator",
            validation_notes="Test validation",
            examiner_ready=True
        )

        self.assertTrue(result)

        # Verify validation
        evidence = self.ecr.get_evidence(evidence_id)
        self.assertEqual(evidence['validation_status'], ValidationStatus.VALIDATED.value)
        self.assertTrue(evidence['examiner_ready'])

    def test_trace_evidence(self):
        """Test evidence traceability."""
        # Register evidence
        for i in range(5):
            self.ecr.register_evidence(
                control_id="TEST-005",
                framework=Framework.NIST_CSF_2_0.value,
                evidence_type=EvidenceType.CONFIG.value,
                source_system=f"System-{i}",
                collection_method=CollectionMethod.AUTOMATED.value,
                retention_period=365
            )

        # Trace evidence
        evidence_list, trace_time = self.ecr.trace_evidence("TEST-005")

        self.assertEqual(len(evidence_list), 5)
        self.assertLess(trace_time, 5.0)  # Must be < 5 seconds
        self.assertLess(trace_time, 1.0)  # Should be < 1 second

    def test_query_examiner_ready_evidence(self):
        """Test query for examiner-ready evidence."""
        # Register evidence with auto-validation
        self.ecr.register_evidence(
            control_id="TEST-006",
            framework=Framework.NIST_CSF_2_0.value,
            evidence_type=EvidenceType.CONFIG.value,
            source_system="GitHub",
            collection_method=CollectionMethod.AUTOMATED.value,
            retention_period=365,
            auto_validate=True
        )

        # Register evidence without validation
        self.ecr.register_evidence(
            control_id="TEST-006",
            framework=Framework.NIST_CSF_2_0.value,
            evidence_type=EvidenceType.LOG.value,
            source_system="SIEM",
            collection_method=CollectionMethod.MANUAL.value,
            retention_period=365,
            auto_validate=False
        )

        # Query examiner-ready evidence
        examiner_ready = self.ecr.query_evidence(
            control_id="TEST-006",
            examiner_ready=True
        )

        self.assertEqual(len(examiner_ready), 1)
        self.assertTrue(examiner_ready[0]['examiner_ready'])

    def test_audit_trail(self):
        """Test audit trail functionality."""
        # Register evidence
        evidence_id = self.ecr.register_evidence(
            control_id="TEST-007",
            framework=Framework.NIST_CSF_2_0.value,
            evidence_type=EvidenceType.CONFIG.value,
            source_system="GitHub",
            collection_method=CollectionMethod.MANUAL.value,
            retention_period=365,
            collected_by="test_user"
        )

        # Validate evidence
        self.ecr.validate_evidence(
            evidence_id=evidence_id,
            validated_by="test_validator"
        )

        # Get audit trail
        audit_trail = self.ecr.get_audit_trail(evidence_id)

        self.assertGreaterEqual(len(audit_trail), 2)  # Created + Validated
        self.assertEqual(audit_trail[0]['action'], 'validated')
        self.assertEqual(audit_trail[1]['action'], 'created')


class TestEvidencePerformance(unittest.TestCase):
    """Performance tests for Evidence Control Registry."""

    def setUp(self):
        """Set up test database."""
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = Path(self.test_dir) / "test_ecr.db"

        from init_ecr_database import initialize_ecr_database
        initialize_ecr_database(self.test_db_path)

        self.ecr = EvidenceControlRegistry(db_path=self.test_db_path)

    def tearDown(self):
        """Clean up test database."""
        shutil.rmtree(self.test_dir)

    def test_bulk_evidence_registration(self):
        """Test bulk evidence registration performance."""
        start_time = datetime.utcnow()

        # Register 100 evidence records
        for i in range(100):
            self.ecr.register_evidence(
                control_id=f"PERF-{i % 10}",
                framework=Framework.NIST_CSF_2_0.value,
                evidence_type=EvidenceType.CONFIG.value,
                source_system="Test",
                collection_method=CollectionMethod.AUTOMATED.value,
                retention_period=365
            )

        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()

        self.assertLess(duration, 10.0)  # Should complete in < 10 seconds
        print(f"\nBulk registration: 100 records in {duration:.3f}s")

    def test_evidence_trace_performance(self):
        """Test evidence trace performance requirement."""
        # Register 50 evidence records for one control
        for i in range(50):
            self.ecr.register_evidence(
                control_id="PERF-TRACE",
                framework=Framework.NIST_CSF_2_0.value,
                evidence_type=EvidenceType.CONFIG.value,
                source_system=f"System-{i}",
                collection_method=CollectionMethod.AUTOMATED.value,
                retention_period=365
            )

        # Trace evidence
        evidence_list, trace_time = self.ecr.trace_evidence("PERF-TRACE")

        self.assertEqual(len(evidence_list), 50)
        self.assertLess(trace_time, 5.0)  # MUST be < 5 minutes (300 seconds)
        self.assertLess(trace_time, 1.0)  # Should be < 1 second
        print(f"\nEvidence trace: 50 records in {trace_time:.3f}s")


if __name__ == '__main__':
    unittest.main(verbosity=2)
