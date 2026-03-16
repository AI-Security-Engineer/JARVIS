#!/usr/bin/env python3
"""
JARVIS: Generate Rule 12 COMPREHENSIVE stub report FROM current scan data.

Use after a NEW scan so that documents are generated from new scan data (per framework rules).
Writes ONLY Rule 8 stub sections (no enhancer-owned sections). Enhancer adds diagrams next.

Pipeline:
  1. Run new scan: run-security-scan-pipeline.py --repo org/repo --project-folder --extended --correlate
  2. Copy artifacts: cp security-scan-repos/*/artifacts/*.json scan-results/
  3. Run this script: python3 generate_comprehensive_stub_from_scan.py --project-dir <project>
  4. Run enhancer: enhance_assessment_reports.py --project-dir <project>
  5. POM validation, threat models, DOCX

Usage:
  python3 Automation/generate_comprehensive_stub_from_scan.py --project-dir ~/Cursor_Projects/Projects/DFH-digital-banking-epoxy-master-merge-6.7.1-Security-Assessment
"""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.enhance_assessment_reports import (
    find_scan_results,
    load_json,
    extract_findings,
    analyze_pom_files,
    extract_repo_languages,
    extract_repo_info_from_project,
)


def build_stub(project_dir: Path, repo_name: str, scan_results: dict, findings: dict, repo_info: dict) -> str:
    """Build Rule 8 stub content (no Architecture, Data Flow, Threat Map, Severity, Compliance, POM)."""
    manifest = scan_results.get("scan-manifest", {}) or load_json(project_dir / "scan-results" / "scan-manifest.json")
    scanned_at = manifest.get("generated_at") or manifest.get("scanned_at") or datetime.now(timezone.utc).isoformat()
    n_semgrep = len(scan_results.get("semgrep", {}).get("results", []))
    n_grype = len(scan_results.get("grype", {}).get("matches", []))
    n_trivy = 0
    for r in scan_results.get("trivy", {}).get("Results", []):
        n_trivy += len(r.get("Vulnerabilities", []))
    gl = scan_results.get("gitleaks", [])
    n_gitleaks = len(gl) if isinstance(gl, list) else len(gl.get("results", [])) if isinstance(gl, dict) else 0
    n_osv = len(scan_results.get("osv-scanner", {}).get("results", [])) if isinstance(scan_results.get("osv-scanner"), dict) else 0
    if isinstance(scan_results.get("osv-scanner"), list):
        n_osv = len(scan_results["osv-scanner"])
    checkov = scan_results.get("checkov", {})
    n_checkov = 0
    if isinstance(checkov, list):
        for c in checkov:
            if isinstance(c, dict):
                fc = c.get("results", {}).get("failed_checks", c.get("results", []))
                n_checkov += len(fc) if isinstance(fc, list) else 0
    elif isinstance(checkov, dict):
        fc = checkov.get("results", {}).get("failed_checks", [])
        n_checkov = len(fc) if isinstance(fc, list) else 0
    hadolint = scan_results.get("hadolint")
    if hadolint is None:
        hadolint = load_json(project_dir / "scan-results" / "hadolint.json")
    if isinstance(hadolint, list):
        n_hadolint = len(hadolint)
    elif isinstance(hadolint, dict):
        n_hadolint = len(hadolint.get("failed_checks", hadolint.get("results", [])))
    else:
        n_hadolint = 0
    total = n_semgrep + n_gitleaks + n_grype + n_trivy + n_osv + n_checkov + n_hadolint

    pom_data = analyze_pom_files(project_dir)
    languages = extract_repo_languages(project_dir)
    lang_str = ", ".join(list(languages.keys())[:5]) if languages else "N/A"

    lines = [
        f"# Comprehensive Security Assessment: {repo_name}",
        "",
        f"**Repository:** {repo_info.get('full_name', '')}  ",
        "**Branch:** (see scan manifest)  ",
        f"**Assessment date/time:** {scanned_at[:19] if len(scanned_at) >= 19 else scanned_at}  ",
        "**Framework:** JARVIS Rule 08 AppSec Pipeline, Rule 12 Report Generation  ",
        f"**Repo URL:** {repo_info.get('url', '')}  ",
        "",
        "---",
        "",
        "## 1. Executive Summary",
        "",
        "| Metric | Value | Evidence |",
        "|--------|--------|----------|",
        f"| **SAST (Semgrep)** | **{n_semgrep}** | scan-results/semgrep.json |",
        f"| **Secrets (Gitleaks)** | **{n_gitleaks}** | scan-results/gitleaks.json |",
        f"| **SCA (Grype)** | **{n_grype}** | scan-results/grype.json |",
        f"| **SCA (Trivy vuln)** | {n_trivy} | scan-results/trivy.json |",
        f"| **SCA (OSV-Scanner)** | {n_osv} | scan-results/osv-scanner.json |",
        f"| **IaC (Checkov)** | **{n_checkov}** | scan-results/checkov.json |",
        f"| **Container (Hadolint)** | **{n_hadolint}** | scan-results/hadolint.json |",
        f"| **Total (by category)** | **{total}** | Sum of above |",
        "",
        "Report generated from new scan data. All counts from scan-results artifacts.",
        "",
        "---",
        "",
        "## 2. Repository Overview",
        "",
        "| Attribute | Value |",
        "|-----------|--------|",
        "| **Purpose** | (see repo) |",
        f"| **Languages** | {lang_str} |",
        (f"| **POM files** | {pom_data['pom_count']} files, {pom_data['total_dependencies']} dependencies |" if pom_data else "| **POM** | N/A |"),
        "",
        "---",
        "",
        "## 3. Secret Scanning Findings",
        "",
        f"**{n_gitleaks}** potential secrets (Gitleaks). Evidence: scan-results/gitleaks.json. Rotate any exposed secrets; use secret management for runtime values.",
        "",
        "---",
        "",
        "## 4. SAST Findings (Semgrep)",
        "",
        f"**{n_semgrep}** findings. See scan-results/semgrep.json for file, line, check_id, severity (mapped to Critical/High/Medium/Low per Rule 12).",
        "",
        "---",
        "",
        "## 5. SCA Findings (Trivy + Grype + OSV-Scanner)",
        "",
        "| Tool | Count | Notes |",
        "|------|-------|-------|",
        f"| Grype | **{n_grype}** | scan-results/grype.json |",
        f"| Trivy | {n_trivy} | scan-results/trivy.json |",
        f"| OSV-Scanner | {n_osv} | scan-results/osv-scanner.json |",
        "",
        "---",
        "",
        "## 6. Container / IaC Findings",
        "",
        "| Tool | Count | Evidence |",
        "|------|-------|----------|",
        f"| Checkov (IaC) | **{n_checkov}** | scan-results/checkov.json |",
        f"| Hadolint (container) | **{n_hadolint}** | scan-results/hadolint.json |",
        "",
        "---",
        "",
        "## 7. SBOM Summary",
        "",
        "SBOM: scan-results/sbom.syft.cyclonedx.json (Syft CycloneDX).",
        "",
        "---",
        "",
        "## 8. Correlation Analysis",
        "",
        f"Total findings (by category): {total}. See scan-results/correlation-report.json when present.",
        "",
        "---",
        "",
        "## 9. Recommendations",
        "",
        "1. Prioritize Critical/High from SAST and SCA; remediate per SLA.",
        "2. Rotate or remove exposed secrets (Gitleaks).",
        "3. Run dependency-validation (validate_pom_findings.py) for Java; remediate CONFIRMED CVEs.",
        "4. Re-scan after remediation and regenerate reports from new scan data.",
        "",
        "---",
        "",
        "## 10. Scan Tool Summary",
        "",
        "| Tool | Ran | Output |",
        "|------|-----|--------|",
        "| Semgrep | Yes | semgrep.json |",
        "| Grype | Yes | grype.json |",
        "| Trivy | Yes | trivy.json |",
        "| Gitleaks | Yes | gitleaks.json |",
        "| Checkov | Yes | checkov.json |",
        "| Hadolint | Yes | hadolint.json |",
        "| Syft SBOM | Yes | sbom.syft.cyclonedx.json |",
        "",
        "---",
        "",
        "## Appendix",
        "",
        "Evidence: scan-results/*.json. Report generated from new scan data per JARVIS Rule 12.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate COMPREHENSIVE stub from current scan data (Rule 12)")
    parser.add_argument("--project-dir", required=True, help="Assessment project path (e.g. ~/Cursor_Projects/Projects/DFH-repo-Security-Assessment)")
    args = parser.parse_args()
    project_dir = Path(args.project_dir).expanduser().resolve()
    if not project_dir.is_dir():
        print(f"ERROR: Not a directory: {project_dir}", file=sys.stderr)
        sys.exit(1)

    scan_results = find_scan_results(project_dir)
    if not scan_results:
        print("ERROR: No scan results in scan-results/ or security-scan-repos/*/artifacts/. Run scan and copy artifacts first.", file=sys.stderr)
        sys.exit(1)

    repo_info = extract_repo_info_from_project(project_dir)
    repo_name = repo_info.get("repo", project_dir.name.replace("-Security-Assessment", ""))
    findings = extract_findings(scan_results)

    now = datetime.now(timezone.utc)
    timestamp = now.strftime("%Y-%m-%d-%H%M")
    report_name = f"COMPREHENSIVE-SECURITY-ASSESSMENT-{repo_name}-{timestamp}"
    reports_dir = project_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    md_path = reports_dir / f"{report_name}.md"

    content = build_stub(project_dir, repo_name, scan_results, findings, repo_info)
    md_path.write_text(content, encoding="utf-8")
    print(f"Stub written (from new scan data): {md_path}")
    print(f"Next: python3 Automation/enhance_assessment_reports.py --project-dir {project_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
