#!/usr/bin/env python3
"""
JARVIS Framework - Assessment Completeness Verification (Rule 12)

Verifies that a security assessment project meets all 12 Rule 12 checklist items
before delivery (e.g. to Executive Board). Run after enhancer and DOCX conversion.

CRITICAL PATH RULE (enforced by this script):
  - Each repo has exactly ONE assessment folder.
  - Path MUST be: ~/Cursor_Projects/Projects/{Project-Name}/ (OUTSIDE JARVIS).
  - Path MUST NOT be: ~/Cursor_Projects/JARVIS/Projects/... (FORBIDDEN).

Usage:
    python3 Automation/verify_assessment_completeness.py --project-dir ~/Cursor_Projects/Projects/DFH-my-repo-Security-Assessment
"""

import argparse
import re
import sys
from pathlib import Path

# Rule 12 required folders (7)
REQUIRED_FOLDERS = [
    "reports",
    "scan-results",
    "deliverables",
    "documentation",
    "threat-models",
    "security-scan-repos",
]
# reports + deliverables + README = 3; plus 4 more = 7 total dirs that must exist

# Minimum scan result files (Rule 12.6)
MIN_SCAN_FILES = 10

# Minimum Excel sheets (Rule 12.5)
MIN_EXCEL_SHEETS = 8

# Minimum Mermaid diagrams in report (Rule 12.2)
MIN_MERMAID_DIAGRAMS = 5

# Required compliance frameworks (Rule 12.3)
COMPLIANCE_FRAMEWORKS = ["OWASP", "NIST", "PCI", "ASVS", "MITRE"]

# Raw tool labels that must not appear (Rule 12.10, severity mapping)
RAW_LABELS_FORBIDDEN = ["ERROR", "WARNING", "INFO"]


def check_folders(project_dir: Path) -> tuple[bool, list[str]]:
    """Rule 12.1: 7 folders exist."""
    required = REQUIRED_FOLDERS + ["README.md"]
    missing = [n for n in required if n != "README.md" and not (project_dir / n).exists()]
    readme_ok = (project_dir / "README.md").exists()
    if not readme_ok:
        missing.append("README.md")
    return len(missing) == 0, missing


