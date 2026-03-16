#!/usr/bin/env python3
"""
JARVIS: Check which credentials in credentials.env can access a given GitHub repo.
Uses jarvis-credentials/credentials.env only. Does not log or print any secret values.
Exit 0 if at least one credential has access; 1 otherwise.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

# GitHub token variable names (framework docs + credentials.env)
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


def check_repo_access(api_base: str, owner: str, repo: str, token: str) -> tuple[bool, str]:
    """Return (has_access, short_reason). Uses only requests if available."""
    try:
        import urllib.request
        url = f"{api_base}/repos/{owner}/{repo}"
        req = urllib.request.Request(url)
        req.add_header("Authorization", f"token {token}")
        req.add_header("Accept", "application/vnd.github.v3+json")
        with urllib.request.urlopen(req, timeout=15) as r:
            if 200 <= r.getcode() < 300:
                return True, "ok"
            return False, f"http_{r.getcode()}"
    except Exception as e:
        code = getattr(e, "code", None) or getattr(e, "status", None)
        if code == 404:
            return False, "not_found_or_no_access"
        if code == 401:
            return False, "unauthorized"
        if code == 403:
            return False, "forbidden"
        return False, type(e).__name__


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    # Default: dfh-digital-insight (override with REPO_OWNER/REPO_NAME env)
    owner = os.environ.get("REPO_OWNER", "dfh-digital-insight")
    repo = os.environ.get("REPO_NAME", "dbk-account-preferences-deploy-resources-prod")

    creds = load_credentials_env(root)
    api_base = get_api_base(creds)

    any_ok = False
    for var in GITHUB_TOKEN_VARS:
        token = creds.get(var) or os.environ.get(var)
        if not token or not token.strip():
            print(f"  {var}: (not set)")
            continue
        ok, reason = check_repo_access(api_base, owner, repo, token)
        status = "access_ok" if ok else reason
        print(f"  {var}: {status}")
        if ok:
            any_ok = True

    if any_ok:
        print("\nResult: At least one credential has access to the repo.")
        return 0
    print("\nResult: No credential in credentials.env has access to the repo.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
