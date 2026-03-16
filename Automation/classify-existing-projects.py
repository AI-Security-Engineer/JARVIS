#!/usr/bin/env python3
"""
Classify Existing Projects Script
Scans Projects/ directory and prompts user to classify each unclassified project
as either 'work' or 'personal'
"""

import sys
import yaml
from pathlib import Path
from datetime import datetime

# JARVIS root directory
JARVIS_ROOT = Path(__file__).parent.parent
PROJECTS_DIR = JARVIS_ROOT / "Projects"
TEMPLATE_FILE = JARVIS_ROOT / "Integrations" / "project-classification-template.yaml"


def load_template():
    """Load the classification template"""
    if TEMPLATE_FILE.exists():
        with open(TEMPLATE_FILE, "r") as f:
            return yaml.safe_load(f)
    return None


def create_classification_file(project_path: Path, project_type: str, template: dict = None):
    """Create project-classification.yaml file"""
    classification_file = project_path / "project-classification.yaml"

    # Get current date
    today = datetime.now().strftime("%Y-%m-%d")

    # Generate repository name suggestion
    repo_name = project_path.name.lower().replace(" ", "-").replace("_", "-")
    # Remove special characters
    repo_name = "".join(c for c in repo_name if c.isalnum() or c == "-")

    # Create classification data
    classification_data = {
        "classification": {
            "type": project_type,
            "classified_date": today,
            "classified_by": "user"
        },
        "github": {
            "organization": "IT-Infrastructure-and-InfoSec" if project_type == "work" else "",
            "account": "ai-business-consulting@proton.me" if project_type == "personal" else "",
            "repository_name": repo_name,
            "repository_created": False
        },
        "compliance": {
            "frameworks": ["NIST CSF 2.0", "NIST AI RMF"] if project_type == "work" else [],
            "sdlc_methodology": "Scrum",
            "grc_alignment": True,
            "secdevops_enabled": True
        },
        "branch_protection": {
            "enabled": True if project_type == "work" else False,
            "require_pr": True,
            "require_approvals": 1,
            "require_status_checks": True,
            "enforce_admins": True
        }
    }

    # Write classification file
    with open(classification_file, "w") as f:
        yaml.dump(classification_data, f, default_flow_style=False, sort_keys=False)

    print(f"✅ Created classification file: {classification_file}")
    return classification_file


def classify_project(project_path: Path, project_name: str):
    """Interactively classify a project"""
    classification_file = project_path / "project-classification.yaml"

    if classification_file.exists():
        print(f"\n📁 {project_name}")
        print("   Already classified (skipping)")
        return True

    print(f"\n📁 {project_name}")
    print(f"   Path: {project_path}")

    while True:
        choice = input("   Is this a (w)ork or (p)ersonal project? [w/p/skip]: ").strip().lower()

        if choice in ["w", "work"]:
            create_classification_file(project_path, "work")
            print("   ✅ Classified as WORK project")
            return True
        elif choice in ["p", "personal"]:
            create_classification_file(project_path, "personal")
            print("   ✅ Classified as PERSONAL project")
            return True
        elif choice in ["s", "skip"]:
            print("   ⏭️  Skipped")
            return False
        else:
            print("   ❌ Invalid choice. Please enter 'w' for work, 'p' for personal, or 's' to skip")


def main():
    """Main classification script"""
    print("=" * 70)
    print("JARVIS Project Classification Script")
    print("=" * 70)
    print(f"Scanning: {PROJECTS_DIR}")
    print()

    if not PROJECTS_DIR.exists():
        print(f"❌ Projects directory not found: {PROJECTS_DIR}")
        sys.exit(1)

    # Find all project directories
    projects = []
    for entry in PROJECTS_DIR.iterdir():
        if entry.is_dir() and not entry.name.startswith("."):
            classification_file = entry / "project-classification.yaml"
            projects.append({
                "name": entry.name,
                "path": entry,
                "classified": classification_file.exists()
            })

    if not projects:
        print("No projects found in Projects/ directory")
        sys.exit(0)

    # Separate classified and unclassified
    classified = [p for p in projects if p["classified"]]
    unclassified = [p for p in projects if not p["classified"]]

    print(f"Total projects: {len(projects)}")
    print(f"Already classified: {len(classified)}")
    print(f"Unclassified: {len(unclassified)}")
    print()

    if len(unclassified) == 0:
        print("✅ All projects are already classified!")
        sys.exit(0)

    print(f"Found {len(unclassified)} unclassified project(s)")
    print("Starting interactive classification...")
    print()

    # Classify each unclassified project
    classified_count = 0
    skipped_count = 0

    for project in unclassified:
        if classify_project(project["path"], project["name"]):
            classified_count += 1
        else:
            skipped_count += 1

    print()
    print("=" * 70)
    print("Classification Summary")
    print("=" * 70)
    print(f"Total projects: {len(projects)}")
    print(f"Previously classified: {len(classified)}")
    print(f"Newly classified: {classified_count}")
    print(f"Skipped: {skipped_count}")
    print(f"Remaining unclassified: {len(unclassified) - classified_count}")
    print()

    if classified_count > 0:
        print("✅ Classification complete!")
    else:
        print("ℹ️  No projects were classified in this run")


if __name__ == "__main__":
    main()
