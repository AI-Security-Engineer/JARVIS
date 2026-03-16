#!/usr/bin/env python3
"""
Pre-commit hook: Check for recent backup before committing JARVIS core changes
Ensures backup-first workflow is followed
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# JARVIS root directory
JARVIS_ROOT = Path(__file__).parent.parent
BACKUP_DIR = JARVIS_ROOT / "Shared-Outputs" / "backups"

# Files that require backup before modification
CORE_FILES = [
    "Automation/",
    "jarvis-mcp-server/",
    "jarvis-common/",
    "Integrations/",
    ".cursorrules",
    "package.json",
    "requirements.txt",
    "pyproject.toml",
    "config/",
]

# Maximum age of backup (hours) - backups older than this trigger warning
MAX_BACKUP_AGE_HOURS = 24


def get_staged_files():
    """Get list of staged files from git"""
    import subprocess
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            capture_output=True,
            text=True,
            cwd=JARVIS_ROOT
        )
        if result.returncode != 0:
            return []
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]
    except Exception:
        return []


def is_core_file(file_path):
    """Check if file is a JARVIS core file requiring backup"""
    file_path_str = str(file_path)
    for core_pattern in CORE_FILES:
        if file_path_str.startswith(core_pattern):
            return True
    return False


def find_recent_backups():
    """Find backups created in the last MAX_BACKUP_AGE_HOURS hours"""
    if not BACKUP_DIR.exists():
        return []

    recent_backups = []
    cutoff_time = datetime.now() - timedelta(hours=MAX_BACKUP_AGE_HOURS)

    for backup_dir in BACKUP_DIR.iterdir():
        if not backup_dir.is_dir():
            continue

        if not backup_dir.name.startswith("jarvis-backup-"):
            continue

        # Check if backup has metadata
        metadata_file = backup_dir / "backup-metadata.json"
        if metadata_file.exists():
            try:
                import json
                with open(metadata_file, "r") as f:
                    metadata = json.load(f)
                backup_time_str = metadata.get("timestamp", "")
                if backup_time_str:
                    backup_time = datetime.fromisoformat(backup_time_str.replace("Z", "+00:00"))
                    if backup_time.replace(tzinfo=None) > cutoff_time:
                        recent_backups.append((backup_dir, backup_time))
            except Exception:
                # If metadata parsing fails, check directory modification time
                mtime = datetime.fromtimestamp(backup_dir.stat().st_mtime)
                if mtime > cutoff_time:
                    recent_backups.append((backup_dir, mtime))
        else:
            # Fallback to directory modification time
            mtime = datetime.fromtimestamp(backup_dir.stat().st_mtime)
            if mtime > cutoff_time:
                recent_backups.append((backup_dir, mtime))

    return sorted(recent_backups, key=lambda x: x[1], reverse=True)


def main():
    """Main backup check"""
    staged_files = get_staged_files()

    # Check if any staged files are core JARVIS files
    core_files_modified = []
    for file_path in staged_files:
        if is_core_file(file_path):
            core_files_modified.append(file_path)

    if not core_files_modified:
        # No core files modified, no backup required
        return 0

    # Core files are being modified - check for recent backup
    recent_backups = find_recent_backups()

    if not recent_backups:
        print("=" * 70)
        print("⚠️  BACKUP REQUIRED BEFORE COMMIT")
        print("=" * 70)
        print("\nYou are modifying JARVIS core files but no recent backup was found.")
        print("\nModified core files:")
        for file_path in core_files_modified:
            print(f"  - {file_path}")
        print("\n📦 Create a backup first:")
        print("   python3 Automation/jarvis-backup-manager.py --backup-personal")
        print("\nThen commit again.")
        print("=" * 70)
        return 1

    # Check if backup includes personal data (required for core changes)
    latest_backup = recent_backups[0]
    backup_dir = latest_backup[0]
    backup_time = latest_backup[1]

    metadata_file = backup_dir / "backup-metadata.json"
    is_personal_backup = False
    if metadata_file.exists():
        try:
            import json
            with open(metadata_file, "r") as f:
                metadata = json.load(f)
            is_personal_backup = metadata.get("backup_personal", False)
        except Exception:
            pass

    if not is_personal_backup:
        print("=" * 70)
        print("⚠️  PERSONAL BACKUP REQUIRED")
        print("=" * 70)
        print(f"\nRecent backup found: {backup_dir.name}")
        print(f"Created: {backup_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("\nHowever, this backup does not include personal data/secrets.")
        print("For core file changes, a full backup with --backup-personal is required.")
        print("\n📦 Create a personal backup:")
        print("   python3 Automation/jarvis-backup-manager.py --backup-personal")
        print("=" * 70)
        return 1

    # Backup is recent and includes personal data - allow commit
    age_hours = (datetime.now() - backup_time.replace(tzinfo=None)).total_seconds() / 3600
    print(f"✓ Backup verified: {backup_dir.name} ({age_hours:.1f} hours ago)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
