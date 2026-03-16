#!/usr/bin/env python3
"""
Update QuickBase record for Project #7510 (Security Assessment).

Uses the same method as jarvis_quickbase_update_record:
- Credentials from jarvis-credentials/credentials.env (QUICKBASE_REALM, QUICKBASE_USER_TOKEN or QUICKBASE_APP_TOKEN)
- QuickBase REST API v1: POST /v1/records with to=tableId, data=[{ fieldId: { value } }]
- Record 7510 in app bfd7gf8wa, table bfd7g2jar

Updates: Review Status (14)=Complete, Security Acknowledgement (15)=Conditional Approval,
         Reviewer notes (22)=full report content from Project-7510-QuickBase-Report.md

Usage:
    python3 Automation/update_project_7510_quickbase.py
"""
import json
import os
import sys
from pathlib import Path

import requests

# JARVIS paths
JARVIS_ROOT = Path(__file__).resolve().parent.parent
PROJECT_7510_ROOT = Path.home() / "Cursor_Projects" / "Projects" / "Project-7510"
REPORT_PATH = PROJECT_7510_ROOT / "deliverables" / "Project-7510-QuickBase-Report.md"

APP_ID = "bfd7gf8wa"
TABLE_ID = "bfd7g2jar"
RECORD_ID = "7510"
# Field IDs from prior QuickBase update (Review Status, Security Acknowledgement, Reviewer notes)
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
    creds = get_quickbase_credentials()
    if not creds:
        print("ERROR: QuickBase credentials not found.")
        print("  Set QUICKBASE_USER_TOKEN (or QUICKBASE_APP_TOKEN) in jarvis-credentials/credentials.env")
        print("  Then run: source Automation/load-credentials.sh  OR  run this script after update-mcp-with-credentials.sh")
        return 1

    if not REPORT_PATH.exists():
        print(f"ERROR: Report not found: {REPORT_PATH}")
        return 1

    report_content = REPORT_PATH.read_text(encoding="utf-8")

    headers = {
        "Content-Type": "application/json",
        "QB-Realm-Hostname": f"{creds['realm']}.quickbase.com",
    }
    if creds.get("user_token"):
        headers["Authorization"] = f"QB-USER-TOKEN {creds['user_token']}"
    if creds.get("app_token"):
        headers["QB-App-Token"] = creds["app_token"]

    # Same payload shape as jarvis-mcp-server/quickbase-client.ts updateRecord
    payload = {
        "to": TABLE_ID,
        "data": [
            {
                "3": {"value": int(RECORD_ID)},
                FIELD_REVIEW_STATUS: {"value": "Complete"},
                FIELD_SECURITY_ACK: {"value": "Conditional Approval"},
                FIELD_REVIEWER_NOTES: {"value": report_content},
            }
        ],
    }

    url = "https://api.quickbase.com/v1/records"
    print("Updating QuickBase record 7510 (Project #7510 Security Assessment)...")
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=60)
        r.raise_for_status()
        print("✅ QuickBase record updated successfully.")
        print(f"   App: {APP_ID}, Table: {TABLE_ID}, Record: {RECORD_ID}")
        print(f"   URL: https://{creds['realm']}.quickbase.com/nav/app/{APP_ID}/table/{TABLE_ID}/action/dr?r={RECORD_ID}")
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
