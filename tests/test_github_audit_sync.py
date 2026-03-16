#!/usr/bin/env python3
"""
Test Suite for GitHub Audit Sync Engine

Tests the GitHub audit sync engine, ECR integration, and Confluence sync.

Author: JARVIS Framework
Date: 2026-01-15
Compliance: NIST CSF 2.0, FFIEC
"""

import sys
import json
import unittest
from pathlib import Path
from datetime import datetime

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.evidence_control_registry import EvidenceControlRegistry
from Automation.sync_github_audit_to_confluence import GitHubAuditSyncEngine
from Automation.control_orchestration_engine import ControlOrchestrationEngine


class TestGitHubAuditECRIntegration(unittest.TestCase):
    """Test GitHub audit evidence registration in ECR."""

    def setUp(self):
        """Set up test fixtures."""
        self.ecr = EvidenceControlRegistry()
        self.github_evidence_id = "35111d5e-4d81-49f7-9d85-277cf003679e"

    def test_ecr_evidence_exists(self):
        """Test that GitHub audit evidence exists in ECR."""
        evidence = self.ecr.get_evidence(self.github_evidence_id)

        self.assertIsNotNone(evidence, "GitHub audit evidence should exist in ECR")
        self.assertEqual(evidence['evidence_id'], self.github_evidence_id)
        self.assertEqual(evidence['source_system'], "GitHub")
        self.assertEqual(evidence['validation_status'], "validated")
        self.assertTrue(evidence['examiner_ready'])

    def test_ecr_evidence_metadata(self):
        """Test that GitHub audit evidence has correct metadata."""
        evidence = self.ecr.get_evidence(self.github_evidence_id)

        self.assertIsNotNone(evidence)

        metadata = evidence.get('metadata', {})

        # Check key metrics
        self.assertEqual(metadata.get('total_repositories'), 9018)
        self.assertEqual(metadata.get('organizations'), 26)

        metrics = metadata.get('metrics', {})
        self.assertEqual(metrics.get('control_gaps'), 46917)
        self.assertEqual(metrics.get('compliance_rate'), 0.00)
        self.assertEqual(metrics.get('high_risk_repositories'), 18)

    def test_ecr_evidence_frameworks(self):
        """Test that GitHub audit evidence has correct compliance frameworks."""
        evidence = self.ecr.get_evidence(self.github_evidence_id)

        self.assertIsNotNone(evidence)
        self.assertEqual(evidence['framework'], "NIST-CSF-2.0")

        metadata = evidence.get('metadata', {})
        frameworks = metadata.get('compliance_frameworks', [])

        self.assertIn("NIST-CSF-2.0", frameworks)
        self.assertIn("FFIEC", frameworks)


class TestGitHubAuditSyncEngine(unittest.TestCase):
    """Test GitHub audit sync engine."""

    def setUp(self):
        """Set up test fixtures."""
        self.sync_engine = GitHubAuditSyncEngine()

    def test_sync_engine_initialization(self):
        """Test that sync engine initializes correctly."""
        self.assertIsNotNone(self.sync_engine.ecr)
        self.assertIsNotNone(self.sync_engine.publisher)
        self.assertEqual(self.sync_engine.audit_evidence_id, "35111d5e-4d81-49f7-9d85-277cf003679e")

    def test_load_github_audit_evidence(self):
        """Test loading GitHub audit evidence from ECR."""
        audit_data = self.sync_engine.load_github_audit_evidence()

        self.assertIsNotNone(audit_data)
        self.assertEqual(audit_data.get('total_repositories'), 9018)
        self.assertEqual(audit_data.get('organizations'), 26)

    def test_validate_sync(self):
        """Test validation of GitHub audit sync."""
        validation_result = self.sync_engine.validate_sync()

        self.assertTrue(validation_result, "Sync validation should pass")


class TestConfluencePageContent(unittest.TestCase):
    """Test that Confluence pages contain GitHub audit data."""

    def setUp(self):
        """Set up test fixtures."""
        self.pages_dir = JARVIS_ROOT / "data" / "confluence_pages"

    def test_parent_page_contains_github_data(self):
        """Test that parent page contains GitHub audit data."""
        parent_page_path = self.pages_dir / "parent_page.json"

        self.assertTrue(parent_page_path.exists(), "Parent page should exist")

        with open(parent_page_path, 'r', encoding='utf-8') as f:
            page_data = json.load(f)

        content = page_data.get('content', '')

        # Check for GitHub audit markers
        self.assertIn('GitHub Enterprise Security Posture', content)
        self.assertIn('9,018', content)
        self.assertIn('46,917', content)

    def test_child_page_3_contains_github_data(self):
        """Test that Child Page 3 contains GitHub security controls."""
        page_path = self.pages_dir / "child_page_3_development_platforms_and_tools.json"

        self.assertTrue(page_path.exists(), "Child Page 3 should exist")

        with open(page_path, 'r', encoding='utf-8') as f:
            page_data = json.load(f)

        content = page_data.get('content', '')

        # Check for GitHub controls
        self.assertIn('GitHub Enterprise Security Controls Status', content)
        self.assertIn('Branch Protection', content)
        self.assertIn('Security Scanning', content)
        self.assertIn('Governance Controls', content)

    def test_child_page_8_contains_github_data(self):
        """Test that Child Page 8 contains GitHub organization breakdown."""
        page_path = self.pages_dir / "child_page_8_technologies_and_architecture.json"

        self.assertTrue(page_path.exists(), "Child Page 8 should exist")

        with open(page_path, 'r', encoding='utf-8') as f:
            page_data = json.load(f)

        content = page_data.get('content', '')

        # Check for GitHub organizations
        self.assertIn('GitHub Enterprise Organizations', content)
        self.assertIn('dfh-digital-insight', content)
        self.assertIn('dfh-swt-banking', content)

    def test_child_page_9_contains_github_data(self):
        """Test that Child Page 9 contains GitHub audit results."""
        page_path = self.pages_dir / "child_page_9_audit_and_compliance_tracking.json"

        self.assertTrue(page_path.exists(), "Child Page 9 should exist")

        with open(page_path, 'r', encoding='utf-8') as f:
            page_data = json.load(f)

        content = page_data.get('content', '')

        # Check for GitHub audit results
        self.assertIn('GitHub Enterprise Audit Results', content)
        self.assertIn('Audit Scope', content)
        self.assertIn('Critical Findings', content)
        self.assertIn('Remediation Priorities', content)


