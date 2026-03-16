#!/usr/bin/env python3
"""
JARVIS Framework - Assessment Time-Stamping Helper

Ensures consistent time-stamping across all assessment activities to support
trending and historical analysis per the ONE REPO = ONE FOLDER rule.

When an existing repo folder exists:
- Update findings with new time-stamped reports
- Preserve historical data
- Enable trend analysis over time

Usage:
    from assessment_timestamping import get_timestamped_filename, create_assessment_history_entry

    filename = get_timestamped_filename("security-assessment", "md")
    # Returns: "security-assessment-20260212-223045.md"
"""

from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import json


def get_timestamp(format: str = "file") -> str:
    """
    Get standardized timestamp string.

    Args:
        format: "file" (for filenames), "iso" (ISO 8601), or "readable"

    Returns:
        Timestamp string
    """
    now = datetime.utcnow()

    if format == "file":
        return now.strftime("%Y%m%d-%H%M%S")
    elif format == "iso":
        return now.isoformat() + "Z"
    elif format == "readable":
        return now.strftime("%Y-%m-%d %H:%M:%S UTC")
    else:
        raise ValueError(f"Unknown format: {format}")


def get_timestamped_filename(base_name: str, extension: str, timestamp: Optional[str] = None) -> str:
    """
    Generate time-stamped filename.

    Args:
        base_name: Base filename (without extension)
        extension: File extension (without dot)
        timestamp: Optional timestamp (uses current time if not provided)

    Returns:
        Time-stamped filename

    Examples:
        get_timestamped_filename("security-assessment", "md")
        # Returns: "security-assessment-20260212-223045.md"

        get_timestamped_filename("scan-results", "json", "20260101-120000")
        # Returns: "scan-results-20260101-120000.json"
    """
    if timestamp is None:
        timestamp = get_timestamp("file")

    return f"{base_name}-{timestamp}.{extension}"


def create_assessment_history_entry(
    project_path: Path,
    assessment_type: str,
    findings_summary: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
) -> Path:
    """
    Create history entry for an assessment.

    Maintains assessment-history.json in project root with all assessment activities.

    Args:
        project_path: Path to project folder
        assessment_type: Type of assessment ("initial", "reassessment", "scan", "audit")
        findings_summary: Summary of findings (e.g., {"critical": 5, "high": 12})
        metadata: Optional additional metadata

    Returns:
        Path to history file
    """
    history_file = project_path / "assessment-history.json"

    # Load existing history
    if history_file.exists():
        with open(history_file, "r") as f:
            history = json.load(f)
    else:
        history = {
            "project": project_path.name,
            "created": get_timestamp("iso"),
            "assessments": []
        }

    # Create new entry
    entry = {
        "timestamp": get_timestamp("iso"),
        "readable_time": get_timestamp("readable"),
        "type": assessment_type,
        "findings": findings_summary,
        "metadata": metadata or {}
    }

    # Add to history
    history["assessments"].append(entry)
    history["last_updated"] = get_timestamp("iso")
    history["total_assessments"] = len(history["assessments"])

    # Save updated history
    with open(history_file, "w") as f:
        json.dump(history, f, indent=2)

    return history_file


def get_assessment_history(project_path: Path) -> Optional[Dict[str, Any]]:
    """
    Get assessment history for a project.

    Args:
        project_path: Path to project folder

    Returns:
        History dict or None if no history exists
    """
    history_file = project_path / "assessment-history.json"

    if not history_file.exists():
        return None

    with open(history_file, "r") as f:
        return json.load(f)


def get_trend_summary(project_path: Path, finding_type: str = "critical") -> Optional[List[Dict[str, Any]]]:
    """
    Get trend data for a specific finding type.

    Args:
        project_path: Path to project folder
        finding_type: Finding severity ("critical", "high", "medium", "low")

    Returns:
        List of {"timestamp", "count"} dicts showing trend over time
    """
    history = get_assessment_history(project_path)

    if not history:
        return None

    trend = []
    for assessment in history.get("assessments", []):
        findings = assessment.get("findings", {})
        count = findings.get(finding_type, 0)

        trend.append({
            "timestamp": assessment["timestamp"],
            "readable_time": assessment["readable_time"],
            "type": assessment["type"],
            "count": count
        })

    return trend


