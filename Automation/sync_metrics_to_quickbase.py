#!/usr/bin/env python3
"""
JARVIS Framework - QuickBase Metrics Sync

Pushes DevSecOps metrics to QuickBase project records:
- Repo-level: Update project records with latest scores
- Org-level: Create portfolio summary records
- Monthly: Archive monthly aggregates

QuickBase Fields (customizable):
- Security Score (custom field)
- DORA Score (custom field)
- DORA Maturity (custom field)
- Compliance Status (multi-select)
- Last Scan Date (date field)
- Critical Vulns (numeric field)
- Remediation SLA (percentage field)

Author: JARVIS Framework
Date: 2026-02-12
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime

import requests

# JARVIS paths
JARVIS_ROOT = Path(__file__).resolve().parent.parent

# QuickBase configuration (from existing scripts)
APP_ID = "bfd7gf8wa"
TABLE_ID = "bfd7g2jar"

# Custom field IDs for metrics (to be configured)
FIELD_SECURITY_SCORE = "50"  # Placeholder - update with actual field ID
FIELD_DORA_SCORE = "51"
FIELD_DORA_MATURITY = "52"
FIELD_CRITICAL_VULNS = "53"
FIELD_HIGH_VULNS = "54"
FIELD_LAST_SCAN_DATE = "55"
FIELD_COMPLIANCE_STATUS = "56"


def get_quickbase_credentials():
    """Load QuickBase credentials from jarvis-credentials/credentials.env."""
    realm = os.environ.get("QUICKBASE_REALM", "").strip().strip("'\"")
    user_token = os.environ.get("QUICKBASE_USER_TOKEN", "").strip().strip("'\"")
    app_token = os.environ.get("QUICKBASE_APP_TOKEN", "").strip().strip("'\"")

    for _root in [JARVIS_ROOT, Path.home() / "Cursor_Projects" / "JARVIS"]:
        creds_file = _root / "jarvis-credentials" / "credentials.env"
        if not creds_file.exists():
            continue
        try:
            with open(creds_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    v = v.strip().strip("'\"").strip()
                    if k.strip() == "QUICKBASE_REALM":
                        realm = realm or v
                    elif k.strip() == "QUICKBASE_USER_TOKEN":
                        user_token = user_token or v
                    elif k.strip() == "QUICKBASE_APP_TOKEN":
                        app_token = app_token or v
        except OSError:
            continue

    realm = realm or "candescent"
    if not user_token and not app_token:
        return None
    return {"realm": realm, "user_token": user_token, "app_token": app_token}


def update_quickbase_record(record_id: str, metrics: dict, creds: dict) -> bool:
    """
    Update QuickBase record with security metrics.

    Args:
        record_id: QuickBase record ID
        metrics: Dictionary with metrics data
        creds: QuickBase credentials

    Returns:
        True if successful, False otherwise
    """
    url = "https://api.quickbase.com/v1/records"

    headers = {
        "QB-Realm-Hostname": f"{creds['realm']}.quickbase.com",
        "Authorization": f"QB-USER-TOKEN {creds['user_token']}",
        "Content-Type": "application/json"
    }

    # Build field updates
    fields = {}

    if "security_score" in metrics:
        fields[FIELD_SECURITY_SCORE] = {"value": metrics["security_score"]}

    if "dora_score" in metrics:
        fields[FIELD_DORA_SCORE] = {"value": metrics["dora_score"]}

    if "dora_maturity" in metrics:
        fields[FIELD_DORA_MATURITY] = {"value": metrics["dora_maturity"]}

    if "critical_vulns" in metrics:
        fields[FIELD_CRITICAL_VULNS] = {"value": metrics["critical_vulns"]}

    if "high_vulns" in metrics:
        fields[FIELD_HIGH_VULNS] = {"value": metrics["high_vulns"]}

    if "last_scan_date" in metrics:
        fields[FIELD_LAST_SCAN_DATE] = {"value": metrics["last_scan_date"]}

    if "compliance_status" in metrics:
        fields[FIELD_COMPLIANCE_STATUS] = {"value": metrics["compliance_status"]}

    payload = {
        "to": TABLE_ID,
        "data": [
            {
                "3": {"value": record_id},  # Record ID field
                **fields
            }
        ],
        "mergeFieldId": 3  # Merge on record ID
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()

        response.json()
        print(f"✅ Updated QuickBase record {record_id}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to update QuickBase record {record_id}: {e}", file=sys.stderr)
        return False


def sync_repo_metrics(metrics_file: Path, record_id: str) -> int:
    """
    Sync repository metrics to QuickBase.

    Args:
        metrics_file: Path to metrics JSON file
        record_id: QuickBase record ID

    Returns:
        0 on success, 1 on failure
    """
    # Load credentials
    creds = get_quickbase_credentials()
    if not creds:
        print("Error: QuickBase credentials not found", file=sys.stderr)
        return 1

    # Load metrics
    try:
        with open(metrics_file) as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error loading metrics: {e}", file=sys.stderr)
        return 1

    # Extract relevant fields for QuickBase
    metrics = {}

    if "security_posture" in data:
        security = data["security_posture"]
        metrics["security_score"] = security.get("overall_score", 0)

        if "vulnerabilities" in security:
            vulns = security["vulnerabilities"]
            metrics["critical_vulns"] = vulns.get("critical", 0)
            metrics["high_vulns"] = vulns.get("high", 0)

        metrics["last_scan_date"] = security.get("last_assessment", datetime.now().isoformat())

    if "dora_metrics" in data:
        dora = data["dora_metrics"]
        metrics["dora_score"] = dora.get("overall_score", 0)
        metrics["dora_maturity"] = dora.get("maturity_level", "unknown")

    if "compliance_scores" in data:
        compliance = data["compliance_scores"]
        # Build compliance status string
        frameworks = []
        if "nist_csf" in compliance and compliance["nist_csf"]:
            frameworks.append(f"NIST CSF: {compliance['nist_csf'].get('compliance_pct', 0):.0f}%")
        if "ffiec" in compliance and compliance["ffiec"]:
            frameworks.append(f"FFIEC: {compliance['ffiec'].get('compliance_pct', 0):.0f}%")
        if "pci_dss" in compliance and compliance["pci_dss"]:
            frameworks.append(f"PCI DSS: {compliance['pci_dss'].get('compliance_pct', 0):.0f}%")

        metrics["compliance_status"] = "; ".join(frameworks)

    # Update QuickBase
    success = update_quickbase_record(record_id, metrics, creds)

    return 0 if success else 1


def main():
    """CLI for QuickBase metrics sync."""
    parser = argparse.ArgumentParser(description="Sync DevSecOps metrics to QuickBase")
    parser.add_argument("--metrics-file", required=True, help="Path to metrics JSON file")
    parser.add_argument("--record-id", required=True, help="QuickBase record ID to update")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be synced without updating")

    args = parser.parse_args()

    metrics_file = Path(args.metrics_file)

    if not metrics_file.exists():
        print(f"Error: Metrics file not found: {metrics_file}", file=sys.stderr)
        return 1

    if args.dry_run:
        print("DRY RUN MODE - No changes will be made")
        print(f"Would sync metrics from {metrics_file} to QuickBase record {args.record_id}")
        return 0

    return sync_repo_metrics(metrics_file, args.record_id)


if __name__ == "__main__":
    sys.exit(main())