class TestControlOrchestration(unittest.TestCase):
    """Test control orchestration engine integration."""

    def setUp(self):
        """Set up test fixtures."""
        self.engine = ControlOrchestrationEngine()

    def test_orchestrate_github_audit_sync(self):
        """Test GitHub audit sync orchestration."""
        result = self.engine.orchestrate_github_audit_sync()

        self.assertTrue(result['success'], "Orchestration should succeed")
        self.assertGreater(len(result['steps']), 0, "Should have completed steps")
        self.assertEqual(len(result['errors']), 0, "Should have no errors")

    def test_compliance_dashboard_created(self):
        """Test that compliance dashboard is created."""
        dashboard_path = JARVIS_ROOT / "data" / "compliance_dashboard.json"

        # Run orchestration to create dashboard
        self.engine.orchestrate_github_audit_sync()

        self.assertTrue(dashboard_path.exists(), "Compliance dashboard should exist")

        with open(dashboard_path, 'r', encoding='utf-8') as f:
            dashboard_data = json.load(f)

        # Check dashboard content
        self.assertIn('github_audit', dashboard_data)
        self.assertIn('nist_csf_compliance', dashboard_data)
        self.assertIn('ffiec_compliance', dashboard_data)


class TestMetricsAccuracy(unittest.TestCase):
    """Test that metrics match source data."""

    def setUp(self):
        """Set up test fixtures."""
        self.ecr = EvidenceControlRegistry()
        self.github_evidence_id = "35111d5e-4d81-49f7-9d85-277cf003679e"

    def test_repository_count_accuracy(self):
        """Test that repository count is accurate."""
        evidence = self.ecr.get_evidence(self.github_evidence_id)
        metadata = evidence.get('metadata', {})

        # Expected values from GitHub audit summary
        self.assertEqual(metadata.get('total_repositories'), 9018)

        metrics = metadata.get('metrics', {})
        self.assertEqual(metrics.get('active_repositories'), 4390)
        self.assertEqual(metrics.get('archived_repositories'), 4628)

    def test_control_gaps_accuracy(self):
        """Test that control gaps count is accurate."""
        evidence = self.ecr.get_evidence(self.github_evidence_id)
        metadata = evidence.get('metadata', {})
        metrics = metadata.get('metrics', {})

        # Expected value from GitHub audit summary
        self.assertEqual(metrics.get('control_gaps'), 46917)

    def test_compliance_rate_accuracy(self):
        """Test that compliance rate is accurate."""
        evidence = self.ecr.get_evidence(self.github_evidence_id)
        metadata = evidence.get('metadata', {})
        metrics = metadata.get('metrics', {})

        # Expected value from GitHub audit summary
        self.assertEqual(metrics.get('compliance_rate'), 0.00)


def run_tests():
    """Run all tests and generate report."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestGitHubAuditECRIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestGitHubAuditSyncEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestConfluencePageContent))
    suite.addTests(loader.loadTestsFromTestCase(TestControlOrchestration))
    suite.addTests(loader.loadTestsFromTestCase(TestMetricsAccuracy))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Generate test report
    report_path = JARVIS_ROOT / "test-reports" / "github_audit_sync_test_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    test_report = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'total_tests': result.testsRun,
        'passed': result.testsRun - len(result.failures) - len(result.errors),
        'failed': len(result.failures),
        'error_count': len(result.errors),
        'success_rate': ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100) if result.testsRun > 0 else 0,
        'failures': [str(f) for f in result.failures],
        'errors': [str(e) for e in result.errors]
    }

    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(test_report, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*80}")
    print(f"Test Report saved to: {report_path}")
    print(f"{'='*80}")
    print("\n📊 Summary:")
    print(f"   - Total Tests: {test_report['total_tests']}")
    print(f"   - Passed: {test_report['passed']}")
    print(f"   - Failed: {test_report['failed']}")
    print(f"   - Errors: {test_report['errors']}")
    print(f"   - Success Rate: {test_report['success_rate']:.2f}%")

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
