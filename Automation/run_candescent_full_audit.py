#!/usr/bin/env python3
"""
JARVIS: Run personal-content audit on all Candescent work repos from manifest.

1. Load Shared-Outputs/audits/candescent-repos-manifest.json (create via list_candescent_github_repos.py).
2. For each repo: clone to a temp dir (or use --clone-dir with existing clones), run audit, collect report.
3. Write aggregated Shared-Outputs/audits/candescent-full-audit-YYYYMMDD.json and .md.

Usage:
  python3 Automation/list_candescent_github_repos.py   # create manifest
  python3 Automation/run_candescent_full_audit.py [--manifest path] [--clone-dir path]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def load_manifest(manifest_path: Path) -> list[dict]:
    with open(manifest_path) as f:
        data = json.load(f)
    return data.get("repos", [])


def main() -> int:
    p = argparse.ArgumentParser(description="Audit all Candescent work repos for personal content.")
    p.add_argument("--manifest", "-m", type=Path,
                   default=JARVIS_ROOT / "Shared-Outputs" / "audits" / "candescent-repos-manifest.json",
                   help="Path to candescent-repos-manifest.json")
    p.add_argument("--clone-dir", type=Path, default=None,
                   help="Dir containing existing clones (repo dirs named org-repo). If not set, clone to temp.")
    p.add_argument("--skip-clone", action="store_true",
                   help="Only audit repos that already exist under --clone-dir (no clone).")
    args = p.parse_args()

    if not args.manifest.exists():
        print(f"Manifest not found: {args.manifest}", file=sys.stderr)
        print("Run: python3 Automation/list_candescent_github_repos.py", file=sys.stderr)
        return 1

    repos = load_manifest(args.manifest)
    if not repos:
        print("No repos in manifest.", file=sys.stderr)
        return 0

    audit_script = JARVIS_ROOT / "Automation" / "audit_candescent_repos_for_personal_content.py"
    config = JARVIS_ROOT / "config" / "candescent-audit-patterns.yaml"
    out_dir = JARVIS_ROOT / "Shared-Outputs" / "audits"
    out_dir.mkdir(parents=True, exist_ok=True)
    date_suffix = datetime.now(timezone.utc).strftime("%Y%m%d")
    aggregated = []
    all_findings_count = 0

    for repo in repos:
        full_name = repo.get("full_name", f"{repo.get('org')}/{repo.get('name')}")
        clone_path = None
        if args.clone_dir:
            safe = full_name.replace("/", "-")
            clone_path = args.clone_dir / safe
            if not clone_path.exists() and not args.skip_clone:
                # Clone
                url = f"https://github.com/{full_name}.git"
                print(f"Cloning {full_name}...", file=sys.stderr)
                r = subprocess.run(
                    ["git", "clone", "--depth", "1", url, str(clone_path)],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                if r.returncode != 0:
                    print(f"  Clone failed: {r.stderr}", file=sys.stderr)
                    aggregated.append({"repo": full_name, "error": "clone_failed", "findings": []})
                    continue
            elif not clone_path.exists():
                continue
        else:
            with tempfile.TemporaryDirectory(prefix="jarvis_audit_") as tmp:
                clone_path = Path(tmp) / full_name.replace("/", "-")
                url = f"https://github.com/{full_name}.git"
                r = subprocess.run(
                    ["git", "clone", "--depth", "1", url, str(clone_path)],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                if r.returncode != 0:
                    print(f"  Clone failed for {full_name}", file=sys.stderr)
                    aggregated.append({"repo": full_name, "error": "clone_failed", "findings": []})
                    continue
                subprocess.run(
                    [
                        sys.executable,
                        str(audit_script),
                        str(clone_path),
                        "--config", str(config),
                        "--output-dir", str(out_dir),
                        "--repo-name", full_name,
                    ],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    cwd=str(JARVIS_ROOT),
                )
                report_path = out_dir / f"candescent-{full_name.replace('/', '-')}-audit-{date_suffix}.json"
                if report_path.exists():
                    with open(report_path) as f:
                        rep = json.load(f)
                    total = rep.get("total", 0)
                    aggregated.append({"repo": full_name, "total": total, "summary": rep.get("summary", {})})
                    all_findings_count += total
                    print(f"  {full_name}: {total} findings", file=sys.stderr)
                else:
                    aggregated.append({"repo": full_name, "total": 0, "summary": {}})
            continue

        # clone_dir path exists
        subprocess.run(
            [
                sys.executable,
                str(audit_script),
                str(clone_path),
                "--config", str(config),
                "--output-dir", str(out_dir),
                "--repo-name", full_name,
            ],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(JARVIS_ROOT),
        )
        report_path = out_dir / f"candescent-{full_name.replace('/', '-')}-audit-{date_suffix}.json"
        if report_path.exists():
            with open(report_path) as f:
                rep = json.load(f)
            total = rep.get("total", 0)
            aggregated.append({"repo": full_name, "total": total, "summary": rep.get("summary", {})})
            all_findings_count += total
            print(f"  {full_name}: {total} findings", file=sys.stderr)
        else:
            aggregated.append({"repo": full_name, "total": 0, "summary": {}})

    full_report = {
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "repos": aggregated,
        "total_findings": all_findings_count,
    }
    json_path = out_dir / f"candescent-full-audit-{date_suffix}.json"
    with open(json_path, "w") as f:
        json.dump(full_report, f, indent=2)
    md_path = out_dir / f"candescent-full-audit-{date_suffix}.md"
    with open(md_path, "w") as f:
        f.write("# Candescent full audit — personal content\n\n")
        f.write(
            f"**Generated:** {full_report['generated_at']}  \n"
            f"**Total findings across repos:** {all_findings_count}\n\n"
        )
        f.write("| Repo | Findings |\n|------|----------|\n")
        for r in aggregated:
            tot = r.get("total", 0)
            f.write(f"| {r['repo']} | {tot} |\n")
    print(f"Wrote {json_path} and {md_path}", file=sys.stderr)
    return 1 if all_findings_count > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
