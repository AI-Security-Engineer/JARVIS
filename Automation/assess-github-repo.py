#!/usr/bin/env python3
"""
Assess a single GitHub repository using JARVIS credentials (GitHub Admin token).
Supports github.com and GitHub Enterprise (GITHUB_API_URL).

This script performs metadata/security-policy assessment only (no scan findings).
For scan-based findings and remediation, see run-security-scan-pipeline and
generate_security_assessment_deliverables; Rule 14.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/assess-github-repo.py dfh-digital-insight/dx-docs
  python3 Automation/assess-github-repo.py https://github.com/dfh-digital-insight/dx-docs

Token: GITHUB_ENTERPRISE_ADMIN_TOKEN (preferred) or GITHUB_WORK_TOKEN from jarvis-credentials/credentials.env
API base: GITHUB_API_URL if set (GitHub Enterprise), else https://api.github.com
"""

import os
import re
import sys
import json
import argparse
from datetime import datetime
from typing import Dict, Optional, Any
from pathlib import Path

import requests

# JARVIS: token from single source (load via source Automation/load-credentials.sh)
def get_token() -> Optional[str]:
    return (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


def get_api_base() -> str:
    url = os.environ.get("GITHUB_API_URL", "").rstrip("/")
    if not url:
        return "https://api.github.com"
    if "/api/v3" not in url:
        url = f"{url}/api/v3"
    return url.rstrip("/")


def parse_repo_spec(spec: str) -> tuple:
    """Return (owner, repo) from 'owner/repo' or URL."""
    spec = spec.strip().rstrip("/")
    if "github.com/" in spec:
        match = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?$", spec)
        if match:
            return match.group(1), match.group(2)
    if "/" in spec:
        parts = spec.split("/", 1)
        return parts[0], parts[1]
    return "", spec


def assess_repo(
    owner: str,
    repo: str,
    token: str,
    api_base: str,
) -> Dict[str, Any]:
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    full_name = f"{owner}/{repo}"
    # Display URL: if GHE, use api_base host; else github.com
    display_host = api_base.replace("/api/v3", "").replace("https://api.", "https://")
    if "api.github.com" in api_base:
        display_url = f"https://github.com/{full_name}"
    else:
        display_url = f"{display_host}/{full_name}"

    assessment: Dict[str, Any] = {
        "full_name": full_name,
        "url": display_url,
        "api_base_used": api_base,
        "assessed_at": datetime.utcnow().isoformat() + "Z",
        "exists": False,
        "accessible": False,
        "error": None,
        "metadata": {},
        "root_contents": [],
        "readme": None,
        "languages": {},
        "security": {},
    }

    try:
        # Repo metadata
        r = requests.get(f"{api_base}/repos/{owner}/{repo}", headers=headers, timeout=15)
        if r.status_code == 404:
            assessment["error"] = f"Repository not found: {full_name} (private or does not exist)"
            return assessment
        if r.status_code in (401, 403):
            assessment["error"] = f"Access denied: {r.status_code} (check token and permissions)"
            if r.status_code == 403 and r.headers.get("X-RateLimit-Remaining") == "0":
                assessment["error"] += " (rate limit exceeded)"
            return assessment
        if r.status_code != 200:
            assessment["error"] = f"API error: {r.status_code} - {r.text[:200]}"
            return assessment

        repo_data = r.json()
        assessment["exists"] = True
        assessment["accessible"] = True
        assessment["metadata"] = {
            "name": repo_data.get("name"),
            "full_name": repo_data.get("full_name"),
            "description": repo_data.get("description"),
            "private": repo_data.get("private"),
            "archived": repo_data.get("archived"),
            "default_branch": repo_data.get("default_branch"),
            "created_at": repo_data.get("created_at"),
            "updated_at": repo_data.get("updated_at"),
            "pushed_at": repo_data.get("pushed_at"),
            "language": repo_data.get("language"),
            "topics": repo_data.get("topics", []),
            "stargazers_count": repo_data.get("stargazers_count", 0),
            "forks_count": repo_data.get("forks_count", 0),
            "open_issues_count": repo_data.get("open_issues_count", 0),
            "has_issues": repo_data.get("has_issues"),
            "has_wiki": repo_data.get("has_wiki"),
            "has_pages": repo_data.get("has_pages"),
        }

        default_branch = repo_data.get("default_branch", "main")

        # Root contents
        rc = requests.get(
            f"{api_base}/repos/{owner}/{repo}/contents/",
            headers=headers,
            params={"ref": default_branch},
            timeout=10,
        )
        if rc.status_code == 200:
            items = rc.json()
            assessment["root_contents"] = [
                {"name": x.get("name"), "type": x.get("type"), "path": x.get("path")}
                for x in (items if isinstance(items, list) else [])
            ]

        # README (auto-detect)
        readme_r = requests.get(
            f"{api_base}/repos/{owner}/{repo}/readme",
            headers=headers,
            params={"ref": default_branch},
            timeout=10,
        )
        if readme_r.status_code == 200:
            readme_data = readme_r.json()
            assessment["readme"] = {
                "path": readme_data.get("name"),
                "sha": readme_data.get("sha"),
                "size": readme_data.get("size"),
                "download_url": readme_data.get("download_url"),
            }
            # Optionally fetch content (base64)
            if readme_data.get("content"):
                import base64
                content_b64 = readme_data.get("content", "").replace("\n", "")
                try:
                    assessment["readme"]["content_preview"] = (
                        base64.b64decode(content_b64).decode("utf-8", errors="replace")[:2000]
                    )
                except Exception:
                    pass

        # Languages
        lang_r = requests.get(
            f"{api_base}/repos/{owner}/{repo}/languages",
            headers=headers,
            timeout=10,
        )
        if lang_r.status_code == 200:
            assessment["languages"] = lang_r.json()

        # Security checks
        security = {
            "has_security_policy": False,
            "has_codeowners": False,
            "has_dependabot": False,
            "branch_protection_enabled": False,
        }
        for path in ["SECURITY.md", ".github/SECURITY.md"]:
            try:
                s = requests.get(
                    f"{api_base}/repos/{owner}/{repo}/contents/{path}",
                    headers=headers,
                    params={"ref": default_branch},
                    timeout=5,
                )
                if s.status_code == 200:
                    security["has_security_policy"] = True
                    break
            except Exception:
                pass
        try:
            co = requests.get(
                f"{api_base}/repos/{owner}/{repo}/contents/.github/CODEOWNERS",
                headers=headers,
                params={"ref": default_branch},
                timeout=5,
            )
            if co.status_code == 200:
                security["has_codeowners"] = True
        except Exception:
            pass
        try:
            dep = requests.get(
                f"{api_base}/repos/{owner}/{repo}/contents/.github/dependabot.yml",
                headers=headers,
                params={"ref": default_branch},
                timeout=5,
            )
            if dep.status_code == 200:
                security["has_dependabot"] = True
        except Exception:
            pass
        try:
            bp = requests.get(
                f"{api_base}/repos/{owner}/{repo}/branches/{default_branch}/protection",
                headers=headers,
                timeout=5,
            )
            if bp.status_code == 200:
                security["branch_protection_enabled"] = True
        except Exception:
            pass
        assessment["security"] = security

    except requests.RequestException as e:
        assessment["error"] = str(e)
    return assessment


def to_markdown(a: Dict[str, Any]) -> str:
    lines = [
        "# Repository Assessment: " + a.get("full_name", ""),
        "",
        f"**Assessed:** {a.get('assessed_at', '')}  ",
        f"**URL:** {a.get('url', '')}  ",
        "",
        "---",
        "",
        "## Summary",
        "",
        "| Attribute | Value |",
        "|-----------|-------|",
        f"| **Accessible** | {'Yes' if a.get('accessible') else 'No'} |",
        f"| **Error** | {a.get('error') or '—'} |",
        "",
    ]
    if a.get("error"):
        return "\n".join(lines)

    m = a.get("metadata", {})
    lines += [
        "## Metadata",
        "",
        "| Field | Value |",
        "|-------|-------|",
        f"| Name | {m.get('name', '')} |",
        f"| Description | {m.get('description') or '—'} |",
        f"| Private | {m.get('private', '')} |",
        f"| Archived | {m.get('archived', '')} |",
        f"| Default branch | {m.get('default_branch', '')} |",
        f"| Primary language | {m.get('language') or '—'} |",
        f"| Topics | {', '.join(m.get('topics', [])) or '—'} |",
        f"| Created | {m.get('created_at', '')} |",
        f"| Updated | {m.get('updated_at', '')} |",
        f"| Pushed | {m.get('pushed_at', '')} |",
        f"| Stars / Forks / Open issues | {m.get('stargazers_count', 0)} / {m.get('forks_count', 0)} / {m.get('open_issues_count', 0)} |",
        "",
    ]
    root = a.get("root_contents", [])
    if root:
        lines += ["## Root contents", ""]
        for item in root:
            lines.append(f"- **{item.get('name', '')}** ({item.get('type', '')})")
        lines += [""]
    lang = a.get("languages", {})
    if lang:
        total = sum(lang.values())
        lines += ["## Languages", ""]
        for name, bytes_count in sorted(lang.items(), key=lambda x: -x[1])[:10]:
            pct = round(100 * bytes_count / total, 1) if total else 0
            lines.append(f"- {name}: {pct}%")
        lines += [""]
    readme = a.get("readme")
    if readme:
        lines += ["## README", "", f"- Path: {readme.get('path', '')}", ""]
        if readme.get("content_preview"):
            lines += ["### Preview", "", "```", readme["content_preview"][:1500], "```", ""]
    sec = a.get("security", {})
    lines += [
        "## Security & compliance",
        "",
        "| Check | Result |",
        "|-------|--------|",
        f"| Security policy (SECURITY.md) | {'Yes' if sec.get('has_security_policy') else 'No'} |",
        f"| CODEOWNERS | {'Yes' if sec.get('has_codeowners') else 'No'} |",
        f"| Dependabot config | {'Yes' if sec.get('has_dependabot') else 'No'} |",
        f"| Branch protection (default) | {'Yes' if sec.get('branch_protection_enabled') else 'No'} |",
        "",
        "---",
        "",
        "*Assessment by JARVIS using GitHub Admin token from jarvis-credentials/credentials.env*",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Assess a GitHub repo using JARVIS credentials")
    parser.add_argument("repo", help="Repository: owner/repo or full GitHub URL")
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    parser.add_argument("--output", "-o", help="Write markdown report to this path")
    parser.add_argument("--json-output", help="Write JSON assessment to this path")
    parser.add_argument("--project-folder", action="store_true",
                        help="Auto-save to correct project folder (enforces ONE REPO = ONE FOLDER rule)")
    args = parser.parse_args()

    token = get_token()
    if not token:
        print("ERROR: No GitHub token. Source credentials first:", file=sys.stderr)
        print("  source Automation/load-credentials.sh", file=sys.stderr)
        print("Set GITHUB_ENTERPRISE_ADMIN_TOKEN or GITHUB_WORK_TOKEN in jarvis-credentials/credentials.env", file=sys.stderr)
        sys.exit(1)

    owner, repo = parse_repo_spec(args.repo)
    if not owner or not repo:
        print("ERROR: Invalid repo spec. Use owner/repo or full GitHub URL", file=sys.stderr)
        sys.exit(1)

    api_base = get_api_base()
    if not args.json:
        print(f"Assessing {owner}/{repo} (API: {api_base})...", file=sys.stderr)

    assessment = assess_repo(owner, repo, token, api_base)

    # Auto-save to project folder (ONE REPO = ONE FOLDER enforcement)
    if args.project_folder:
        try:
            from assessment_folder_registry import get_or_create_assessment_folder
            from assessment_timestamping import create_assessment_history_entry, get_standard_filename

            project_path = get_or_create_assessment_folder(owner, repo, create_structure=True)

            # Save both markdown and JSON to reports/ folder (time-stamped)
            md_filename = get_standard_filename("initial_assessment", "md")
            json_filename = get_standard_filename("initial_assessment", "json")

            md_path = project_path / "reports" / md_filename
            json_path = project_path / "reports" / json_filename

            md_path.parent.mkdir(parents=True, exist_ok=True)
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(to_markdown(assessment))
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(assessment, f, indent=2)

            # Create assessment history entry (for trending/historical analysis)
            try:
                # Basic findings from security checks
                security = assessment.get("security", {})
                findings_summary = {
                    "has_security_policy": 1 if security.get("has_security_policy") else 0,
                    "has_codeowners": 1 if security.get("has_codeowners") else 0,
                    "has_dependabot": 1 if security.get("has_dependabot") else 0,
                    "branch_protection": 1 if security.get("branch_protection_enabled") else 0
                }

                metadata = {
                    "accessible": assessment.get("accessible", False),
                    "api_base": assessment.get("api_base_used", ""),
                    "has_readme": assessment.get("readme") is not None
                }

                history_file = create_assessment_history_entry(
                    project_path,
                    "initial_assessment",
                    findings_summary,
                    metadata
                )
                print(f"✓ Assessment history updated: {history_file.name}", file=sys.stderr)
            except Exception as e:
                print(f"Warning: Could not update assessment history: {e}", file=sys.stderr)

            print(f"✓ Saved to project folder: {project_path.name}/reports/", file=sys.stderr)
            print(f"  - {md_filename}", file=sys.stderr)
            print(f"  - {json_filename}", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Could not auto-save to project folder: {e}", file=sys.stderr)

    if args.json:
        print(json.dumps(assessment, indent=2))
    else:
        print(to_markdown(assessment))

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(to_markdown(assessment))
        print(f"Wrote report to {args.output}", file=sys.stderr)
    if args.json_output:
        Path(args.json_output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.json_output, "w", encoding="utf-8") as f:
            json.dump(assessment, f, indent=2)
        print(f"Wrote JSON to {args.json_output}", file=sys.stderr)

    sys.exit(0 if assessment.get("accessible") else 1)


if __name__ == "__main__":
    main()
