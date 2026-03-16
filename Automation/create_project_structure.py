#!/usr/bin/env python3
"""
Create standardized subdirectory structure in all existing projects.
"""
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent
PROJECTS_DIR = JARVIS_ROOT / 'Projects'

# Standard subdirectories to create
STANDARD_DIRS = [
    'docs',
    'docs/guides',
    'reports',
    'reports/status',
    'reports/analysis',
    'reports/audit',
    'deliverables',
    'deliverables/final',
    'deliverables/draft',
    'qa',
    'qa/reviews',
    'qa/required-actions',
]

def create_structure_for_project(project_path):
    """Create standard directory structure for a project."""
    created = []
    for dir_name in STANDARD_DIRS:
        dir_path = project_path / dir_name
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            created.append(dir_name)
        # Create .gitkeep to ensure directories are tracked
        gitkeep = dir_path / '.gitkeep'
        if not gitkeep.exists():
            gitkeep.touch()
    return created

def main():
    """Create structure for all projects."""
    if not PROJECTS_DIR.exists():
        print(f"Projects directory not found: {PROJECTS_DIR}")
        return

    projects = [d for d in PROJECTS_DIR.iterdir() if d.is_dir() and not d.name.startswith('.')]

    print(f"Creating standardized structure for {len(projects)} projects...")
    print("=" * 80)

    for project in sorted(projects):
        created = create_structure_for_project(project)
        if created:
            print(f"✓ {project.name}: Created {len(created)} directories")
        else:
            print(f"  {project.name}: Structure already exists")

    print("=" * 80)
    print("Done!")

if __name__ == '__main__':
    main()
