#!/usr/bin/env python3
"""
JARVIS Framework - Security Assessment Project Creator

Creates standardized 9-folder structure for security assessment projects.

Standard folders (per JARVIS Framework):
1. deliverables/ - Final deliverables
2. docs/ - General documentation
3. documentation/ - Technical documentation
4. handoffs/ - Agent handoff documents
5. reports/ - Analysis reports, status reports
6. scripts/ - Automation scripts
7. test-reports/ - Testing results
8. tests/ - Test files
9. metrics/ - DORA, security posture, compliance metrics (NEW)

Usage:
    python3 create_security_assessment_project.py <project-name>
    python3 create_security_assessment_project.py --apply-all-assessments

Example:
    python3 create_security_assessment_project.py DFH-dbk-example-Security-Assessment
"""

import argparse
import os
import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).parent.parent
PROJECTS_DIR = Path(os.environ.get('JARVIS_PROJECTS_DIR', Path.home() / 'Cursor_Projects' / 'Projects'))

# Standard 9-folder structure for security assessments
SECURITY_ASSESSMENT_FOLDERS = [
    'deliverables',
    'docs',
    'documentation',
    'handoffs',
    'reports',
    'scripts',
    'test-reports',
    'tests',
    'metrics',  # NEW: 9th folder for DevSecOps metrics
]

# Metrics subfolder structure
METRICS_SUBFOLDERS = [
    'metrics/time-series',
    'metrics/dashboards',
    'metrics/trends',
]


def create_security_assessment_structure(project_path: Path, verbose: bool = True) -> int:
    """
    Create 9-folder security assessment structure.

    Returns:
        Number of folders created
    """
    created_count = 0

    # Create main 9 folders
    for folder in SECURITY_ASSESSMENT_FOLDERS:
        folder_path = project_path / folder
        if not folder_path.exists():
            folder_path.mkdir(parents=True, exist_ok=True)
            created_count += 1
            if verbose:
                print(f"  ✓ Created {folder}/")
        elif verbose:
            print(f"  ✓ {folder}/ (already exists)")

    # Create metrics subfolders
    for subfolder in METRICS_SUBFOLDERS:
        subfolder_path = project_path / subfolder
        if not subfolder_path.exists():
            subfolder_path.mkdir(parents=True, exist_ok=True)
            created_count += 1
            if verbose:
                print(f"  ✓ Created {subfolder}/")

    # Create .gitkeep files to ensure empty directories are tracked
    for folder in SECURITY_ASSESSMENT_FOLDERS + [sf.split('/')[0] for sf in METRICS_SUBFOLDERS]:
        gitkeep = project_path / folder / '.gitkeep'
        if not gitkeep.exists():
            gitkeep.touch()

    # Create README.md if it doesn't exist
    readme_path = project_path / 'README.md'
    if not readme_path.exists():
        create_assessment_readme(project_path, readme_path)
        if verbose:
            print("  ✓ Created README.md")

    return created_count


def create_assessment_readme(project_path: Path, readme_path: Path):
    """Create README.md for security assessment project."""
    project_name = project_path.name
    current_date = datetime.now().strftime("%Y-%m-%d")

    content = f"""# {project_name}

**Created:** {current_date}
**Type:** Security Assessment
**Framework:** JARVIS DevSecOps Metrics

---

## Project Structure

This project follows the JARVIS Framework 9-folder standard structure:

### Core Folders (8 standard)
1. **deliverables/** - Final assessment deliverables
2. **docs/** - General documentation
3. **documentation/** - Technical documentation and specifications
4. **handoffs/** - Agent handoff documents
5. **reports/** - Assessment reports, status updates, analysis
6. **scripts/** - Automation and helper scripts
7. **test-reports/** - Testing results and validation reports
8. **tests/** - Test files and test data

### Metrics Folder (9th - NEW)
9. **metrics/** - DevSecOps metrics and dashboards
   - `time-series/` - Historical metrics by month (YYYY-MM.json)
   - `dashboards/` - Executive, engineering, and audit dashboards
   - `trends/` - Vulnerability and remediation trends

---

## Metrics Collection

This project includes automated DORA metrics tracking:

- **Deployment Frequency** → Security Gate Pass Rate
- **Lead Time for Changes** → Mean Time to Remediate (MTTR)
- **Change Failure Rate** → Security Regression Rate
- **Mean Time to Restore** → Incident Response Time

Plus comprehensive GRC compliance mapping:
- NIST CSF 2.0
- FFIEC (mapped via NIST CSF)
- PCI DSS 4.0
- OWASP Top 10, ASVS, MASVS
- MITRE ATT&CK

---

## Quick Start

### Run Security Scan
```bash
python3 ~/Cursor_Projects/JARVIS/Automation/run-security-scan-pipeline.py \\
  --repo owner/repo \\
  --output-base {project_path.name}/security-scan-repos
```

### Calculate Metrics
```bash
python3 ~/Cursor_Projects/JARVIS/Automation/calculate_dora_metrics.py \\
  --artifacts-dir {project_path.name}/security-scan-repos/owner-repo/artifacts \\
  --repo-path {project_path.name}/repo \\
  --output {project_path.name}/metrics/dora-security-metrics.json
```

### Generate Dashboards
```bash
python3 ~/Cursor_Projects/JARVIS/Automation/generate_metrics_report.py \\
  --repo owner/repo \\
  --period $(date +%Y-%m) \\
  --format markdown
```

---

## Assessment Workflow

1. **Initial Assessment** - Run security scans (SAST, SCA, secrets, DAST)
2. **Metrics Collection** - Calculate DORA and compliance metrics
3. **Dashboard Generation** - Create executive, engineering, audit views
4. **Sync to Systems** - Push metrics to QuickBase and Confluence
5. **Continuous Monitoring** - Track improvements over time

---

**Framework:** JARVIS DevSecOps Metrics System
**Version:** 1.0.0
**Last Updated:** {current_date}
"""

    with open(readme_path, 'w') as f:
        f.write(content)


