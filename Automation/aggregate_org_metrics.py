#!/usr/bin/env python3
"""
JARVIS Framework - Organization-Level Metrics Aggregator

Aggregates metrics across all repositories to provide organization-wide views:
- Portfolio-wide security posture
- Aggregate DORA metrics
- Organization compliance status
- Risk heat map by repository
- Top vulnerabilities across organization
- Remediation velocity trends
- Outlier identification

Supports calendar-period reporting: run without --repo to get metrics for a month
or date range (e.g. --month 2026-01 or --start 2026-01-01 --end 2026-01-31).

Output: Portfolio dashboard JSON for organization-wide reporting

Author: JARVIS Framework
Date: 2026-02-12
"""

import json
import re
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import statistics

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Projects directory
PROJECTS_DIR = Path(os.environ.get('JARVIS_PROJECTS_DIR', Path.home() / 'Cursor_Projects' / 'Projects'))

from Automation.dora_security_models import OrganizationMetrics
from Automation.metrics_time_series import TimeSeriesStorage

# Logging (JARVIS SDLC)
try:
    from Automation.logging_utility import JarvisLogger, LogLevel
    _logger = JarvisLogger(context_name="aggregate_org_metrics")
except ImportError:
    _logger = None

def _log(level: str, message: str, **context) -> None:
    if _logger:
        try:
            lvl = getattr(LogLevel, level.upper(), LogLevel.INFO)
            _logger.log(lvl, "aggregate_org_metrics", message, context or None)
        except Exception:
            pass
    if level.upper() in ("ERROR", "CRITICAL"):
        print(f"[{level}] {message}", file=sys.stderr)
    else:
        print(message, file=sys.stdout)

# YYYY-MM and YYYY-MM-DD validation (validation-before-claim)
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def validate_month(year_month: str) -> Tuple[bool, str]:
    """Validate YYYY-MM. Returns (ok, error_message)."""
    if not year_month or not MONTH_RE.match(year_month):
        return False, "Month must be YYYY-MM (e.g. 2026-01)"
    _y, m = int(year_month[:4]), int(year_month[5:7])
    if m < 1 or m > 12:
        return False, "Month must be 01-12"
    return True, ""


def validate_date(date_str: str) -> Tuple[bool, str]:
    """Validate YYYY-MM-DD. Returns (ok, error_message)."""
    if not date_str or not DATE_RE.match(date_str):
        return False, "Date must be YYYY-MM-DD (e.g. 2026-01-15)"
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True, ""
    except ValueError as e:
        return False, str(e)


def discover_assessment_projects() -> List[Path]:
    """
    Discover all security assessment projects with metrics.

    Returns:
        List of paths to assessment project directories
    """
    if not PROJECTS_DIR.exists():
        return []

    assessment_projects = []
    seen = set()

    # Search roots: Projects/ top-level AND Projects/protect/repo-audit/
    search_roots = [PROJECTS_DIR, PROJECTS_DIR / "protect" / "repo-audit"]

    for root in search_roots:
        if not root.exists():
            continue
        for project_dir in root.iterdir():
            if not project_dir.is_dir():
                continue
            if project_dir.resolve() in seen:
                continue
            name = project_dir.name
            if 'Security-Assessment' in name or 'Security-Review' in name:
                metrics_dir = project_dir / "metrics"
                if metrics_dir.exists():
                    assessment_projects.append(project_dir)
                    seen.add(project_dir.resolve())

    return sorted(assessment_projects)


