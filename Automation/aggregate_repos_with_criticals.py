#!/usr/bin/env python3
"""
JARVIS Framework — Aggregate repos with critical findings for CAB report.

Walks REPO_AUDIT_DIR, reads security-scan-repos/*/artifacts/scan-manifest.json
from each assessment folder, computes total_critical = semgrep_critical + trivy_critical,
and outputs a JSON list of repos with at least one critical finding, including
paths to deliverables/critical-findings-contacts.csv.

Usage:
  python3 Automation/aggregate_repos_with_criticals.py
  python3 Automation/aggregate_repos_with_criticals.py --output Shared-Outputs/cab-critical-repos.json
  python3 Automation/aggregate_repos_with_criticals.py --repo-audit-dir /path/to/repo-audit
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.assessment_folder_registry import REPO_AUDIT_DIR


def aggregate_repos_with_criticals(repo_audit_dir: Path) -> List[Dict[str, Any]]:
    """Return list of { repo, assessment_folder, total_critical, contacts_csv, contacts_md }."""
    repo_audit_dir = Path(repo_audit_dir).resolve()
    if not repo_audit_dir.is_dir():
        return []

    results: List[Dict[str, Any]] = []

    for folder in sorted(repo_audit_dir.iterdir()):
        if not folder.is_dir():
            continue
        if "Security-Assessment" not in folder.name:
            continue
        scan_repos = folder / "security-scan-repos"
        if not scan_repos.is_dir():
            continue

        for subdir in scan_repos.iterdir():
            if not subdir.is_dir():
                continue
            artifacts_dir = subdir / "artifacts"
            manifest_path = artifacts_dir / "scan-manifest.json"
            if not manifest_path.exists():
                continue
            try:
                data = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception:
                continue
            findings = data.get("findings") or {}
            semgrep_c = findings.get("semgrep_critical", 0) or 0
            trivy_c = findings.get("trivy_critical", 0) or 0
            total_critical = semgrep_c + trivy_c
            if total_critical <= 0:
                continue
            owner = data.get("repo_owner") or ""
            repo_name = data.get("repo_name") or ""
            if not owner or not repo_name:
                # Fallback from subdir name
                name = subdir.name
                if name.startswith("dfh-digital-insight-"):
                    owner, repo_name = "dfh-digital-insight", name[len("dfh-digital-insight-"):]
                elif "-" in name:
                    owner, repo_name = name.split("-", 1)
            repo_spec = f"{owner}/{repo_name}" if owner and repo_name else subdir.name
            deliverables = folder / "deliverables"
            contacts_csv = deliverables / "critical-findings-contacts.csv"
            contacts_md = deliverables / "critical-findings-contacts.md"
            results.append({
                "repo": repo_spec,
                "assessment_folder": folder.name,
                "total_critical": total_critical,
                "semgrep_critical": semgrep_c,
                "trivy_critical": trivy_c,
                "contacts_csv": str(contacts_csv) if contacts_csv.exists() else None,
                "contacts_md": str(contacts_md) if contacts_md.exists() else None,
            })
            break
        else:
            pass

    return results


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate repos with critical findings for CAB report."
    )
    parser.add_argument(
        "--repo-audit-dir",
        type=str,
        default=None,
        help=f"Repo-audit directory (default: {REPO_AUDIT_DIR})",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output JSON path (default: Shared-Outputs/cab-critical-repos-YYYYMMDD.json)",
    )
    args = parser.parse_args()

    repo_audit_dir = Path(args.repo_audit_dir).expanduser().resolve() if args.repo_audit_dir else REPO_AUDIT_DIR
    if not repo_audit_dir.exists():
        print(f"ERROR: Repo-audit dir does not exist: {repo_audit_dir}", file=sys.stderr)
        return 1

    entries = aggregate_repos_with_criticals(repo_audit_dir)
    out_obj = {
        "generated": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source": "aggregate_repos_with_criticals.py",
        "repo_audit_dir": str(repo_audit_dir),
        "repos_with_criticals_count": len(entries),
        "repos_with_criticals": entries,
    }

    if args.output:
        out_path = Path(args.output).expanduser().resolve()
    else:
        shared = JARVIS_ROOT / "Shared-Outputs"
        shared.mkdir(parents=True, exist_ok=True)
        date_str = datetime.now().strftime("%Y%m%d")
        out_path = shared / f"cab-critical-repos-{date_str}.json"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out_obj, indent=2), encoding="utf-8")
    print(f"Found {len(entries)} repos with critical findings. Wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
