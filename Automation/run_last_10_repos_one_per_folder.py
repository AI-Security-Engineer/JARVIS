#!/usr/bin/env python3
"""
JARVIS: Run security scan pipeline for the "last 10" repos, one repo per folder (ONE REPO = ONE FOLDER).

Each repo is scanned with --project-folder so it gets its own assessment folder. Runs up to N
scans in parallel (default 4) to complete quickly. After scans, runs ensure_assessment_documentation
for the last 10 folders to generate deliverables and reports.

Usage:
  source jarvis-credentials/credentials.env  # or load-credentials.sh
  python3 Automation/run_last_10_repos_one_per_folder.py
  python3 Automation/run_last_10_repos_one_per_folder.py --parallel 2 --dry-run

Per-repo, per-team: Each folder is for that repo/branch so each team reviews only their findings.
DORA can aggregate later; report and documentation generation is per repo.
"""

import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Last 10 repos (owner/repo) and optional branch. Order: digital-banking first, then rest.
# Branches: digital-banking=epoxy-master-merge-6.7.1, ts-pipeline=release/1.1.11.1
# Folder naming: branch-aware (see assessment_folder_registry; / in branch -> _ in folder name)
DEFAULT_REPOS = [
    ("dfh-digital-insight", "digital-banking", "epoxy-master-merge-6.7.1"),
    ("dfh-digital-insight", "dbk-niis-c-jha-symitar-symxchange", None),
    ("dfh-digital-insight", "dbk-ts-pipeline-batch-importer", "release/1.1.11.1"),
    ("dfh-digital-insight", "dbk-account-preferences-deploy-resources-nonprod", None),
    ("dfh-digital-insight", "dbk-cbs2", None),
    ("dfh-digital-insight", "dbk-mm-instant-payments", None),
    ("dfh-digital-insight", "dbk-psa-application-automatedsavings", None),
    ("dfh-digital-insight", "dbk-sie-authentications", None),
    ("dfh-digital-insight", "dbk-mnv-dataproc-channel-intelligence", None),
    ("dfh-digital-insight", "dbk-niis-c-corelation-keystone-keybridge", None),
]


def run_one(owner: str, repo: str, branch: Optional[str], dry_run: bool) -> tuple:
    """Run pipeline for one repo. Returns (repo_spec, success, message)."""
    repo_spec = f"{owner}/{repo}"
    if dry_run:
        return (repo_spec, True, f"dry-run: would scan {repo_spec}" + (f" branch={branch}" if branch else ""))
    cmd = [
        sys.executable,
        str(JARVIS_ROOT / "Automation" / "run-security-scan-pipeline.py"),
        "--repo",
        repo_spec,
        "--project-folder",
    ]
    if branch:
        cmd.extend(["--branch", branch])
    try:
        r = subprocess.run(
            cmd,
            cwd=str(JARVIS_ROOT),
            capture_output=True,
            text=True,
            timeout=1800,
        )
        if r.returncode == 0:
            return (repo_spec, True, "OK")
        return (repo_spec, False, r.stderr or r.stdout or f"exit {r.returncode}")
    except subprocess.TimeoutExpired:
        return (repo_spec, False, "timeout")
    except Exception as e:
        return (repo_spec, False, str(e))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run last 10 repos one-per-folder (ONE REPO = ONE FOLDER), then generate docs."
    )
    parser.add_argument("--parallel", type=int, default=4, help="Max concurrent scans (default 4)")
    parser.add_argument("--dry-run", action="store_true", help="Only print what would be run")
    parser.add_argument("--skip-docs", action="store_true", help="Do not run ensure_assessment_documentation after")
    args = parser.parse_args()

    repos = DEFAULT_REPOS
    print(f"One repo per folder: {len(repos)} repo(s), parallel={args.parallel}")
    if args.dry_run:
        for owner, repo, branch in repos:
            _, _, msg = run_one(owner, repo, branch, dry_run=True)
            print(f"  {msg}")
        return 0

    results = []
    with ThreadPoolExecutor(max_workers=args.parallel) as executor:
        futures = {
            executor.submit(run_one, owner, repo, branch, False): (owner, repo)
            for owner, repo, branch in repos
        }
        for future in as_completed(futures):
            repo_spec, ok, msg = future.result()
            results.append((repo_spec, ok))
            status = "OK" if ok else "FAILED"
            print(f"  {status}: {repo_spec} — {msg[:80] if msg else ''}")
    failed = [r for r, ok in results if not ok]
    if failed:
        print(f"Failed: {failed}", file=sys.stderr)

    if not args.skip_docs and results:
        print("\nRunning ensure_assessment_documentation --last-10-repos ...")
        r = subprocess.run(
            [
                sys.executable,
                str(JARVIS_ROOT / "Automation" / "ensure_assessment_documentation.py"),
                "--last-10-repos",
            ],
            cwd=str(JARVIS_ROOT),
            timeout=300,
        )
        if r.returncode != 0:
            print("WARNING: ensure_assessment_documentation failed.", file=sys.stderr)
            return 1

    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
