#!/usr/bin/env python3
"""
Compute Executive KPI: AppSec Risk Reduction Velocity
Calculates percentage reduction in CRITICAL + HIGH risks over 30-day period.
"""

import json
import os
import glob
from datetime import datetime
from typing import Dict, Optional, Tuple

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/governance"
BASELINE_DATE = "2025-12-22"  # v1.0.0 declaration date

def load_agent_d_output(file_path: str) -> Optional[Dict]:
    """Load Agent D (Risk & Automation) output."""
    with open(file_path, 'r') as f:
        return json.load(f)

def count_critical_high_risks(agent_d_output: Dict) -> Tuple[int, int, int]:
    """
    Count CRITICAL and HIGH risks from Agent D output.

    Returns:
        (critical_count, high_count, total_critical_high)
    """
    risks = agent_d_output.get("risks_identified", [])

    critical_count = 0
    high_count = 0

    for risk in risks:
        if isinstance(risk, dict):
            severity = risk.get("severity", "").upper()
            if severity == "CRITICAL":
                critical_count += 1
            elif severity == "HIGH":
                high_count += 1
        elif isinstance(risk, str):
            # Handle string risk identifiers (legacy format)
            if "critical" in risk.lower() or "manual" in risk.lower():
                critical_count += 1
            elif "high" in risk.lower() or "ncr" in risk.lower() or "orphan" in risk.lower():
                high_count += 1

    total = critical_count + high_count
    return critical_count, high_count, total

def find_baseline_output() -> Optional[str]:
    """Find baseline Agent D output (v1.0.0 declaration date)."""
    files = glob.glob(os.path.join(INPUT_DIR, "agent_d_output_*.json"))
    if not files:
        return None

    # Find output closest to baseline date
    baseline_dt = datetime.strptime(BASELINE_DATE, "%Y-%m-%d")
    closest_file = None
    min_diff = None

    for f in files:
        # Extract timestamp from filename
        filename = os.path.basename(f)
        try:
            # Format: agent_d_output_YYYYMMDD_HHMMSS.json
            timestamp_str = filename.replace("agent_d_output_", "").replace(".json", "")
            file_dt = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
            diff = abs((file_dt - baseline_dt).total_seconds())
            if min_diff is None or diff < min_diff:
                min_diff = diff
                closest_file = f
        except:
            continue

    return closest_file

def find_current_output() -> Optional[str]:
    """Find most recent Agent D output."""
    files = glob.glob(os.path.join(INPUT_DIR, "agent_d_output_*.json"))
    if not files:
        return None

    return max(files, key=os.path.getctime)

