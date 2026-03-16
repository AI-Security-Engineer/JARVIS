#!/usr/bin/env python3
"""
JARVIS: Generate "contacts for critical findings" list per repo.

Uses credentials from jarvis-credentials/credentials.env (GITHUB_ENTERPRISE_ADMIN_TOKEN
or GITHUB_WORK_TOKEN). Fetches contributors, collaborators, and optionally CODEOWNERS;
enriches with GitHub user profile (login, name, email where visible). Writes
deliverables/critical-findings-contacts.md and .csv for escalation when a critical
finding is found.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/generate_critical_findings_contacts.py --project-dir ~/Cursor_Projects/Projects/protect/repo-audit/DFH-dbk-cbs2-Security-Assessment
  python3 Automation/generate_critical_findings_contacts.py --repo dfh-digital-insight/dbk-cbs2 --output-dir ./deliverables

When run with --project-dir (e.g. after a scan), repo is inferred from the assessment
folder and artifacts; ownership data is used if present, else fetched.
"""

import argparse
import base64
import csv
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
REPO_AUDIT_DIR = Path(os.environ.get("JARVIS_PROJECTS_DIR", Path.home() / "Cursor_Projects" / "Projects")) / "protect" / "repo-audit"

try:
    import requests
except ImportError:
    requests = None