def generate_trend_report(project_path: Path) -> str:
    """
    Generate markdown trend report from assessment history.

    Args:
        project_path: Path to project folder

    Returns:
        Markdown report string
    """
    history = get_assessment_history(project_path)

    if not history:
        return "No assessment history found."

    lines = [
        f"# Assessment Trend Report: {history['project']}",
        "",
        f"**Total Assessments:** {history['total_assessments']}  ",
        f"**First Assessment:** {history['created']}  ",
        f"**Last Updated:** {history['last_updated']}  ",
        "",
        "## Assessment History",
        "",
        "| Date | Type | Critical | High | Medium | Low |",
        "|------|------|----------|------|--------|-----|"
    ]

    for assessment in history.get("assessments", []):
        findings = assessment.get("findings", {})
        lines.append(
            f"| {assessment['readable_time']} "
            f"| {assessment['type']} "
            f"| {findings.get('critical', 0)} "
            f"| {findings.get('high', 0)} "
            f"| {findings.get('medium', 0)} "
            f"| {findings.get('low', 0)} |"
        )

    # Add trend analysis
    lines.extend([
        "",
        "## Trend Analysis",
        ""
    ])

    for severity in ["critical", "high", "medium", "low"]:
        trend = get_trend_summary(project_path, severity)
        if trend and len(trend) >= 2:
            first = trend[0]["count"]
            last = trend[-1]["count"]
            change = last - first

            if change < 0:
                emoji = "📉"
                direction = "decreased"
            elif change > 0:
                emoji = "📈"
                direction = "increased"
            else:
                emoji = "➡️"
                direction = "unchanged"

            lines.append(
                f"- **{severity.capitalize()}**: {emoji} {direction} "
                f"({first} → {last}, change: {change:+d})"
            )

    return "\n".join(lines)


# Standard file naming conventions
NAMING_CONVENTIONS = {
    "initial_assessment": "initial-assessment-{timestamp}",
    "reassessment": "reassessment-{timestamp}",
    "security_scan": "security-scan-{timestamp}",
    "scan_results": "scan-results-{timestamp}",
    "findings_report": "findings-report-{timestamp}",
    "compliance_report": "compliance-report-{timestamp}",
    "executive_summary": "executive-summary-{timestamp}",
    "technical_report": "technical-report-{timestamp}",
    "audit_evidence": "audit-evidence-{timestamp}",
    "dora_metrics": "dora-metrics-{timestamp}",
    "security_posture": "security-posture-{timestamp}",
}


def get_standard_filename(report_type: str, extension: str = "md", timestamp: Optional[str] = None) -> str:
    """
    Get standardized filename for report type.

    Args:
        report_type: Type from NAMING_CONVENTIONS keys
        extension: File extension (without dot)
        timestamp: Optional timestamp (uses current time if not provided)

    Returns:
        Standardized filename

    Examples:
        get_standard_filename("initial_assessment", "md")
        # Returns: "initial-assessment-20260212-223045.md"

        get_standard_filename("security_scan", "json")
        # Returns: "security-scan-20260212-223045.json"
    """
    if report_type not in NAMING_CONVENTIONS:
        raise ValueError(f"Unknown report type: {report_type}. Valid types: {list(NAMING_CONVENTIONS.keys())}")

    if timestamp is None:
        timestamp = get_timestamp("file")

    base_name = NAMING_CONVENTIONS[report_type].format(timestamp=timestamp)
    return f"{base_name}.{extension}"


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 assessment_timestamping.py <project-path>")
        print("\nExample:")
        print("  python3 assessment_timestamping.py ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment")
        sys.exit(1)

    project_path = Path(sys.argv[1])

    if not project_path.exists():
        print(f"Error: Project path not found: {project_path}")
        sys.exit(1)

    # Generate and print trend report
    report = generate_trend_report(project_path)
    print(report)

    # Save to reports folder
    report_file = project_path / "reports" / get_standard_filename("findings_report", "md")
    report_file.parent.mkdir(parents=True, exist_ok=True)
    with open(report_file, "w") as f:
        f.write(report)

    print(f"\n✓ Trend report saved to: {report_file}")
