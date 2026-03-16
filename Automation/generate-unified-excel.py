#!/usr/bin/env python3
"""
Generate M365 Excel report from unified-report.json.
"""
import argparse
import json
from pathlib import Path
import pandas as pd

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", required=True, help="Path to unified-report.json")
    parser.add_argument("--output", required=True, help="Path to output .xlsx")
    args = parser.parse_args()

    data = json.loads(Path(args.json).read_text())
    repos = data.get("repos", [])

    rows = []
    for r in repos:
        f = r.get("findings", {})
        tools = r.get("tools", [])
        rows.append({
            "Repository": r.get("repo"),
            "Semgrep Findings": f.get("semgrep", 0),
            "Trivy Vulnerabilities": f.get("trivy_vuln", 0),
            "Trivy Secrets": f.get("trivy_secret", 0),
            "Trivy Misconfigurations": f.get("trivy_misconfig", 0),
            "OSV Vulnerabilities": f.get("osv_vuln", 0),
            "SBOM Generated": "Yes" if "trivy_sbom" in tools or "syft_sbom" in tools else "No",
            "Scanned At": r.get("scanned_at"),
            "Artifacts Dir": r.get("artifacts_dir")
        })

    df = pd.DataFrame(rows)

    # Reorder columns
    cols = ["Repository", "Semgrep Findings", "Trivy Vulnerabilities", "Trivy Secrets", "Trivy Misconfigurations", "OSV Vulnerabilities", "SBOM Generated", "Scanned At", "Artifacts Dir"]
    df = df[cols]

    # Write to Excel
    try:
        df.to_excel(args.output, index=False, sheet_name="Security Scan Summary")
        print(f"Wrote {args.output}")
    except ImportError:
        print("pandas/openpyxl not installed, writing CSV instead")
        csv_path = args.output.replace(".xlsx", ".csv")
        df.to_csv(csv_path, index=False)
        print(f"Wrote {csv_path}")

if __name__ == "__main__":
    main()