def load_latest_metrics(project_dir: Path) -> Optional[Dict[str, Any]]:
    """
    Load latest metrics from a project's time-series data.

    Args:
        project_dir: Path to assessment project directory

    Returns:
        Latest metrics data or None if not available
    """
    metrics_dir = project_dir / "metrics"

    try:
        storage = TimeSeriesStorage(metrics_dir)
        all_months = storage.get_all_months()

        if not all_months:
            return None

        # Get most recent month
        latest_month = all_months[-1]
        month_data = storage.get_month_data(latest_month)

        if not month_data or not month_data.get("data_points"):
            return None

        # Get most recent data point from the month
        latest_point = month_data["data_points"][-1]

        return {
            "project_name": project_dir.name,
            "project_path": str(project_dir),
            "repo": month_data.get("repo", project_dir.name),
            "month": latest_month,
            "timestamp": latest_point.get("timestamp"),
            "dora": latest_point.get("dora", {}),
            "security": latest_point.get("security", {}),
            "compliance": latest_point.get("compliance", {}),
            "metadata": latest_point.get("metadata", {})
        }

    except Exception as e:
        _log("WARN", f"Could not load metrics from {project_dir.name}: {e}")
        return None


def load_metrics_for_month(project_dir: Path, year_month: str) -> Optional[Dict[str, Any]]:
    """
    Load metrics for a specific calendar month from a project's time-series data.
    Used for calendar-period reporting (e.g. January, February) without requiring --repo.

    Args:
        project_dir: Path to assessment project directory
        year_month: Month in YYYY-MM format (e.g. 2026-01)

    Returns:
        Metrics data for that month (latest data point in month) or None if not available
    """
    metrics_dir = project_dir / "metrics"
    try:
        storage = TimeSeriesStorage(metrics_dir)
        month_data = storage.get_month_data(year_month)
        if not month_data or not month_data.get("data_points"):
            return None
        latest_point = month_data["data_points"][-1]
        return {
            "project_name": project_dir.name,
            "project_path": str(project_dir),
            "repo": month_data.get("repo", project_dir.name),
            "month": year_month,
            "timestamp": latest_point.get("timestamp"),
            "dora": latest_point.get("dora", {}),
            "security": latest_point.get("security", {}),
            "compliance": latest_point.get("compliance", {}),
            "metadata": latest_point.get("metadata", {}),
        }
    except Exception as e:
        _log("WARN", f"Could not load metrics for {year_month} from {project_dir.name}: {e}")
        return None


def load_metrics_for_date_range(
    project_dir: Path, start_date: str, end_date: str
) -> Optional[Dict[str, Any]]:
    """
    Load metrics for a date range; aggregates to latest data point in range per project.
    Used for calendar-period reporting (e.g. --start 2026-01-01 --end 2026-01-31) without --repo.

    Args:
        project_dir: Path to assessment project directory
        start_date: Start date YYYY-MM-DD
        end_date: End date YYYY-MM-DD

    Returns:
        Single metrics dict using latest data point in range, or None
    """
    metrics_dir = project_dir / "metrics"
    try:
        storage = TimeSeriesStorage(metrics_dir)
        data_points = storage.get_date_range(start_date, end_date)
        if not data_points:
            return None
        latest_point = data_points[-1]
        return {
            "project_name": project_dir.name,
            "project_path": str(project_dir),
            "repo": latest_point.get("metadata", {}).get("repo", project_dir.name),
            "month": latest_point.get("timestamp", "")[:7] if latest_point.get("timestamp") else "",
            "timestamp": latest_point.get("timestamp"),
            "dora": latest_point.get("dora", {}),
            "security": latest_point.get("security", {}),
            "compliance": latest_point.get("compliance", {}),
            "metadata": latest_point.get("metadata", {}),
        }
    except Exception as e:
        _log("WARN", f"Could not load metrics for {start_date}..{end_date} from {project_dir.name}: {e}")
        return None


