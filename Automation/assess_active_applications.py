#!/usr/bin/env python3
"""
Assess how many applications are actively being developed.

Uses JARVIS sources:
- data/github_audit_evidence.json: active_repositories (non-archived, from audit)
- Contrast Security API: applications (if credentials valid)
- QuickBase (bfd7gf8wa/bfd7g2jar): project records, count "In Progress"

Usage:
  python3 Automation/assess_active_applications.py
  python3 Automation/assess_active_applications.py --output test-reports/active-applications-report.json
"""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def load_github_audit_metrics():
    """Read active/archived repo counts from GitHub audit evidence."""
    path = JARVIS_ROOT / "data" / "github_audit_evidence.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "total_repositories": data.get("total_repositories"),
            "active_repositories": data.get("metrics", {}).get("active_repositories"),
            "archived_repositories": data.get("metrics", {}).get("archived_repositories"),
            "organizations": data.get("organizations"),
            "assessment_date": data.get("assessment_date"),
        }
    except Exception:
        return None


def get_contrast_app_count():
    """Return (total_apps, active_estimate) or (None, None) on error."""
    sys.path.insert(0, str(JARVIS_ROOT))
    try:
        from Automation.contrast_credentials import get_contrast_credentials
        from Automation.contrast_list_applications import list_all_applications
    except ImportError:
        return None, None
    creds = get_contrast_credentials()
    if not creds:
        return None, None
    apps = list_all_applications(creds)
    if apps is None:
        return None, None
    return len(apps), len(apps)


def get_quickbase_project_counts():
    """Query QuickBase table bfd7gf8wa/bfd7g2jar; return (total, in_progress) or (None, None)."""
    creds = _qb_creds()
    if not creds:
        return None, None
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
    payload = {
        "from": "bfd7g2jar",
        "select": [3, 6, 14],
        "where": "",
        "limit": 1000,
        "skip": 0,
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=30)
        if r.status_code != 200:
            return None, None
        data = r.json()
        records = data.get("data") or []
        in_progress = sum(1 for rec in records if (rec.get("14") or {}).get("value") == "In Progress")
        return len(records), in_progress
    except Exception:
        return None, None


def _qb_creds():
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


def main():
    parser = argparse.ArgumentParser(description="Assess actively developed applications")
    parser.add_argument("--output", "-o", type=Path, help="Write JSON report here")
    args = parser.parse_args()

    report = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "sources": {},
        "summary": {},
    }

    # GitHub (audit evidence)
    gh = load_github_audit_metrics()
    if gh:
        report["sources"]["github_audit_evidence"] = gh
        report["summary"]["github_active_repositories"] = gh.get("active_repositories")
        report["summary"]["github_total_repositories"] = gh.get("total_repositories")
        report["summary"]["github_archived_repositories"] = gh.get("archived_repositories")

    # Contrast
    c_total, c_active = get_contrast_app_count()
    if c_total is not None:
        report["sources"]["contrast"] = {"total_applications": c_total, "active_estimate": c_active}
        report["summary"]["contrast_total_applications"] = c_total
        report["summary"]["contrast_active_estimate"] = c_active
    else:
        report["sources"]["contrast"] = "unavailable (auth or API error)"
        report["summary"]["contrast_total_applications"] = None

    # QuickBase projects
    qb_total, qb_in_progress = get_quickbase_project_counts()
    if qb_total is not None:
        report["sources"]["quickbase_projects"] = {
            "table": "bfd7g2jar",
            "records_in_sample": qb_total,
            "in_progress": qb_in_progress,
        }
        report["summary"]["quickbase_records_sampled"] = qb_total
        report["summary"]["quickbase_in_progress"] = qb_in_progress
    else:
        report["sources"]["quickbase_projects"] = "unavailable (auth or API error)"

    # Console output
    print("=" * 60)
    print("Actively developed applications (assessment)")
    print("=" * 60)
    if gh:
        print(f"\nGitHub (from audit evidence {gh.get('assessment_date', 'N/A')}):")
        print(f"  Active repositories (non-archived): {gh.get('active_repositories')}")
        print(f"  Archived repositories:               {gh.get('archived_repositories')}")
        print(f"  Total repositories:                  {gh.get('total_repositories')}")
    if c_total is not None:
        print("\nContrast Security:")
        print(f"  Total applications: {c_total}")
        print(f"  Active (estimate):  {c_active}")
    else:
        print("\nContrast Security: unavailable (check credentials)")
    if qb_total is not None:
        print("\nQuickBase (projects table, sample):")
        print(f"  Records in sample: {qb_total}")
        print(f"  Status 'In Progress': {qb_in_progress}")
    else:
        print("\nQuickBase: unavailable (check credentials)")
    print("\n" + "=" * 60)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Report written to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
