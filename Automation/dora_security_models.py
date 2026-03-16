#!/usr/bin/env python3
"""
JARVIS Framework - DORA & Security Metrics Data Models

Defines data structures for DevSecOps metrics integrating:
- DORA metrics (deployment frequency, lead time, change failure rate, MTTR)
- Security posture (vulnerabilities, controls, scan coverage)
- GRC compliance scores (NIST CSF 2.0, FFIEC, PCI DSS, OWASP, MITRE ATT&CK)
- Time-series tracking and monthly aggregations

Author: JARVIS Framework
Date: 2026-02-12
Compliance: NIST CSF 2.0, FFIEC, PCI DSS 4.0, OWASP Top 10, ASVS, MASVS, MITRE ATT&CK
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from enum import Enum


class TrendDirection(Enum):
    """Trend direction for metrics."""
    IMPROVING = "improving"
    STABLE = "stable"
    DEGRADING = "degrading"
    UNKNOWN = "unknown"


class MaturityLevel(Enum):
    """Security maturity levels aligned with NIST CSF."""
    TIER_0_PARTIAL = "tier_0_partial"
    TIER_1_RISK_INFORMED = "tier_1_risk_informed"
    TIER_2_REPEATABLE = "tier_2_repeatable"
    TIER_3_ADAPTIVE = "tier_3_adaptive"
    TIER_4_OPTIMIZING = "tier_4_optimizing"


class RiskLevel(Enum):
    """Risk level classifications."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


@dataclass
class DeploymentFrequencyMetrics:
    """DORA Deployment Frequency → Security Gate Pass Rate."""
    total_deployments: int = 0
    passed_clean: int = 0
    passed_with_waivers: int = 0
    blocked_critical: int = 0
    blocked_high: int = 0
    blocked_other: int = 0
    pass_rate: float = 0.0  # percentage
    improvement_vs_prior_period: Optional[float] = None  # percentage change

    def calculate_pass_rate(self):
        """Calculate deployment pass rate."""
        if self.total_deployments == 0:
            self.pass_rate = 0.0
            return
        passed = self.passed_clean + self.passed_with_waivers
        self.pass_rate = (passed / self.total_deployments) * 100


@dataclass
class RemediationTimeMetrics:
    """DORA Lead Time → Mean Time to Remediate (MTTR) by severity."""
    critical: Dict[str, Any] = field(default_factory=lambda: {
        "mean_days": 0,
        "median_days": 0,
        "target_days": 7,
        "sla_compliance": 0.0,
        "count": 0
    })
    high: Dict[str, Any] = field(default_factory=lambda: {
        "mean_days": 0,
        "median_days": 0,
        "target_days": 14,
        "sla_compliance": 0.0,
        "count": 0
    })
    medium: Dict[str, Any] = field(default_factory=lambda: {
        "mean_days": 0,
        "median_days": 0,
        "target_days": 30,
        "sla_compliance": 0.0,
        "count": 0
    })
    low: Dict[str, Any] = field(default_factory=lambda: {
        "mean_days": 0,
        "median_days": 0,
        "target_days": 90,
        "sla_compliance": 0.0,
        "count": 0
    })
    overall_trend: TrendDirection = TrendDirection.UNKNOWN


@dataclass
class SecurityRegressionMetrics:
    """DORA Change Failure Rate → Security Regression Rate."""
    deployments_analyzed: int = 0
    new_vulns_introduced: int = 0
    regression_rate_pct: float = 0.0
    target_rate_pct: float = 5.0
    status: str = "unknown"  # above_target, at_target, below_target
    root_causes: List[str] = field(default_factory=list)

    def calculate_regression_rate(self):
        """Calculate security regression rate."""
        if self.deployments_analyzed == 0:
            self.regression_rate_pct = 0.0
            return
        self.regression_rate_pct = (self.new_vulns_introduced / self.deployments_analyzed) * 100

        if self.regression_rate_pct > self.target_rate_pct:
            self.status = "above_target"
        elif self.regression_rate_pct == self.target_rate_pct:
            self.status = "at_target"
        else:
            self.status = "below_target"


