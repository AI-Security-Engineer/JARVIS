#!/usr/bin/env python3
"""
JARVIS: Fetch a QuickBase record by app/table/record ID using credentials.env.

Uses same credential pattern as update_project_7510_quickbase.py (jarvis-credentials/credentials.env).
QuickBase API v1: POST /v1/records/query with where {3.EX.recordId}.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/get_quickbase_record.py --app bfd7gf8wa --table bfd7g2jar --record 7478
  python3 Automation/get_quickbase_record.py --app bfd7gf8wa --table bfd7g2jar --record 7478 -o /path/to/output.json
"""
import json
import os
import sys
from pathlib import Path

import requests

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def get_quickbase_credentials():
    """Load QuickBase creds from jarvis-credentials/credentials.env (same as update_project_7510_quickbase)."""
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
    import argparse
    parser = argparse.ArgumentParser(description="Get QuickBase record by ID")
    parser.add_argument("--app", default="bfd7gf8wa", help="QuickBase app ID")
    parser.add_argument("--table", default="bfd7g2jar", help="Table ID")
    parser.add_argument("--record", required=True, help="Record ID (e.g. 7478)")
    parser.add_argument("-o", "--output", help="Write JSON to this path")
    args = parser.parse_args()

    creds = get_quickbase_credentials()
    if not creds:
        print("ERROR: QuickBase credentials not found. Set QUICKBASE_USER_TOKEN in jarvis-credentials/credentials.env", file=sys.stderr)
        return 1

    headers = {
        "Content-Type": "application/json",
        "QB-Realm-Hostname": f"{creds['realm']}.quickbase.com",
    }
    if creds.get("user_token"):
        headers["Authorization"] = f"QB-USER-TOKEN {creds['user_token']}"
    if creds.get("app_token"):
        headers["QB-App-Token"] = creds["app_token"]

    # Query record by ID (field 3 = record ID in QuickBase)
    url = "https://api.quickbase.com/v1/records/query"
    payload = {
        "from": args.table,
        "where": f"{{3.EX.{args.record}}}",
        "select": [],
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()
        records = data.get("data") or []
        if not records:
            print(f"No record found for record ID {args.record}", file=sys.stderr)
            return 1
        record = records[0]
        out = {
            "app_id": args.app,
            "table_id": args.table,
            "record_id": args.record,
            "url": f"https://{creds['realm']}.quickbase.com/nav/app/{args.app}/table/{args.table}/action/dr?rid={args.record}",
            "record": record,
            "fields": record,
        }
        print(json.dumps(out, indent=2))
        if args.output:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=2)
            print(f"Wrote {args.output}", file=sys.stderr)
        return 0
    except requests.exceptions.HTTPError as e:
        print(f"QuickBase query failed: {e}", file=sys.stderr)
        if e.response is not None:
            try:
                print(e.response.json(), file=sys.stderr)
            except Exception:
                print(e.response.text[:500], file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
