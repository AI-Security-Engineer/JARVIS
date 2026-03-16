#!/usr/bin/env python3
"""
Check for duplicate files after migration.
"""
import os
from pathlib import Path
from collections import defaultdict

JARVIS_ROOT = Path(__file__).parent.parent

def find_duplicates():
    """Find duplicate files by name."""
    file_locations = defaultdict(list)

    # Scan all relevant directories
    scan_dirs = [
        JARVIS_ROOT / 'Shared-Outputs',
        JARVIS_ROOT / 'Projects',
        JARVIS_ROOT,
    ]

    ignore_dirs = {'.git', 'node_modules', 'venv', 'dist', '__pycache__',
                   'jarvis-cursor-complete-package', 'mcp-package-transfer',
                   'mcp-servers-package', '.cursor'}

    for scan_dir in scan_dirs:
        if not scan_dir.exists():
            continue

        for root, dirs, files in os.walk(scan_dir):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if d not in ignore_dirs]

            rel_root = Path(root).relative_to(JARVIS_ROOT)
            if any(ignore in str(rel_root) for ignore in ignore_dirs):
                continue

            for file in files:
                if file.endswith(('.md', '.docx', '.json')):
                    file_locations[file].append(str(rel_root / file))

    # Find duplicates
    duplicates = {name: locs for name, locs in file_locations.items() if len(locs) > 1}

    return duplicates

def check_migration_issues():
    """Check for files that should have been migrated."""
    issues = []

    # Check Shared-Outputs root for project-specific files
    shared_outputs = JARVIS_ROOT / 'Shared-Outputs'
    if shared_outputs.exists():
        for file_path in shared_outputs.iterdir():
            if file_path.is_file() and file_path.suffix in ['.md', '.docx']:
                filename = file_path.name
                # Skip if it's in a subdirectory
                if file_path.parent.name in ['framework', 'coordination', 'system', 'packages', 'mermaid_images']:
                    continue

                # Check if it looks like a project file
                if any(filename.startswith(prefix) for prefix in ['moo-', 'mcp-', 'COMPASS-', 'cursor-']):
                    issues.append(f"Project file in Shared-Outputs root: {file_path.relative_to(JARVIS_ROOT)}")

    # Check root level for files that should be in projects
    root_files = list(JARVIS_ROOT.glob('*.md')) + list(JARVIS_ROOT.glob('*.docx'))
    for file_path in root_files:
        filename = file_path.name
        if filename in ['README.md', 'README.docx', 'JARVIS-PACKAGE-README.md', 'JARVIS-PACKAGE-README.docx']:
            continue

        # Check if it looks like it should be in a project
        if any(filename.startswith(prefix) for prefix in ['moo-', 'mcp-', 'COMPASS-', 'cursor-', 'ATLASSIAN-', 'GOVERNANCE-', 'ASSESSMENT-']):
            issues.append(f"Project file at root level: {file_path.name}")

    # Check for legacy folders at root
    legacy_folders = ['IAM-EntraID', 'Executive-Report-Agent', 'Excel-WBS-Agent']
    for folder in legacy_folders:
        if (JARVIS_ROOT / folder).exists():
            issues.append(f"Legacy folder still at root: {folder}/")

    return issues

def main():
    """Main check function."""
    print("=" * 80)
    print("DUPLICATE FILE CHECK")
    print("=" * 80)

    duplicates = find_duplicates()

    if duplicates:
        print(f"\n⚠️  Found {len(duplicates)} files with duplicate names:")
        for filename, locations in sorted(duplicates.items())[:20]:
            print(f"\n  {filename}:")
            for loc in locations:
                print(f"    - {loc}")
        if len(duplicates) > 20:
            print(f"\n  ... and {len(duplicates) - 20} more")
    else:
        print("\n✅ No duplicate files found")

    print("\n" + "=" * 80)
    print("MIGRATION ISSUES CHECK")
    print("=" * 80)

    issues = check_migration_issues()

    if issues:
        print(f"\n⚠️  Found {len(issues)} potential migration issues:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\n✅ No migration issues found")

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Duplicates: {len(duplicates)}")
    print(f"Issues: {len(issues)}")

    if duplicates or issues:
        print("\n⚠️  Review needed")
        return 1
    else:
        print("\n✅ All checks passed")
        return 0

if __name__ == '__main__':
    exit(main())
