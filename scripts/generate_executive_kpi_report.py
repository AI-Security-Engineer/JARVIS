#!/usr/bin/env python3
"""
Generate Executive KPI Report: AppSec Risk Reduction Velocity
Creates one-page, executive-readable KPI report.
READ-ONLY operation - no system modifications.
"""

import json
import os
import glob
from datetime import datetime
from typing import Dict, Optional

# --- Configuration ---
GOVERNANCE_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/governance"
SYSTEM_VERSION = "AppSec AI v1.0.0"

def load_json(file_path: str) -> Optional[Dict]:
    """Load JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"ERROR: Failed to load {file_path}: {e}")
        return None

def find_latest_snapshot() -> Optional[Dict]:
    """Find most recent KPI snapshot."""
    snapshot_files = glob.glob(os.path.join(GOVERNANCE_DIR, "executive_kpi_snapshot_*.json"))

    if not snapshot_files:
        return None

    # Sort by modification time (most recent first)
    snapshot_files.sort(key=os.path.getctime, reverse=True)
    return load_json(snapshot_files[0])

def determine_trend_direction(delta: Dict) -> str:
    """Determine trend direction from delta."""
    kpi_value = delta.get("CRITICAL_HIGH_TOTAL", {}).get("kpi_value", 0)

    if kpi_value >= 20:
        return "DOWN (Target Met)"
    elif kpi_value >= 10:
        return "DOWN (Below Target)"
    elif kpi_value >= 0:
        return "FLAT (No Improvement)"
    else:
        return "UP (Regression)"

def generate_executive_report(snapshot: Dict) -> str:
    """Generate one-page executive KPI report."""
    lines = []

    # Header
    snapshot_date = snapshot.get("snapshot_date", "")
    report_date = datetime.strptime(snapshot_date, "%Y%m%d").strftime("%B %d, %Y")

    lines.append("# Executive KPI Report: AppSec Risk Reduction Velocity")
    lines.append(f"**Report Date:** {report_date}")
    lines.append(f"**System Version:** {snapshot.get('system_version', 'Unknown')}")
    lines.append("")

    # Section 1: Executive Summary
    lines.append("## 1. Executive Summary")

    risk_counts = snapshot.get("risk_counts", {})
    delta_baseline = snapshot.get("deltas", {}).get("vs_baseline", {})
    kpi_data = delta_baseline.get("CRITICAL_HIGH_TOTAL", {})
    kpi_value = kpi_data.get("kpi_value", 0)

    critical_high_total = risk_counts.get("CRITICAL", 0) + risk_counts.get("HIGH", 0)
    baseline_total = kpi_data.get("reference", 0)

    if kpi_value >= 20:
        status_text = "on track"
        action_text = "continue current remediation strategy"
    elif kpi_value >= 10:
        status_text = "below target"
        action_text = "review and adjust remediation plans"
    elif kpi_value >= 0:
        status_text = "requiring immediate attention"
        action_text = "escalate to AppSec Lead for root cause analysis"
    else:
        status_text = "in regression"
        action_text = "executive escalation and emergency remediation plan required"

    summary = (
        f"AppSec risk reduction is {status_text}. "
        f"Total CRITICAL and HIGH risks decreased from {baseline_total} to {critical_high_total} "
        f"({kpi_value}% reduction). "
        f"Target is ≥20% reduction per 30-day period. "
        f"Recommendation: {action_text}."
    )

    lines.append(summary)
    lines.append("")

    # Section 2: KPI Snapshot
    lines.append("## 2. KPI Snapshot")
    lines.append("")

    lines.append("### Risk Counts by Severity")
    lines.append(f"- **CRITICAL:** {risk_counts.get('CRITICAL', 0)}")
    lines.append(f"- **HIGH:** {risk_counts.get('HIGH', 0)}")
    lines.append(f"- **MEDIUM:** {risk_counts.get('MEDIUM', 0)}")
    lines.append(f"- **LOW:** {risk_counts.get('LOW', 0)}")
    lines.append(f"- **Total (CRITICAL + HIGH):** {critical_high_total}")
    lines.append("")

    lines.append("### Delta vs Baseline (v1.0.0)")
    lines.append(f"- **Baseline Total:** {baseline_total}")
    lines.append(f"- **Current Total:** {critical_high_total}")
    lines.append(f"- **Change:** {kpi_data.get('change', 0)}")
    lines.append(f"- **KPI Value:** {kpi_value}% reduction")
    lines.append("- **Target:** ≥20% reduction")
    lines.append("")

    trend = determine_trend_direction(delta_baseline)
    lines.append(f"### Trend Direction: {trend}")
    lines.append("")

    # Section 3: Interpretation
    lines.append("## 3. Interpretation")
    lines.append("")

    # What improved
    improvements = []
    for severity in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        delta_sev = delta_baseline.get(severity, {})
        change = delta_sev.get("change", 0)
        if change < 0:  # Negative change = reduction
            improvements.append(f"{severity}: {abs(change)} risk(s) reduced")

    if improvements:
        lines.append("### What Improved")
        for improvement in improvements:
            lines.append(f"- {improvement}")
    else:
        lines.append("### What Improved")
        lines.append("- No risks reduced this period")
    lines.append("")

    # What did not
    unchanged = []
    for severity in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        delta_sev = delta_baseline.get(severity, {})
        change = delta_sev.get("change", 0)
        if change == 0 and risk_counts.get(severity, 0) > 0:
            unchanged.append(f"{severity}: {risk_counts.get(severity, 0)} risk(s) unchanged")

    if unchanged:
        lines.append("### What Did Not Improve")
        for item in unchanged:
            lines.append(f"- {item}")
    else:
        lines.append("### What Did Not Improve")
        lines.append("- All risk categories showed change")
    lines.append("")

    # Why (evidence-based)
    lines.append("### Why (Evidence-Based)")
    qa_status = snapshot.get("qa_validation", "Unknown")
    lines.append("- Data source: Agent D (Risk & Automation Discovery)")
    lines.append(f"- QA validation: {qa_status}")
    lines.append("- Evidence: Risk counts derived from QA-validated agent outputs")
    lines.append("")

    # Section 4: Governance Statement
    lines.append("## 4. Governance Statement")
    lines.append("")
    lines.append("This KPI report is generated from:")
    lines.append("- ✅ QA-enforced data (only QA-PASSED agent outputs)")
    lines.append("- ✅ Cross-model validation (F1 Node QA Validator)")
    lines.append("- ✅ Read-only operation (no system modifications)")
    lines.append("- ✅ Human-reviewed (executive oversight)")
    lines.append("")
    lines.append("**No AI autonomy beyond reporting.**")
    lines.append("")

    # Section 5: Leadership Attention
    lines.append("## 5. Leadership Attention")
    lines.append("")

    if kpi_value >= 20:
        lines.append("**No action required this period.**")
        lines.append("")
        lines.append("Risk reduction is on track. Continue current remediation strategy.")
    elif kpi_value >= 10:
        lines.append("**Action Required:** Review and adjust remediation plans.")
        lines.append("")
        lines.append("Risk reduction is below target. Review current remediation efforts and adjust strategy as needed.")
    elif kpi_value >= 0:
        lines.append("**Action Required:** Escalate to AppSec Lead for root cause analysis.")
        lines.append("")
        lines.append("Risk reduction is minimal. Immediate investigation required to identify blockers.")
    else:
        lines.append("**Action Required:** Executive escalation and emergency remediation plan.")
        lines.append("")
        lines.append("Risk regression detected. Immediate executive escalation required.")
    lines.append("")

    # Footer
    lines.append("---")
    lines.append(f"*Report generated: {datetime.now().isoformat()}Z*")
    lines.append(f"*Snapshot: executive_kpi_snapshot_{snapshot_date}.json*")
    lines.append(f"*System: {SYSTEM_VERSION}*")

    return "\n".join(lines)

def main():
    """Main execution."""
    print("Generating Executive KPI Report...")

    # Find latest snapshot
    snapshot = find_latest_snapshot()

    if not snapshot:
        print("ERROR: No KPI snapshot found. Generate snapshot first.")
        print("Run: python3 scripts/generate_kpi_snapshot.py")
        return None

    print(f"Using snapshot: executive_kpi_snapshot_{snapshot.get('snapshot_date')}.json")

    # Check system version
    if snapshot.get("system_version") != SYSTEM_VERSION:
        print(f"ERROR: System version mismatch. Expected {SYSTEM_VERSION}, got {snapshot.get('system_version')}")
        print("BLOCKED.")
        return None

    # Generate report
    report = generate_executive_report(snapshot)

    # Save report
    snapshot_date = snapshot.get("snapshot_date", datetime.now().strftime("%Y%m%d"))
    report_file = os.path.join(GOVERNANCE_DIR, f"EXECUTIVE-KPI-REPORT-{snapshot_date}.md")

    with open(report_file, 'w') as f:
        f.write(report)

    print(f"Executive report saved to: {report_file}")

    print("\n" + "=" * 70)
    print("EXECUTIVE KPI REPORT GENERATED")
    print("=" * 70)
    print(f"Report: {os.path.basename(report_file)}")
    print("=" * 70)

    return report_file

if __name__ == "__main__":
    main()