def get_github_token() -> Optional[str]:
    """Use same token order as pipeline (credentials.env)."""
    return (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


def api_get(uri: str, token: str, params: Optional[Dict] = None) -> Optional[Any]:
    api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    url = uri if uri.startswith("http") else f"{api_base}{uri}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}
    try:
        r = requests.get(url, headers=headers, params=params or {}, timeout=30)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception:
        return None


def fetch_contributors(owner: str, repo: str, token: str, max_pages: int = 5) -> List[Dict]:
    out: List[Dict] = []
    for page in range(1, max_pages + 1):
        data = api_get(f"/repos/{owner}/{repo}/contributors", token, {"per_page": 100, "page": page})
        if not isinstance(data, list):
            break
        for u in data:
            out.append({"login": u.get("login"), "id": u.get("id"), "contributions": u.get("contributions", 0), "type": u.get("type", "User")})
        if len(data) < 100:
            break
    return out


def fetch_collaborators(owner: str, repo: str, token: str) -> List[Dict]:
    data = api_get(f"/repos/{owner}/{repo}/collaborators", token, {"per_page": 100})
    if not isinstance(data, list):
        return []
    return [{"login": u.get("login"), "id": u.get("id"), "permissions": u.get("permissions")} for u in data]


def fetch_user(login: str, token: str, cache: Dict[str, Dict]) -> Dict[str, Optional[str]]:
    if login in cache:
        return cache[login]
    data = api_get(f"/users/{login}", token)
    if not isinstance(data, dict):
        cache[login] = {"login": login, "name": None, "email": None}
        return cache[login]
    cache[login] = {
        "login": data.get("login"),
        "name": data.get("name"),
        "email": data.get("email"),
    }
    return cache[login]


def fetch_codeowners_logins(owner: str, repo: str, token: str, default_branch: str) -> Set[str]:
    """Fetch .github/CODEOWNERS content and parse @org/team and @username. Returns set of logins (teams as-is)."""
    data = api_get(f"/repos/{owner}/{repo}/contents/.github/CODEOWNERS", token, {"ref": default_branch})
    if not data or not isinstance(data, dict) or "content" not in data:
        return set()
    try:
        content = base64.b64decode(data["content"]).decode("utf-8", errors="replace")
    except Exception:
        return set()
    # Match @username or @org/team (GitHub format)
    logins = set()
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("#") or not line:
            continue
        # After the path pattern, rest of line is owners: @user1 @org/team1
        for m in re.finditer(r"@([a-zA-Z0-9][a-zA-Z0-9-]*)(?:/([a-zA-Z0-9_-]+))?", line):
            if m.group(2):
                logins.add(f"{m.group(1)}/{m.group(2)}")  # org/team
            else:
                logins.add(m.group(1))  # user
    return logins


def get_default_branch(owner: str, repo: str, token: str) -> str:
    data = api_get(f"/repos/{owner}/{repo}", token)
    if isinstance(data, dict) and data.get("default_branch"):
        return data["default_branch"]
    return "main"


def build_contact_list(
    owner: str,
    repo: str,
    token: str,
    user_cache: Dict[str, Dict],
    top_contributors_n: int = 15,
) -> List[Dict[str, Any]]:
    """Build prioritized contact list: CODEOWNERS > collaborators (push/admin) > top contributors."""
    default_branch = get_default_branch(owner, repo, token)
    contributors = fetch_contributors(owner, repo, token)
    collaborators = fetch_collaborators(owner, repo, token)
    codeowners = fetch_codeowners_logins(owner, repo, token, default_branch)

    # Unique logins with priority and reason
    # Priority 1: CODEOWNERS (we store as "codeowner")
    # Priority 2: Collaborators with push or admin
    # Priority 3: Top contributors by contribution count
    seen: Set[str] = set()
    contacts: List[Dict[str, Any]] = []

    def add(login: str, reason: str, priority: int, extra: Optional[Dict] = None):
        if not login or login in seen:
            return
        seen.add(login)
        # Skip bot accounts for contact list (optional: could keep for audit)
        if login.endswith("[bot]") or login in ("renovate[bot]", "dependabot[bot]", "cdx-auto-merge-bot[bot]"):
            return
        profile = fetch_user(login, token, user_cache)
        contacts.append({
            "priority": priority,
            "reason": reason,
            "login": profile.get("login") or login,
            "name": profile.get("name"),
            "email": profile.get("email"),
            **(extra or {}),
        })

    # CODEOWNERS
    for co in sorted(codeowners):
        add(co, "CODEOWNERS", 1, {"codeowner_path": True})

    # Collaborators with push or admin
    for c in collaborators:
        perms = c.get("permissions") or {}
        if perms.get("admin") or perms.get("push"):
            add(c.get("login"), "Collaborator (push/admin)", 2, {"permissions": perms})

    # Top contributors
    for i, c in enumerate(sorted(contributors, key=lambda x: x.get("contributions", 0), reverse=True)[:top_contributors_n]):
        add(c.get("login"), "Top contributor", 3, {"contributions": c.get("contributions", 0)})

    contacts.sort(key=lambda x: (x["priority"], -(x.get("contributions") or 0)))
    return contacts


def write_outputs(contacts: List[Dict], repo_spec: str, output_dir: Path) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # CSV
    csv_path = output_dir / "critical-findings-contacts.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["priority", "reason", "login", "name", "email", "contributions"])
        w.writeheader()
        for r in contacts:
            w.writerow({
                "priority": r["priority"],
                "reason": r["reason"],
                "login": r["login"],
                "name": r.get("name") or "",
                "email": r.get("email") or "",
                "contributions": r.get("contributions") or "",
            })
    print(f"  CSV: {csv_path}")

    # Markdown
    md_path = output_dir / "critical-findings-contacts.md"
    lines = [
        "# Contacts for Critical Findings",
        "",
        f"**Repository:** `{repo_spec}`",
        "",
        "Use this list to notify the right people when a **critical** finding is reported for this repo.",
        "",
        "| Priority | Reason | Login | Name | Email |",
        "|----------|--------|-------|------|-------|",
    ]
    for r in contacts:
        name = (r.get("name") or "").replace("|", "\\|")
        email = (r.get("email") or "—").replace("|", "\\|")
        lines.append(f"| {r['priority']} | {r['reason']} | {r['login']} | {name} | {email} |")
    lines.extend(["", "> **Note:** Email is only present when visible on the user's public GitHub profile.", ""])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  MD:  {md_path}")


def infer_repo_from_project_dir(project_dir: Path) -> Optional[Tuple[str, str, Path]]:
    """Infer owner, repo from assessment folder; security-scan-repos/<owner>-<repo>/artifacts."""
    project_dir = Path(project_dir).resolve()
    scan_repos = project_dir / "security-scan-repos"
    if not scan_repos.is_dir():
        return None
    for d in scan_repos.iterdir():
        if d.is_dir() and (d / "artifacts").exists():
            name = d.name
            # Convention: dfh-digital-insight-reponame -> owner=dfh-digital-insight, repo=reponame
            if name.startswith("dfh-digital-insight-"):
                owner = "dfh-digital-insight"
                repo = name[len("dfh-digital-insight-"):]
            elif "-" in name:
                parts = name.split("-", 1)
                owner, repo = parts[0], parts[1]
            else:
                continue
            return (owner, repo, d / "artifacts")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate critical-findings contact list for a repo.")
    parser.add_argument("--project-dir", type=str, help="Assessment folder (e.g. .../DFH-dbk-cbs2-Security-Assessment)")
    parser.add_argument("--repo", type=str, help="Owner/repo (e.g. dfh-digital-insight/dbk-cbs2)")
    parser.add_argument("--output-dir", type=str, help="Output directory (default: project-dir/deliverables or ./deliverables)")
    parser.add_argument("--top-n", type=int, default=15, help="Top N contributors to include (default: 15)")
    args = parser.parse_args()

    if not requests:
        print("ERROR: requests not installed. pip install requests", file=sys.stderr)
        return 1

    token = get_github_token()
    if not token:
        print("ERROR: No GitHub token. Run: source Automation/load-credentials.sh", file=sys.stderr)
        return 1

    owner, repo, output_dir = None, None, None
    if args.project_dir:
        project_dir = Path(args.project_dir).expanduser().resolve()
        inferred = infer_repo_from_project_dir(project_dir)
        if not inferred:
            print("ERROR: Could not infer repo from project-dir (no security-scan-repos/*/artifacts).", file=sys.stderr)
            return 1
        owner, repo, _ = inferred
        output_dir = project_dir / "deliverables"
    elif args.repo:
        if "/" not in args.repo:
            print("ERROR: --repo must be owner/repo", file=sys.stderr)
            return 1
        owner, repo = args.repo.split("/", 1)
        output_dir = Path(args.output_dir or "./deliverables").expanduser().resolve()
    else:
        print("ERROR: Provide --project-dir or --repo", file=sys.stderr)
        return 1

    if args.output_dir:
        output_dir = Path(args.output_dir).expanduser().resolve()

    repo_spec = f"{owner}/{repo}"
    print(f"Building contact list for {repo_spec} ...")
    user_cache: Dict[str, Dict] = {}
    contacts = build_contact_list(owner, repo, token, user_cache, top_contributors_n=args.top_n)
    if not contacts:
        print("  No contacts found (contributors/collaborators may be empty or API limited).")
    write_outputs(contacts, repo_spec, output_dir)
    print(f"  Done: {len(contacts)} contacts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