@dataclass
class IncidentResponseMetrics:
    """DORA Mean Time to Restore → Security Incident Response Time."""
    critical_exploits: Dict[str, Any] = field(default_factory=lambda: {
        "mean_hours": 0.0,
        "target_hours": 4.0,
        "incidents_last_90d": 0,
        "sla_compliance": 0.0
    })
    high_vulnerabilities: Dict[str, Any] = field(default_factory=lambda: {
        "mean_hours": 0.0,
        "target_hours": 24.0,
        "incidents_last_90d": 0,
        "sla_compliance": 0.0
    })
    security_incidents: Dict[str, Any] = field(default_factory=lambda: {
        "mean_hours": 0.0,
        "target_hours": 2.0,
        "incidents_last_90d": 0,
        "sla_compliance": 0.0
    })
    overall_status: str = "unknown"  # exceeding, meeting, missing


@dataclass
class DORAMetrics:
    """Complete DORA metrics with security overlay."""
    deployment_frequency: DeploymentFrequencyMetrics = field(default_factory=DeploymentFrequencyMetrics)
    lead_time_for_changes: RemediationTimeMetrics = field(default_factory=RemediationTimeMetrics)
    change_failure_rate: SecurityRegressionMetrics = field(default_factory=SecurityRegressionMetrics)
    mean_time_to_restore: IncidentResponseMetrics = field(default_factory=IncidentResponseMetrics)
    overall_score: float = 0.0  # 0-100
    maturity_level: str = "developing"  # developing, performing, elite


@dataclass
class VulnerabilityMetrics:
    """Vulnerability tracking by severity."""
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    total: int = 0
    vs_baseline: Optional[Dict[str, Any]] = None
    trend: TrendDirection = TrendDirection.UNKNOWN

    def calculate_total(self):
        """Calculate total vulnerabilities."""
        self.total = self.critical + self.high + self.medium + self.low


@dataclass
class SecurityControlMetrics:
    """Security control implementation status."""
    implemented: int = 0
    partial: int = 0
    missing: int = 0
    not_applicable: int = 0
    total_applicable: int = 0
    coverage_pct: float = 0.0
    maturity_level: MaturityLevel = MaturityLevel.TIER_0_PARTIAL

    def calculate_coverage(self):
        """Calculate control coverage percentage."""
        if self.total_applicable == 0:
            self.coverage_pct = 0.0
            return
        self.coverage_pct = (self.implemented / self.total_applicable) * 100


@dataclass
class ScanCoverageMetrics:
    """Security scanning coverage."""
    sast_enabled: bool = False
    sca_enabled: bool = False
    secrets_enabled: bool = False
    dast_enabled: bool = False
    iac_enabled: bool = False
    container_enabled: bool = False
    coverage_score: float = 0.0  # 0-100
    last_scan_date: Optional[str] = None

    def calculate_coverage(self):
        """Calculate overall scan coverage score."""
        enabled_count = sum([
            self.sast_enabled,
            self.sca_enabled,
            self.secrets_enabled,
            self.dast_enabled,
            self.iac_enabled,
            self.container_enabled
        ])
        self.coverage_score = (enabled_count / 6) * 100


@dataclass
class SecurityPosture:
    """Complete security posture metrics."""
    vulnerabilities: VulnerabilityMetrics = field(default_factory=VulnerabilityMetrics)
    security_controls: SecurityControlMetrics = field(default_factory=SecurityControlMetrics)
    scan_coverage: ScanCoverageMetrics = field(default_factory=ScanCoverageMetrics)
    overall_score: float = 0.0  # 0-100
    risk_level: RiskLevel = RiskLevel.MEDIUM
    last_assessment: Optional[str] = None


