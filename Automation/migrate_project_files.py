#!/usr/bin/env python3
"""
Migrate project-specific files from Shared-Outputs to their respective Projects.
"""
import shutil
from pathlib import Path
from collections import defaultdict

JARVIS_ROOT = Path(__file__).parent.parent
SHARED_OUTPUTS = JARVIS_ROOT / 'Shared-Outputs'
PROJECTS_DIR = JARVIS_ROOT / 'Projects'

# Project file mappings: (pattern, project_name, target_subdir)
PROJECT_MAPPINGS = [
    # Moo-Chatbot files
    ('moo-', 'Moo-Chatbot', 'reports/status'),
    # MCP-Integration-Test files
    ('mcp-', 'MCP-Integration-Test', 'reports'),
    ('jarvis-cursor-rules-mcp-', 'MCP-Integration-Test', 'reports'),
    # COMPASS files
    ('COMPASS-', 'COMPASS', 'reports'),
    ('COMPASS_', 'COMPASS', 'reports'),
    # Cursor_Remediation_Plan files
    ('cursor-', 'Cursor_Remediation_Plan', 'reports'),
    ('Cursor ', 'Cursor_Remediation_Plan', 'reports'),
    ('security-cursor-', 'Cursor_Remediation_Plan', 'reports'),
    ('draft-response-kamran-cursor-', 'Cursor_Remediation_Plan', 'reports'),
    ('draft-responses-ai-cursor', 'Cursor_Remediation_Plan', 'reports'),
    ('unanswered-questions-ai-cursor', 'Cursor_Remediation_Plan', 'reports'),
]

# Root level files to migrate
ROOT_MAPPINGS = [
    ('ATLASSIAN-', 'MCP-Integration-Test', 'reports'),
    ('FIX-MCP-SERVERS', 'MCP-Integration-Test', 'reports'),
    ('MCP-SERVERS-', 'MCP-Integration-Test', 'reports'),
    ('CODE-INDEXING-SETUP', 'MCP-Integration-Test', 'docs'),
    ('EXPLORE-JIRA-CONFLUENCE', 'MCP-Integration-Test', 'docs'),
    ('GOVERNANCE-ASSESSMENT-REPORT', None, None),  # Need to determine project
    ('ASSESSMENT-VALIDATION-REPORT', None, None),  # Need to determine project
]

def find_matching_project(filename):
    """Find which project a file belongs to."""
    filename_lower = filename.lower()

    for pattern, project, subdir in PROJECT_MAPPINGS:
        if filename.startswith(pattern) or pattern.lower() in filename_lower:
            return project, subdir

    return None, None

def migrate_file(source_path, dest_project, dest_subdir, filename):
    """Migrate a file to project directory."""
    if dest_project is None:
        return False, "No project match found"

    project_dir = PROJECTS_DIR / dest_project
    if not project_dir.exists():
        return False, f"Project directory not found: {dest_project}"

    dest_dir = project_dir / dest_subdir
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / filename

    if dest_path.exists():
        return False, f"File already exists: {dest_path}"

    try:
        shutil.move(str(source_path), str(dest_path))
        return True, f"→ {dest_project}/{dest_subdir}/{filename}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def migrate_root_file(root_file, dest_project, dest_subdir):
    """Migrate a root-level file to project."""
    source_path = JARVIS_ROOT / root_file
    if not source_path.exists():
        return False, "File not found"

    return migrate_file(source_path, dest_project, dest_subdir, root_file)

def main():
    """Migrate project-specific files."""
    print("Migrating project-specific files from Shared-Outputs...")
    print("=" * 80)

    migrated = defaultdict(int)
    skipped = []

    # Process Shared-Outputs files
    print("\nProcessing Shared-Outputs files...")
    for file_path in SHARED_OUTPUTS.rglob('*'):
        if file_path.is_file() and file_path.suffix in ['.md', '.docx', '.json']:
            # Skip already organized directories
            if file_path.parent.name in ['framework', 'coordination', 'system', 'packages', 'mermaid_images']:
                continue

            filename = file_path.name
            project, subdir = find_matching_project(filename)

            if project:
                success, message = migrate_file(file_path, project, subdir, filename)
                if success:
                    migrated[project] += 1
                    print(f"  ✓ {filename} {message}")
                else:
                    skipped.append((filename, message))
            else:
                skipped.append((filename, "No project match"))

    # Process root-level files
    print("\nProcessing root-level files...")
    for root_file in JARVIS_ROOT.glob('*.md'):
        if root_file.name.startswith('ROOT/'):
            continue

        filename = root_file.name
        project, subdir = find_matching_project(filename)

        if project:
            success, message = migrate_root_file(filename, project, subdir)
            if success:
                migrated[project] += 1
                print(f"  ✓ {filename} {message}")
            else:
                skipped.append((filename, message))
        else:
            # Check if it's a known standalone file
            if filename in ['README.md', 'JARVIS-PACKAGE-README.md']:
                continue
            skipped.append((filename, "No project match"))

    for root_file in JARVIS_ROOT.glob('*.docx'):
        filename = root_file.name
        project, subdir = find_matching_project(filename)

        if project:
            success, message = migrate_root_file(filename, project, subdir)
            if success:
                migrated[project] += 1
                print(f"  ✓ {filename} {message}")
            else:
                skipped.append((filename, message))
        else:
            if filename in ['README.docx', 'JARVIS-PACKAGE-README.docx']:
                continue
            skipped.append((filename, "No project match"))

    print("\n" + "=" * 80)
    print("Migration Summary:")
    for project, count in sorted(migrated.items()):
        print(f"  {project}: {count} files")

    if skipped:
        print(f"\nSkipped {len(skipped)} files (see details above)")

    print("Done!")

if __name__ == '__main__':
    main()
