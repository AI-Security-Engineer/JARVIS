#!/usr/bin/env python3
"""
JARVIS: Pre-push hook — block push to Candescent work remote if repo contains personal content.

Run only when pushing to remote named 'work' (IT-Infrastructure-and-InfoSec).
Uses PRE_COMMIT_REMOTE_NAME when run under pre-commit; else reads git config for current push.
Exits 0 to allow push; 1 to block (and print findings summary).

Usage: Called by pre-commit on git push. Do not run manually except to test.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def get_push_remote() -> str | None:
    """Remote name being pushed to. Pre-commit sets PRE_COMMIT_REMOTE_NAME."""
    return os.environ.get("PRE_COMMIT_REMOTE_NAME")


def main() -> int:
    remote = get_push_remote()
    if remote != "work":
        return 0

    # Run full repo audit; block if any finding
    r = subprocess.run(
        [
            sys.executable,
            str(JARVIS_ROOT / "Automation" / "audit_candescent_repos_for_personal_content.py"),
            str(JARVIS_ROOT),
            "--output-dir",
            str(JARVIS_ROOT / "Shared-Outputs" / "audits"),
        ],
        cwd=str(JARVIS_ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if r.returncode == 0:
        return 0
    print("Candescent work push blocked: personal content detected.", file=sys.stderr)
    print("Run: python3 Automation/audit_candescent_repos_for_personal_content.py .", file=sys.stderr)
    print("See Shared-Outputs/audits/ for the report. Redact findings before pushing to work.", file=sys.stderr)
    if r.stderr:
        print(r.stderr, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
