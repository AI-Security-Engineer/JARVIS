#!/usr/bin/env python3
"""
JARVIS: List GitHub organizations accessible with current credentials.

Uses jarvis-credentials/credentials.env. Calls GET /user/orgs (paginated)
for each GitHub token and reports unique organization count and names.
Does not log or print any secret values.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/list_github_organizations.py

  Or (script loads credentials from file):
  python3 Automation/list_github_organizations.py

Exit 0 if at least one token returned orgs; 1 otherwise.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
GITHUB_TOKEN_VARS = [
    "GITHUB_ENTERPRISE_ADMIN_TOKEN",
    "GITHUB_WORK_TOKEN",
    "GITHUB_TOKEN",
    "GITHUB_ENTERPRISE_ADMIN_TOKEN_2",
    "GITHUB_ENTERPRISE_TOKEN",
    "GITHUB_PERSONAL_ACCESS_TOKEN",
]


def load_credentials_env(root: Path) -> dict[str, str]:
    """Parse credentials.env; return dict of KEY -> value. No logging of values."""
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
                key, val = m.group(1), m.group(2)
                val = val.strip().strip("'\"").strip()
                if val:
                    out[key] = val
    return out


def get_api_base(creds: dict[str, str]) -> str:
    url = (creds.get("GITHUB_API_URL") or os.environ.get("GITHUB_API_URL") or "").rstrip("/")
    if not url:
        return "https://api.github.com"
    if "/api/v3" not in url:
        url = f"{url}/api/v3"
    return url.rstrip("/")


def fetch_user_orgs(api_base: str, token: str) -> list[str]:
    """GET /user/orgs paginated; return list of org logins."""
    import json
    import urllib.request
    orgs = []
    url = f"{api_base}/user/orgs?per_page=100"
    while url:
        req = urllib.request.Request(url)
        req.add_header("Authorization", f"token {token}")
        req.add_header("Accept", "application/vnd.github.v3+json")
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            data = raw.decode("utf-8") if isinstance(raw, bytes) else raw
            page = json.loads(data)
            for org in page:
                login = org.get("login")
                if login:
                    orgs.append(login)
            # Pagination: Link header
            link = r.headers.get("Link", "") if hasattr(r, "headers") else ""
            url = None
            for part in link.split(","):
                if 'rel="next"' in part:
                    u = part.split(";")[0].strip(" <>")
                    if u:
                        url = u
                    break
    return orgs


def main() -> int:
    creds = load_credentials_env(JARVIS_ROOT)
    api_base = get_api_base(creds)
    all_orgs = set()
    tokens_used = 0

    for var in GITHUB_TOKEN_VARS:
        token = creds.get(var) or os.environ.get(var)
        if not token or not token.strip():
            print(f"  {var}: (not set)", file=sys.stderr)
            continue
        try:
            orgs = fetch_user_orgs(api_base, token)
            if orgs:
                all_orgs.update(orgs)
                tokens_used += 1
                print(f"  {var}: {len(orgs)} orgs", file=sys.stderr)
            else:
                print(f"  {var}: 0 orgs (or no access)", file=sys.stderr)
        except Exception as e:
            print(f"  {var}: error — {e}", file=sys.stderr)

    count = len(all_orgs)
    print(f"\nTotal unique organizations (across all tokens): {count}")
    if all_orgs:
        for login in sorted(all_orgs):
            print(login)
    return 0 if count > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
