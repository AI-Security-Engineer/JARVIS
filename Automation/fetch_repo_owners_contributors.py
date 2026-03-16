#!/usr/bin/env python3
"""
Fetch repo owner (org) and contributors for assessment repos; write repo-ownership.json
per repo and a combined CSV report. Uses GitHub API with token from env.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/fetch_repo_owners_contributors.py --manifest Automation/rescan-non-pending-20260306.txt
  python3 Automation/fetch_repo_owners_contributors.py --manifest ... --output Shared-Outputs/repo-owners-report.csv
"""
import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
REPO_AUDIT_DIR = Path(os.environ.get("JARVIS_PROJECTS_DIR", Path.home() / "Cursor_Projects" / "Projects")) / "protect" / "repo-audit"

try:
    import requests
except ImportError:
    requests = None


def get_github_token() -> Optional[str]:
    return (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


def fetch_repo_info(owner: str, repo: str, token: str) -> Optional[Dict]:
    """GET /repos/{owner}/{repo} for default branch, org, etc."""
    api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}
    try:
        r = requests.get(f"{api_base}/repos/{owner}/{repo}", headers=headers, timeout=30)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception:
        return None


def fetch_contributors(owner: str, repo: str, token: str, max_pages: int = 3) -> List[Dict]:
    """GET /repos/{owner}/{repo}/contributors (up to max_pages)."""
    api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}
    out = []
    for page in range(1, max_pages + 1):
        try:
            r = requests.get(
                f"{api_base}/repos/{owner}/{repo}/contributors",
                headers=headers,
                params={"per_page": 100, "page": page},
                timeout=30,
            )
            if r.status_code != 200:
                break
            data = r.json()
            if not isinstance(data, list):
                break
            for u in data:
                out.append({
                    "login": u.get("login"),
                    "id": u.get("id"),
                    "contributions": u.get("contributions", 0),
                    "type": u.get("type", "User"),
                })
            if len(data) < 100:
                break
        except Exception:
            break
    return out


def main():
    parser = argparse.ArgumentParser(description="Fetch repo owners and contributors for manifest repos.")
    parser.add_argument("--manifest", default="Automation/rescan-non-pending-20260306.txt", help="Path to manifest (owner/repo [branch] per line)")
    parser.add_argument("--output", default="", help="Output CSV path (default: Shared-Outputs/repo-owners-contributors-report.csv)")
    parser.add_argument("--write-ownership-json", action="store_true", default=True, help="Write repo-ownership.json into each assessment folder artifacts (default: True)")
    parser.add_argument("--no-write-ownership-json", action="store_false", dest="write_ownership_json")
    args = parser.parse_args()

    if not requests:
        print("ERROR: requests not installed. pip install requests", file=sys.stderr)
        return 1
    token = get_github_token()
    if not token:
        print("ERROR: No GitHub token. Run: source Automation/load-credentials.sh", file=sys.stderr)
        return 1

    manifest_path = (JARVIS_ROOT / args.manifest).resolve()
    if not manifest_path.exists():
        print(f"ERROR: Manifest not found: {manifest_path}", file=sys.stderr)
        return 1

    lines = [
        L.split("#", 1)[0].strip()
        for L in manifest_path.read_text().splitlines()
        if L.strip() and not L.strip().startswith("#")
    ]

    from Automation.assessment_folder_registry import generate_assessment_folder_name

    out_path = Path(args.output).resolve() if args.output else JARVIS_ROOT / "Shared-Outputs" / "repo-owners-contributors-report.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows: List[Dict] = []
    for line in lines:
        parts = line.split(None, 1)
        repo_spec = parts[0]
        branch = parts[1] if len(parts) > 1 else None
        if "/" not in repo_spec:
            continue
        owner, repo_name = repo_spec.split("/", 1)
        folder_name = generate_assessment_folder_name(owner, repo_name, branch)
        project_dir = REPO_AUDIT_DIR / folder_name
        artifacts_dir = project_dir / "security-scan-repos" / f"{owner}-{repo_name}" / "artifacts"

        repo_info = fetch_repo_info(owner, repo_name, token)
        contributors = fetch_contributors(owner, repo_name, token)
        repo_owner_login = (repo_info.get("owner") or {}).get("login", owner) if repo_info else owner
        repo_owner_type = (repo_info.get("owner") or {}).get("type", "Organization") if repo_info else "Organization"
        default_branch = (repo_info or {}).get("default_branch", "")

        # Top 10 contributors by contributions
        top = sorted(contributors, key=lambda x: x.get("contributions", 0), reverse=True)[:10]
        contributors_str = "; ".join(f"{c.get('login', '')}({c.get('contributions', 0)})" for c in top)

        row = {
            "repo": repo_spec,
            "branch": branch or "default",
            "assessment_folder": folder_name,
            "repo_owner": repo_owner_login,
            "repo_owner_type": repo_owner_type,
            "default_branch": default_branch,
            "contributors_count": len(contributors),
            "top_contributors": contributors_str,
        }
        rows.append(row)

        if args.write_ownership_json and artifacts_dir.exists():
            ownership = {
                "repo": repo_spec,
                "repo_owner": repo_owner_login,
                "repo_owner_type": repo_owner_type,
                "default_branch": default_branch,
                "contributors": contributors,
                "collaborators": [],
                "fetched_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat().replace("+00:00", "Z"),
            }
            artifacts_dir.mkdir(parents=True, exist_ok=True)
            (artifacts_dir / "repo-ownership.json").write_text(json.dumps(ownership, indent=2))
            print(f"  {repo_spec}: owner={repo_owner_login}, contributors={len(contributors)}, wrote repo-ownership.json")
        else:
            print(f"  {repo_spec}: owner={repo_owner_login}, contributors={len(contributors)}")

    # Write CSV
    fieldnames = ["repo", "branch", "assessment_folder", "repo_owner", "repo_owner_type", "default_branch", "contributors_count", "top_contributors"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"\nReport: {out_path} ({len(rows)} repos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
