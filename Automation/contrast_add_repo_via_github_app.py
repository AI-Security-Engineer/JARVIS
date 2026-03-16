#!/usr/bin/env python3
"""
JARVIS Framework: Add a GitHub repository to Contrast via GitHub App installation API.

Uses the same env as assess-github-repo: GITHUB_ENTERPRISE_ADMIN_TOKEN (or GITHUB_WORK_TOKEN/GITHUB_TOKEN)
and optional GITHUB_API_URL. Load via: source Automation/load-credentials.sh.

GitHub API (docs.github.com/rest/apps/installations):
- "Add a repository to an app installation" requires a classic PAT with repo scope;
  the authenticated user must have admin access to the repository.
- List installations: GET /user/installations (preferred) or GET /orgs/{org}/installations.

Flow: list installations → get repo id → PUT /user/installations/{id}/repositories/{repo_id}.
Once added, Contrast scans the repo (Contrast docs: Add or disconnect GitHub repositories).

Usage:
    source Automation/load-credentials.sh   # same as assess-github-repo / GitHub Security Assessment
    python3 Automation/contrast_add_repo_via_github_app.py --repo dfh-digital-insight/dbk-mm-payment-processor
    python3 Automation/contrast_add_repo_via_github_app.py --repo owner/repo-name [--dry-run]

References:
    Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md
    https://docs.github.com/en/rest/apps/installations#add-a-repository-to-an-app-installation
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def load_github_credentials() -> Tuple[Optional[str], str]:
    """
    Load GitHub token and API base from environment only — same as Automation/assess-github-repo.py.
    Run after: source Automation/load-credentials.sh (exports credentials.env into env).
    So whatever API base the assessment used, this script will use the same.
    """
    token = (
        os.getenv("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.getenv("GITHUB_WORK_TOKEN")
        or os.getenv("GITHUB_TOKEN")
    )
    url = (os.getenv("GITHUB_API_URL") or "").rstrip("/")
    if not url:
        url = "https://api.github.com"
    if "/api/v3" not in url and "api.github.com" not in url and "/api/" not in url:
        url = f"{url}/api/v3"
    api_base = url.rstrip("/")
    return (token, api_base)


def _headers(token: str) -> Dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def get_installations_for_user(api_base: str, token: str) -> List[Dict[str, Any]]:
    """GET /user/installations — list app installations the authenticated user can access (preferred for classic PAT)."""
    try:
        import requests
    except ImportError:
        print("Error: requests required. pip install requests", file=sys.stderr)
        return []
    url = f"{api_base}/user/installations"
    r = requests.get(url, headers=_headers(token), timeout=30)
    r.raise_for_status()
    data = r.json()
    return data.get("installations") or []


def get_installations_for_org(api_base: str, token: str, org: str) -> List[Dict[str, Any]]:
    """GET /orgs/{org}/installations — list app installations for the org (token needs org admin/read)."""
    try:
        import requests
    except ImportError:
        print("Error: requests required. pip install requests", file=sys.stderr)
        return []
    url = f"{api_base}/orgs/{org}/installations"
    r = requests.get(url, headers=_headers(token), timeout=30)
    if r.status_code == 404:
        raise ValueError(
            f"GET /orgs/{org}/installations returned 404 at {api_base}. "
            "Often this means the token cannot list app installations for this org (needs org admin or admin:read). "
            "Repo access works (assessment succeeds); add the repo via GitHub: Settings → Applications → Contrast Security → Repository access."
        )
    r.raise_for_status()
    data = r.json()
    return data.get("installations") or []


def get_repo_id(api_base: str, token: str, owner: str, repo: str) -> Optional[int]:
    """GET /repos/{owner}/{repo} — return repository id (token must have admin access to repo)."""
    try:
        import requests
    except ImportError:
        return None
    url = f"{api_base}/repos/{owner}/{repo}"
    r = requests.get(url, headers=_headers(token), timeout=30)
    r.raise_for_status()
    return r.json().get("id")


def add_repo_to_installation(
    api_base: str, token: str, installation_id: int, repository_id: int
) -> bool:
    """PUT /user/installations/{installation_id}/repositories/{repository_id}."""
    try:
        import requests
    except ImportError:
        return False
    url = f"{api_base}/user/installations/{installation_id}/repositories/{repository_id}"
    r = requests.put(url, headers=_headers(token), timeout=30)
    if r.status_code == 204:
        return True
    print(f"GitHub API response: {r.status_code} {r.text}", file=sys.stderr)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Add a GitHub repo to Contrast via GitHub App installation (JARVIS credentials)."
    )
    parser.add_argument(
        "--repo",
        "-r",
        required=True,
        help="Repository in form owner/repo (e.g. dfh-digital-insight/dbk-mm-payment-processor)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print what would be done, do not PUT")
    args = parser.parse_args()

    if "/" not in args.repo or args.repo.count("/") != 1:
        print("Error: --repo must be owner/repo", file=sys.stderr)
        return 1

    owner, repo = args.repo.split("/", 1)
    token, api_base = load_github_credentials()
    print(f"Using API base: {api_base}", file=sys.stderr)
    if not token:
        print(
            "Error: No GitHub token in env. Run: source Automation/load-credentials.sh (same as assess-github-repo.py)",
            file=sys.stderr,
        )
        return 1

    installations = []
    try:
        installations = get_installations_for_user(api_base, token)
    except Exception as e:
        resp = getattr(e, "response", None)
        if resp is not None and getattr(resp, "status_code", None) == 403:
            print(
                "Note: GET /user/installations returned 403; trying org installations.",
                file=sys.stderr,
            )
        else:
            print(f"Note: /user/installations failed: {e}", file=sys.stderr)
    if not installations:
        try:
            installations = get_installations_for_org(api_base, token, owner)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    if not installations:
        print(
            "Error: No app installations found. Use a classic PAT with repo scope; for org list, token needs org admin. For GHE set GITHUB_API_URL.",
            file=sys.stderr,
        )
        return 1

    contrast_installation = None
    for inst in installations:
        app_slug = (inst.get("app_slug") or "").lower()
        account = inst.get("account") or {}
        login = (account.get("login") or "").lower()
        if "contrast" in app_slug or "contrast" in (inst.get("app_slug") or ""):
            contrast_installation = inst
            break
        if login == owner or login == "dfh-digital-insight":
            contrast_installation = inst
            break
    if not contrast_installation:
        contrast_installation = installations[0]
        print(
            f"Note: Contrast app not identified by slug; using first installation (id={contrast_installation.get('id')}, app_slug={contrast_installation.get('app_slug')}).",
            file=sys.stderr,
        )
    installation_id = contrast_installation["id"]

    repo_id = get_repo_id(api_base, token, owner, repo)
    if not repo_id:
        print(f"Error: Could not get repository id for {owner}/{repo}. Check token has access.", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"Dry run: would PUT {api_base}/user/installations/{installation_id}/repositories/{repo_id}")
        print(f"  (add repo {owner}/{repo} (id={repo_id}) to installation {installation_id})")
        return 0

    if add_repo_to_installation(api_base, token, installation_id, repo_id):
        print(f"Added repository {owner}/{repo} to Contrast GitHub App installation (id={installation_id}).")
        print("Contrast should list the repo under Projects; it may scan automatically.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
