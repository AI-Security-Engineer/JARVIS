#!/usr/bin/env python3
"""
JARVIS Bidirectional Sync Tool

Compares and synchronizes JARVIS Framework installations between two systems,
selecting the best and most developed features from each.

Usage:
    python3 jarvis-bidirectional-sync.py --analyze
    python3 jarvis-bidirectional-sync.py --sync --direction push --dry-run
    python3 jarvis-bidirectional-sync.py --sync --direction pull --dry-run
    python3 jarvis-bidirectional-sync.py --sync --direction merge --dry-run

Author: SIGIL (Claude Opus 4.5)
Created: 2026-02-08
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Add parent directory to path for imports
SCRIPT_DIR = Path(__file__).parent
JARVIS_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

try:
    from kali_credentials import get_kali_credentials
except ImportError:
    def get_kali_credentials():
        """Fallback if kali_credentials not available."""
        return {
            'host': os.getenv('KALI_SSH_HOST', '10.20.30.157'),
            'user': os.getenv('KALI_SSH_USER', 'jarvis'),
            'key_path': os.getenv('KALI_SSH_KEY_PATH', '')
        }

# Configuration
DEFAULT_LOCAL_PATH = JARVIS_ROOT
DEFAULT_REMOTE_PATH_TEMPLATE = "/home/{user}/JARVIS"

# Directories to compare and sync
SYNC_DIRECTORIES = [
    "Automation",
    "Documentation",
    "Knowledge-Base",
    "Integrations/PAI",
    "Integrations/fabric-mcp-server",
    ".cursor/rules",
    "config",
    "tests",
]

# Files to compare
SYNC_FILES = [
    ".cursorrules",
    "README.md",
]

# Directories to exclude from sync
EXCLUDE_PATTERNS = [
    ".git",
    "node_modules",
    "__pycache__",
    "*.pyc",
    ".venv*",
    "venv",
    "*.log",
    "Shared-Outputs/backups",
    "jarvis-credentials",  # Never auto-sync credentials
    ".cursor/capability-report.json",  # Regenerated locally
]


class JARVISSync:
    """Bidirectional sync manager for JARVIS Framework installations."""

    def __init__(self, local_path: Path, remote_host: str, remote_user: str,
                 remote_path: str, ssh_key: Optional[str] = None):
        self.local_path = Path(local_path)
        self.remote_host = remote_host
        self.remote_user = remote_user
        self.remote_path = remote_path
        self.ssh_key = ssh_key
        self.remote_target = f"{remote_user}@{remote_host}:{remote_path}"

    def _ssh_command(self, base_cmd: str = "ssh") -> List[str]:
        """Build SSH command with optional key."""
        cmd = [base_cmd, "-o", "ConnectTimeout=10", "-o", "BatchMode=yes"]
        if self.ssh_key:
            cmd.extend(["-i", self.ssh_key])
        return cmd

    def _run_ssh(self, command: str) -> Tuple[bool, str]:
        """Execute command on remote system via SSH."""
        ssh_cmd = self._ssh_command()
        ssh_cmd.append(f"{self.remote_user}@{self.remote_host}")
        ssh_cmd.append(command)

        try:
            result = subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, "SSH command timed out"
        except Exception as e:
            return False, str(e)

    def test_connection(self) -> bool:
        """Test SSH connection to remote system."""
        print(f"Testing connection to {self.remote_user}@{self.remote_host}...")
        success, output = self._run_ssh("hostname && echo 'SSH OK'")
        if success:
            print(f"  ✓ Connected: {output.strip().split()[0]}")
            return True
        else:
            print(f"  ✗ Connection failed: {output}")
            return False

    def get_local_stats(self) -> Dict:
        """Get statistics about local JARVIS installation."""
        stats = {
            "path": str(self.local_path),
            "hostname": subprocess.run(["hostname"], capture_output=True, text=True).stdout.strip(),
            "directories": {},
            "files": {},
            "total_files": 0,
            "total_size": 0,
        }

        for dir_name in SYNC_DIRECTORIES:
            dir_path = self.local_path / dir_name
            if dir_path.exists():
                file_count = sum(1 for _ in dir_path.rglob("*") if _.is_file())
                stats["directories"][dir_name] = {
                    "exists": True,
                    "file_count": file_count,
                }
                stats["total_files"] += file_count
            else:
                stats["directories"][dir_name] = {"exists": False, "file_count": 0}

        for file_name in SYNC_FILES:
            file_path = self.local_path / file_name
            if file_path.exists():
                stats["files"][file_name] = {
                    "exists": True,
                    "size": file_path.stat().st_size,
                    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                }
            else:
                stats["files"][file_name] = {"exists": False}

        return stats

    def get_remote_stats(self) -> Dict:
        """Get statistics about remote JARVIS installation."""
        stats = {
            "path": self.remote_path,
            "hostname": "",
            "directories": {},
            "files": {},
            "total_files": 0,
        }

        # Get hostname
        success, output = self._run_ssh("hostname")
        if success:
            stats["hostname"] = output.strip()

        # Check if JARVIS exists on remote
        success, output = self._run_ssh(f"test -d {self.remote_path} && echo 'EXISTS'")
        if not success or "EXISTS" not in output:
            stats["exists"] = False
            return stats

        stats["exists"] = True

        # Get directory stats
        for dir_name in SYNC_DIRECTORIES:
            remote_dir = f"{self.remote_path}/{dir_name}"
            success, output = self._run_ssh(
                f"if [ -d '{remote_dir}' ]; then find '{remote_dir}' -type f | wc -l; else echo 0; fi"
            )
            if success:
                try:
                    file_count = int(output.strip())
                    stats["directories"][dir_name] = {"exists": True, "file_count": file_count}
                    stats["total_files"] += file_count
                except ValueError:
                    stats["directories"][dir_name] = {"exists": False, "file_count": 0}
            else:
                stats["directories"][dir_name] = {"exists": False, "file_count": 0}

        # Get file stats
        for file_name in SYNC_FILES:
            remote_file = f"{self.remote_path}/{file_name}"
            success, output = self._run_ssh(
                f"if [ -f '{remote_file}' ]; then stat -c '%s %Y' '{remote_file}'; else echo 'MISSING'; fi"
            )
            if success and "MISSING" not in output:
                try:
                    parts = output.strip().split()
                    stats["files"][file_name] = {
                        "exists": True,
                        "size": int(parts[0]),
                        "modified": datetime.fromtimestamp(int(parts[1])).isoformat(),
                    }
                except (ValueError, IndexError):
                    stats["files"][file_name] = {"exists": False}
            else:
                stats["files"][file_name] = {"exists": False}

        return stats

    def compare_systems(self) -> Dict:
        """Compare local and remote JARVIS installations."""
        print("\n=== Comparing JARVIS Installations ===\n")

        local_stats = self.get_local_stats()
        remote_stats = self.get_remote_stats()

        comparison = {
            "timestamp": datetime.now().isoformat(),
            "local": local_stats,
            "remote": remote_stats,
            "differences": {
                "directories": {},
                "files": {},
            },
            "recommendations": [],
        }

        # Compare directories
        print("Directory Comparison:")
        print("-" * 70)
        print(f"{'Directory':<35} {'Local':<15} {'Remote':<15} {'Diff'}")
        print("-" * 70)

        for dir_name in SYNC_DIRECTORIES:
            local_dir = local_stats["directories"].get(dir_name, {})
            remote_dir = remote_stats["directories"].get(dir_name, {})

            local_count = local_dir.get("file_count", 0)
            remote_count = remote_dir.get("file_count", 0)
            diff = local_count - remote_count

            if local_count > 0 or remote_count > 0:
                diff_str = f"+{diff}" if diff > 0 else str(diff) if diff < 0 else "="
                print(f"{dir_name:<35} {local_count:<15} {remote_count:<15} {diff_str}")

                comparison["differences"]["directories"][dir_name] = {
                    "local_count": local_count,
                    "remote_count": remote_count,
                    "difference": diff,
                }

                if diff > 10:
                    comparison["recommendations"].append(
                        f"PUSH: {dir_name} has {diff} more files locally - consider pushing to remote"
                    )
                elif diff < -10:
                    comparison["recommendations"].append(
                        f"PULL: {dir_name} has {-diff} more files on remote - consider pulling"
                    )

        print("-" * 70)
        print(f"{'TOTAL':<35} {local_stats['total_files']:<15} {remote_stats.get('total_files', 0):<15}")
        print()

        # Compare specific files
        print("\nFile Comparison:")
        print("-" * 70)
        for file_name in SYNC_FILES:
            local_file = local_stats["files"].get(file_name, {})
            remote_file = remote_stats["files"].get(file_name, {})

            local_exists = local_file.get("exists", False)
            remote_exists = remote_file.get("exists", False)

            if local_exists and remote_exists:
                local_size = local_file.get("size", 0)
                remote_size = remote_file.get("size", 0)
                if local_size != remote_size:
                    print(f"{file_name}: DIFFERS (local: {local_size}B, remote: {remote_size}B)")
                    comparison["differences"]["files"][file_name] = "size_mismatch"
                else:
                    print(f"{file_name}: SAME (size: {local_size}B)")
            elif local_exists and not remote_exists:
                print(f"{file_name}: LOCAL ONLY")
                comparison["differences"]["files"][file_name] = "local_only"
            elif not local_exists and remote_exists:
                print(f"{file_name}: REMOTE ONLY")
                comparison["differences"]["files"][file_name] = "remote_only"
            else:
                print(f"{file_name}: MISSING BOTH")

        # Print recommendations
        if comparison["recommendations"]:
            print("\n=== Recommendations ===")
            for rec in comparison["recommendations"]:
                print(f"  → {rec}")

        return comparison

    def sync(self, direction: str = "push", dry_run: bool = True) -> bool:
        """
        Sync JARVIS installations.

        Args:
            direction: 'push' (local→remote), 'pull' (remote→local), or 'merge'
            dry_run: If True, only show what would be done
        """
        if direction not in ["push", "pull", "merge"]:
            print(f"Invalid direction: {direction}")
            return False

        print(f"\n=== JARVIS Sync: {direction.upper()} {'(DRY RUN)' if dry_run else ''} ===\n")

        # Build rsync command
        rsync_cmd = ["rsync", "-avz", "--progress"]

        if dry_run:
            rsync_cmd.append("--dry-run")

        # Add excludes
        for pattern in EXCLUDE_PATTERNS:
            rsync_cmd.extend(["--exclude", pattern])

        # Add SSH options
        ssh_opts = f"ssh -o ConnectTimeout=10 -o BatchMode=yes"
        if self.ssh_key:
            ssh_opts += f" -i {self.ssh_key}"
        rsync_cmd.extend(["-e", ssh_opts])

        if direction == "push":
            # Local → Remote
            for dir_name in SYNC_DIRECTORIES:
                local_dir = self.local_path / dir_name
                if local_dir.exists():
                    remote_dir = f"{self.remote_user}@{self.remote_host}:{self.remote_path}/{dir_name}"
                    # Ensure parent exists
                    parent = str(Path(dir_name).parent)
                    if parent != ".":
                        self._run_ssh(f"mkdir -p {self.remote_path}/{parent}")

                    cmd = rsync_cmd + [f"{local_dir}/", remote_dir + "/"]
                    print(f"Syncing {dir_name}...")
                    subprocess.run(cmd)

            # Sync individual files
            for file_name in SYNC_FILES:
                local_file = self.local_path / file_name
                if local_file.exists():
                    remote_file = f"{self.remote_user}@{self.remote_host}:{self.remote_path}/{file_name}"
                    cmd = rsync_cmd + [str(local_file), remote_file]
                    print(f"Syncing {file_name}...")
                    subprocess.run(cmd)

        elif direction == "pull":
            # Remote → Local
            for dir_name in SYNC_DIRECTORIES:
                remote_dir = f"{self.remote_user}@{self.remote_host}:{self.remote_path}/{dir_name}/"
                local_dir = self.local_path / dir_name
                local_dir.mkdir(parents=True, exist_ok=True)

                cmd = rsync_cmd + [remote_dir, str(local_dir) + "/"]
                print(f"Pulling {dir_name}...")
                subprocess.run(cmd)

            # Pull individual files
            for file_name in SYNC_FILES:
                remote_file = f"{self.remote_user}@{self.remote_host}:{self.remote_path}/{file_name}"
                local_file = self.local_path / file_name

                cmd = rsync_cmd + [remote_file, str(local_file)]
                print(f"Pulling {file_name}...")
                subprocess.run(cmd)

        elif direction == "merge":
            # Bidirectional merge - more complex, needs conflict resolution
            print("Merge mode: Comparing file timestamps to determine newest versions...")
            print("This requires manual review. Use --analyze first to see differences.")
            print("\nSuggested workflow:")
            print("1. Run: python3 jarvis-bidirectional-sync.py --analyze > comparison.json")
            print("2. Review comparison.json")
            print("3. Manually decide which directories to push/pull")
            print("4. Use --sync --direction push/pull for each directory")
            return False

        print("\n✓ Sync complete" + (" (dry run - no changes made)" if dry_run else ""))
        return True

    def get_remote_tools(self) -> Dict:
        """Get installed tools on remote system."""
        tools = {}
        tool_list = [
            "nuclei", "nikto", "sqlmap", "nmap", "masscan",
            "gobuster", "ffuf", "whatweb", "wpscan", "eyewitness",
            "trivy", "semgrep", "zap", "zaproxy", "httpx", "subfinder"
        ]

        for tool in tool_list:
            success, output = self._run_ssh(f"which {tool} 2>/dev/null")
            if success and output.strip():
                tools[tool] = {"installed": True, "path": output.strip()}
            else:
                tools[tool] = {"installed": False}

        return tools

    def compare_tools(self) -> Dict:
        """Compare installed security tools between systems."""
        print("\n=== Security Tool Comparison ===\n")

        local_tools = {}
        tool_list = [
            "nuclei", "nikto", "sqlmap", "nmap", "masscan",
            "gobuster", "ffuf", "whatweb", "wpscan", "eyewitness",
            "trivy", "semgrep", "zap", "zaproxy", "httpx", "subfinder"
        ]

        # Check local tools
        for tool in tool_list:
            result = subprocess.run(["which", tool], capture_output=True, text=True)
            if result.returncode == 0:
                local_tools[tool] = {"installed": True, "path": result.stdout.strip()}
            else:
                local_tools[tool] = {"installed": False}

        # Check remote tools
        remote_tools = self.get_remote_tools()

        print(f"{'Tool':<15} {'Local':<25} {'Remote':<25}")
        print("-" * 65)

        comparison = {"local": local_tools, "remote": remote_tools, "differences": []}

        for tool in tool_list:
            local_status = "✓ " + local_tools[tool].get("path", "") if local_tools[tool]["installed"] else "✗ Not installed"
            remote_status = "✓ " + remote_tools[tool].get("path", "") if remote_tools[tool]["installed"] else "✗ Not installed"

            local_display = local_status[:23] if len(local_status) > 23 else local_status
            remote_display = remote_status[:23] if len(remote_status) > 23 else remote_status

            print(f"{tool:<15} {local_display:<25} {remote_display:<25}")

            # Track differences
            if local_tools[tool]["installed"] != remote_tools[tool]["installed"]:
                if local_tools[tool]["installed"]:
                    comparison["differences"].append(f"{tool}: local only")
                else:
                    comparison["differences"].append(f"{tool}: remote only")

        if comparison["differences"]:
            print("\nDifferences found:")
            for diff in comparison["differences"]:
                print(f"  → {diff}")

        return comparison


def main():
    parser = argparse.ArgumentParser(
        description="JARVIS Bidirectional Sync Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Analyze differences:
    python3 jarvis-bidirectional-sync.py --analyze

  Push local to remote (dry run):
    python3 jarvis-bidirectional-sync.py --sync --direction push --dry-run

  Pull remote to local:
    python3 jarvis-bidirectional-sync.py --sync --direction pull

  Compare installed tools:
    python3 jarvis-bidirectional-sync.py --compare-tools
        """
    )

    parser.add_argument("--analyze", action="store_true",
                       help="Compare local and remote installations")
    parser.add_argument("--sync", action="store_true",
                       help="Synchronize installations")
    parser.add_argument("--direction", choices=["push", "pull", "merge"],
                       default="push", help="Sync direction (default: push)")
    parser.add_argument("--dry-run", action="store_true",
                       help="Show what would be done without making changes")
    parser.add_argument("--compare-tools", action="store_true",
                       help="Compare installed security tools")
    parser.add_argument("--local", type=str, default=str(DEFAULT_LOCAL_PATH),
                       help=f"Local JARVIS path (default: {DEFAULT_LOCAL_PATH})")
    parser.add_argument("--remote-host", type=str,
                       help="Remote host (default: from credentials)")
    parser.add_argument("--remote-user", type=str,
                       help="Remote user (default: from credentials)")
    parser.add_argument("--remote-path", type=str, default=None,
                       help=f"Remote JARVIS path (default: {DEFAULT_REMOTE_PATH_TEMPLATE})")
    parser.add_argument("--ssh-key", type=str,
                       help="SSH key path (default: from credentials)")
    parser.add_argument("--json", action="store_true",
                       help="Output results as JSON")

    args = parser.parse_args()

    # Get credentials
    creds = get_kali_credentials()

    remote_host = args.remote_host or creds.get('host', '10.20.30.157')
    remote_user = args.remote_user or creds.get('user', 'jarvis')
    ssh_key = args.ssh_key or creds.get('key_path', None)
    if ssh_key == '':
        ssh_key = None

    remote_path = args.remote_path or DEFAULT_REMOTE_PATH_TEMPLATE.format(user=remote_user)

    # Create sync manager
    sync = JARVISSync(
        local_path=Path(args.local),
        remote_host=remote_host,
        remote_user=remote_user,
        remote_path=remote_path,
        ssh_key=ssh_key
    )

    # Test connection first
    if not sync.test_connection():
        print("\n✗ Cannot connect to remote system. Please set up SSH key authentication first.")
        print("\nQuick setup:")
        print(f"  ssh-copy-id {remote_user}@{remote_host}")
        print("\nSee: Documentation/JARVIS-BIDIRECTIONAL-SYNC-STRATEGY.md")
        sys.exit(1)

    # Execute requested action
    if args.analyze:
        result = sync.compare_systems()
        if args.json:
            print(json.dumps(result, indent=2))
    elif args.compare_tools:
        result = sync.compare_tools()
        if args.json:
            print(json.dumps(result, indent=2))
    elif args.sync:
        sync.sync(direction=args.direction, dry_run=args.dry_run)
    else:
        # Default: show comparison
        sync.compare_systems()
        print("\nUse --sync to synchronize, --compare-tools to compare security tools")


if __name__ == "__main__":
    main()
