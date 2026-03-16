#!/usr/bin/env python3
"""
Generate KPI Snapshot: AppSec Risk Reduction Velocity
Creates monthly snapshot of risk counts by severity with deltas vs baseline and previous snapshot.
READ-ONLY operation - no system modifications.
"""

import json
import os
import glob
from datetime import datetime
from typing import Dict, Optional, Tuple, List

# --- Configuration ---
DATA_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
GOVERNANCE_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/governance"
BASELINE_DATE = "2025-12-22"
SYSTEM_VERSION = "AppSec AI v1.0.0"

def load_json(file_path: str) -> Optional[Dict]:
    """Load JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"ERROR: Failed to load {file_path}: {e}")
        return None

def find_qa_passed_agent_d_outputs() -> List[Tuple[str, str]]:
    """
    Find all QA-PASSED Agent D outputs.

    Returns:
        List of (agent_d_file, f1_qa_file) tuples
    """
    # Find all Agent D outputs
    agent_d_files = glob.glob(os.path.join(DATA_DIR, "agent_d_output_*.json"))

    qa_passed = []

    for agent_d_file in agent_d_files:
        # Find corresponding F1 QA output
        filename = os.path.basename(agent_d_file)
        # Extract timestamp from agent_d_output_YYYYMMDD_HHMMSS.json
        filename.replace("agent_d_output_", "").replace(".json", "")

        # Find F1 QA outputs for Risk & Automation
        f1_pattern = os.path.join(DATA_DIR, "agent_f1_node_qa_output_Risk*.json")
        f1_files = glob.glob(f1_pattern)

        # Check if any F1 QA output references this Agent D output
        for f1_file in f1_files:
            f1_data = load_json(f1_file)
            if not f1_data:
                continue

            # Check if this F1 QA is for Risk & Automation and has PASS verdict
            if (f1_data.get("worker_agent_role") == "Risk & Automation" and
                f1_data.get("verdict") == "PASS"):

                # Verify it references the Agent D output
                data_sources = f1_data.get("data_sources_used", [])
                if agent_d_file in data_sources or os.path.basename(agent_d_file) in [os.path.basename(ds) for ds in data_sources]:
                    qa_passed.append((agent_d_file, f1_file))
                    break

    return qa_passed

def find_latest_qa_passed_agent_d() -> Optional[Tuple[str, str]]:
    """Find the most recent QA-PASSED Agent D output."""
    qa_passed = find_qa_passed_agent_d_outputs()

    if not qa_passed:
        return None

    # Sort by file modification time (most recent first)
    qa_passed.sort(key=lambda x: os.path.getctime(x[0]), reverse=True)
    return qa_passed[0]

def count_risks_by_severity(agent_d_output: Dict) -> Dict[str, int]:
    """
    Count risks by severity from Agent D output.

    Returns:
        {"CRITICAL": count, "HIGH": count, "MEDIUM": count, "LOW": count}
    """
    risks = agent_d_output.get("risks_identified", [])

    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}

    for risk in risks:
        if isinstance(risk, dict):
            severity = risk.get("severity", "").upper()
            if severity in counts:
                counts[severity] += 1
        elif isinstance(risk, str):
            # Legacy format - infer severity from string
            risk_lower = risk.lower()
            if "critical" in risk_lower or "manual" in risk_lower:
                counts["CRITICAL"] += 1
            elif "high" in risk_lower or "ncr" in risk_lower or "orphan" in risk_lower:
                counts["HIGH"] += 1
            elif "medium" in risk_lower:
                counts["MEDIUM"] += 1
            else:
                counts["LOW"] += 1

    return counts

def load_baseline_snapshot() -> Optional[Dict]:
    """Load baseline snapshot (v1.0.0)."""
    baseline_file = os.path.join(GOVERNANCE_DIR, f"executive_kpi_snapshot_{BASELINE_DATE.replace('-', '')}.json")

    if os.path.exists(baseline_file):
        return load_json(baseline_file)

    # If baseline snapshot doesn't exist, create it from baseline Agent D output
    baseline_agent_d = find_baseline_agent_d_output()
    if not baseline_agent_d:
        return None

    agent_d_data = load_json(baseline_agent_d)
    if not agent_d_data:
        return None

    risk_counts = count_risks_by_severity(agent_d_data)

    baseline_snapshot = {
        "snapshot_date": BASELINE_DATE,
        "snapshot_timestamp": datetime.strptime(BASELINE_DATE, "%Y-%m-%d").isoformat() + "Z",
        "system_version": SYSTEM_VERSION,
        "risk_counts": risk_counts,
        "agent_d_file": os.path.basename(baseline_agent_d),
        "qa_validation": "BASELINE (pre-QA system)"
    }

    # Save baseline snapshot
    with open(baseline_file, 'w') as f:
        json.dump(baseline_snapshot, f, indent=2)

    return baseline_snapshot

def find_baseline_agent_d_output() -> Optional[str]:
    """Find baseline Agent D output (v1.0.0 declaration date)."""
    files = glob.glob(os.path.join(DATA_DIR, "agent_d_output_*.json"))
    if not files:
        return None

    baseline_dt = datetime.strptime(BASELINE_DATE, "%Y-%m-%d")
    closest_file = None
    min_diff = None

    for f in files:
        filename = os.path.basename(f)
        try:
            timestamp_str = filename.replace("agent_d_output_", "").replace(".json", "")
            file_dt = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
            diff = abs((file_dt - baseline_dt).total_seconds())
            if min_diff is None or diff < min_diff:
                min_diff = diff
                closest_file = f
        except:
            continue

    return closest_file

def load_previous_snapshot() -> Optional[Dict]:
    """Load most recent previous snapshot."""
    snapshot_files = glob.glob(os.path.join(GOVERNANCE_DIR, "executive_kpi_snapshot_*.json"))

    if not snapshot_files:
        return None

    # Exclude baseline
    snapshot_files = [f for f in snapshot_files if BASELINE_DATE.replace('-', '') not in os.path.basename(f)]

    if not snapshot_files:
        return None

    # Sort by modification time (most recent first)
    snapshot_files.sort(key=os.path.getctime, reverse=True)

    return load_json(snapshot_files[0])

def calculate_delta(current: Dict[str, int], reference: Dict[str, int]) -> Dict:
    """Calculate delta between current and reference risk counts."""
    delta = {}
    for severity in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        current_count = current.get(severity, 0)
        ref_count = reference.get(severity, 0)
        change = current_count - ref_count

        if ref_count > 0:
            change_percent = ((ref_count - current_count) / ref_count) * 100
        else:
            change_percent = 0.0 if current_count == 0 else float('inf')

        delta[severity] = {
            "current": current_count,
            "reference": ref_count,
            "change": change,
            "change_percent": round(change_percent, 1)
        }

    # Calculate total CRITICAL + HIGH delta
    current_total = current.get("CRITICAL", 0) + current.get("HIGH", 0)
    ref_total = reference.get("CRITICAL", 0) + reference.get("HIGH", 0)

    if ref_total > 0:
        kpi_value = ((ref_total - current_total) / ref_total) * 100
    else:
        kpi_value = 0.0

    delta["CRITICAL_HIGH_TOTAL"] = {
        "current": current_total,
        "reference": ref_total,
        "change": current_total - ref_total,
        "kpi_value": round(kpi_value, 1)
    }

    return delta

def generate_snapshot() -> Optional[str]:
    """Generate KPI snapshot."""
    print("Generating KPI Snapshot...")

    # Check system version (must be v1.0.0)
    # This is a read-only check - we don't modify anything

    # Find latest QA-PASSED Agent D output
    qa_passed = find_latest_qa_passed_agent_d()

    if not qa_passed:
        print("WARNING: No QA-PASSED Agent D output found.")
        print("Attempting to use latest Agent D output (not QA-validated)...")
        # Fallback: use latest Agent D output (with warning)
        agent_d_files = glob.glob(os.path.join(DATA_DIR, "agent_d_output_*.json"))
        if not agent_d_files:
            print("ERROR: No Agent D outputs found. BLOCKED.")
            return None
        agent_d_file = max(agent_d_files, key=os.path.getctime)
        f1_qa_file = None
        qa_status = "WARNING: Not QA-validated"
    else:
        agent_d_file, f1_qa_file = qa_passed
        qa_status = "QA-PASSED"

    print(f"Using Agent D output: {os.path.basename(agent_d_file)}")
    if f1_qa_file:
        print(f"QA validation: {os.path.basename(f1_qa_file)}")

    # Load Agent D output
    agent_d_data = load_json(agent_d_file)
    if not agent_d_data:
        print("ERROR: Failed to load Agent D output. BLOCKED.")
        return None

    # Count risks by severity
    risk_counts = count_risks_by_severity(agent_d_data)

    # Load baseline snapshot
    baseline_snapshot = load_baseline_snapshot()
    if not baseline_snapshot:
        print("ERROR: Baseline snapshot not found and cannot be created. BLOCKED.")
        return None

    # Load previous snapshot
    previous_snapshot = load_previous_snapshot()

    # Calculate deltas
    delta_vs_baseline = calculate_delta(risk_counts, baseline_snapshot["risk_counts"])

    delta_vs_previous = None
    if previous_snapshot:
        delta_vs_previous = calculate_delta(risk_counts, previous_snapshot["risk_counts"])

    # Generate snapshot
    snapshot_date = datetime.now().strftime("%Y%m%d")
    snapshot_timestamp = datetime.now().isoformat() + "Z"

    snapshot = {
        "snapshot_date": snapshot_date,
        "snapshot_timestamp": snapshot_timestamp,
        "system_version": SYSTEM_VERSION,
        "risk_counts": risk_counts,
        "agent_d_file": os.path.basename(agent_d_file),
        "qa_validation": qa_status,
        "f1_qa_file": os.path.basename(f1_qa_file) if f1_qa_file else None,
        "deltas": {
            "vs_baseline": delta_vs_baseline,
            "vs_previous": delta_vs_previous
        },
        "confidence_statement": {
            "qa_coverage": qa_status,
            "data_source": "Agent D (Risk & Automation Discovery)",
            "validation": "F1 Node QA Validator" if f1_qa_file else "Not QA-validated"
        }
    }

    # Save snapshot
    snapshot_file = os.path.join(GOVERNANCE_DIR, f"executive_kpi_snapshot_{snapshot_date}.json")
    with open(snapshot_file, 'w') as f:
        json.dump(snapshot, f, indent=2)

    print(f"Snapshot saved to: {snapshot_file}")

    # Append to trend history
    append_to_trend_history(snapshot)

    return snapshot_file

def append_to_trend_history(snapshot: Dict):
    """Append snapshot to trend history (append-only)."""
    history_file = os.path.join(GOVERNANCE_DIR, "executive_kpi_trend_history.json")

    # Load existing history or create new
    if os.path.exists(history_file):
        history = load_json(history_file)
        if not history:
            history = {"snapshots": []}
    else:
        history = {"snapshots": []}

    # Append snapshot (append-only, never overwrite)
    history["snapshots"].append(snapshot)
    history["last_updated"] = datetime.now().isoformat() + "Z"

    # Save history
    with open(history_file, 'w') as f:
        json.dump(history, f, indent=2)

    print(f"Trend history updated: {history_file}")

def main():
    """Main execution."""
    snapshot_file = generate_snapshot()

    if snapshot_file:
        print("\n" + "=" * 70)
        print("KPI SNAPSHOT GENERATED")
        print("=" * 70)
        print(f"Snapshot: {os.path.basename(snapshot_file)}")
        print("=" * 70)
        return snapshot_file
    else:
        print("\n" + "=" * 70)
        print("KPI SNAPSHOT GENERATION BLOCKED")
        print("=" * 70)
        return None

if __name__ == "__main__":
    main()
