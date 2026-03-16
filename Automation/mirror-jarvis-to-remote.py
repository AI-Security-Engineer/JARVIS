#!/usr/bin/env python3
"""
JARVIS: 1-to-1 mirror of the JARVIS Framework to a remote host (e.g. Jarvis-Kali).

Copies the full repo tree (tooling, credentials, Integrations, .cursor, etc.)
preserving structure. Optionally mirrors ~/Cursor_Projects/Projects as well.
No restructure and no redaction — credentials and secrets are included.

Excludes only: .git, node_modules, __pycache__, .venv*, venv, *.log, and
Shared-Outputs/backups to save space. Remote can run capability discovery and
use the framework as-is.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/mirror-jarvis-to-remote.py
  python3 Automation/mirror-jarvis-to-remote.py --destination <user>@10.20.30.157:/home/<user>/JARVIS
  python3 Automation/mirror-jarvis-to-remote.py --include-projects

Default destination: from kali_credentials (KALI_SSH_USER@KALI_SSH_HOST:/home/<user>/JARVIS).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.kali_credentials import get_kali_credentials

# Rsync excludes: 1-to-1 copy but skip heavy/recreatable dirs
RSYNC_EXCLUDES = [
    ".git",
    "node_modules",
    "__pycache__",
    "*.pyc",
    ".venv",
    "venv",
    ".venv-*",
    "*.log",
    "*.tmp",
    ".DS_Store",
    "Shared-Outputs/backups",
]


def build_rsync_cmd(
    source: Path,
    dest: str,
    key_path: str = "",
    excludes: list[str] | None = None,
) -> list[str]:
    """Build rsync command with SSH and excludes. dest should be user@host:path (trailing / added for dir)."""
    excludes = excludes or RSYNC_EXCLUDES
    ssh_opts = " -o ConnectTimeout=15 -o StrictHostKeyChecking=accept-new -o BatchMode=yes"
    if key_path and Path(key_path).expanduser().exists():
        ssh_opts = f" -i {Path(key_path).expanduser()}{ssh_opts}"
    cmd = [
        "rsync",
        "-avz",
        "--progress",
        "-e",
        f"ssh{ssh_opts}",
    ]
    for ex in excludes:
        cmd.extend(["--exclude", ex])
    cmd.append(f"{source}/")
    # Ensure remote path ends with / so contents go into that directory
    cmd.append(dest if dest.rstrip().endswith("/") else f"{dest.rstrip()}/")
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1-to-1 mirror JARVIS (and optionally Projects) to remote host."
    )
    parser.add_argument(
        "--destination",
        metavar="user@host:path",
        help="Remote destination (default: from kali_credentials → user@host:/home/user/JARVIS)",
    )
    parser.add_argument(
        "--include-projects",
        action="store_true",
        help="Also mirror ~/Cursor_Projects/Projects to remote ~/Cursor_Projects/Projects",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show rsync commands without running",
    )
    args = parser.parse_args()

    if args.destination:
        # Parse user@host:path
        dest = args.destination
        if ":" not in dest or "@" not in dest:
            print("Error: --destination must be user@host:path", file=sys.stderr)
            return 1
        remote_user = dest.split("@")[0]
        remote_host = dest.split("@")[1].split(":")[0]
        remote_base = dest.split(":", 1)[1]
        key_path = ""
        creds = get_kali_credentials()
        if creds and creds.get("host") == remote_host:
            key_path = creds.get("key_path") or ""
    else:
        creds = get_kali_credentials()
        if not creds:
            print(
                "Error: No destination. Set KALI_SSH_HOST (and KALI_SSH_USER) in jarvis-credentials/credentials.env, or use --destination user@host:path",
                file=sys.stderr,
            )
            return 1
        remote_user = creds["user"]
        remote_host = creds["host"]
        key_path = creds.get("key_path") or ""
        remote_base = f"/home/{remote_user}/JARVIS"
        dest = f"{remote_user}@{remote_host}:{remote_base}"

    print(f"📤 1-to-1 mirror: {JARVIS_ROOT} → {dest}")
    print("   (credentials, Integrations, .cursor, tooling — no redaction)")
    if args.include_projects:
        projects_src = Path.home() / "Cursor_Projects" / "Projects"
        projects_dest = f"{remote_user}@{remote_host}:/home/{remote_user}/Cursor_Projects/Projects"
        print(f"   + Projects: {projects_src} → {projects_dest}")

    # Ensure remote base dir exists
    if not args.dry_run:
        ssh_cmd = [
            "ssh",
            "-o", "ConnectTimeout=15",
            "-o", "StrictHostKeyChecking=accept-new",
            "-o", "BatchMode=yes",
        ]
        if key_path and Path(key_path).expanduser().exists():
            ssh_cmd.extend(["-i", str(Path(key_path).expanduser())])
        ssh_cmd.extend([f"{remote_user}@{remote_host}", f"mkdir -p {remote_base}"])
        subprocess.run(ssh_cmd, check=True, capture_output=True)

    cmd_jarvis = build_rsync_cmd(JARVIS_ROOT, dest, key_path)
    if args.dry_run:
        print("Would run:", " ".join(cmd_jarvis))
        if args.include_projects:
            cmd_projects = build_rsync_cmd(
                Path.home() / "Cursor_Projects" / "Projects",
                projects_dest,
                key_path,
            )
            print("Would run:", " ".join(cmd_projects))
        return 0

    try:
        subprocess.run(cmd_jarvis, check=True)
        print("   ✓ JARVIS mirror complete.")
    except subprocess.CalledProcessError as e:
        print(f"   ✗ JARVIS mirror failed: {e}", file=sys.stderr)
        return 1

    if args.include_projects:
        projects_src = Path.home() / "Cursor_Projects" / "Projects"
        if not projects_src.is_dir():
            print(f"   ⚠ Projects dir not found: {projects_src}; skipping.", file=sys.stderr)
        else:
            projects_dest = f"{remote_user}@{remote_host}:/home/{remote_user}/Cursor_Projects/Projects"
            # Create full path on remote (same SSH/key as rsync)
            ssh_cmd = [
                "ssh",
                "-o", "ConnectTimeout=15",
                "-o", "StrictHostKeyChecking=accept-new",
                "-o", "BatchMode=yes",
            ]
            if key_path and Path(key_path).expanduser().exists():
                ssh_cmd.extend(["-i", str(Path(key_path).expanduser())])
            ssh_cmd.extend([f"{remote_user}@{remote_host}", f"mkdir -p /home/{remote_user}/Cursor_Projects/Projects"])
            subprocess.run(ssh_cmd, check=True, capture_output=True, timeout=15)
            cmd_projects = build_rsync_cmd(projects_src, projects_dest, key_path)
            try:
                subprocess.run(cmd_projects, check=True)
                print("   ✓ Projects mirror complete.")
            except subprocess.CalledProcessError as e:
                print(f"   ✗ Projects mirror failed: {e}", file=sys.stderr)
                return 1

    print("\n✅ Mirror complete. On remote, JARVIS root is the mirrored path (e.g. /home/<user>/JARVIS).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