def aggregate_dora_metrics(all_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregate DORA metrics across all repositories.

    Args:
        all_metrics: List of repository metrics

    Returns:
        Aggregated DORA metrics
    """
    deployment_rates = []
    critical_mttrs = []
    regression_rates = []
    incident_mttrs = []

    for metrics in all_metrics:
        dora = metrics.get("dora", {})

        if "deployment_frequency" in dora:
            rate = dora["deployment_frequency"].get("rate", 0)
            if rate > 0:
                deployment_rates.append(rate)

        if "lead_time" in dora:
            mttr = dora["lead_time"].get("critical", 0)
            if mttr > 0:
                critical_mttrs.append(mttr)

        if "change_failure_rate" in dora:
            rate = dora["change_failure_rate"].get("rate", 0)
            if rate >= 0:
                regression_rates.append(rate)

        if "mttr" in dora:
            mttr = dora["mttr"].get("critical", 0)
            if mttr > 0:
                incident_mttrs.append(mttr)

    def calc_stats(values: List[float]) -> Dict[str, float]:
        if not values:
            return {"min": 0, "max": 0, "avg": 0, "median": 0, "p90": 0}

        sorted_vals = sorted(values)
        n = len(sorted_vals)
        return {
            "min": min(sorted_vals),
            "max": max(sorted_vals),
            "avg": statistics.mean(sorted_vals),
            "median": statistics.median(sorted_vals),
            "p90": sorted_vals[int(n * 0.9)] if n > 0 else 0
        }

    return {
        "deployment_pass_rate": calc_stats(deployment_rates),
        "critical_mttr_days": calc_stats(critical_mttrs),
        "security_regression_rate": calc_stats(regression_rates),
        "incident_response_hours": calc_stats(incident_mttrs),
        "repos_analyzed": len([m for m in all_metrics if m.get("dora")]),
        "overall_maturity": calculate_org_dora_maturity(deployment_rates, critical_mttrs, regression_rates)
    }


def calculate_org_dora_maturity(pass_rates: List[float], mttrs: List[float], regressions: List[float]) -> str:
    """Calculate organization-wide DORA maturity level."""
    if not pass_rates or not mttrs:
        return "unknown"

    avg_pass_rate = statistics.mean(pass_rates) if pass_rates else 0
    avg_mttr = statistics.mean(mttrs) if mttrs else 999
    avg_regression = statistics.mean(regressions) if regressions else 100

    if avg_pass_rate >= 90 and avg_mttr < 7 and avg_regression < 3:
        return "elite"
    elif avg_pass_rate >= 75 and avg_mttr < 14 and avg_regression < 10:
        return "performing"
    elif avg_pass_rate >= 60 and avg_mttr < 30 and avg_regression < 20:
        return "developing"
    else:
        return "emerging"


def aggregate_security_posture(all_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregate security posture across all repositories.

    Args:
        all_metrics: List of repository metrics

    Returns:
        Aggregated security posture
    """
    total_critical = 0
    total_high = 0
    total_medium = 0
    total_low = 0
    security_scores = []

    for metrics in all_metrics:
        security = metrics.get("security", {})

        total_critical += security.get("critical", 0)
        total_high += security.get("high", 0)
        total_medium += security.get("medium", 0)
        total_low += security.get("low", 0)

        score = security.get("overall_score", 0)
        if score > 0:
            security_scores.append(score)

    return {
        "vulnerabilities": {
            "critical": total_critical,
            "high": total_high,
            "medium": total_medium,
            "low": total_low,
            "total": total_critical + total_high + total_medium + total_low
        },
        "overall_score": {
            "avg": statistics.mean(security_scores) if security_scores else 0,
            "min": min(security_scores) if security_scores else 0,
            "max": max(security_scores) if security_scores else 0,
            "median": statistics.median(security_scores) if security_scores else 0
        },
        "repos_analyzed": len([m for m in all_metrics if m.get("security")])
    }


def identify_high_risk_repos(all_metrics: List[Dict[str, Any]], threshold: int = 5) -> List[Dict[str, Any]]:
    """
    Identify high-risk repositories.

    Args:
        all_metrics: List of repository metrics
        threshold: Critical vulnerability threshold for high-risk classification

    Returns:
        List of high-risk repository details
    """
    high_risk = []

    for metrics in all_metrics:
        security = metrics.get("security", {})
        critical = security.get("critical", 0)
        high_vulns = security.get("high", 0)
        score = security.get("overall_score", 0)

        # High-risk criteria: >threshold critical, or >10 high, or score <50
        if critical > threshold or high_vulns > 10 or (score > 0 and score < 50):
            high_risk.append({
                "repo": metrics.get("repo"),
                "project_name": metrics.get("project_name"),
                "critical_vulns": critical,
                "high_vulns": high_vulns,
                "security_score": score,
                "risk_level": "CRITICAL" if critical > threshold else "HIGH"
            })

    # Sort by risk (critical count desc, then high count desc)
    high_risk.sort(key=lambda x: (x["critical_vulns"], x["high_vulns"]), reverse=True)

    return high_risk


def identify_top_vulnerabilities(all_metrics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Identify top vulnerability types across organization.

    NOTE: This requires access to detailed scan artifacts, which may not be available
    in aggregated metrics. Returns placeholder structure for now.

    Args:
        all_metrics: List of repository metrics

    Returns:
        List of top vulnerability types
    """
    # Placeholder implementation
    # In full implementation, would parse all scan artifacts and count CWEs/CVEs
    return [
        {"type": "CWE-79", "name": "Cross-Site Scripting (XSS)", "count": 0, "severity": "HIGH"},
        {"type": "CWE-89", "name": "SQL Injection", "count": 0, "severity": "CRITICAL"},
        {"type": "CVE-2024-*", "name": "Dependency Vulnerabilities", "count": 0, "severity": "HIGH"}
    ]


def calculate_org_metrics(
    organization_name: str = "DFH",
    year_month: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> OrganizationMetrics:
    """
    Calculate organization-wide metrics.
    Can use latest data (no period), a single month (--month YYYY-MM), or a date range (--start/--end).
    No --repo required: discovers all assessment projects and aggregates for the requested period.

    Args:
        organization_name: Organization name
        year_month: Optional YYYY-MM for calendar month (e.g. 2026-01)
        start_date: Optional start date YYYY-MM-DD (with end_date)
        end_date: Optional end date YYYY-MM-DD (with start_date)

    Returns:
        OrganizationMetrics with aggregated data
    """
    org_metrics = OrganizationMetrics(
        organization_name=organization_name,
        assessment_date=datetime.now().isoformat() + "Z"
    )

    # Discover all assessment projects (no repo filter)
    projects = discover_assessment_projects()
    org_metrics.total_repos = len(projects)

    # Load metrics from all projects for the requested period
    all_metrics = []
    for project_dir in projects:
        if year_month:
            metrics = load_metrics_for_month(project_dir, year_month)
        elif start_date and end_date:
            metrics = load_metrics_for_date_range(project_dir, start_date, end_date)
        else:
            metrics = load_latest_metrics(project_dir)
        if metrics:
            all_metrics.append(metrics)

    # Aggregate DORA metrics
    org_metrics.aggregate_dora = aggregate_dora_metrics(all_metrics)

    # Aggregate security posture
    org_metrics.aggregate_security = aggregate_security_posture(all_metrics)

    # Identify high-risk repos
    org_metrics.high_risk_repos = [r["repo"] for r in identify_high_risk_repos(all_metrics)]

    # Identify top vulnerabilities
    org_metrics.top_vulnerabilities = identify_top_vulnerabilities(all_metrics)

    # Create portfolio dashboard data
    org_metrics.portfolio_dashboard = {
        "total_projects": org_metrics.total_repos,
        "projects_with_metrics": len(all_metrics),
        "coverage_percentage": (len(all_metrics) / org_metrics.total_repos * 100) if org_metrics.total_repos > 0 else 0,
        "high_risk_count": len(org_metrics.high_risk_repos),
        "assessment_date": org_metrics.assessment_date,
        "dora_maturity": org_metrics.aggregate_dora.get("overall_maturity", "unknown") if org_metrics.aggregate_dora else "unknown"
    }

    return org_metrics


def main():
    """CLI for organization metrics aggregation. No --repo required; use --month or --start/--end for calendar period."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Aggregate organization-wide security metrics. Run without --repo; use --month or --start/--end for a calendar period (e.g. January, February)."
    )
    parser.add_argument("--org-name", default="DFH", help="Organization name")
    parser.add_argument("--output", help="Output JSON file")
    parser.add_argument("--format", default="json", choices=["json", "summary"],
                       help="Output format")
    parser.add_argument("--month", metavar="YYYY-MM", help="Calendar month for metrics (e.g. 2026-01, 2026-02). No repo required.")
    parser.add_argument("--start", metavar="YYYY-MM-DD", help="Start date for period (use with --end)")
    parser.add_argument("--end", metavar="YYYY-MM-DD", help="End date for period (use with --start)")

    args = parser.parse_args()

    # Validation before claim: validate period args
    year_month = getattr(args, "month", None)
    start_date = getattr(args, "start", None)
    end_date = getattr(args, "end", None)

    if year_month:
        ok, err = validate_month(year_month)
        if not ok:
            _log("ERROR", err)
            return 1
    if start_date or end_date:
        if not start_date or not end_date:
            _log("ERROR", "Both --start and --end are required for date range.")
            return 1
        for label, d in (("--start", start_date), ("--end", end_date)):
            ok, err = validate_date(d)
            if not ok:
                _log("ERROR", f"{label}: {err}")
                return 1
        if start_date > end_date:
            _log("ERROR", "Start date must be before or equal to end date.")
            return 1

    _log("INFO", "Discovering security assessment projects...")
    projects = discover_assessment_projects()
    _log("INFO", f"Found {len(projects)} assessment projects with metrics")

    period_desc = ""
    if year_month:
        period_desc = f" for month {year_month}"
    elif start_date and end_date:
        period_desc = f" for period {start_date} to {end_date}"

    _log("INFO", f"Aggregating organization-wide metrics for {args.org_name}{period_desc}...")
    try:
        org_metrics = calculate_org_metrics(
            args.org_name,
            year_month=year_month,
            start_date=start_date,
            end_date=end_date,
        )
    except Exception as e:
        _log("ERROR", f"Failed to calculate org metrics: {e}")
        return 1

    if period_desc:
        org_metrics.assessment_date = (year_month + "-01T00:00:00Z") if year_month else (start_date + "T00:00:00Z")

    if args.format == "json":
        output_data = org_metrics.to_dict()

        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w') as f:
                json.dump(output_data, f, indent=2)
            print(f"\nOrganization metrics saved to: {output_path}")
        else:
            print(json.dumps(output_data, indent=2))

    elif args.format == "summary":
        print("\n=== Organization Metrics Summary ===")
        print(f"Organization: {org_metrics.organization_name}")
        print(f"Total Repositories: {org_metrics.total_repos}")
        print(f"With Metrics: {org_metrics.portfolio_dashboard.get('projects_with_metrics', 0)}")
        print()

        if org_metrics.aggregate_dora:
            dora = org_metrics.aggregate_dora
            print(f"DORA Maturity: {dora.get('overall_maturity', 'unknown').upper()}")
            print(f"  Avg Deployment Pass Rate: {dora.get('deployment_pass_rate', {}).get('avg', 0):.1f}%")
            print(f"  Avg Critical MTTR: {dora.get('critical_mttr_days', {}).get('avg', 0):.1f} days")

        if org_metrics.aggregate_security:
            security = org_metrics.aggregate_security
            vulns = security.get("vulnerabilities", {})
            print()
            print("Security Posture:")
            print(f"  Total Vulnerabilities: {vulns.get('total', 0)}")
            print(f"    Critical: {vulns.get('critical', 0)}")
            print(f"    High: {vulns.get('high', 0)}")
            print(f"  Avg Security Score: {security.get('overall_score', {}).get('avg', 0):.1f}/100")

        print()
        print(f"High-Risk Repositories: {len(org_metrics.high_risk_repos)}")
        for repo in org_metrics.high_risk_repos[:5]:  # Top 5
            print(f"  - {repo}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
