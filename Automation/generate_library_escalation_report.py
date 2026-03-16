#!/usr/bin/env python3
"""
Generate a combined library escalation report using JARVIS scripts AND Wiz, with correlation.

Runs build_library_escalation_list (with Wiz enabled unless --no-wiz), then produces:
  - MD report (this script)
  - DOCX via JARVIS framework: Automation/convert_single_md_to_word.py
  - Excel via build_library_escalation_list --excel (same CSV data as .xlsx)

Report includes: JARVIS findings (repos, versions, direct/transitive, owners), Wiz findings
(issues, severity, status), and correlation where a Wiz issue name/description mentions a JARVIS
repo identifier (or slug).

Usage:
  python3 Automation/generate_library_escalation_report.py <query> [--output-dir DIR] [--no-wiz] [--no-excel] [--no-docx]
Example:
  python3 Automation/generate_library_escalation_report.py jackson-databind
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def _load_credentials():
    """Load credentials from jarvis-credentials/credentials.env (same as load-credentials.sh) so Wiz and other env are set before invoking build_library_escalation_list. Framework: Rule 6 proven workflow."""
    creds = JARVIS_ROOT / "jarvis-credentials" / "credentials.env"
    if not creds.exists():
        return
    import os
    for line in creds.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip().strip("'\"").strip()
        if k and v:
            os.environ.setdefault(k, v)


def _slug_from_identifier(identifier: str) -> str:
    """Return a short slug for matching (e.g. dbk-bb-payments from dfh-digital-insight-dbk-bb-payments)."""
    for prefix in ("dfh-digital-insight-", "dfh-swt-banking-", "dfh-swt-"):
        if identifier.startswith(prefix):
            return identifier[len(prefix):]
    return identifier


def _correlate(jarvis_rows: list[dict], wiz_rows: list[dict]) -> tuple[list[tuple[dict, list[str]]], list[dict], list[dict]]:
    """
    Match Wiz issues to JARVIS repos by repo identifier/slug in wiz_issue_name or wiz_issue_description.
    Returns: (wiz_with_matched_repos, jarvis_with_no_wiz_match, wiz_with_no_jarvis_match).
    """
    repo_identifiers = {r["identifier"] for r in jarvis_rows}
    slugs = {_slug_from_identifier(rid): rid for rid in repo_identifiers}
    # Prefer longer slugs to avoid false positives
    slug_order = sorted(slugs.keys(), key=len, reverse=True)

    wiz_with_matched: list[tuple[dict, list[str]]] = []
    wiz_no_match: list[dict] = []

    for w in wiz_rows:
        text = (w.get("wiz_issue_name") or "") + " " + (w.get("wiz_issue_description") or "")
        text_lower = text.lower()
        matched = []
        for slug in slug_order:
            if slug.lower() in text_lower:
                matched.append(slugs[slug])
        for rid in repo_identifiers:
            if rid not in matched and rid.lower() in text_lower:
                matched.append(rid)
        if matched:
            wiz_with_matched.append((w, matched))
        else:
            wiz_no_match.append(w)

    jarvis_ids_with_wiz = set()
    for w, repos in wiz_with_matched:
        jarvis_ids_with_wiz.update(repos)
    jarvis_no_match = [r for r in jarvis_rows if r["identifier"] not in jarvis_ids_with_wiz]

    return wiz_with_matched, jarvis_no_match, wiz_no_match


def _convert_md_to_docx(md_path: Path, docx_path: Path) -> bool:
    """Convert report MD to DOCX using JARVIS framework script (convert_single_md_to_word.py)."""
    convert_script = JARVIS_ROOT / "Automation" / "convert_single_md_to_word.py"
    if not convert_script.exists():
        return False
    r = subprocess.run(
        [sys.executable, str(convert_script), str(md_path), str(docx_path)],
        cwd=str(JARVIS_ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    return r.returncode == 0 and docx_path.exists()


def _run_escalation(query: str, output_dir: Path, no_wiz: bool, excel: bool) -> Path | None:
    """Run build_library_escalation_list; return path to CSV or None."""
    import build_library_escalation_list as mod
    argv = [
        "build_library_escalation_list.py",
        query,
        "--output-dir", str(output_dir),
    ]
    if no_wiz:
        argv.append("--no-wiz")
    if excel:
        argv.append("--excel")
    orig = sys.argv
    try:
        sys.argv = argv
        mod.main()
    finally:
        sys.argv = orig
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    safe = mod._sanitize_query_for_filename(query)
    csv_path = output_dir / f"library-escalation-{safe}-{date_str}.csv"
    return csv_path if csv_path.exists() else None


def _write_report(
    query: str,
    csv_path: Path,
    report_path: Path,
    jarvis_rows: list[dict],
    wiz_rows: list[dict],
    wiz_with_matched: list[tuple[dict, list[str]]],
    jarvis_no_match: list[dict],
    wiz_no_match: list[dict],
) -> None:
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    n_jarvis = len(jarvis_rows)
    n_wiz = len(wiz_rows)
    unique_repos = len({r["identifier"] for r in jarvis_rows})
    direct = sum(1 for r in jarvis_rows if r.get("dependency_type") == "direct")
    transitive = sum(1 for r in jarvis_rows if r.get("dependency_type") == "transitive")
    unknown_dep = n_jarvis - direct - transitive

    lines = [
        f"# Library Escalation Report: {query}",
        "",
        f"**Generated:** {date_str}",
        f"**Query:** {query}",
        "**Data sources:** JARVIS (SBOM + Trivy + repo ownership) and Wiz API; correlated where Wiz issue name/description mentions a JARVIS repo.",
        "",
        "---",
        "",
        "## 1. Executive summary",
        "",
        "| Metric | Count |",
        "|--------|--------|",
        f"| **Total JARVIS occurrences** | {n_jarvis} |",
        f"| **Unique repos (JARVIS)** | {unique_repos} |",
        f"| **Direct dependency** | {direct} |",
        f"| **Transitive dependency** | {transitive} |",
        f"| **Dependency type unknown** | {unknown_dep} |",
        f"| **Wiz issues (matching library)** | {n_wiz} |",
        f"| **Wiz issues correlated to JARVIS repos** | {len(wiz_with_matched)} |",
        f"| **JARVIS repos with no correlated Wiz issue** | {len(jarvis_no_match)} |",
        f"| **Wiz issues with no correlated JARVIS repo** | {len(wiz_no_match)} |",
        "",
        "---",
        "",
        "## 2. JARVIS findings (repos, versions, direct/transitive, owners)",
        "",
    ]
    if not jarvis_rows:
        lines.append("No JARVIS rows (no SBOMs found under artifact bases).")
    else:
        lines.append("| Repo | Version | Dependency type | Owners / contacts |")
        lines.append("|------|---------|------------------|-------------------|")
        seen = set()
        for r in jarvis_rows:
            key = (r["identifier"], r.get("version"))
            if key in seen:
                continue
            seen.add(key)
            dep = r.get("dependency_type") or "—"
            owners = (r.get("owners_contacts") or "").strip() or "—"
            lines.append(f"| {r['identifier']} | {r.get('version', '')} | {dep} | {owners} |")
    lines.extend([
        "",
        "---",
        "",
        "## 3. Wiz findings (issues, severity, status)",
        "",
    ])
    if not wiz_rows:
        lines.append("No Wiz issues (Wiz not configured or no issues matched the library query in name/description).")
    else:
        lines.append("| Issue ID | Severity | Status | Name (excerpt) |")
        lines.append("|----------|----------|--------|----------------|")
        for r in wiz_rows:
            name = (r.get("wiz_issue_name") or "")[:80]
            if len((r.get("wiz_issue_name") or "")) > 80:
                name += "..."
            lines.append(f"| {r.get('identifier', '')} | {r.get('severity', '')} | {r.get('status', '')} | {name} |")
    lines.extend([
        "",
        "---",
        "",
        "## 4. Correlation (JARVIS ↔ Wiz)",
        "",
        "Correlation is by substring: a Wiz issue is linked to a JARVIS repo if the repo identifier (or slug) appears in the Wiz issue name or description.",
        "",
    ])
    if wiz_with_matched:
        lines.append("### 4.1 Wiz issues that match JARVIS repos")
        lines.append("")
        for w, repos in wiz_with_matched:
            lines.append(f"- **Wiz issue** {w.get('identifier', '')} (severity: {w.get('severity')}, status: {w.get('status')})")
            lines.append(f"  - Likely relates to JARVIS repo(s): {', '.join(repos)}")
            lines.append("")
    if jarvis_no_match and wiz_rows:
        lines.append("### 4.2 JARVIS repos with no correlated Wiz issue")
        lines.append("")
        for r in jarvis_no_match[:30]:
            lines.append(f"- {r['identifier']} (version {r.get('version', '')})")
        if len(jarvis_no_match) > 30:
            lines.append(f"- ... and {len(jarvis_no_match) - 30} more")
        lines.append("")
    if wiz_no_match:
        lines.append("### 4.3 Wiz issues with no correlated JARVIS repo")
        lines.append("")
        for w in wiz_no_match[:20]:
            lines.append(f"- {w.get('identifier')} — { (w.get('wiz_issue_name') or '')[:60]}")
        if len(wiz_no_match) > 20:
            lines.append(f"- ... and {len(wiz_no_match) - 20} more")
        lines.append("")
    lines.extend([
        "---",
        "",
        "## 5. Escalation",
        "",
        "### 5.1 GitHub (repo owners)",
        "",
        "Use the **Owners / contacts** column from the JARVIS table (§2). If empty, run scans with `--include-ownership` so `artifacts/repo-ownership.json` is produced, then regenerate this report.",
        "",
        "### 5.2 Wiz",
        "",
        "Use the Wiz UI or API with the **Issue ID** from §3 to see resource, project, and assigned owner. Escalate to the resource/project owner shown in Wiz.",
        "",
        "---",
        "",
        "## 6. Artifacts",
        "",
        f"| File | Description |",
        f"|------|-------------|",
        f"| {report_path.name} | This report (MD) |",
        f"| {report_path.stem}.docx | This report (DOCX, JARVIS convert_single_md_to_word) |",
        f"| {csv_path.name} | Full escalation CSV (JARVIS + Wiz) |",
        f"| library-escalation-{report_path.stem.replace('LIBRARY-ESCALATION-REPORT-', '', 1)}.xlsx | Escalation data (Excel) |",
        "",
        "---",
        "",
        "## 7. Regenerate",
        "",
        "Produces MD, DOCX (framework script), and Excel by default. Use `--no-docx` or `--no-excel` to skip.",
        "",
        "```bash",
        f"python3 Automation/generate_library_escalation_report.py {query}",
        "```",
        "",
    ])
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate combined JARVIS + Wiz library escalation report with correlation."
    )
    parser.add_argument("query", help="Library/package name (e.g. jackson-databind, com.fasterxml.jackson.core:jackson-databind)")
    parser.add_argument("--output-dir", type=Path, default=JARVIS_ROOT / "Shared-Outputs", help="Output directory for CSV and report")
    parser.add_argument("--no-wiz", action="store_true", help="Skip Wiz (report will have no Wiz section or correlation)")
    parser.add_argument("--no-excel", action="store_true", help="Skip Excel output (default: produce MD, DOCX, and Excel)")
    parser.add_argument("--no-docx", action="store_true", help="Skip DOCX conversion (default: produce DOCX via convert_single_md_to_word.py)")
    args = parser.parse_args()
    query = args.query.strip()
    output_dir = Path(args.output_dir).expanduser()
    if not output_dir.is_absolute():
        output_dir = (JARVIS_ROOT / output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    _load_credentials()

    csv_path = _run_escalation(query, output_dir, args.no_wiz, excel=not args.no_excel)
    if not csv_path:
        print("Escalation produced no CSV.", file=sys.stderr)
        return 1

    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    jarvis_rows = [r for r in rows if r.get("source") == "JARVIS"]
    wiz_rows = [r for r in rows if r.get("source") == "Wiz"]

    wiz_with_matched, jarvis_no_match, wiz_no_match = _correlate(jarvis_rows, wiz_rows)

    safe = re.sub(r"[^\w\-.]", "-", query.strip())
    safe = re.sub(r"-+", "-", safe).strip("-")[:40] or "query"
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    report_path = output_dir / f"LIBRARY-ESCALATION-REPORT-{safe}-{date_str}.md"
    _write_report(
        query, csv_path, report_path,
        jarvis_rows, wiz_rows,
        wiz_with_matched, jarvis_no_match, wiz_no_match,
    )
    print(f"Report (MD): {report_path}")

    # DOCX via JARVIS framework conversion script
    if not args.no_docx:
        docx_path = output_dir / f"LIBRARY-ESCALATION-REPORT-{safe}-{date_str}.docx"
        if _convert_md_to_docx(report_path, docx_path):
            print(f"Report (DOCX): {docx_path}")
        else:
            print("DOCX: skipped (convert_single_md_to_word.py failed or missing)", file=sys.stderr)

    # Excel is produced by build_library_escalation_list when not --no-excel
    if not args.no_excel:
        xlsx_path = output_dir / f"library-escalation-{safe}-{date_str}.xlsx"
        if xlsx_path.exists():
            print(f"Report (Excel): {xlsx_path}")
        else:
            print("Excel: not produced (run with Excel enabled; requires openpyxl)", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(JARVIS_ROOT / "Automation"))
    sys.exit(main())
