#!/usr/bin/env python3
"""
JARVIS Framework — Build rescan manifest from existing assessment folders.

Walks REPO_AUDIT_DIR (protect/repo-audit), finds all assessment folders that
contain security-scan-repos/, infers owner/repo from the scan subdir name
(e.g. dfh-digital-insight-dbk-cbs2), and optionally from scan-manifest.json.
Outputs a JSON manifest compatible with batch_assess_from_manifest.py.

Usage:
  python3 Automation/build_rescan_manifest_from_folders.py
  python3 Automation/build_rescan_manifest_from_folders.py --output Shared-Outputs/rescan-149-manifest.json
  python3 Automation/build_rescan_manifest_from_folders.py --repo-audit-dir /path/to/repo-audit
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.assessment_folder_registry import REPO_AUDIT_DIR


def infer_owner_repo_from_scan_dir(scan_subdir_name: str) -> Optional[Tuple[str, str]]:
    """Infer (owner, repo) from security-scan-repos subdir name (e.g. dfh-digital-insight-dbk-cbs2)."""
    name = scan_subdir_name.strip()
    if not name or not "-" in name:
        return None
    if name.startswith("dfh-digital-insight-"):
        return ("dfh-digital-insight", name[len("dfh-digital-insight-"):])
    parts = name.split("-", 1)
    return (parts[0], parts[1])


def infer_owner_repo_from_manifest(artifacts_dir: Path) -> Optional[Tuple[str, str]]:
    """Read scan-manifest.json and return (repo_owner, repo_name) if present."""
    manifest_path = artifacts_dir / "scan-manifest.json"
    if not manifest_path.exists():
        return None
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        owner = data.get("repo_owner")
        repo = data.get("repo_name")
        if owner and repo:
            return (owner, repo)
    except Exception:
        pass
    return None


def discover_assessment_folders(repo_audit_dir: Path) -> List[Dict[str, Any]]:
    """Return list of { repo, assessment_folder, optional branch } for batch manifest."""
    repo_audit_dir = Path(repo_audit_dir).resolve()
    if not repo_audit_dir.is_dir():
        return []

    entries: List[Dict[str, Any]] = []
    seen_repos: set = set()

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
            artifacts = subdir / "artifacts"
            if not artifacts.exists():
                continue
            # Prefer manifest for owner/repo
            pair = infer_owner_repo_from_manifest(artifacts) or infer_owner_repo_from_scan_dir(subdir.name)
            if not pair:
                continue
            owner, repo = pair
            if not owner or not repo:
                continue
            repo_spec = f"{owner}/{repo}"
            if repo_spec in seen_repos:
                continue
            seen_repos.add(repo_spec)
            entries.append({
                "repo": repo_spec,
                "assessment_folder": folder.name,
                "external_facing": False,
            })
            break  # one repo per assessment folder
        else:
            # Folder has security-scan-repos but no valid subdir with artifacts
            pass

    return entries


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build rescan manifest JSON from existing assessment folders in repo-audit."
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
        help="Output JSON path (default: Shared-Outputs/rescan-149-manifest-YYYYMMDD.json)",
    )
    args = parser.parse_args()

    repo_audit_dir = Path(args.repo_audit_dir).expanduser().resolve() if args.repo_audit_dir else REPO_AUDIT_DIR
    if not repo_audit_dir.exists():
        print(f"ERROR: Repo-audit dir does not exist: {repo_audit_dir}", file=sys.stderr)
        return 1

    entries = discover_assessment_folders(repo_audit_dir)
    manifest = {
        "generated": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source": "build_rescan_manifest_from_folders.py",
        "repo_audit_dir": str(repo_audit_dir),
        "total_repos": len(entries),
        "repos": entries,
    }

    if args.output:
        out_path = Path(args.output).expanduser().resolve()
    else:
        shared = JARVIS_ROOT / "Shared-Outputs"
        shared.mkdir(parents=True, exist_ok=True)
        date_str = datetime.now().strftime("%Y%m%d")
        out_path = shared / f"rescan-149-manifest-{date_str}.json"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote manifest with {len(entries)} repos to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
