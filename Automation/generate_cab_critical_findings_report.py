#!/usr/bin/env python3
"""
JARVIS Framework — Generate CAB Critical Findings Report.

Reads the aggregate JSON from aggregate_repos_with_criticals.py, optionally
embeds top contacts from each repo's critical-findings-contacts.csv, and
produces a Markdown report plus Word (M365-compatible) for the CAB team.

Usage:
  python3 Automation/generate_cab_critical_findings_report.py
  python3 Automation/generate_cab_critical_findings_report.py --input Shared-Outputs/cab-critical-repos-20260307.json
  python3 Automation/generate_cab_critical_findings_report.py --output-dir ~/Cursor_Projects/Projects/protect/repo-audit
"""

import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.assessment_folder_registry import REPO_AUDIT_DIR


def load_aggregate(path: Path) -> Dict[str, Any]:
    """Load cab-critical-repos JSON."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return data


def read_top_contacts(csv_path: Path, max_rows: int = 5) -> List[Dict[str, str]]:
    """Read first max_rows from critical-findings-contacts.csv; return list of {login, name, email}."""
    if not csv_path.exists():
        return []
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = []
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                rows.append({
                    "login": row.get("login", "").strip(),
                    "name": (row.get("name") or "").strip(),
                    "email": (row.get("email") or "").strip(),
                })
            return rows
    except Exception:
        return []


def build_report_md(
    aggregate: Dict[str, Any],
    report_date: str,
    total_repos_scanned: int,
    include_contacts: bool = True,
) -> str:
    """Build CAB report Markdown content."""
    repos = aggregate.get("repos_with_criticals") or []
    count = len(repos)
    generated = aggregate.get("generated", "")

    lines = [
        "# CAB Critical Findings Report — March 2026",
        "",
        f"**Report date:** {report_date}",
        f"**Data generated:** {generated}",
        "",
        "## Summary",
        "",
        f"Of **{total_repos_scanned}** rescanned repositories, **{count}** currently have at least one critical finding (Semgrep ERROR and/or Trivy CRITICAL).",
        "",
        "Use the table below to identify repositories and the recommended contacts for escalation.",
        "",
        "## Repositories with Critical Findings",
        "",
        "| Repo | Assessment folder | Critical count | Contacts |",
        "|------|-------------------|----------------|----------|",
    ]

    for r in repos:
        repo = r.get("repo", "")
        folder = r.get("assessment_folder", "")
        total_c = r.get("total_critical", 0)
        contacts_csv = r.get("contacts_csv")
        contacts_md = r.get("contacts_md")
        contact_cell = "—"
        if include_contacts and contacts_csv:
            csv_path = Path(contacts_csv)
            top = read_top_contacts(csv_path, 5)
            if top:
                parts = []
                for c in top:
                    name = c.get("name") or c.get("login")
                    if c.get("email"):
                        parts.append(f"{name} ({c['email']})")
                    else:
                        parts.append(name or c.get("login", ""))
                contact_cell = "; ".join(parts)[:200]
                if len(parts) > 1 and len(contact_cell) >= 200:
                    contact_cell = contact_cell[:197] + "..."
            else:
                contact_cell = f"See [contacts CSV]({contacts_csv})" if contacts_md else "See deliverables"
        elif contacts_md:
            contact_cell = f"See [critical-findings-contacts.md]({contacts_md})"
        # Escape pipe in table cells
        repo = (repo or "").replace("|", "\\|")
        folder = (folder or "").replace("|", "\\|")
        contact_cell = (contact_cell or "").replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {repo} | {folder} | {total_c} | {contact_cell} |")

    lines.extend([
        "",
        "---",
        "",
        "**Note:** Contact lists are generated per repo from CODEOWNERS, collaborators, and top contributors. Email is included when visible on the user's public GitHub profile.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate CAB Critical Findings Report (MD + DOCX)."
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Input aggregate JSON (default: Shared-Outputs/cab-critical-repos-YYYYMMDD.json)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help=f"Directory for report MD and DOCX (default: {REPO_AUDIT_DIR})",
    )
    parser.add_argument(
        "--report-date",
        type=str,
        default=None,
        help="Report date for title (default: next Monday YYYY-MM-DD or today)",
    )
    parser.add_argument(
        "--total-repos",
        type=int,
        default=149,
        help="Total repos scanned for summary (default: 149)",
    )
    parser.add_argument(
        "--no-word",
        action="store_true",
        help="Skip Word conversion",
    )
    args = parser.parse_args()

    # Resolve input
    if args.input:
        in_path = Path(args.input).expanduser().resolve()
    else:
        shared = JARVIS_ROOT / "Shared-Outputs"
        date_str = datetime.now().strftime("%Y%m%d")
        in_path = shared / f"cab-critical-repos-{date_str}.json"
        if not in_path.exists():
            # Try latest
            candidates = list(shared.glob("cab-critical-repos-*.json"))
            if candidates:
                in_path = max(candidates, key=lambda p: p.stat().st_mtime)
            else:
                print(f"ERROR: No aggregate JSON found (e.g. {in_path}). Run aggregate_repos_with_criticals.py first.", file=sys.stderr)
                return 1
    if not in_path.exists():
        print(f"ERROR: Input not found: {in_path}", file=sys.stderr)
        return 1

    aggregate = load_aggregate(in_path)
    output_dir = Path(args.output_dir or REPO_AUDIT_DIR).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    report_date = args.report_date or datetime.now().strftime("%Y-%m-%d")
    md_content = build_report_md(
        aggregate,
        report_date=report_date,
        total_repos_scanned=args.total_repos,
        include_contacts=True,
    )
    base_name = "DFH-CAB-Critical-Findings-Report-2026-03-09"
    md_path = output_dir / f"{base_name}.md"
    md_path.write_text(md_content, encoding="utf-8")
    print(f"Wrote {md_path}")

    if not args.no_word:
        convert_script = JARVIS_ROOT / "Automation" / "convert_all_md_to_word_with_mermaid.py"
        if convert_script.exists():
            try:
                r = subprocess.run(
                    [sys.executable, str(convert_script), "--path", str(output_dir)],
                    cwd=str(JARVIS_ROOT),
                    capture_output=True,
                    text=True,
                    timeout=300,
                )
                if r.returncode == 0:
                    docx_path = output_dir / f"{base_name}.docx"
                    if docx_path.exists():
                        print(f"Wrote {docx_path}")
                    else:
                        print("Word conversion completed but DOCX path not found.", file=sys.stderr)
                else:
                    print(f"Word conversion failed: {r.stderr or r.stdout}", file=sys.stderr)
            except subprocess.TimeoutExpired:
                print("Word conversion timed out.", file=sys.stderr)
            except Exception as e:
                print(f"Word conversion error: {e}", file=sys.stderr)
        else:
            print("convert_all_md_to_word_with_mermaid.py not found; skipping DOCX.", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
