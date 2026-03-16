#!/usr/bin/env python3
"""
Compliance Metrics Module

This module calculates and tracks compliance metrics for audit-ready reporting.
Provides real-time compliance scoring, coverage analysis, and trend tracking.

Author: JARVIS Framework
Date: 2026-01-14
Compliance: NIST CSF 2.0, FFIEC, PCI DSS 4.0, OWASP Top 10:2025, NIST AI RMF
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict

from evidence_control_registry import EvidenceControlRegistry
from control_orchestration_engine import ControlOrchestrationEngine, ComplianceState
from control_ownership_matrix import ControlOwnershipMatrix

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
METRICS_PATH = JARVIS_ROOT / "data" / "compliance_metrics.json"


@dataclass
class ComplianceMetrics:
    """Compliance metrics data class."""
    timestamp: str
    control_coverage: float
    automated_evidence: float
    audit_findings: int
    evidence_trace_time: float
    drift_detection_active: bool
    total_controls: int
    compliant_controls: int
    non_compliant_controls: int
    pending_controls: int
    exception_controls: int
    total_evidence: int
    validated_evidence: int
    examiner_ready_evidence: int
    by_framework: Dict[str, Any]
    by_subsidiary: Dict[str, Any]
    reviews_due: int
    ownership_coverage: float


class ComplianceMetricsEngine:
    """Compliance metrics calculation engine."""

    def __init__(self):
        """Initialize compliance metrics engine."""
        self.ecr = EvidenceControlRegistry()
        self.engine = ControlOrchestrationEngine()
        self.ownership = ControlOwnershipMatrix()
        self.metrics_path = METRICS_PATH

    def calculate_control_coverage(self) -> Tuple[float, Dict[str, int]]:
        """
        Calculate control coverage percentage.

        Returns:
            Tuple[float, Dict]: Coverage percentage and control counts
        """
        controls = self.engine.controls_cache

        total_controls = len(controls)
        if total_controls == 0:
            return 0.0, {'total': 0, 'with_evidence': 0}

        controls_with_evidence = 0
        for control in controls.values():
            if control.related_evidence and len(control.related_evidence) > 0:
                controls_with_evidence += 1

        coverage = (controls_with_evidence / total_controls) * 100

        counts = {
            'total': total_controls,
            'with_evidence': controls_with_evidence,
            'without_evidence': total_controls - controls_with_evidence
        }

        logger.info(f"Control coverage: {coverage:.2f}% ({controls_with_evidence}/{total_controls})")
        return coverage, counts

    def calculate_automated_evidence(self) -> Tuple[float, Dict[str, int]]:
        """
        Calculate automated evidence collection percentage.

        Returns:
            Tuple[float, Dict]: Automation percentage and evidence counts
        """
        # Query all evidence
        all_evidence = self.ecr.query_evidence(limit=10000)

        total_evidence = len(all_evidence)
        if total_evidence == 0:
            return 0.0, {'total': 0, 'automated': 0, 'manual': 0}

        automated_evidence = sum(
            1 for e in all_evidence
            if e['collection_method'] in ['automated', 'MCP', 'scheduled']
        )

        automation_percentage = (automated_evidence / total_evidence) * 100

        counts = {
            'total': total_evidence,
            'automated': automated_evidence,
            'manual': total_evidence - automated_evidence
        }

        logger.info(f"Automated evidence: {automation_percentage:.2f}% ({automated_evidence}/{total_evidence})")
        return automation_percentage, counts

    def calculate_evidence_trace_time(self, sample_size: int = 10) -> Tuple[float, List[float]]:
        """
        Calculate average evidence trace time across sample controls.

        Args:
            sample_size: Number of controls to sample

        Returns:
            Tuple[float, List[float]]: Average trace time and individual times
        """
        controls = list(self.engine.controls_cache.values())[:sample_size]

        trace_times = []
        for control in controls:
            _, trace_time = self.ecr.trace_evidence(control.control_id)
            trace_times.append(trace_time)

        avg_trace_time = sum(trace_times) / len(trace_times) if trace_times else 0.0

        logger.info(f"Average evidence trace time: {avg_trace_time:.3f}s (sample: {len(trace_times)})")
        return avg_trace_time, trace_times

    def calculate_compliance_by_framework(self) -> Dict[str, Any]:
        """
        Calculate compliance metrics by framework.

        Returns:
            Dict: Framework-specific compliance metrics
        """
        by_framework = {}

        for control in self.engine.controls_cache.values():
            framework = control.framework

            if framework not in by_framework:
                by_framework[framework] = {
                    'total_controls': 0,
                    'compliant': 0,
                    'non_compliant': 0,
                    'pending': 0,
                    'exception': 0,
                    'compliance_score': 0.0
                }

            by_framework[framework]['total_controls'] += 1

            if control.compliance_state == ComplianceState.COMPLIANT.value:
                by_framework[framework]['compliant'] += 1
            elif control.compliance_state == ComplianceState.NON_COMPLIANT.value:
                by_framework[framework]['non_compliant'] += 1
            elif control.compliance_state == ComplianceState.PENDING.value:
                by_framework[framework]['pending'] += 1
            elif control.compliance_state == ComplianceState.EXCEPTION.value:
                by_framework[framework]['exception'] += 1

        # Calculate compliance scores
        for framework, metrics in by_framework.items():
            total = metrics['total_controls']
            if total > 0:
                compliant = metrics['compliant'] + metrics['exception']  # Exceptions count as compliant
                metrics['compliance_score'] = (compliant / total) * 100

        logger.info(f"Compliance by framework: {len(by_framework)} frameworks")
        return by_framework

    def calculate_compliance_by_subsidiary(self) -> Dict[str, Any]:
        """
        Calculate compliance metrics by subsidiary.

        Returns:
            Dict: Subsidiary-specific compliance metrics
        """
        by_subsidiary = {}

        # Get all ownership records
        ownership_records = self.ownership.query_ownership(limit=10000)

        for record in ownership_records:
            subsidiary = record['subsidiary']
            control_id = record['control_id']

            if subsidiary not in by_subsidiary:
                by_subsidiary[subsidiary] = {
                    'total_controls': 0,
                    'compliant': 0,
                    'non_compliant': 0,
                    'pending': 0
                }

            by_subsidiary[subsidiary]['total_controls'] += 1

            # Get control state
            control = self.engine.get_control(control_id)
            if control:
                if control.compliance_state == ComplianceState.COMPLIANT.value:
                    by_subsidiary[subsidiary]['compliant'] += 1
                elif control.compliance_state == ComplianceState.NON_COMPLIANT.value:
                    by_subsidiary[subsidiary]['non_compliant'] += 1
                elif control.compliance_state == ComplianceState.PENDING.value:
                    by_subsidiary[subsidiary]['pending'] += 1

        logger.info(f"Compliance by subsidiary: {len(by_subsidiary)} subsidiaries")
        return by_subsidiary

    def calculate_comprehensive_metrics(self) -> ComplianceMetrics:
        """
        Calculate comprehensive compliance metrics.

        Returns:
            ComplianceMetrics: Complete metrics object
        """
        logger.info("Calculating comprehensive compliance metrics...")

        # Control coverage
        control_coverage, coverage_counts = self.calculate_control_coverage()

        # Automated evidence
        automated_evidence, evidence_counts = self.calculate_automated_evidence()

        # Evidence trace time
        avg_trace_time, _ = self.calculate_evidence_trace_time(sample_size=10)

        # Compliance by framework
        by_framework = self.calculate_compliance_by_framework()

        # Compliance by subsidiary
        by_subsidiary = self.calculate_compliance_by_subsidiary()

        # Control state counts
        controls = self.engine.controls_cache.values()
        compliant_controls = sum(1 for c in controls if c.compliance_state == ComplianceState.COMPLIANT.value)
        non_compliant_controls = sum(1 for c in controls if c.compliance_state == ComplianceState.NON_COMPLIANT.value)
        pending_controls = sum(1 for c in controls if c.compliance_state == ComplianceState.PENDING.value)
        exception_controls = sum(1 for c in controls if c.compliance_state == ComplianceState.EXCEPTION.value)

        # Evidence counts
        all_evidence = self.ecr.query_evidence(limit=10000)
        validated_evidence = sum(1 for e in all_evidence if e['validation_status'] == 'validated')
        examiner_ready_evidence = sum(1 for e in all_evidence if e['examiner_ready'])

        # Drift detection
        drifted_controls = self.engine.detect_drift()
        drift_detection_active = len(drifted_controls) > 0

        # Reviews due
        reviews_due_list = self.ownership.get_reviews_due(days_ahead=7)
        reviews_due = len(reviews_due_list)

        # Ownership coverage
        ownership_validation = self.ownership.validate_ownership_coverage()
        ownership_coverage = ownership_validation['coverage_percentage']

        # Audit findings (placeholder - would come from audit system)
        audit_findings = non_compliant_controls  # Critical findings

        metrics = ComplianceMetrics(
            timestamp=datetime.utcnow().isoformat() + 'Z',
            control_coverage=control_coverage,
            automated_evidence=automated_evidence,
            audit_findings=audit_findings,
            evidence_trace_time=avg_trace_time,
            drift_detection_active=drift_detection_active,
            total_controls=coverage_counts['total'],
            compliant_controls=compliant_controls,
            non_compliant_controls=non_compliant_controls,
            pending_controls=pending_controls,
            exception_controls=exception_controls,
            total_evidence=evidence_counts['total'],
            validated_evidence=validated_evidence,
            examiner_ready_evidence=examiner_ready_evidence,
            by_framework=by_framework,
            by_subsidiary=by_subsidiary,
            reviews_due=reviews_due,
            ownership_coverage=ownership_coverage
        )

        logger.info("Comprehensive metrics calculation complete")
        return metrics

    def save_metrics(self, metrics: ComplianceMetrics) -> None:
        """
        Save metrics to file.

        Args:
            metrics: Compliance metrics object
        """
        self.metrics_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing metrics history
        history = []
        if self.metrics_path.exists():
            try:
                history = json.loads(self.metrics_path.read_text())
            except Exception as e:
                logger.warning(f"Could not load metrics history: {e}")

        # Add new metrics
        history.append(asdict(metrics))

        # Keep last 90 days of metrics
        cutoff_date = datetime.utcnow() - timedelta(days=90)
        history = [
            m for m in history
            if datetime.fromisoformat(m['timestamp'].replace('Z', '+00:00')) > cutoff_date
        ]

        # Save
        self.metrics_path.write_text(json.dumps(history, indent=2))
        logger.info(f"Metrics saved: {self.metrics_path} ({len(history)} records)")

    def get_metrics_history(self, days: int = 30) -> List[ComplianceMetrics]:
        """
        Get metrics history for specified days.

        Args:
            days: Number of days of history

        Returns:
            List[ComplianceMetrics]: Historical metrics
        """
        if not self.metrics_path.exists():
            return []

        try:
            history = json.loads(self.metrics_path.read_text())

            cutoff_date = datetime.utcnow() - timedelta(days=days)
            filtered = [
                ComplianceMetrics(**m) for m in history
                if datetime.fromisoformat(m['timestamp'].replace('Z', '+00:00')) > cutoff_date
            ]

            return filtered
        except Exception as e:
            logger.error(f"Failed to load metrics history: {e}")
            return []

    def generate_compliance_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive compliance report.

        Returns:
            Dict: Compliance report
        """
        metrics = self.calculate_comprehensive_metrics()

        # Determine audit readiness
        audit_ready = (
            metrics.control_coverage >= 95.0 and
            metrics.automated_evidence >= 70.0 and
            metrics.audit_findings == 0 and
            metrics.evidence_trace_time < 300.0  # < 5 minutes
        )

        report = {
            'report_date': metrics.timestamp,
            'audit_ready': audit_ready,
            'summary': {
                'control_coverage': f"{metrics.control_coverage:.2f}%",
                'automated_evidence': f"{metrics.automated_evidence:.2f}%",
                'critical_findings': metrics.audit_findings,
                'evidence_trace_time': f"{metrics.evidence_trace_time:.3f}s",
                'drift_detection': 'Active' if metrics.drift_detection_active else 'Inactive'
            },
            'controls': {
                'total': metrics.total_controls,
                'compliant': metrics.compliant_controls,
                'non_compliant': metrics.non_compliant_controls,
                'pending': metrics.pending_controls,
                'exception': metrics.exception_controls
            },
            'evidence': {
                'total': metrics.total_evidence,
                'validated': metrics.validated_evidence,
                'examiner_ready': metrics.examiner_ready_evidence
            },
            'by_framework': metrics.by_framework,
            'by_subsidiary': metrics.by_subsidiary,
            'ownership': {
                'coverage': f"{metrics.ownership_coverage:.2f}%",
                'reviews_due': metrics.reviews_due
            },
            'audit_requirements': {
                'control_coverage_target': '95%',
                'control_coverage_actual': f"{metrics.control_coverage:.2f}%",
                'control_coverage_met': metrics.control_coverage >= 95.0,
                'automated_evidence_target': '70%',
                'automated_evidence_actual': f"{metrics.automated_evidence:.2f}%",
                'automated_evidence_met': metrics.automated_evidence >= 70.0,
                'critical_findings_target': '0',
                'critical_findings_actual': str(metrics.audit_findings),
                'critical_findings_met': metrics.audit_findings == 0,
                'evidence_trace_time_target': '< 5 minutes',
                'evidence_trace_time_actual': f"{metrics.evidence_trace_time:.3f}s",
                'evidence_trace_time_met': metrics.evidence_trace_time < 300.0
            }
        }

        logger.info(f"Compliance report generated - Audit ready: {audit_ready}")
        return report

    def calculate_compliance_score(self, framework: Optional[str] = None) -> float:
        """
        Calculate overall compliance score.

        Args:
            framework: Optional framework filter

        Returns:
            float: Compliance score (0-100)
        """
        controls = self.engine.controls_cache.values()

        if framework:
            controls = [c for c in controls if c.framework == framework]

        if not controls:
            return 0.0

        total = len(controls)
        compliant = sum(
            1 for c in controls
            if c.compliance_state in [ComplianceState.COMPLIANT.value, ComplianceState.EXCEPTION.value]
        )

        score = (compliant / total) * 100
        logger.info(f"Compliance score{' for ' + framework if framework else ''}: {score:.2f}%")
        return score


# Convenience functions
def calculate_comprehensive_metrics() -> ComplianceMetrics:
    """Calculate comprehensive metrics (convenience function)."""
    engine = ComplianceMetricsEngine()
    return engine.calculate_comprehensive_metrics()


def generate_compliance_report() -> Dict[str, Any]:
    """Generate compliance report (convenience function)."""
    engine = ComplianceMetricsEngine()
    return engine.generate_compliance_report()


def calculate_compliance_score(framework: Optional[str] = None) -> float:
    """Calculate compliance score (convenience function)."""
    engine = ComplianceMetricsEngine()
    return engine.calculate_compliance_score(framework)


def save_metrics() -> None:
    """Calculate and save metrics (convenience function)."""
    engine = ComplianceMetricsEngine()
    metrics = engine.calculate_comprehensive_metrics()
    engine.save_metrics(metrics)


if __name__ == "__main__":
    # Generate and save metrics
    engine = ComplianceMetricsEngine()
    metrics = engine.calculate_comprehensive_metrics()
    engine.save_metrics(metrics)

    # Generate report
    report = engine.generate_compliance_report()
    print(json.dumps(report, indent=2))
