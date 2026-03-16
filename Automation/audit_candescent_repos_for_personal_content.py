#!/usr/bin/env python3
"""
JARVIS: Audit a repo (local clone) for personal content that must not be in Candescent work GitHub.

Scans tracked files for: credentials/secrets, personal IPs, personal projects (Compass, SAGE,
Scholarship, SIGIL, etc.), and personal identity. Uses config/candescent-audit-patterns.yaml.
Allowlist suppresses false positives (e.g. Compass/SAGE style name in document_style_compass_sage.py).

Usage:
  python3 Automation/audit_candescent_repos_for_personal_content.py /path/to/repo [--config path] [--output-dir path]
  python3 Automation/audit_candescent_repos_for_personal_content.py .   # audit JARVIS from repo root

Output: JSON report + optional markdown summary in --output-dir (default Shared-Outputs/audits).
Exit: 0 if no findings, 1 if findings (or error).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def load_config(config_path: Path) -> dict:
    import yaml
    with open(config_path) as f:
        return yaml.safe_load(f) or {}


def git_ls_files(repo_path: Path) -> list[str]:
    """Return list of repo-relative paths for all tracked files."""
    r = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=repo_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if r.returncode != 0:
        return []
    return [p for p in r.stdout.split("\0") if p.strip()]


def is_allowlisted(rel_path: str, category: str, allowlist: list[dict]) -> bool:
    for entry in allowlist:
        if entry.get("path_contains") and entry["path_contains"] in rel_path:
            cats = entry.get("categories")
            if cats is None or category in cats:
                return True
    return False


def run_regex(pat: str, line: str) -> list[tuple[int, str]]:
    """Return list of (start, matched_text) for pattern (regex string)."""
    out = []
    try:
        for m in re.finditer(pat, line):
            out.append((m.start(), m.group(0)))
    except re.error:
        pass
    return out


def scan_line(
    line: str,
    line_no: int,
    rel_path: str,
    config: dict,
    allowlist: list[dict],
) -> list[dict]:
    """Scan one line; return list of finding dicts (category, rule_id, snippet, etc.)."""
    findings = []
    line.lower()

    # Secrets
    for kw in config.get("secrets", {}).get("keywords", []):
        if kw in line:
            if not is_allowlisted(rel_path, "secrets", allowlist):
                findings.append({
                    "category": "secrets",
                    "rule_id": "secret_keyword",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": kw,
                })
            break
    for re_entry in config.get("secrets", {}).get("regexes", []):
        pat = re_entry.get("pattern", "")
        for start, matched in run_regex(pat, line):
            if not is_allowlisted(rel_path, "secrets", allowlist):
                findings.append({
                    "category": "secrets",
                    "rule_id": re_entry.get("description", "secret_regex"),
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": matched[:50] + ("..." if len(matched) > 50 else ""),
                })
            break

    # Personal IPs
    for re_entry in config.get("personal_ips", {}).get("regexes", []):
        pat = re_entry.get("pattern", "")
        for start, matched in run_regex(pat, line):
            if not is_allowlisted(rel_path, "personal_ips", allowlist):
                findings.append({
                    "category": "personal_ips",
                    "rule_id": re_entry.get("description", "personal_ip"),
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": matched,
                })
            break
    for name in config.get("personal_ips", {}).get("node_names", []):
        if name in line:
            if not is_allowlisted(rel_path, "personal_ips", allowlist):
                findings.append({
                    "category": "personal_ips",
                    "rule_id": "node_name",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": name,
                })
            break

    # Personal projects
    for kw in config.get("personal_projects", {}).get("keywords", []):
        if kw in line:
            if not is_allowlisted(rel_path, "personal_projects", allowlist):
                findings.append({
                    "category": "personal_projects",
                    "rule_id": "keyword",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": kw,
                })
            break
    for frag in config.get("personal_projects", {}).get("path_fragments", []):
        if frag in line:
            if not is_allowlisted(rel_path, "personal_projects", allowlist):
                findings.append({
                    "category": "personal_projects",
                    "rule_id": "path_fragment",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": frag,
                })
            break
    for name in config.get("personal_projects", {}).get("project_names", []):
        if name in line:
            if not is_allowlisted(rel_path, "personal_projects", allowlist):
                findings.append({
                    "category": "personal_projects",
                    "rule_id": "project_name",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": name,
                })
            break

    # Personal identity
    for kw in config.get("personal_identity", {}).get("keywords", []):
        if kw in line:
            if not is_allowlisted(rel_path, "personal_identity", allowlist):
                findings.append({
                    "category": "personal_identity",
                    "rule_id": "keyword",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": kw[:30] + "..." if len(kw) > 30 else kw,
                })
            break
    for org in config.get("personal_identity", {}).get("org_mentions", []):
        if org in line:
            if not is_allowlisted(rel_path, "personal_identity", allowlist):
                findings.append({
                    "category": "personal_identity",
                    "rule_id": "org_mention",
                    "line": line_no,
                    "snippet": line.strip()[:200],
                    "match": org,
                })
            break

    return findings


def audit_repo(repo_path: Path, config_path: Path) -> tuple[list[dict], dict]:
    """Scan repo; return (findings list, summary dict)."""
    config = load_config(config_path)
    allowlist = config.get("allowlist", [])
    tracked = git_ls_files(repo_path)
    all_findings = []
    for rel in tracked:
        abs_path = repo_path / rel
        if not abs_path.is_file():
            continue
        try:
            text = abs_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for line_no, line in enumerate(text.splitlines(), 1):
            for f in scan_line(line, line_no, rel, config, allowlist):
                f["file"] = rel
                all_findings.append(f)
    summary = {}
    for c in ("secrets", "personal_ips", "personal_projects", "personal_identity"):
        summary[c] = sum(1 for x in all_findings if x["category"] == c)
    return all_findings, summary


def main() -> int:
    p = argparse.ArgumentParser(description="Audit repo for personal content (Candescent work repos must be clean).")
    p.add_argument("repo_path", type=Path, nargs="?", default=Path("."),
                   help="Path to repo clone (default: current dir)")
    p.add_argument("--config", "-c", type=Path,
                   default=JARVIS_ROOT / "config" / "candescent-audit-patterns.yaml",
                   help="Path to audit patterns YAML")
    p.add_argument("--output-dir", "-o", type=Path,
                   default=JARVIS_ROOT / "Shared-Outputs" / "audits",
                   help="Directory for JSON and MD reports")
    p.add_argument("--repo-name", type=str, default="",
                   help="Override repo name in report (e.g. IT-Infrastructure-and-InfoSec/JARVIS)")
    args = p.parse_args()

    repo_path = args.repo_path.resolve()
    if not (repo_path / ".git").exists():
        print(f"Not a git repo: {repo_path}", file=sys.stderr)
        return 1
    if not args.config.exists():
        print(f"Config not found: {args.config}", file=sys.stderr)
        return 1

    findings, summary = audit_repo(repo_path, args.config)
    repo_name = args.repo_name or "local"
    try:
        r = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=repo_path, capture_output=True, text=True, timeout=5,
        )
        branch = (r.stdout or "main").strip() or "main"
    except Exception:
        branch = "main"

    report = {
        "repo": repo_name,
        "branch": branch,
        "scanned_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "findings": findings,
        "summary": summary,
        "total": len(findings),
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    date_suffix = datetime.now(timezone.utc).strftime("%Y%m%d")
    safe_name = repo_name.replace("/", "-")
    json_path = args.output_dir / f"candescent-{safe_name}-audit-{date_suffix}.json"
    with open(json_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote {json_path}", file=sys.stderr)

    md_path = args.output_dir / f"candescent-{safe_name}-audit-{date_suffix}.md"
    with open(md_path, "w") as f:
        f.write(f"# Candescent personal content audit: {repo_name}\n\n")
        f.write(f"**Branch:** {branch}  \n**Scanned:** {report['scanned_at']}  \n\n")
        f.write("## Summary\n\n")
        f.write("| Category | Count |\n|----------|-------|\n")
        for k, v in summary.items():
            f.write(f"| {k} | {v} |\n")
        f.write(f"| **Total** | **{len(findings)}** |\n\n")
        if findings:
            f.write("## Findings\n\n")
            by_file = {}
            for x in findings:
                by_file.setdefault(x["file"], []).append(x)
            for file_path in sorted(by_file.keys()):
                f.write(f"### `{file_path}`\n\n")
                for x in by_file[file_path]:
                    f.write(f"- **L{x['line']}** [{x['category']}] {x['rule_id']}: `{x.get('match', '')}`  \n")
                    f.write(f"  `{x['snippet'][:100]}...`  \n\n")
    print(f"Wrote {md_path}", file=sys.stderr)

    if findings:
        print(f"Total findings: {len(findings)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
