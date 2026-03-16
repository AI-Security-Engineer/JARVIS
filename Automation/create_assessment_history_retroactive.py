#!/usr/bin/env python3
"""
Create assessment history files retroactively for repositories that were scanned
without the --project-folder flag.
"""

import json
from pathlib import Path
from datetime import datetime

# Projects directory
PROJECTS_DIR = Path.home() / "Cursor_Projects" / "Projects"

# Repositories to process
REPOS = [
    "DFH-dbk-ts-pipeline-batch-importer-Security-Assessment",
    "DFH-dbk-account-preferences-deploy-resources-nonprod-Security-Assessment",
    "DBK-cbs2-Security-Assessment",
    "DFH-Instant-Payments-Security-Assessment",
]

def create_history_from_scans(project_folder: Path):
    """Create assessment history from existing scan data."""

    # Find scan artifacts
    scan_repos_dir = project_folder / "security-scan-repos"
    if not scan_repos_dir.exists():
        print("  ⚠️  No scan data found")
        return False

    # Find scan manifest
    manifests = list(scan_repos_dir.rglob("scan-manifest.json"))
    if not manifests:
        print("  ⚠️  No scan manifest found")
        return False

    manifest_path = manifests[0]
    with open(manifest_path, "r") as f:
        manifest = json.load(f)

    scan_timestamp = manifest.get("generated_at", datetime.utcnow().isoformat() + "Z")
    findings = manifest.get("findings", {})

    # Calculate total findings
    total_findings = sum([
        findings.get("semgrep", 0),
        findings.get("trivy_vuln", 0),
        findings.get("trivy_secret", 0),
        findings.get("trivy_misconfig", 0)
    ])

    # Create findings summary (rough severity mapping)
    findings_summary = {
        "critical": findings.get("trivy_secret", 0),  # Secrets are critical
        "high": findings.get("semgrep", 0),  # SAST findings are high
        "medium": findings.get("trivy_misconfig", 0),  # Misconfigs are medium
        "low": findings.get("trivy_vuln", 0),  # Vulns without severity are low
        "total": total_findings
    }

    # Create assessment history
    history = {
        "project": project_folder.name,
        "created": scan_timestamp,
        "last_updated": datetime.utcnow().isoformat() + "Z",
        "total_assessments": 1,
        "assessments": [
            {
                "timestamp": scan_timestamp,
                "readable_time": datetime.fromisoformat(scan_timestamp.replace("Z", "")).strftime("%Y-%m-%d %H:%M:%S UTC"),
                "type": "security_scan",
                "findings": findings_summary,
                "metadata": {
                    "scan_manifest": str(manifest_path.relative_to(project_folder)),
                    "tools_ran": manifest.get("tools_ran", {}),
                    "retroactively_created": True
                }
            }
        ]
    }

    # Save history file
    history_file = project_folder / "assessment-history.json"
    with open(history_file, "w") as f:
        json.dump(history, f, indent=2)

    print(f"  ✅ Created assessment history: {findings_summary['total']} total findings")
    return True

def main():
    print("Creating assessment history files retroactively...")
    print("=" * 70)

    created = 0
    for repo_folder in REPOS:
        project_path = PROJECTS_DIR / repo_folder

        if not project_path.exists():
            print(f"\n❌ {repo_folder}")
            print("  Folder not found")
            continue

        # Check if history already exists
        history_file = project_path / "assessment-history.json"
        if history_file.exists():
            print(f"\n✓ {repo_folder}")
            print("  Assessment history already exists")
            continue

        print(f"\n📁 {repo_folder}")
        if create_history_from_scans(project_path):
            created += 1

    print("\n" + "=" * 70)
    print(f"✅ Created {created}/{len(REPOS)} assessment history files")

if __name__ == "__main__":
    main()
