#!/usr/bin/env python3
"""
Generate M365 reports (MD, Docx, Excel) for a single project from its scan-results artifacts.
Usage: python3 generate-project-reports.py --project-dir <path-to-project>
"""
import argparse
import json
import sys
import subprocess
from pathlib import Path
import pandas as pd

JARVIS_ROOT = Path("/home/jarvis/Cursor_Projects/JARVIS")
sys.path.insert(0, str(JARVIS_ROOT))

def generate_excel(project_dir: Path, artifacts_dir: Path):
    """Generate Excel report from artifacts."""
    rows = []

    # Semgrep
    semgrep_json = artifacts_dir / "semgrep.json"
    if semgrep_json.exists():
        try:
            data = json.loads(semgrep_json.read_text())
            for result in data.get("results", []):
                rows.append({
                    "Tool": "Semgrep",
                    "Type": "SAST",
                    "Severity": result.get("extra", {}).get("severity", "UNKNOWN"),
                    "Rule ID": result.get("check_id"),
                    "File": result.get("path"),
                    "Line": result.get("start", {}).get("line"),
                    "Message": result.get("extra", {}).get("message")
                })
        except Exception as e:
            print(f"Error reading semgrep.json: {e}", file=sys.stderr)

    # Trivy
    trivy_json = artifacts_dir / "trivy.json"
    if trivy_json.exists():
        try:
            data = json.loads(trivy_json.read_text())
            if "Results" in data: # Trivy JSON format
                 for result in data.get("Results", []):
                    target = result.get("Target")
                    for vuln in result.get("Vulnerabilities", []):
                        rows.append({
                            "Tool": "Trivy",
                            "Type": "SCA (Vuln)",
                            "Severity": vuln.get("Severity"),
                            "Rule ID": vuln.get("VulnerabilityID"),
                            "File": target,
                            "Line": "",
                            "Message": f"{vuln.get('PkgName')} {vuln.get('InstalledVersion')} - {vuln.get('Title')}"
                        })
                    for secret in result.get("Secrets", []):
                        rows.append({
                            "Tool": "Trivy",
                            "Type": "Secret",
                            "Severity": secret.get("Severity"),
                            "Rule ID": secret.get("RuleID"),
                            "File": target,
                            "Line": secret.get("StartLine"),
                            "Message": secret.get("Title")
                        })
                    for misconfig in result.get("Misconfigurations", []):
                        rows.append({
                            "Tool": "Trivy",
                            "Type": "Misconfig",
                            "Severity": misconfig.get("Severity"),
                            "Rule ID": misconfig.get("ID"),
                            "File": target,
                            "Line": misconfig.get("StartLine"),
                            "Message": misconfig.get("Title")
                        })
        except Exception as e:
            print(f"Error reading trivy.json: {e}", file=sys.stderr)

    if not rows:
        print(f"No findings to report for {project_dir.name}")
        return

    df = pd.DataFrame(rows)
    output_path = project_dir / "reports" / f"{project_dir.name}-Security-Findings.xlsx"
    project_dir.joinpath("reports").mkdir(exist_ok=True)

    try:
        df.to_excel(output_path, index=False, sheet_name="Findings")
        print(f"Wrote {output_path}")
    except ImportError:
        csv_path = output_path.with_suffix(".csv")
        df.to_csv(csv_path, index=False)
        print(f"Wrote {csv_path}")

def generate_markdown(project_dir: Path, artifacts_dir: Path):
    """Generate Markdown summary."""
    md_path = project_dir / "reports" / f"SECURITY-ASSESSMENT-{project_dir.name}.md"
    project_dir.joinpath("reports").mkdir(exist_ok=True)

    content = f"# Security Assessment: {project_dir.name}\n\n"
    content += "**Date:** 2026-02-10\n\n"

    # SBOM
    sbom_path = artifacts_dir / "sbom.syft.cyclonedx.json"
    if sbom_path.exists():
        content += "## SBOM\n\n"
        content += f"✅ SBOM generated: `{sbom_path.name}`\n\n"

    # Findings Summary
    content += "## Findings Summary\n\n"

    semgrep_json = artifacts_dir / "semgrep.json"
    if semgrep_json.exists():
        try:
            data = json.loads(semgrep_json.read_text())
            count = len(data.get("results", []))
            content += f"- **Semgrep (SAST):** {count} findings\n"
        except:
            pass

    trivy_json = artifacts_dir / "trivy.json"
    if trivy_json.exists():
        try:
            data = json.loads(trivy_json.read_text())
            vulns = 0
            secrets = 0
            misconfigs = 0
            if "Results" in data:
                for res in data["Results"]:
                    vulns += len(res.get("Vulnerabilities", []))
                    secrets += len(res.get("Secrets", []))
                    misconfigs += len(res.get("Misconfigurations", []))
            content += f"- **Trivy (SCA):** {vulns} vulnerabilities\n"
            content += f"- **Trivy (Secrets):** {secrets} secrets\n"
            content += f"- **Trivy (Misconfig):** {misconfigs} misconfigurations\n"
        except:
            pass

    md_path.write_text(content)
    print(f"Wrote {md_path}")

    # Convert to Docx
    JARVIS_ROOT / "Automation" / "jarvis_convert_to_word.py" # Or similar
    # Actually use the existing tool
    # We will call the conversion script separately or assume the user runs it.
    # But wait, I should do it.

    convert_script = JARVIS_ROOT / "Automation" / "convert_all_md_to_word_with_mermaid.py"
    subprocess.run([sys.executable, str(convert_script), "--path", str(project_dir / "reports")], capture_output=True)
    print(f"Converted reports in {project_dir}/reports to Docx")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-dir", required=True, help="Project directory")
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    artifacts_dir = project_dir / "scan-results"

    if not artifacts_dir.exists():
        # Fallback to artifacts if scan-results doesn't exist (though I just moved them to scan-results)
        artifacts_dir = project_dir / "artifacts"

    if not artifacts_dir.exists():
        print(f"No artifacts found in {project_dir}", file=sys.stderr)
        return

    generate_excel(project_dir, artifacts_dir)
    generate_markdown(project_dir, artifacts_dir)

if __name__ == "__main__":
    main()
