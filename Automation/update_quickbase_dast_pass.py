#!/usr/bin/env python3
"""
Update QuickBase record with DAST Pass and full reviewer notes (story + suggestions).

Uses the same method as update_project_7510_quickbase.py and jarvis_quickbase_update_record:
- Credentials from jarvis-credentials/credentials.env
- QuickBase REST API v1: POST /v1/records with to=tableId, data=[{ fieldId: { value } }]
- App bfd7gf8wa, table bfd7g2jar
- Fields: Review Status (14)=Pass, Security Acknowledgement (15)=Pass, Reviewer notes (22)=report content

Usage:
    python3 Automation/update_quickbase_dast_pass.py --record-id RECORD_ID [--report PATH]

Example:
    python3 Automation/update_quickbase_dast_pass.py --record-id 7510
    python3 Automation/update_quickbase_dast_pass.py --record-id 7510 --report ~/Cursor_Projects/Projects/Kali-VM-DAST-Integration/deliverables/DAST-dx-docs-QuickBase-Report.md
"""
import argparse
import json
import os
import sys
from pathlib import Path

import requests

# JARVIS paths
JARVIS_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REPORT = Path.home() / "Cursor_Projects" / "Projects" / "Kali-VM-DAST-Integration" / "deliverables" / "DAST-dx-docs-QuickBase-Report.md"

APP_ID = "bfd7gf8wa"
TABLE_ID = "bfd7g2jar"
FIELD_REVIEW_STATUS = "14"
FIELD_SECURITY_ACK = "15"
FIELD_REVIEWER_NOTES = "22"


def get_quickbase_credentials():
    """Load QuickBase creds from jarvis-credentials/credentials.env (same as MCP)."""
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


def main():
    parser = argparse.ArgumentParser(
        description="Update QuickBase record with DAST Pass and full report (story + suggestions)."
    )
    parser.add_argument(
        "--record-id",
        required=True,
        help="QuickBase record ID (numeric) to update",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT,
        help=f"Path to report markdown (default: {DEFAULT_REPORT})",
    )
    args = parser.parse_args()

    record_id = args.record_id.strip()
    try:
        record_id_int = int(record_id)
    except ValueError:
        print("ERROR: --record-id must be numeric (QuickBase Record ID#).")
        return 1

    creds = get_quickbase_credentials()
    if not creds:
        print("ERROR: QuickBase credentials not found.")
        print("  Set QUICKBASE_USER_TOKEN (or QUICKBASE_APP_TOKEN) in jarvis-credentials/credentials.env")
        print("  Then run: source Automation/load-credentials.sh  OR  run this script after update-mcp-with-credentials.sh")
        return 1

    report_path = args.report.expanduser().resolve()
    if not report_path.exists():
        print(f"ERROR: Report not found: {report_path}")
        return 1

    report_content = report_path.read_text(encoding="utf-8")

    headers = {
        "Content-Type": "application/json",
        "QB-Realm-Hostname": f"{creds['realm']}.quickbase.com",
    }
    if creds.get("user_token"):
        headers["Authorization"] = f"QB-USER-TOKEN {creds['user_token']}"
    if creds.get("app_token"):
        headers["QB-App-Token"] = creds["app_token"]

    payload = {
        "to": TABLE_ID,
        "data": [
            {
                "3": {"value": record_id_int},
                FIELD_REVIEW_STATUS: {"value": "Pass"},
                FIELD_SECURITY_ACK: {"value": "Pass"},
                FIELD_REVIEWER_NOTES: {"value": report_content},
            }
        ],
    }

    url = "https://api.quickbase.com/v1/records"
    print(f"Updating QuickBase record {record_id} (DAST Pass — dx-docs)...")
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=60)
        r.raise_for_status()
        print("✅ QuickBase record updated successfully.")
        print(f"   App: {APP_ID}, Table: {TABLE_ID}, Record: {record_id}")
        print("   Review Status: Pass | Security Acknowledgement: Pass")
        print(f"   URL: https://{creds['realm']}.quickbase.com/nav/app/{APP_ID}/table/{TABLE_ID}/action/dr?rid={record_id}")
        return 0
    except requests.exceptions.HTTPError as e:
        print(f"❌ QuickBase update failed: {e}")
        if e.response is not None:
            try:
                err = e.response.json()
                print(f"   Response: {json.dumps(err, indent=2)[:500]}")
            except Exception:
                print(f"   Response text: {e.response.text[:500]}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