def apply_to_all_assessments(verbose: bool = True):
    """Apply 9-folder structure to all existing security assessment projects."""
    if not PROJECTS_DIR.exists():
        print(f"❌ Projects directory not found: {PROJECTS_DIR}")
        return

    # Find all security assessment projects
    assessment_projects = []
    for project_dir in PROJECTS_DIR.iterdir():
        if project_dir.is_dir() and 'Security-Assessment' in project_dir.name:
            assessment_projects.append(project_dir)

    if not assessment_projects:
        print("No security assessment projects found.")
        return

    print(f"Found {len(assessment_projects)} security assessment projects")
    print("=" * 80)

    total_created = 0
    for project_path in sorted(assessment_projects):
        if verbose:
            print(f"\n📁 {project_path.name}")
        created = create_security_assessment_structure(project_path, verbose=verbose)
        total_created += created
        if not verbose and created > 0:
            print(f"  ✓ {project_path.name}: Created {created} folders")

    print("=" * 80)
    print(f"✅ Complete! Created {total_created} folders across {len(assessment_projects)} projects")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Create JARVIS 9-folder security assessment project structure"
    )
    parser.add_argument(
        "project_name",
        nargs='?',
        help="Project name (e.g., DFH-dbk-example-Security-Assessment) OR owner/repo (with --from-repo)"
    )
    parser.add_argument(
        "--apply-all-assessments",
        action="store_true",
        help="Apply structure to all existing security assessment projects"
    )
    parser.add_argument(
        "--from-repo",
        action="store_true",
        help="Treat project_name as owner/repo and use ONE REPO = ONE FOLDER enforcement"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Minimize output (only show summary)"
    )

    args = parser.parse_args()

    # Ensure Projects directory exists
    if not PROJECTS_DIR.exists():
        PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Created Projects directory: {PROJECTS_DIR}")

    if args.apply_all_assessments:
        apply_to_all_assessments(verbose=not args.quiet)
    elif args.project_name:
        # ONE REPO = ONE FOLDER enforcement
        if args.from_repo:
            parts = args.project_name.split("/", 1)
            if len(parts) != 2:
                print("Error: With --from-repo, provide owner/repo format", file=sys.stderr)
                return 1
            owner, repo = parts
            try:
                from assessment_folder_registry import get_or_create_assessment_folder
                project_path = get_or_create_assessment_folder(owner, repo, create_structure=True, verbose=not args.quiet)
                print("\n✅ Complete! Project structure ready at:")
                print(f"   {project_path}")
                print("\n✓ ONE REPO = ONE FOLDER rule enforced")
                return 0
            except Exception as e:
                print(f"Error: Could not create/find assessment folder: {e}", file=sys.stderr)
                return 1
        else:
            project_path = PROJECTS_DIR / args.project_name

            if project_path.exists():
                print(f"📁 Updating existing project: {args.project_name}")
            else:
                print(f"📁 Creating new project: {args.project_name}")
                project_path.mkdir(parents=True, exist_ok=True)

            created = create_security_assessment_structure(project_path, verbose=not args.quiet)

            print("\n✅ Complete! Project structure ready at:")
            print(f"   {project_path}")

            if created > 0:
                print(f"\n📊 Created {created} folders following JARVIS 9-folder standard")
    else:
        parser.print_help()
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