def compute_kpi(baseline_file: str, current_file: str) -> Dict:
    """Compute KPI from baseline and current Agent D outputs."""
    baseline_data = load_agent_d_output(baseline_file)
    current_data = load_agent_d_output(current_file)

    if not baseline_data or not current_data:
        return None

    # Count risks
    baseline_critical, baseline_high, baseline_total = count_critical_high_risks(baseline_data)
    current_critical, current_high, current_total = count_critical_high_risks(current_data)

    # Calculate KPI
    if baseline_total == 0:
        kpi_value = 0.0  # No baseline risks
        kpi_status = "N/A"
    else:
        kpi_value = ((baseline_total - current_total) / baseline_total) * 100
        if kpi_value >= 20:
            kpi_status = "✅ MET"
        elif kpi_value >= 10:
            kpi_status = "⚠️ BELOW TARGET"
        elif kpi_value >= 0:
            kpi_status = "🔴 CRITICAL"
        else:
            kpi_status = "🔴 REGRESSION"

    # Extract risk details for breakdown
    baseline_risks = baseline_data.get("risks_identified", [])
    current_risks = current_data.get("risks_identified", [])

    # Identify risk changes
    baseline_risk_types = {}
    current_risk_types = {}

    for risk in baseline_risks:
        if isinstance(risk, dict):
            risk_type = risk.get("risk_type", "Unknown")
            severity = risk.get("severity", "").upper()
            baseline_risk_types[risk_type] = severity
        elif isinstance(risk, str):
            baseline_risk_types[risk] = "UNKNOWN"

    for risk in current_risks:
        if isinstance(risk, dict):
            risk_type = risk.get("risk_type", "Unknown")
            severity = risk.get("severity", "").upper()
            current_risk_types[risk_type] = severity
        elif isinstance(risk, str):
            current_risk_types[risk] = "UNKNOWN"

    # Calculate period duration
    baseline_timestamp = os.path.getctime(baseline_file)
    current_timestamp = os.path.getctime(current_file)
    period_days = (current_timestamp - baseline_timestamp) / (24 * 3600)

    return {
        "kpi_id": "APPSEC-KPI-001",
        "kpi_name": "AppSec Risk Reduction Velocity",
        "period_start": datetime.fromtimestamp(baseline_timestamp).isoformat() + "Z",
        "period_end": datetime.fromtimestamp(current_timestamp).isoformat() + "Z",
        "period_days": round(period_days, 1),
        "baseline": {
            "critical_risks": baseline_critical,
            "high_risks": baseline_high,
            "total_critical_high": baseline_total,
            "file": os.path.basename(baseline_file)
        },
        "current": {
            "critical_risks": current_critical,
            "high_risks": current_high,
            "total_critical_high": current_total,
            "file": os.path.basename(current_file)
        },
        "kpi_value": round(kpi_value, 1),
        "kpi_status": kpi_status,
        "target": 20.0,
        "risk_breakdown": {
            "critical": {
                "start": baseline_critical,
                "end": current_critical,
                "change": current_critical - baseline_critical,
                "change_percent": round(((baseline_critical - current_critical) / baseline_critical * 100) if baseline_critical > 0 else 0, 1)
            },
            "high": {
                "start": baseline_high,
                "end": current_high,
                "change": current_high - baseline_high,
                "change_percent": round(((baseline_high - current_high) / baseline_high * 100) if baseline_high > 0 else 0, 1)
            }
        },
        "risk_types": {
            "baseline": baseline_risk_types,
            "current": current_risk_types
        }
    }

