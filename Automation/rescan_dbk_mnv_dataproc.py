#!/usr/bin/env python3
"""
Rescan runner for dbk-mnv-dataproc-channel-intelligence.
Identifies changes since the last scan (current local state) and runs security scans if updates are found.
Automatically detects the most recently updated remote branch.
"""

import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Configuration
PROJECT_DIR = Path("/home/jarvis/Cursor_Projects/Projects/DFH-dbk-mnv-dataproc-channel-intelligence-Security-Assessment")
REPO_DIR = PROJECT_DIR / "repo"
SCAN_RESULTS_DIR = PROJECT_DIR / "scan-results"
SCAN_PIPELINE_SCRIPT = Path("/home/jarvis/Cursor_Projects/JARVIS/Automation/run-security-scan-pipeline.py")

def run_command(cmd, cwd=None, capture_output=True):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            capture_output=capture_output,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {' '.join(cmd)}")
        print(f"Stderr: {e.stderr}")
        return None

def main():
    print(f"Starting rescan process for {REPO_DIR.name}...")

    if not REPO_DIR.exists():
        print(f"Error: Repo directory not found at {REPO_DIR}")
        sys.exit(1)

    # 1. Identify current state (Last Scan State)
    print("Identifying current local state (Last Scan State)...")
    current_commit = run_command(["git", "rev-parse", "HEAD"], cwd=REPO_DIR)
    current_branch = run_command(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=REPO_DIR)

    if not current_commit:
        print("Failed to get current commit.")
        sys.exit(1)

    print(f"Current Branch: {current_branch}")
    print(f"Current Commit (Last Scan): {current_commit}")

    # 2. Fetch latest changes
    print("Fetching latest changes from origin...")
    run_command(["git", "fetch", "--all"], cwd=REPO_DIR)

    # 3. Find most recently updated remote branch
    print("Finding most recently updated remote branch...")
    # git for-each-ref --sort=-committerdate refs/remotes/origin --format='%(refname:short) %(committerdate:iso) %(objectname)' | head -n 1
    latest_ref_info = run_command(
        ["git", "for-each-ref", "--sort=-committerdate", "refs/remotes/origin", "--format=%(refname:short)|%(committerdate:iso)|%(objectname)"],
        cwd=REPO_DIR
    )

    if not latest_ref_info:
        print("Failed to list remote refs.")
        sys.exit(1)

    latest_ref_line = latest_ref_info.split('\n')[0]
    latest_branch, latest_date, latest_commit = latest_ref_line.split('|')

    print(f"Most Recent Activity: {latest_branch} on {latest_date}")
    print(f"Latest Commit: {latest_commit}")

    # 4. Compare
    if current_commit == latest_commit:
        print("\nNo changes detected since the last scan (comparing against most recent remote activity).")
        sys.exit(0)
    else:
        print(f"\nChanges detected! ({current_commit[:7]} -> {latest_commit[:7]})")
        print(f"Target Branch: {latest_branch}")

        # Generate Diff Summary
        print("\n--- Change Summary ---")
        diff_stat = run_command(["git", "diff", "--stat", current_commit, latest_commit], cwd=REPO_DIR)
        print(diff_stat)

        # Detailed file list
        changed_files = run_command(["git", "diff", "--name-only", current_commit, latest_commit], cwd=REPO_DIR)

        summary_file = PROJECT_DIR / f"changes_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_file, "w") as f:
            f.write(f"Change Summary for {REPO_DIR.name}\n")
            f.write(f"Date: {datetime.now().isoformat()}\n")
            f.write(f"Baseline (Last Scan): {current_branch} ({current_commit})\n")
            f.write(f"Latest (New Scan): {latest_branch} ({latest_commit})\n")
            f.write("\n--- Statistics ---\n")
            f.write(diff_stat + "\n")
            f.write("\n--- Changed Files ---\n")
            f.write(changed_files + "\n")

        print(f"\nDetailed change summary saved to: {summary_file}")

        # 5. Update and Rescan
        print(f"\nChecking out {latest_branch} for scanning...")
        # Remove 'origin/' prefix for local checkout
        local_branch_name = latest_branch.replace("origin/", "")

        # Check if branch exists locally
        branches = run_command(["git", "branch"], cwd=REPO_DIR)
        if local_branch_name in branches:
             run_command(["git", "checkout", local_branch_name], cwd=REPO_DIR)
             run_command(["git", "pull", "origin", local_branch_name], cwd=REPO_DIR)
        else:
             run_command(["git", "checkout", "-b", local_branch_name, latest_branch], cwd=REPO_DIR)

        print("\nRunning security scan pipeline...")

        scan_cmd = [
            sys.executable,
            str(SCAN_PIPELINE_SCRIPT),
            "--path", str(REPO_DIR),
            "--output-base", str(PROJECT_DIR / "security-scan-repos"),
            "--out-dir", str(SCAN_RESULTS_DIR)
        ]

        try:
            subprocess.run(scan_cmd, check=True)
            print("\nScan complete. Results updated in:")
            print(f"  {SCAN_RESULTS_DIR}")
        except subprocess.CalledProcessError:
            print("\nError running security scan pipeline.")
            sys.exit(1)

if __name__ == "__main__":
    main()