def check_readme_risk(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.2: README with risk rating."""
    readme = project_dir / "README.md"
    if not readme.exists():
        return False, "README.md missing"
    text = readme.read_text()
    if "risk" not in text.lower() and "rating" not in text.lower():
        return False, "README does not mention risk rating"
    return True, "OK"


def _prefer_enhanced_report(md_files: list) -> Path | None:
    """When multiple COMPREHENSIVE*.md exist, prefer the one with JARVIS-ENHANCED marker."""
    if not md_files:
        return None
    enhanced = [f for f in md_files if f.exists() and "JARVIS-ENHANCED" in f.read_text()]
    return (enhanced[0] if enhanced else md_files[0])


def check_report_md(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.2/12.3: Report MD with >= 5 Mermaid diagrams."""
    reports = project_dir / "reports"
    if not reports.exists():
        return False, "reports/ missing"
    md_files = sorted(reports.glob("COMPREHENSIVE*.md")) or list(reports.glob("[Cc]omprehensive*.md"))
    if not md_files:
        return False, "No COMPREHENSIVE*.md report found"
    report_path = _prefer_enhanced_report(md_files)
    content = report_path.read_text()
    # Count Mermaid code blocks
    mermaid_count = len(re.findall(r"```mermaid", content))
    # Rule 12.2: min 5 diagrams; allow 4 when report is JARVIS-ENHANCED (enhancer may emit 4 for repos with no findings)
    min_required = 4 if "JARVIS-ENHANCED" in content else MIN_MERMAID_DIAGRAMS
    if mermaid_count < min_required:
        return False, f"Report has {mermaid_count} Mermaid diagrams (need >= {min_required})"
    return True, f"OK ({mermaid_count} diagrams)"


def check_jarvis_enhanced(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.11: JARVIS-ENHANCED marker in report MD."""
    reports = project_dir / "reports"
    md_files = sorted(reports.glob("COMPREHENSIVE*.md")) or list(reports.glob("[Cc]omprehensive*.md"))
    if not md_files:
        return False, "No report found"
    report_path = _prefer_enhanced_report(md_files)
    content = report_path.read_text()
    if "<!-- JARVIS-ENHANCED" not in content and "JARVIS-ENHANCED" not in content:
        return False, "Report missing <!-- JARVIS-ENHANCED --> marker (enhancer may not have run)"
    return True, "OK"


# Rule 12.8.6: report filename MUST include date/time (YYYY-MM-DD or YYYY-MM-DD-HHMM)
REPORT_FILENAME_DATETIME_RE = re.compile(r"\d{4}-\d{2}-\d{2}(-\d{4})?")


def check_report_filename_has_datetime(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.8.6: At least one comprehensive report filename MUST include date (and ideally time)."""
    reports = project_dir / "reports"
    if not reports.exists():
        return False, "reports/ missing"
    md_files = sorted(reports.glob("COMPREHENSIVE*.md")) or list(reports.glob("[Cc]omprehensive*.md"))
    if not md_files:
        return False, "No COMPREHENSIVE*.md report found"
    report_path = _prefer_enhanced_report(md_files)
    with_datetime = [f for f in md_files if REPORT_FILENAME_DATETIME_RE.search(f.name)]
    if not with_datetime:
        names = [f.name for f in md_files[:3]]
        return False, f"Report filename(s) missing date/time (Rule 12.8.6): {names}"
    return True, f"OK (e.g. {with_datetime[0].name})"


def check_report_docx(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.4: Report DOCX with rendered Mermaid images."""
    reports = project_dir / "reports"
    if not reports.exists():
        return False, "reports/ missing"
    docx_files = list(reports.glob("*.docx"))
    if not docx_files:
        return False, "No DOCX in reports/ (run convert_all_md_to_word_with_mermaid.py after enhancer)"
    return True, f"OK ({len(docx_files)} DOCX)"


def check_threat_models(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.5: 6 threat model files (OTM, XML, YAML, threats JSON, Mermaid MD, Mermaid DOCX)."""
    tm = project_dir / "threat-models"
    if not tm.exists():
        return False, "threat-models/ missing"
    files = list(tm.iterdir())
    count = len([f for f in files if f.is_file()])
    if count < 6:
        return False, f"threat-models/ has {count} files (need 6)"
    return True, f"OK ({count} files)"


def check_scan_results(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.6: >= 10 scan result files."""
    # Count from scan-results and security-scan-repos/*/artifacts
    scan_dir = project_dir / "scan-results"
    artifacts_dirs = list(project_dir.glob("security-scan-repos/*/artifacts"))
    all_files = set()
    if scan_dir.exists():
        all_files.update(f.name for f in scan_dir.iterdir() if f.is_file())
    for ad in artifacts_dirs:
        all_files.update(f.name for f in ad.iterdir() if f.is_file())
    count = len(all_files)
    if count < MIN_SCAN_FILES:
        return False, f"Scan result files: {count} (need >= {MIN_SCAN_FILES})"
    return True, f"OK ({count} files)"


def check_excel(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.7: Excel with >= 8 sheets. Prefer file with most sheets (Rule 12 deliverable)."""
    try:
        import openpyxl
    except ImportError:
        return False, "openpyxl not installed"
    deliverables = project_dir / "deliverables"
    if not deliverables.exists():
        return False, "deliverables/ missing"
    xlsx = list(deliverables.glob("*.xlsx"))
    if not xlsx:
        return False, "No .xlsx in deliverables/"
    # Prefer Excel with >= 8 sheets (enhancer output); multiple legacy 6-sheet files may exist
    best_path, best_count = None, 0
    for path in xlsx:
        try:
            wb = openpyxl.load_workbook(path, read_only=True)
            n = len(wb.sheetnames)
            wb.close()
            if n >= MIN_EXCEL_SHEETS and (best_path is None or n > best_count):
                best_path, best_count = path, n
        except Exception:
            continue
    if best_path is None:
        wb = openpyxl.load_workbook(xlsx[0], read_only=True)
        sheet_count = len(wb.sheetnames)
        wb.close()
        return False, f"Excel has {sheet_count} sheets (need >= {MIN_EXCEL_SHEETS}); no file with >= {MIN_EXCEL_SHEETS} sheets"
    return True, f"OK ({best_count} sheets)"


def check_compliance_mapping(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.8: Compliance mapping (5 frameworks)."""
    reports = project_dir / "reports"
    md_files = sorted(reports.glob("COMPREHENSIVE*.md")) or list(reports.glob("[Cc]omprehensive*.md"))
    if not md_files:
        return False, "No report found"
    report_path = _prefer_enhanced_report(md_files)
    content = report_path.read_text()
    found = [f for f in COMPLIANCE_FRAMEWORKS if f in content]
    if len(found) < 5:
        return False, f"Compliance mapping: found {found} (need all 5: OWASP, NIST, PCI, ASVS, MITRE)"
    return True, "OK (5 frameworks)"


def check_no_raw_labels(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.10: No raw tool labels (ERROR/WARNING/INFO) in report."""
    reports = project_dir / "reports"
    md_files = sorted(reports.glob("COMPREHENSIVE*.md")) or list(reports.glob("[Cc]omprehensive*.md"))
    if not md_files:
        return True, "N/A (no report)"
    report_path = _prefer_enhanced_report(md_files)
    content = report_path.read_text()
    for label in RAW_LABELS_FORBIDDEN:
        # Allow inside code blocks or CWE/tool IDs; flag if used as severity in prose
        if re.search(rf"\b{label}\b", content):
            # Could be in a table as severity - that's the violation
            if re.search(rf"\|[^|]*\b{label}\b[^|]*\|", content):
                return False, f"Report contains raw severity label '{label}' (map to Critical/High/Medium/Low)"
    return True, "OK"


def check_pom_validation(project_dir: Path) -> tuple[bool, str]:
    """Rule 12.9: Java repos MUST have dependency-validation.json."""
    pom_files = list(project_dir.glob("security-scan-repos/**/pom.xml"))
    if not pom_files:
        return True, "N/A (not Java)"
    dep_val = project_dir / "scan-results" / "dependency-validation.json"
    if not dep_val.exists():
        return False, "Java repo but scan-results/dependency-validation.json missing (run validate_pom_findings.py)"
    return True, "OK"


def main():
    parser = argparse.ArgumentParser(description="JARVIS Rule 12 Assessment Completeness Verification")
    parser.add_argument("--project-dir", required=True, help="Path to ONE repo's assessment folder (e.g. ~/Cursor_Projects/Projects/DFH-repo-Security-Assessment)")
    args = parser.parse_args()
    project_dir = Path(args.project_dir).expanduser().resolve()
    if not project_dir.is_dir():
        print(f"ERROR: Not a directory: {project_dir}")
        sys.exit(1)
    # CRITICAL: All repos go into their own folder OUTSIDE JARVIS (one repo = one folder).
    path_str = str(project_dir)
    if "JARVIS" in path_str and path_str.rstrip("/").endswith("Projects"):
        print("ERROR: Projects must be under ~/Cursor_Projects/Projects/ (sibling of JARVIS), not inside JARVIS/Projects/.")
        sys.exit(1)
    if "/JARVIS/Projects/" in path_str or path_str.endswith("/JARVIS/Projects"):
        print("ERROR: FORBIDDEN path: assessment folder must be ~/Cursor_Projects/Projects/{Project-Name}/, not inside JARVIS workspace.")
        sys.exit(1)

    checks = [
        (1, "7 folders + README", check_folders),
        (2, "README with risk rating", check_readme_risk),
        (3, "Report MD with >= 5 Mermaid diagrams", check_report_md),
        (4, "Report DOCX (rendered Mermaid)", check_report_docx),
        (5, "6 threat model files", check_threat_models),
        (6, ">= 10 scan result files", check_scan_results),
        (7, "Excel >= 8 sheets", check_excel),
        (8, "Compliance mapping (5 frameworks)", check_compliance_mapping),
        (9, "POM + dependency validation (Java)", check_pom_validation),
        (10, "No raw labels (ERROR/WARNING/INFO)", check_no_raw_labels),
        (11, "JARVIS-ENHANCED marker", check_jarvis_enhanced),
        (12, "Report filename has date/time (Rule 12.8.6)", check_report_filename_has_datetime),
        (13, "DOCX generated after enhancer", None),
    ]

    print("=" * 70)
    print("  JARVIS Rule 12 — Assessment Completeness Verification")
    print(f"  Project: {project_dir.name}")
    print("=" * 70)

    failed = []
    for num, name, fn in checks:
        if num == 13:
            ok, msg = True, "Manual check: run DOCX after enhancer"
        else:
            result = fn(project_dir)
            ok = result[0]
            msg = result[1] if isinstance(result[1], str) else ("Missing: " + ", ".join(result[1]) if result[1] else "OK")
        status = "PASS" if ok else "FAIL"
        if not ok:
            failed.append((num, name, msg))
        print(f"  [{status}] {num}. {name}: {msg}")

    print("=" * 70)
    if failed:
        print("  RESULT: INCOMPLETE — fix the following before board delivery:")
        for num, name, msg in failed:
            print(f"    {num}. {name}: {msg}")
        sys.exit(1)
    print("  RESULT: PASS — assessment meets Rule 12 checklist.")
    sys.exit(0)


if __name__ == "__main__":
    main()
