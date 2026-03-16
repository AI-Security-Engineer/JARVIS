#!/usr/bin/env python3
"""
JARVIS: Count GitHub organization members (and optionally unique contributors across repos).
Uses credentials from jarvis-credentials/credentials.env or env.
Usage:
  source Automation/load-credentials.sh
  python3 Automation/count_github_org_members.py [--org ORG] [--contributors]
  If --org omitted, lists orgs and counts members for first org (or all if --all-orgs).
"""
import argparse
import os
import re
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def load_credentials_env(root: Path) -> dict:
    creds_file = root / "jarvis-credentials" / "credentials.env"
    out = {}
    if not creds_file.exists():
        return out
    with open(creds_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", line)
            if m:
                key, val = m.group(1), m.group(2).strip().strip("'\"").strip()
                if val:
                    out[key] = val
    return out


def get_token(creds: dict) -> str | None:
    return (
        creds.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or creds.get("GITHUB_WORK_TOKEN")
        or creds.get("GITHUB_TOKEN")
        or os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


def get_api_base(creds: dict) -> str:
    url = (creds.get("GITHUB_API_URL") or os.environ.get("GITHUB_API_URL") or "").rstrip("/")
    if not url:
        return "https://api.github.com"
    if "/api/v3" in url:
        return url
    return url.rstrip("/") + "/api/v3" if url else "https://api.github.com"


def main():
    parser = argparse.ArgumentParser(description="Count GitHub org members")
    parser.add_argument("--org", default="", help="Organization login (e.g. dfh-digital-insight)")
    parser.add_argument("--all-orgs", action="store_true", help="Count members for all accessible orgs")
    args = parser.parse_args()

    creds = load_credentials_env(JARVIS_ROOT)
    token = get_token(creds)
    if not token:
        print("No GitHub token found. Set GITHUB_TOKEN or run: source Automation/load-credentials.sh", file=sys.stderr)
        sys.exit(1)
    api_base = get_api_base(creds)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}

    try:
        import requests
    except ImportError:
        print("pip install requests", file=sys.stderr)
        sys.exit(1)

    orgs_to_count = []
    if args.org:
        orgs_to_count = [args.org]
    elif args.all_orgs:
        r = requests.get(f"{api_base}/user/orgs", headers=headers, params={"per_page": 100}, timeout=30)
        if r.status_code != 200:
            print(f"Failed to list orgs: {r.status_code}", file=sys.stderr)
            sys.exit(1)
        orgs_to_count = [o["login"] for o in r.json()]
    else:
        r = requests.get(f"{api_base}/user/orgs", headers=headers, params={"per_page": 100}, timeout=30)
        if r.status_code != 200:
            print(f"Failed to list orgs: {r.status_code}", file=sys.stderr)
            sys.exit(1)
        org_list = r.json()
        if not org_list:
            print("No organizations found for this token.", file=sys.stderr)
            sys.exit(1)
        orgs_to_count = [org_list[0]["login"]]
        if len(org_list) > 1:
            print(f"Using first org: {orgs_to_count[0]}. Use --org ORG or --all-orgs for others.", file=sys.stderr)

    total_members = 0
    for org in orgs_to_count:
        count = 0
        page = 1
        while True:
            r = requests.get(
                f"{api_base}/orgs/{org}/members",
                headers=headers,
                params={"per_page": 100, "page": page},
                timeout=30,
            )
            if r.status_code != 200:
                print(f"{org}: API returned {r.status_code}", file=sys.stderr)
                break
            data = r.json()
            if not isinstance(data, list):
                break
            count += len(data)
            if len(data) < 100:
                break
            page += 1
        total_members += count
        print(f"{org}: {count} members")
    if len(orgs_to_count) > 1:
        print(f"Total (all orgs): {total_members} members")
    sys.exit(0)


if __name__ == "__main__":
    main()