@dataclass
class FrameworkCompliance:
    """Compliance score for a specific framework."""
    framework_name: str
    framework_version: str
    controls_applicable: int = 0
    controls_implemented: int = 0
    controls_partial: int = 0
    controls_missing: int = 0
    compliance_pct: float = 0.0
    maturity_level: str = "developing"
    last_assessed: Optional[str] = None

    def calculate_compliance(self):
        """Calculate compliance percentage."""
        if self.controls_applicable == 0:
            self.compliance_pct = 0.0
            return
        # Full credit for implemented, partial credit for partial
        weighted_implemented = self.controls_implemented + (self.controls_partial * 0.5)
        self.compliance_pct = (weighted_implemented / self.controls_applicable) * 100


@dataclass
class ComplianceScore:
    """Comprehensive GRC compliance scores."""
    nist_csf: Optional[FrameworkCompliance] = None
    ffiec: Optional[FrameworkCompliance] = None
    pci_dss: Optional[FrameworkCompliance] = None
    owasp_top10: Optional[FrameworkCompliance] = None
    owasp_asvs: Optional[FrameworkCompliance] = None
    owasp_masvs: Optional[FrameworkCompliance] = None
    mitre_attck: Optional[Dict[str, Any]] = None  # Tactics/techniques coverage
    overall_compliance_score: float = 0.0

    def calculate_overall_score(self):
        """Calculate weighted overall compliance score."""
        scores = []
        weights = []

        frameworks = [
            (self.nist_csf, 0.25),
            (self.ffiec, 0.20),
            (self.pci_dss, 0.15),
            (self.owasp_top10, 0.15),
            (self.owasp_asvs, 0.15),
            (self.owasp_masvs, 0.10)
        ]

        for framework, weight in frameworks:
            if framework is not None:
                scores.append(framework.compliance_pct * weight)
                weights.append(weight)

        if weights:
            self.overall_compliance_score = sum(scores) / sum(weights)
        else:
            self.overall_compliance_score = 0.0


@dataclass
class TimeSeriesDataPoint:
    """Single data point in time series."""
    timestamp: str
    dora: Optional[Dict[str, Any]] = None
    security: Optional[Dict[str, Any]] = None
    compliance: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MonthlyAggregate:
    """Monthly aggregated metrics."""
    month: str  # YYYY-MM
    repo: str
    data_points: List[TimeSeriesDataPoint] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)

    def calculate_summary(self):
        """Calculate monthly summary statistics."""
        if not self.data_points:
            return

        # Extract deployment pass rates
        pass_rates = []
        critical_mttrs = []
        vuln_counts = []
        compliance_scores = []

        for dp in self.data_points:
            if dp.dora and 'deployment_frequency' in dp.dora:
                if 'rate' in dp.dora['deployment_frequency']:
                    pass_rates.append(dp.dora['deployment_frequency']['rate'])

            if dp.dora and 'lead_time' in dp.dora:
                if 'critical' in dp.dora['lead_time']:
                    critical_mttrs.append(dp.dora['lead_time']['critical'])

            if dp.security:
                total = sum(dp.security.values()) if isinstance(dp.security, dict) else 0
                vuln_counts.append(total)

            if dp.compliance:
                if 'nist_csf' in dp.compliance:
                    compliance_scores.append(dp.compliance['nist_csf'])

        # Calculate averages and trends
        self.summary = {
            "avg_deployment_pass_rate": sum(pass_rates) / len(pass_rates) if pass_rates else 0,
            "avg_critical_mttr": sum(critical_mttrs) / len(critical_mttrs) if critical_mttrs else 0,
            "avg_vulnerability_count": sum(vuln_counts) / len(vuln_counts) if vuln_counts else 0,
            "avg_compliance_score": sum(compliance_scores) / len(compliance_scores) if compliance_scores else 0,
            "data_points_count": len(self.data_points),
            "vulnerability_trend": self._calculate_trend(vuln_counts),
            "compliance_trend": self._calculate_trend(compliance_scores)
        }

    @staticmethod
    def _calculate_trend(values: List[float]) -> str:
        """Calculate trend from values."""
        if len(values) < 2:
            return "unknown"

        # Simple linear trend: compare first half to second half
        mid = len(values) // 2
        first_half = sum(values[:mid]) / mid if mid > 0 else 0
        second_half = sum(values[mid:]) / (len(values) - mid) if len(values) - mid > 0 else 0

        if second_half < first_half * 0.95:  # 5% improvement threshold
            return "improving"
        elif second_half > first_half * 1.05:  # 5% degradation threshold
            return "degrading"
        else:
            return "stable"


