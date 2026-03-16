#!/usr/bin/env python3
"""
JARVIS Framework - DORA Metrics Calculator

Calculates DORA metrics with security overlay from:
- Security scan artifacts (Semgrep, Trivy, OSV-Scanner, Gitleaks)
- GitHub API data (deployments, PRs, issues)
- Git history (remediation tracking)

DORA Metrics:
1. Deployment Frequency → Security Gate Pass Rate
2. Lead Time for Changes → Mean Time to Remediate (MTTR)
3. Change Failure Rate → Security Regression Rate
4. Mean Time to Restore → Incident Response Time

Author: JARVIS Framework
Date: 2026-02-12
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.dora_security_models import (
    DORAMetrics,
    DeploymentFrequencyMetrics,
    RemediationTimeMetrics,
    SecurityRegressionMetrics,
    IncidentResponseMetrics
)
from Automation.severity_mapping import normalize_semgrep, normalize_sca

try:
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("Warning: requests module not found. GitHub API features disabled.", file=sys.stderr)


def get_github_token() -> Optional[str]:
    """Get GitHub token from environment."""
    return (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


def parse_semgrep_results(semgrep_file: Path) -> Dict[str, List[Dict]]:
    """Parse Semgrep SAST results."""
    if not semgrep_file.exists():
        return {"critical": [], "high": [], "medium": [], "low": []}

    try:
        with open(semgrep_file) as f:
            data = json.load(f)

        findings_by_severity = {"critical": [], "high": [], "medium": [], "low": []}

        for result in data.get("results", []):
            severity_raw = result.get("extra", {}).get("severity", "INFO")
            rule_id = result.get("check_id", "")
            severity = normalize_semgrep(severity_raw, rule_id)

            finding = {
                "tool": "Semgrep",
                "severity": severity,
                "rule_id": rule_id,
                "message": result.get("extra", {}).get("message", ""),
                "file": result.get("path", ""),
                "line": result.get("start", {}).get("line", 0),
                "cwe": result.get("extra", {}).get("metadata", {}).get("cwe", [])
            }

            findings_by_severity[severity.lower()].append(finding)

        return findings_by_severity

    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error parsing Semgrep results: {e}", file=sys.stderr)
        return {"critical": [], "high": [], "medium": [], "low": []}


def parse_trivy_results(trivy_file: Path) -> Dict[str, List[Dict]]:
    """Parse Trivy SCA results."""
    if not trivy_file.exists():
        return {"critical": [], "high": [], "medium": [], "low": []}

    try:
        with open(trivy_file) as f:
            data = json.load(f)

        findings_by_severity = {"critical": [], "high": [], "medium": [], "low": []}

        for result in data.get("Results", []):
            for vuln in result.get("Vulnerabilities", []):
                severity_raw = vuln.get("Severity", "UNKNOWN")
                severity = normalize_sca(severity_raw).lower()

                finding = {
                    "tool": "Trivy",
                    "severity": severity,
                    "vuln_id": vuln.get("VulnerabilityID", ""),
                    "package": vuln.get("PkgName", ""),
                    "installed_version": vuln.get("InstalledVersion", ""),
                    "fixed_version": vuln.get("FixedVersion", ""),
                    "cvss_score": vuln.get("CVSS", {}).get("nvd", {}).get("V3Score", 0)
                }

                findings_by_severity[severity].append(finding)

        return findings_by_severity

    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error parsing Trivy results: {e}", file=sys.stderr)
        return {"critical": [], "high": [], "medium": [], "low": []}


def calculate_deployment_frequency(artifacts_dir: Path, repo_path: Path,
                                   github_api_url: Optional[str] = None) -> DeploymentFrequencyMetrics:
    """
    Calculate Deployment Frequency → Security Gate Pass Rate.

    Analyzes:
    - Total deployments (from GitHub API or git tags)
    - Deployments blocked by critical/high findings
    - Deployments passed with waivers
    - Clean deployments
    """
    metrics = DeploymentFrequencyMetrics()

    # Parse current scan results to determine if would block
    semgrep_findings = parse_semgrep_results(artifacts_dir / "semgrep.json")
    trivy_findings = parse_trivy_results(artifacts_dir / "trivy.json")

    critical_count = len(semgrep_findings["critical"]) + len(trivy_findings["critical"])
    high_count = len(semgrep_findings["high"]) + len(trivy_findings["high"])

    # Simulate deployment decision
    # In real implementation, this would query actual deployment history
    metrics.total_deployments = 1  # Current scan

    if critical_count > 0:
        metrics.blocked_critical = 1
    elif high_count > 5:  # Threshold: more than 5 high findings blocks
        metrics.blocked_high = 1
    else:
        if high_count > 0:
            metrics.passed_with_waivers = 1  # Would need waiver for high findings
        else:
            metrics.passed_clean = 1

    metrics.calculate_pass_rate()

    # TODO: Query GitHub API for actual deployment history over last 30 days
    # if HAS_REQUESTS and github_api_url:
    #     deployments = query_github_deployments(github_api_url)
    #     metrics = aggregate_deployment_history(deployments)

    return metrics


def calculate_remediation_time(artifacts_dir: Path, repo_path: Path,
                                previous_scans: List[Path] = None) -> RemediationTimeMetrics:
    """
    Calculate Lead Time for Changes → Mean Time to Remediate (MTTR).

    Tracks how long it takes to fix vulnerabilities by severity.
    Requires historical scan data to calculate accurate MTTR.
    """
    metrics = RemediationTimeMetrics()

    if not previous_scans:
        # No historical data, return empty metrics
        return metrics

    # Parse current findings
    current_semgrep = parse_semgrep_results(artifacts_dir / "semgrep.json")
    current_trivy = parse_trivy_results(artifacts_dir / "trivy.json")

    current_findings = set()
    for severity in ["critical", "high", "medium", "low"]:
        for finding in current_semgrep[severity]:
            current_findings.add((finding["rule_id"], finding["file"], severity))
        for finding in current_trivy[severity]:
            current_findings.add((finding["vuln_id"], finding["package"], severity))

    # Track remediation times by comparing with previous scans
    remediation_times = {"critical": [], "high": [], "medium": [], "low": []}

    for prev_scan_dir in previous_scans:
        prev_semgrep = parse_semgrep_results(prev_scan_dir / "semgrep.json")
        parse_trivy_results(prev_scan_dir / "trivy.json")

        for severity in ["critical", "high", "medium", "low"]:
            for finding in prev_semgrep[severity]:
                key = (finding["rule_id"], finding["file"], severity)
                if key not in current_findings:
                    # This finding was remediated
                    # Calculate days between scans
                    days = calculate_days_between_scans(prev_scan_dir, artifacts_dir)
                    remediation_times[severity].append(days)

    # Calculate mean and median MTTR for each severity
    for severity in ["critical", "high", "medium", "low"]:
        if remediation_times[severity]:
            times = remediation_times[severity]
            metrics_dict = getattr(metrics, severity)
            metrics_dict["mean_days"] = sum(times) / len(times)
            metrics_dict["median_days"] = sorted(times)[len(times) // 2]
            metrics_dict["count"] = len(times)

            # Calculate SLA compliance
            target = metrics_dict["target_days"]
            compliant = sum(1 for t in times if t <= target)
            metrics_dict["sla_compliance"] = (compliant / len(times)) * 100

    return metrics


def calculate_security_regression(artifacts_dir: Path, previous_scan_dir: Optional[Path]) -> SecurityRegressionMetrics:
    """
    Calculate Change Failure Rate → Security Regression Rate.

    Compares current scan with previous to identify new vulnerabilities introduced.
    """
    metrics = SecurityRegressionMetrics()
    metrics.deployments_analyzed = 1

    if not previous_scan_dir or not previous_scan_dir.exists():
        # No baseline for comparison
        return metrics

    # Parse current and previous findings
    current_semgrep = parse_semgrep_results(artifacts_dir / "semgrep.json")
    current_trivy = parse_trivy_results(artifacts_dir / "trivy.json")

    prev_semgrep = parse_semgrep_results(previous_scan_dir / "semgrep.json")
    prev_trivy = parse_trivy_results(previous_scan_dir / "trivy.json")

    # Build sets of finding identifiers
    current_ids = set()
    for severity in ["critical", "high", "medium", "low"]:
        for finding in current_semgrep[severity]:
            current_ids.add(f"semgrep:{finding['rule_id']}:{finding['file']}")
        for finding in current_trivy[severity]:
            current_ids.add(f"trivy:{finding['vuln_id']}:{finding['package']}")

    prev_ids = set()
    for severity in ["critical", "high", "medium", "low"]:
        for finding in prev_semgrep[severity]:
            prev_ids.add(f"semgrep:{finding['rule_id']}:{finding['file']}")
        for finding in prev_trivy[severity]:
            prev_ids.add(f"trivy:{finding['vuln_id']}:{finding['package']}")

    # Calculate new vulnerabilities (regressions)
    new_vulns = current_ids - prev_ids
    metrics.new_vulns_introduced = len(new_vulns)
    metrics.calculate_regression_rate()

    # Identify root causes (basic heuristics)
    if metrics.new_vulns_introduced > 0:
        # Check for dependency updates
        if any("trivy:" in v for v in new_vulns):
            metrics.root_causes.append("dependency_updates_without_review")
        # Check for new code
        if any("semgrep:" in v for v in new_vulns):
            metrics.root_causes.append("insufficient_pre-commit_scanning")

    return metrics


def calculate_incident_response_time(artifacts_dir: Path, repo_path: Path) -> IncidentResponseMetrics:
    """
    Calculate Mean Time to Restore → Security Incident Response Time.

    In full implementation, would track:
    - Critical exploit patch time
    - High vulnerability remediation time
    - Security incident resolution time

    For now, provides baseline metrics.
    """
    metrics = IncidentResponseMetrics()

    # Parse current findings to estimate response urgency
    semgrep_findings = parse_semgrep_results(artifacts_dir / "semgrep.json")
    trivy_findings = parse_trivy_results(artifacts_dir / "trivy.json")

    critical_count = len(semgrep_findings["critical"]) + len(trivy_findings["critical"])
    high_count = len(semgrep_findings["high"]) + len(trivy_findings["high"])

    # Set baseline targets
    metrics.critical_exploits["incidents_last_90d"] = critical_count
    metrics.high_vulnerabilities["incidents_last_90d"] = high_count

    # In real implementation, would query incident tracking system
    # For now, assume meeting SLAs if findings are recent
    if critical_count == 0:
        metrics.critical_exploits["sla_compliance"] = 100.0
    if high_count == 0:
        metrics.high_vulnerabilities["sla_compliance"] = 100.0

    return metrics


def calculate_days_between_scans(prev_scan_dir: Path, current_scan_dir: Path) -> int:
    """Calculate days between two scan directories based on timestamps."""
    try:
        # Try to extract date from directory name (e.g., scan-2026-02-01)
        # Or use directory modification time
        prev_time = prev_scan_dir.stat().st_mtime
        current_time = current_scan_dir.stat().st_mtime

        days = (current_time - prev_time) / (60 * 60 * 24)
        return int(days)
    except Exception:
        return 30  # Default to 30 days if can't determine


def calculate_repo_dora_metrics(repo_path: Path, artifacts_dir: Path,
                                  previous_scan_dir: Optional[Path] = None,
                                  github_api_url: Optional[str] = None) -> DORAMetrics:
    """
    Calculate complete DORA metrics for a repository.

    Args:
        repo_path: Path to cloned repository
        artifacts_dir: Path to security scan artifacts
        previous_scan_dir: Path to previous scan for comparison
        github_api_url: GitHub API URL for deployment data

    Returns:
        Complete DORA metrics with security overlay
    """
    dora = DORAMetrics()

    # Calculate each DORA metric
    dora.deployment_frequency = calculate_deployment_frequency(artifacts_dir, repo_path, github_api_url)
    dora.lead_time_for_changes = calculate_remediation_time(artifacts_dir, repo_path, [previous_scan_dir] if previous_scan_dir else None)
    dora.change_failure_rate = calculate_security_regression(artifacts_dir, previous_scan_dir)
    dora.mean_time_to_restore = calculate_incident_response_time(artifacts_dir, repo_path)

    # Calculate overall DORA score (0-100)
    # Weighted average of individual metrics
    scores = []

    # Deployment frequency score (pass rate)
    scores.append(dora.deployment_frequency.pass_rate * 0.25)

    # Lead time score (inverse of MTTR, normalized)
    critical_mttr = dora.lead_time_for_changes.critical.get("mean_days", 30)
    mttr_score = max(0, 100 - (critical_mttr / 30 * 100)) * 0.25
    scores.append(mttr_score)

    # Change failure score (inverse of regression rate)
    regression_score = max(0, 100 - (dora.change_failure_rate.regression_rate_pct * 10)) * 0.25
    scores.append(regression_score)

    # MTTR score (incident response)
    critical_mttr_hours = dora.mean_time_to_restore.critical_exploits.get("mean_hours", 24)
    mttr_incident_score = max(0, 100 - (critical_mttr_hours / 24 * 100)) * 0.25
    scores.append(mttr_incident_score)

    dora.overall_score = sum(scores)

    # Determine maturity level
    if dora.overall_score >= 85:
        dora.maturity_level = "elite"
    elif dora.overall_score >= 70:
        dora.maturity_level = "performing"
    elif dora.overall_score >= 50:
        dora.maturity_level = "developing"
    else:
        dora.maturity_level = "emerging"

    return dora


def main():
    """CLI for calculating DORA metrics."""
    import argparse

    parser = argparse.ArgumentParser(description="Calculate DORA security metrics")
    parser.add_argument("--artifacts-dir", required=True, help="Path to scan artifacts directory")
    parser.add_argument("--repo-path", required=True, help="Path to repository")
    parser.add_argument("--previous-scan", help="Path to previous scan artifacts for comparison")
    parser.add_argument("--output", help="Output JSON file for metrics")

    args = parser.parse_args()

    artifacts_dir = Path(args.artifacts_dir)
    repo_path = Path(args.repo_path)
    previous_scan = Path(args.previous_scan) if args.previous_scan else None

    if not artifacts_dir.exists():
        print(f"Error: Artifacts directory not found: {artifacts_dir}", file=sys.stderr)
        return 1

    # Calculate metrics
    dora = calculate_repo_dora_metrics(repo_path, artifacts_dir, previous_scan)

    # Output results
    if args.output:
        from dataclasses import asdict
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(asdict(dora), f, indent=2, default=str)
        print(f"DORA metrics saved to: {output_path}")
    else:
        # Print summary
        print("=== DORA Security Metrics ===")
        print(f"Overall Score: {dora.overall_score:.1f}/100")
        print(f"Maturity Level: {dora.maturity_level.upper()}")
        print()
        print(f"Deployment Frequency (Security Gate Pass Rate): {dora.deployment_frequency.pass_rate:.1f}%")
        print(f"Lead Time (Critical MTTR): {dora.lead_time_for_changes.critical.get('mean_days', 0):.1f} days")
        print(f"Change Failure Rate (Security Regressions): {dora.change_failure_rate.regression_rate_pct:.1f}%")
        print(f"MTTR (Incident Response): {dora.mean_time_to_restore.critical_exploits.get('mean_hours', 0):.1f} hours")

    return 0


if __name__ == "__main__":
    sys.exit(main())
