#!/usr/bin/env python3
"""
JARVIS: Capture DAST evidence screenshots using EyeWitness on Jarvis-Kali VM.

Runs EyeWitness on the Kali VM (xvfb-run for headless) and pulls the screenshot
back to the project dast/screenshots/. Use when Playwright is not available on
CommandCenter; Kali has EyeWitness and xvfb-run.

Usage:
  python3 Automation/capture-dast-evidence-via-kali.py --url https://example.com --output-dir ~/Cursor_Projects/Projects/MyProject/dast

Requires: Kali credentials (KALI_SSH_HOST, KALI_SSH_USER in jarvis-credentials/credentials.env).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# JARVIS root
JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.kali_credentials import get_kali_credentials


def ssh_run(host: str, user: str, command: str, key_path: str = "", timeout: int = 120) -> subprocess.CompletedProcess:
    cmd = ["ssh", "-o", "ConnectTimeout=15", "-o", "StrictHostKeyChecking=accept-new", "-o", "BatchMode=yes"]
    if key_path and Path(key_path).expanduser().exists():
        cmd.extend(["-i", str(Path(key_path).expanduser())])
    cmd.extend([f"{user}@{host}", command])
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def scp_from(host: str, user: str, remote_path: str, local_path: Path, key_path: str = "") -> bool:
    cmd = ["scp", "-o", "ConnectTimeout=15", "-o", "StrictHostKeyChecking=accept-new", "-o", "BatchMode=yes"]
    if key_path and Path(key_path).expanduser().exists():
        cmd.extend(["-i", str(Path(key_path).expanduser())])
    cmd.extend([f"{user}@{host}:{remote_path}", str(local_path)])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return r.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture DAST evidence screenshot via EyeWitness on Kali.")
    parser.add_argument("--url", required=True, help="Target URL to capture")
    parser.add_argument("--output-dir", required=True, help="Project dast dir (e.g. ~/Cursor_Projects/Projects/MyProject/dast)")
    parser.add_argument("--date", default=None, help="Date suffix for filename (default: YYYY-MM-DD)")
    args = parser.parse_args()

    creds = get_kali_credentials()
    if not creds:
        print("Kali credentials not found. Set KALI_SSH_HOST in jarvis-credentials/credentials.env", file=sys.stderr)
        return 1

    out_dir = Path(args.output_dir).expanduser().resolve()
    screenshots_dir = out_dir / "screenshots"
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    date_suffix = args.date or datetime.now().strftime("%Y-%m-%d")

    # Safe dir name on remote
    remote_dir = "/tmp/ew-dast-evidence"
    host, user, key_path = creds["host"], creds["user"], creds.get("key_path") or ""

    # Run EyeWitness on Kali with xvfb (headless)
    cmd = f"rm -rf {remote_dir} && xvfb-run -a eyewitness --single {args.url!r} -d {remote_dir} --no-prompt 2>/dev/null; ls {remote_dir}/screens/ 2>/dev/null || true"
    print(f"Running EyeWitness on Kali ({host}) for {args.url} ...", file=sys.stderr)
    r = ssh_run(host, user, cmd, key_path, timeout=90)
    if r.returncode != 0 and not r.stdout:
        print(r.stderr or "EyeWitness failed", file=sys.stderr)

    # Find screenshot file (EyeWitness names it from URL)
    r2 = ssh_run(host, user, f"ls {remote_dir}/screens/*.png 2>/dev/null || true", key_path, timeout=10)
    remote_files = (r2.stdout or "").strip().split()
    if not remote_files:
        print("No screenshot produced by EyeWitness.", file=sys.stderr)
        return 1

    remote_png = remote_files[0]
    local_name = f"target-url-{date_suffix}.png"
    local_path = screenshots_dir / local_name
    if scp_from(host, user, remote_png, local_path, key_path):
        print(f"Screenshot saved: {local_path}", file=sys.stderr)
        return 0
    print("Failed to copy screenshot from Kali.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
