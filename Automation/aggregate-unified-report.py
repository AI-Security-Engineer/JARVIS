#!/usr/bin/env python3
"""
Aggregate per-repo scan manifests into a unified report.
Usage: python3 aggregate-unified-report.py --base-dir <security-scan-repos-dir> --output-dir <project-root>
"""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-dir", required=True, help="Directory containing <repo>/artifacts/scan-manifest.json")
    parser.add_argument("--output-dir", required=True, help="Directory to write unified-report.json/md")
    args = parser.parse_args()

    base_dir = Path(args.base_dir)
    out_dir = Path(args.output_dir)

    manifests = []
    for manifest_path in base_dir.rglob("scan-manifest.json"):
        try:
            m = json.loads(manifest_path.read_text())
            # Ensure repo name is present and meaningful
            dir_name = manifest_path.parent.parent.name
            if "repo" not in m or m["repo"] == "repo":
                m["repo"] = dir_name
            manifests.append(m)
        except Exception as e:
            print(f"Error reading {manifest_path}: {e}", file=sys.stderr)

    # Sort by repo name
    manifests.sort(key=lambda x: x.get("repo", ""))

    # Aggregate totals
    totals = {
        "semgrep_findings": 0,
        "trivy_vulnerabilities": 0,
        "trivy_secrets": 0,
        "trivy_misconfigurations": 0,
        "osv_vulnerabilities": 0,
    }

    for m in manifests:
        f = m.get("findings", {})
        totals["semgrep_findings"] += f.get("semgrep", 0)
        totals["trivy_vulnerabilities"] += f.get("trivy_vuln", 0)
        totals["trivy_secrets"] += f.get("trivy_secret", 0)
        totals["trivy_misconfigurations"] += f.get("trivy_misconfig", 0)
        totals["osv_vulnerabilities"] += f.get("osv_vuln", 0)

    report = {
        "workflow": "security-scan-unified",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "repos_scanned": len(manifests),
        "totals": totals,
        "repos": manifests
    }

    # Write JSON
    json_path = out_dir / "unified-report.json"
    json_path.write_text(json.dumps(report, indent=2))
    print(f"Wrote {json_path}")

    # Write Markdown
    md_path = out_dir / "unified-report.md"
    md_content = f"""# Unified Security Scan Report

**Generated:** {report['generated_at']}
**Repos Scanned:** {report['repos_scanned']}

## Totals
- **Semgrep Findings:** {totals['semgrep_findings']}
- **Trivy Vulnerabilities:** {totals['trivy_vulnerabilities']}
- **Trivy Secrets:** {totals['trivy_secrets']}
- **Trivy Misconfigurations:** {totals['trivy_misconfigurations']}

## Repository Details

| Repository | Semgrep | Trivy Vuln | Trivy Secret | Trivy Misconfig | SBOM |
|------------|:-------:|:----------:|:------------:|:---------------:|:----:|
"""
    for m in manifests:
        f = m.get("findings", {})
        tools = m.get("tools", [])
        sbom = "✅" if "trivy_sbom" in tools or "syft_sbom" in tools else "❌"
        md_content += f"| {m.get('repo')} | {f.get('semgrep', '-')} | {f.get('trivy_vuln', '-')} | {f.get('trivy_secret', '-')} | {f.get('trivy_misconfig', '-')} | {sbom} |\n"

    md_path.write_text(md_content)
    print(f"Wrote {md_path}")

if __name__ == "__main__":
    main()
