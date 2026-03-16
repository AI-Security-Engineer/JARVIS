#!/usr/bin/env python3
"""
JARVIS: List repositories under Candescent work GitHub orgs for personal-content audit.

Uses GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN from jarvis-credentials/credentials.env.
Orgs: IT-Infrastructure-and-InfoSec, dfh-digital-insight (and optionally other dfh-*).
Writes Shared-Outputs/audits/candescent-repos-manifest.json.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/list_candescent_github_repos.py [--output path] [--orgs org1,org2]

Exit 0 if manifest written; 1 if no token or API error.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).resolve().parent.parent

# Candescent work orgs (option b: IT-Infrastructure-and-InfoSec + dfh-digital-insight / dfh-*)
DEFAULT_ORGS = [
    "IT-Infrastructure-and-InfoSec",
    "dfh-digital-insight",
]


def load_credentials_env(root: Path) -> dict[str, str]:
    """Parse credentials.env; return dict of KEY -> value."""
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


def get_token(creds: dict[str, str]) -> str | None:
    for var in ("GITHUB_WORK_TOKEN", "GITHUB_ENTERPRISE_ADMIN_TOKEN", "GITHUB_TOKEN"):
        t = creds.get(var) or os.environ.get(var)
        if t and t.strip():
            return t.strip()
    return None


def fetch_org_repos(api_base: str, token: str, org: str) -> list[dict]:
    """GET /orgs/:org/repos (paginated). Return list of repo dicts with name, default_branch, pushed_at."""
    import urllib.request
    repos = []
    url = f"{api_base}/orgs/{org}/repos?per_page=100&sort=pushed"
    while url:
        req = urllib.request.Request(url)
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github.v3+json")
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            data = raw.decode("utf-8") if isinstance(raw, bytes) else raw
            page = json.loads(data)
            for repo in page:
                repos.append({
                    "org": org,
                    "name": repo.get("name", ""),
                    "full_name": repo.get("full_name", f"{org}/{repo.get('name', '')}"),
                    "default_branch": repo.get("default_branch", "main"),
                    "pushed_at": repo.get("pushed_at") or repo.get("updated_at"),
                    "private": repo.get("private", False),
                })
            link = r.headers.get("Link", "") if hasattr(r, "headers") else ""
            url = None
            for part in link.split(","):
                if 'rel="next"' in part:
                    u = part.split(";")[0].strip(" <>")
                    if u:
                        url = u
                    break
    return repos


def main() -> int:
    import argparse
    p = argparse.ArgumentParser(description="List Candescent work GitHub repos for audit.")
    p.add_argument("--output", "-o", type=Path, default=None,
                  help="Output JSON path (default: Shared-Outputs/audits/candescent-repos-manifest.json)")
    p.add_argument("--orgs", type=str, default="",
                  help="Comma-separated orgs (default: IT-Infrastructure-and-InfoSec,dfh-digital-insight)")
    args = p.parse_args()

    creds = load_credentials_env(JARVIS_ROOT)
    api_base = get_api_base(creds)
    token = get_token(creds)
    if not token:
        print(
            "No GitHub token. Set GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN in "
            "jarvis-credentials/credentials.env",
            file=sys.stderr,
        )
        return 1

    orgs = [s.strip() for s in args.orgs.split(",") if s.strip()] if args.orgs else DEFAULT_ORGS
    all_repos = []
    for org in orgs:
        try:
            repos = fetch_org_repos(api_base, token, org)
            all_repos.extend(repos)
            print(f"  {org}: {len(repos)} repos", file=sys.stderr)
        except Exception as e:
            print(f"  {org}: error — {e}", file=sys.stderr)

    out_path = args.output or (JARVIS_ROOT / "Shared-Outputs" / "audits" / "candescent-repos-manifest.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "orgs": orgs,
        "repos": all_repos,
        "count": len(all_repos),
    }
    with open(out_path, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"Wrote {len(all_repos)} repos to {out_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
