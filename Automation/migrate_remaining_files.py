#!/usr/bin/env python3
"""
Migrate remaining root-level files and handle unknown files.
"""
import shutil
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent
SHARED_OUTPUTS = JARVIS_ROOT / 'Shared-Outputs'
PROJECTS_DIR = JARVIS_ROOT / 'Projects'

# Root files that are framework-level (go to Shared-Outputs/framework/)
FRAMEWORK_ROOT_FILES = [
    'GOVERNANCE-ASSESSMENT-REPORT',
    'GOVERNANCE-STATUS-CONFIRMATION',
    'IMPLEMENTATION-COMPLETE-V4',
    'IMPLEMENTATION-SUMMARY',
    'PROJECT-REVIEW-2025-01-27',
    'TCREI-ALIGNMENT-ANALYSIS',
    'TCREI-IMPLEMENTATION-COMPLETE',
]

# Root files that are MCP-related (go to MCP-Integration-Test)
MCP_ROOT_FILES = [
    'ATLASSIAN-API-STATUS',
    'ATLASSIAN-CONNECTION-STATUS',
    'ATLASSIAN-CREDENTIALS-UPDATED',
    'CODE-INDEXING-SETUP',
    'EXPLORE-JIRA-CONFLUENCE',
    'COMPLETE-IMPLEMENTATION-REPORT',
]

# Root files that are assessment/validation (could be framework or project-specific)
# ASSESSMENT-VALIDATION-REPORT is about Mo'o, so goes to Moo-Chatbot
ASSESSMENT_FILES = {
    'ASSESSMENT-VALIDATION-REPORT': 'Moo-Chatbot',
}

def migrate_file(source_name, dest_project, dest_subdir, is_root=True):
    """Migrate a file."""
    if is_root:
        source_path = JARVIS_ROOT / source_name
    else:
        source_path = SHARED_OUTPUTS / source_name

    if not source_path.exists():
        # Try with .md extension
        source_path = source_path.with_suffix('.md')
        if not source_path.exists():
            # Try with .docx extension
            source_path = source_path.with_suffix('.docx')
            if not source_path.exists():
                return False, f"File not found: {source_name}"

    filename = source_path.name

    if dest_project == 'framework':
        dest_dir = SHARED_OUTPUTS / 'framework'
    elif dest_project == 'coordination':
        dest_dir = SHARED_OUTPUTS / 'coordination'
    elif dest_project == 'system':
        dest_dir = SHARED_OUTPUTS / 'system'
    else:
        project_dir = PROJECTS_DIR / dest_project
        if not project_dir.exists():
            return False, f"Project not found: {dest_project}"
        dest_dir = project_dir / dest_subdir

    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / filename

    if dest_path.exists():
        return False, f"File already exists: {dest_path}"

    try:
        shutil.move(str(source_path), str(dest_path))
        # Also move .docx if .md was moved
        if source_path.suffix == '.md':
            docx_source = source_path.with_suffix('.docx')
            if docx_source.exists():
                docx_dest = dest_path.with_suffix('.docx')
                if not docx_dest.exists():
                    shutil.move(str(docx_source), str(docx_dest))
        return True, f"→ {dest_project}/{dest_subdir if dest_project != 'framework' else ''}/{filename}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    """Migrate remaining files."""
    print("Migrating remaining root-level files...")
    print("=" * 80)

    migrated = 0
    skipped = []

    # Migrate framework root files
    print("\nMigrating framework root files...")
    for file_base in FRAMEWORK_ROOT_FILES:
        for ext in ['.md', '.docx']:
            success, message = migrate_file(file_base + ext, 'framework', '', is_root=True)
            if success:
                migrated += 1
                print(f"  ✓ {file_base}{ext} {message}")
            elif "not found" not in message:
                skipped.append((file_base + ext, message))

    # Migrate MCP root files
    print("\nMigrating MCP root files...")
    for file_base in MCP_ROOT_FILES:
        for ext in ['.md', '.docx']:
            success, message = migrate_file(file_base + ext, 'MCP-Integration-Test', 'reports', is_root=True)
            if success:
                migrated += 1
                print(f"  ✓ {file_base}{ext} {message}")
            elif "not found" not in message:
                skipped.append((file_base + ext, message))

    # Migrate assessment files
    print("\nMigrating assessment files...")
    for file_base, project in ASSESSMENT_FILES.items():
        for ext in ['.md', '.docx']:
            success, message = migrate_file(file_base + ext, project, 'reports', is_root=True)
            if success:
                migrated += 1
                print(f"  ✓ {file_base}{ext} {message}")
            elif "not found" not in message:
                skipped.append((file_base + ext, message))

    print("\n" + "=" * 80)
    print(f"Migrated {migrated} files")
    if skipped:
        print(f"Skipped {len(skipped)} files")
    print("Done!")

if __name__ == '__main__':
    main()