@dataclass
class RepositoryMetrics:
    """Complete metrics for a single repository."""
    repo_full_name: str
    repo_url: str
    assessment_date: str
    dora_metrics: DORAMetrics = field(default_factory=DORAMetrics)
    security_posture: SecurityPosture = field(default_factory=SecurityPosture)
    compliance_scores: ComplianceScore = field(default_factory=ComplianceScore)
    risk_posture: Dict[str, Any] = field(default_factory=lambda: {
        "inherent_risk": "high",
        "residual_risk": "medium",
        "risk_reduction": "0%",
        "risk_trend": "stable"
    })
    executive_summary: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RepositoryMetrics':
        """Create instance from dictionary."""
        # Convert nested dataclasses
        if 'dora_metrics' in data:
            data['dora_metrics'] = DORAMetrics(**data['dora_metrics'])
        if 'security_posture' in data:
            data['security_posture'] = SecurityPosture(**data['security_posture'])
        if 'compliance_scores' in data:
            data['compliance_scores'] = ComplianceScore(**data['compliance_scores'])

        return cls(**data)


@dataclass
class OrganizationMetrics:
    """Aggregated metrics across all repositories."""
    organization_name: str
    assessment_date: str
    total_repos: int = 0
    repo_metrics: List[RepositoryMetrics] = field(default_factory=list)
    aggregate_dora: Optional[DORAMetrics] = None
    aggregate_security: Optional[SecurityPosture] = None
    aggregate_compliance: Optional[ComplianceScore] = None
    high_risk_repos: List[str] = field(default_factory=list)
    top_vulnerabilities: List[Dict[str, Any]] = field(default_factory=list)
    portfolio_dashboard: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


# Utility functions for metrics calculations

def calculate_overall_security_score(security_posture: SecurityPosture) -> float:
    """
    Calculate overall security score (0-100) from security posture.

    Weighted calculation:
    - Vulnerability count: 40%
    - Control coverage: 30%
    - Scan coverage: 30%
    """
    # Vulnerability score (inverse - fewer is better)
    vuln_total = security_posture.vulnerabilities.total
    if vuln_total == 0:
        vuln_score = 100.0
    elif vuln_total < 10:
        vuln_score = 90.0
    elif vuln_total < 25:
        vuln_score = 75.0
    elif vuln_total < 50:
        vuln_score = 60.0
    elif vuln_total < 100:
        vuln_score = 40.0
    else:
        vuln_score = 20.0

    # Control coverage score
    control_score = security_posture.security_controls.coverage_pct

    # Scan coverage score
    scan_score = security_posture.scan_coverage.coverage_score

    # Weighted average
    overall_score = (vuln_score * 0.4) + (control_score * 0.3) + (scan_score * 0.3)

    return round(overall_score, 2)


def calculate_dora_maturity_level(dora_metrics: DORAMetrics) -> str:
    """
    Calculate DORA maturity level based on metrics.

    Levels:
    - Elite: Top performers
    - Performing: Above average
    - Developing: Average
    - Emerging: Below average
    """
    score = dora_metrics.overall_score

    if score >= 85:
        return "elite"
    elif score >= 70:
        return "performing"
    elif score >= 50:
        return "developing"
    else:
        return "emerging"


def map_nist_csf_tier(compliance_pct: float) -> MaturityLevel:
    """Map NIST CSF compliance percentage to tier."""
    if compliance_pct >= 90:
        return MaturityLevel.TIER_4_OPTIMIZING
    elif compliance_pct >= 75:
        return MaturityLevel.TIER_3_ADAPTIVE
    elif compliance_pct >= 60:
        return MaturityLevel.TIER_2_REPEATABLE
    elif compliance_pct >= 40:
        return MaturityLevel.TIER_1_RISK_INFORMED
    else:
        return MaturityLevel.TIER_0_PARTIAL
