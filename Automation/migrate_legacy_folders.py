#!/usr/bin/env python3
"""
Migrate legacy folders (IAM-EntraID, Executive-Report-Agent, Excel-WBS-Agent) to Projects/.
"""
import shutil
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent
PROJECTS_DIR = JARVIS_ROOT / 'Projects'

LEGACY_FOLDERS = [
    'IAM-EntraID',
    'Executive-Report-Agent',
    'Excel-WBS-Agent',
]

def migrate_legacy_folder(folder_name):
    """Migrate a legacy folder to Projects/ and reorganize."""
    source = JARVIS_ROOT / folder_name
    dest = PROJECTS_DIR / folder_name

    if not source.exists():
        return False, f"Source folder not found: {folder_name}"

    if dest.exists():
        return False, f"Destination already exists: {dest}"

    # Move the folder
    try:
        shutil.move(str(source), str(dest))
        print(f"  ✓ Moved {folder_name}/ → Projects/{folder_name}/")

        # Create standard structure if it doesn't exist
        standard_dirs = [
            'docs', 'reports', 'reports/status', 'deliverables', 'qa', 'qa/reviews'
        ]
        for dir_name in standard_dirs:
            dir_path = dest / dir_name
            if not dir_path.exists():
                dir_path.mkdir(parents=True, exist_ok=True)
                (dir_path / '.gitkeep').touch()

        # Move existing files to appropriate subdirectories
        moved_count = 0
        for file_path in dest.rglob('*'):
            if file_path.is_file() and file_path.suffix in ['.md', '.docx']:
                filename = file_path.name
                # Skip if already in a standard directory
                if any(std_dir in str(file_path.relative_to(dest)) for std_dir in standard_dirs):
                    continue

                # Determine target directory based on filename
                target_dir = None
                if 'qa' in filename.lower() or 'review' in filename.lower():
                    target_dir = dest / 'qa' / 'reviews'
                elif 'report' in filename.lower() or 'status' in filename.lower():
                    target_dir = dest / 'reports' / 'status'
                elif 'deliverable' in filename.lower() or 'final' in filename.lower():
                    target_dir = dest / 'deliverables' / 'final'
                else:
                    target_dir = dest / 'docs'

                if target_dir and target_dir != file_path.parent:
                    target_dir.mkdir(parents=True, exist_ok=True)
                    target_file = target_dir / filename
                    if not target_file.exists():
                        shutil.move(str(file_path), str(target_file))
                        moved_count += 1

        if moved_count > 0:
            print(f"    → Reorganized {moved_count} files into standard structure")

        return True, f"Migrated and reorganized {folder_name}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    """Migrate all legacy folders."""
    print("Migrating legacy folders to Projects/...")
    print("=" * 80)

    migrated = 0
    errors = []

    for folder_name in LEGACY_FOLDERS:
        print(f"\nProcessing {folder_name}...")
        success, message = migrate_legacy_folder(folder_name)
        if success:
            migrated += 1
        else:
            errors.append((folder_name, message))
            print(f"  ✗ {message}")

    print("\n" + "=" * 80)
    print(f"Migrated {migrated} folders")
    if errors:
        print(f"Errors: {len(errors)}")
        for folder, error in errors:
            print(f"  {folder}: {error}")
    print("Done!")

if __name__ == '__main__':
    main()
