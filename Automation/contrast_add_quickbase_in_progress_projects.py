#!/usr/bin/env python3
"""
Add QuickBase "In Progress" projects to Contrast Scan (SAST) via Contrast integration.

- Queries QuickBase table bfd7gf8wa/bfd7g2jar for records where Review Status (14) = "In Progress".
- For each project name (field 6), creates a Contrast Scan project via contrast_scan_create_project.
- Uses JARVIS credentials (jarvis-credentials/credentials.env) for both QB and Contrast.

Usage:
  python3 Automation/contrast_add_quickbase_in_progress_projects.py --dry-run
  python3 Automation/contrast_add_quickbase_in_progress_projects.py
  python3 Automation/contrast_add_quickbase_in_progress_projects.py --language JAVA --output test-reports/contrast-add-qb-report.json

References:
  Automation/contrast_scan_create_project.py
  Automation/assess_active_applications.py (_qb_creds, QB table)

Note: If Contrast Scan API returns 401, the credentials in credentials.env may not have
Scan (SAST) project-create permission. Use Contrast UI or a token with Scan write access;
see Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# QB table (same as assess_active_applications / update_project_7510)
QB_TABLE_ID = "bfd7g2jar"
QB_FIELD_RECORD_ID = "3"
QB_FIELD_NAME = "6"
QB_FIELD_REVIEW_STATUS = "14"
CONTRAST_NAME_MAX = 255
CONTRAST_NAME_MIN = 3


def get_quickbase_credentials():
    """Load QuickBase creds from jarvis-credentials/credentials.env."""
    import os
    realm = os.environ.get("QUICKBASE_REALM", "").strip().strip("'\"")
    user_token = os.environ.get("QUICKBASE_USER_TOKEN", "").strip().strip("'\"")
    app_token = os.environ.get("QUICKBASE_APP_TOKEN", "").strip().strip("'\"")
    for _root in [JARVIS_ROOT, Path.home() / "Cursor_Projects" / "JARVIS"]:
        creds_file = _root / "jarvis-credentials" / "credentials.env"
        if not creds_file.exists():
            continue
        try:
            for line in creds_file.read_text().splitlines():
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
        except Exception:
            continue
    realm = realm or "candescent"
    if not user_token and not app_token:
        return None
    return {"realm": realm, "user_token": user_token, "app_token": app_token}


def fetch_quickbase_in_progress_projects():
    """
    Query QuickBase for all records where field 14 (Review Status) = "In Progress".
    Returns list of dicts with record_id and name (field 6). Paginates up to 10 pages.
    """
    creds = get_quickbase_credentials()
    if not creds:
        return None, "QuickBase credentials not found"

    import requests
    url = "https://api.quickbase.com/v1/records/query"
    headers = {
        "Content-Type": "application/json",
        "QB-Realm-Hostname": f"{creds['realm']}.quickbase.com",
    }
    if creds.get("user_token"):
        headers["Authorization"] = f"QB-USER-TOKEN {creds['user_token']}"
    if creds.get("app_token"):
        headers["QB-App-Token"] = creds["app_token"]

    # Where: field 14 exactly equals "In Progress"
    where = "{'14'.EX.'In Progress'}"
    all_records = []
    skip = 0
    limit = 100

    for _ in range(20):
        payload = {
            "from": QB_TABLE_ID,
            "select": [int(QB_FIELD_RECORD_ID), int(QB_FIELD_NAME)],
            "where": where,
            "limit": limit,
            "skip": skip,
        }
        try:
            r = requests.post(url, json=payload, headers=headers, timeout=30)
            r.raise_for_status()
            data = r.json()
            records = data.get("data") or []
            if not records:
                break
            all_records.extend(records)
            if len(records) < limit:
                break
            skip += limit
        except requests.exceptions.RequestException as e:
            return None, str(e)

    out = []
    for rec in all_records:
        rid = (rec.get(QB_FIELD_RECORD_ID) or {}).get("value")
        name_val = (rec.get(QB_FIELD_NAME) or {}).get("value")
        name = (name_val or "").strip() if isinstance(name_val, str) else str(name_val or "").strip()
        if name:
            out.append({"record_id": rid, "name": name})
    return out, None


def sanitize_contrast_name(name: str) -> str:
    """Contrast project name: 3–255 chars. Strip, replace problematic chars, truncate."""
    s = (name or "").strip()
    s = re.sub(r'[\r\n\t]+', ' ', s)
    if len(s) > CONTRAST_NAME_MAX:
        s = s[:CONTRAST_NAME_MAX]
    return s


def main():
    parser = argparse.ArgumentParser(
        description="Add QuickBase In Progress projects to Contrast Scan (SAST)."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch from QB and list only; do not create Contrast projects",
    )
    parser.add_argument(
        "--language",
        "-l",
        default="UNKNOWN",
        help="Contrast project language (JAVA, JAVASCRIPT, DOTNET, UNKNOWN). Default: UNKNOWN",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        help="Write JSON report of created/failed/skipped",
    )
    args = parser.parse_args()

    projects, err = fetch_quickbase_in_progress_projects()
    if err:
        print(f"Error fetching QuickBase projects: {err}", file=sys.stderr)
        return 1
    if not projects:
        print("No QuickBase 'In Progress' projects found.")
        return 0

    # Dedupe by name (keep first)
    seen = set()
    unique = []
    for p in projects:
        n = p["name"]
        if n not in seen:
            seen.add(n)
            unique.append(p)

    report = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "source": "QuickBase table bfd7g2jar, field 14 = 'In Progress'",
        "total_from_qb": len(projects),
        "unique_names": len(unique),
        "created": [],
        "failed": [],
        "skipped": [],
    }

    print(f"Found {len(unique)} unique QuickBase 'In Progress' projects.")
    if args.dry_run:
        print("Dry run: would create Contrast Scan projects for:")
        for p in unique:
            safe = sanitize_contrast_name(p["name"])
            if len(safe) < CONTRAST_NAME_MIN:
                print(f"  [SKIP] record_id={p['record_id']} name='{p['name'][:50]}...' (name too short)")
                report["skipped"].append({"record_id": p["record_id"], "name": p["name"], "reason": "name too short"})
            else:
                print(f"  {safe[:80]}")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return 0

    from Automation.contrast_scan_create_project import create_scan_project

    for p in unique:
        name = p["name"]
        safe = sanitize_contrast_name(name)
        if len(safe) < CONTRAST_NAME_MIN:
            report["skipped"].append({"record_id": p["record_id"], "name": name, "reason": "name too short"})
            continue
        result = create_scan_project(
            name=safe,
            language=args.language.upper(),
            archived=False,
            dry_run=False,
        )
        if result and result.get("dry_run") is not True:
            report["created"].append({"record_id": p["record_id"], "name": safe, "contrast_project": result.get("id") or result.get("name")})
        else:
            report["failed"].append({"record_id": p["record_id"], "name": safe})

    print(f"\nCreated: {len(report['created'])}, Failed: {len(report['failed'])}, Skipped: {len(report['skipped'])}")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Report written to {args.output}")

    return 0 if not report["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
