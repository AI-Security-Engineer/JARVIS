#!/usr/bin/env python3
"""Cross-platform entry point for GitHub repository security assessment.

Replaces run-assessment-scan.sh for Windows and macOS native compatibility.
Equivalent to: source load-credentials.sh && ./run-assessment-scan.sh owner/repo [branch]

Usage:
    python run-assessment-scan.py owner/repo
    python run-assessment-scan.py owner/repo --branch main
    python run-assessment-scan.py owner/repo --branch release/1.2 --extended

Platform support:
    Linux / macOS:  Use this script OR run-assessment-scan.sh (both work)
    Windows native: Use this script (run-assessment-scan.sh requires WSL2)
    Windows WSL2:   Use run-assessment-scan.sh
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def load_credentials() -> None:
    """Load credentials from jarvis-credentials/credentials.env into os.environ."""
    env_file = JARVIS_ROOT / "jarvis-credentials" / "credentials.env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            os.environ.setdefault(k, v)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run JARVIS security assessment pipeline (cross-platform)."
    )
    parser.add_argument("repo", help="GitHub repository in owner/repo format")
    parser.add_argument("--branch", default=None, help="Branch or tag to scan")
    parser.add_argument(
        "--no-extended", dest="extended", action="store_false", default=True,
        help="Skip extended scan tools"
    )
    parser.add_argument(
        "--no-correlate", dest="correlate", action="store_false", default=True,
        help="Skip correlation analysis"
    )
    parser.add_argument(
        "--no-age-tracker", dest="age_tracker", action="store_false", default=True,
        help="Skip findings age tracker"
    )
    args = parser.parse_args()

    load_credentials()

    cmd = [
        sys.executable,
        str(JARVIS_ROOT / "Automation" / "run-security-scan-pipeline.py"),
        "--repo", args.repo,
        "--project-folder",
        "--category", "protect/repo-audit",
    ]
    if args.extended:
        cmd.append("--extended")
    if args.correlate:
        cmd.append("--correlate")
    if args.age_tracker:
        cmd.append("--age-tracker")
    if args.branch:
        cmd += ["--branch", args.branch]

    print(f"[run-assessment-scan] Starting: {args.repo}"
          + (f" @ {args.branch}" if args.branch else ""))
    print(f"[run-assessment-scan] Command: {' '.join(cmd[1:])}")

    result = subprocess.run(cmd, cwd=str(JARVIS_ROOT))
    if result.returncode == 0:
        print("[run-assessment-scan] Scan completed successfully.")
    else:
        print(f"[run-assessment-scan] Scan exited with error (code {result.returncode}).",
              file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