def generate_executive_report(kpi_data: Dict) -> str:
    """Generate executive KPI report in Markdown."""
    lines = []
    lines.append("# AppSec Risk Reduction Velocity - Executive KPI Report")
    lines.append(f"**KPI ID:** {kpi_data['kpi_id']}")
    lines.append(f"**Period:** {kpi_data['period_start'][:10]} to {kpi_data['period_end'][:10]} ({kpi_data['period_days']} days)")
    lines.append("")

    lines.append("## KPI Summary")
    lines.append(f"- **Baseline Risks (CRITICAL + HIGH):** {kpi_data['baseline']['total_critical_high']}")
    lines.append(f"- **Current Risks (CRITICAL + HIGH):** {kpi_data['current']['total_critical_high']}")
    lines.append(f"- **KPI Value:** {kpi_data['kpi_value']}% reduction")
    lines.append(f"- **Target:** ≥{kpi_data['target']}% reduction")
    lines.append(f"- **Status:** {kpi_data['kpi_status']}")
    lines.append("")

    lines.append("## Risk Breakdown")
    lines.append("### CRITICAL Risks")
    lines.append(f"- Start: {kpi_data['risk_breakdown']['critical']['start']}")
    lines.append(f"- End: {kpi_data['risk_breakdown']['critical']['end']}")
    lines.append(f"- Change: {kpi_data['risk_breakdown']['critical']['change']} ({kpi_data['risk_breakdown']['critical']['change_percent']}% reduction)")
    lines.append("")

    lines.append("### HIGH Risks")
    lines.append(f"- Start: {kpi_data['risk_breakdown']['high']['start']}")
    lines.append(f"- End: {kpi_data['risk_breakdown']['high']['end']}")
    lines.append(f"- Change: {kpi_data['risk_breakdown']['high']['change']} ({kpi_data['risk_breakdown']['high']['change_percent']}% reduction)")
    lines.append("")

    # Risk type changes
    baseline_types = kpi_data['risk_types']['baseline']
    current_types = kpi_data['risk_types']['current']

    reduced_risks = []
    new_risks = []
    unchanged_risks = []

    for risk_type in set(list(baseline_types.keys()) + list(current_types.keys())):
        baseline_sev = baseline_types.get(risk_type)
        current_sev = current_types.get(risk_type)

        if baseline_sev and not current_sev:
            reduced_risks.append(risk_type)
        elif not baseline_sev and current_sev:
            new_risks.append(risk_type)
        elif baseline_sev == current_sev:
            unchanged_risks.append(risk_type)

    if reduced_risks:
        lines.append("## Top Risk Reductions")
        for i, risk in enumerate(reduced_risks[:5], 1):
            lines.append(f"{i}. **{risk}**: Removed (was {baseline_types.get(risk, 'UNKNOWN')})")
        lines.append("")

    if new_risks:
        lines.append("## New Risks Identified")
        for i, risk in enumerate(new_risks[:5], 1):
            lines.append(f"{i}. **{risk}**: {current_types.get(risk, 'UNKNOWN')}")
        lines.append("")

    if unchanged_risks:
        lines.append("## Risks Requiring Attention")
        for i, risk in enumerate(unchanged_risks[:5], 1):
            lines.append(f"{i}. **{risk}**: {baseline_types.get(risk, 'UNKNOWN')} (no change)")
        lines.append("")

    lines.append("---")
    lines.append(f"*Report generated: {datetime.now().isoformat()}Z*")
    lines.append(f"*Baseline: {kpi_data['baseline']['file']}*")
    lines.append(f"*Current: {kpi_data['current']['file']}*")

    return "\n".join(lines)

def main():
    """Main execution."""
    print("Computing Executive KPI: AppSec Risk Reduction Velocity...")

    # Find baseline and current outputs
    baseline_file = find_baseline_output()
    current_file = find_current_output()

    if not baseline_file:
        print("ERROR: Baseline Agent D output not found.")
        return None

    if not current_file:
        print("ERROR: Current Agent D output not found.")
        return None

    print(f"Baseline: {os.path.basename(baseline_file)}")
    print(f"Current: {os.path.basename(current_file)}")

    # Compute KPI
    kpi_data = compute_kpi(baseline_file, current_file)

    if not kpi_data:
        print("ERROR: KPI computation failed.")
        return None

    # Save KPI JSON
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    kpi_json_path = os.path.join(OUTPUT_DIR, f"executive_kpi_{timestamp}.json")
    with open(kpi_json_path, 'w') as f:
        json.dump(kpi_data, f, indent=2)
    print(f"KPI JSON saved to: {kpi_json_path}")

    # Generate and save executive report
    report = generate_executive_report(kpi_data)
    report_path = os.path.join(OUTPUT_DIR, f"executive_kpi_report_{timestamp}.md")
    with open(report_path, 'w') as f:
        f.write(report)
    print(f"Executive report saved to: {report_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("EXECUTIVE KPI SUMMARY")
    print("=" * 70)
    print(f"KPI Value: {kpi_data['kpi_value']}% reduction")
    print(f"Status: {kpi_data['kpi_status']}")
    print(f"Baseline: {kpi_data['baseline']['total_critical_high']} risks (CRITICAL: {kpi_data['baseline']['critical_risks']}, HIGH: {kpi_data['baseline']['high_risks']})")
    print(f"Current: {kpi_data['current']['total_critical_high']} risks (CRITICAL: {kpi_data['current']['critical_risks']}, HIGH: {kpi_data['current']['high_risks']})")
    print(f"Period: {kpi_data['period_days']} days")
    print("=" * 70)

    return kpi_json_path, report_path

if __name__ == "__main__":
    main()
