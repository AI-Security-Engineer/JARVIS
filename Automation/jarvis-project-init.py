#!/usr/bin/env python3
"""
JARVIS Project Initialization Script
Creates a new project structure following JARVIS standards

Usage:
    python3 jarvis-project-init.py <project-name> [--domain <domain>] [--description <description>]

Example:
    python3 jarvis-project-init.py my-security-project --domain security --description "Security audit project"
"""

import argparse
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Get JARVIS root directory (parent of Automation/)
ROOT_DIR = Path(__file__).parent.parent
TEMPLATE_PATH = ROOT_DIR / "Integrations" / "project-template.yaml"
PROJECTS_DIR = ROOT_DIR / "Projects"


def get_current_date():
    """Get current date using JARVIS time utility."""
    try:
        result = subprocess.run(
            [sys.executable, str(ROOT_DIR / "Automation" / "get_current_time.py"), "date"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Fallback to system date
        return datetime.now().strftime("%Y-%m-%d")


def validate_project_name(name: str) -> bool:
    """Validate project name (alphanumeric, hyphens, underscores only)."""
    import re
    return bool(re.match(r'^[a-zA-Z0-9_-]+$', name))


def create_project_structure(project_name: str, domain: str, description: str):
    """Create project directory structure and files."""
    project_dir = PROJECTS_DIR / project_name

    if project_dir.exists():
        print(f"❌ Error: Project '{project_name}' already exists at {project_dir}")
        sys.exit(1)

    print(f"📁 Creating project structure for '{project_name}'...")

    # Create directories (standardized structure)
    directories = [
        project_dir,
        project_dir / "agents",
        project_dir / "docs",
        project_dir / "docs" / "guides",
        project_dir / "reports",
        project_dir / "reports" / "status",
        project_dir / "reports" / "analysis",
        project_dir / "reports" / "audit",
        project_dir / "deliverables",
        project_dir / "deliverables" / "final",
        project_dir / "deliverables" / "draft",
        project_dir / "qa",
        project_dir / "qa" / "reviews",
        project_dir / "qa" / "required-actions",
        project_dir / "synchronization",
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created {directory.relative_to(ROOT_DIR)}")

    # Copy and customize project template
    if TEMPLATE_PATH.exists():
        current_date = get_current_date()

        with open(TEMPLATE_PATH, 'r') as f:
            template_content = f.read()

        # Replace template placeholders
        template_content = template_content.replace('project-name', project_name)
        template_content = template_content.replace('"security|data-governance|development|research"', f'"{domain}"')
        template_content = template_content.replace('Brief project description', description)
        template_content = template_content.replace('"2025-01-27"', f'"{current_date}"')
        template_content = template_content.replace('"planning|active|completed|on-hold"', '"planning"')

        # Write project config
        config_path = project_dir / "project-config.yaml"
        with open(config_path, 'w') as f:
            f.write(template_content)
        print(f"  ✓ Created {config_path.relative_to(ROOT_DIR)}")
    else:
        print(f"  ⚠️  Warning: Template not found at {TEMPLATE_PATH}, skipping config file")

    # Create .cursorrules placeholder
    cursorrules_path = project_dir / ".cursorrules"
    cursorrules_content = f"""# JARVIS Project: {project_name}
# Domain: {domain}
# Created: {get_current_date()}
#
# This project uses JARVIS framework for multi-agent orchestration.
# Configure project-specific agent settings here.
"""
    with open(cursorrules_path, 'w') as f:
        f.write(cursorrules_content)
    print(f"  ✓ Created {cursorrules_path.relative_to(ROOT_DIR)}")

    # Create README
    readme_path = project_dir / "README.md"
    readme_content = f"""# {project_name.replace('-', ' ').title()}

**Domain:** {domain}
**Created:** {get_current_date()}
**Status:** Planning

## Description

{description}

## Project Structure

```
{project_name}/
├── .cursorrules              # Project-specific agent configuration
├── project-config.yaml       # Tool selection and project settings
├── agents/                   # Project-specific agents
├── docs/                     # Project documentation
│   └── guides/              # How-to guides
├── reports/                  # Project reports and status updates
│   ├── status/              # Status reports
│   ├── analysis/           # Analysis reports
│   └── audit/              # Audit reports
├── deliverables/            # Final deliverables
│   ├── final/               # Completed deliverables
│   └── draft/               # Draft deliverables
├── qa/                       # QA reviews and validation
│   ├── reviews/             # QA review reports
│   └── required-actions/    # QA action items
└── synchronization/          # Synchronization engine files
```

## Next Steps

1. Review and customize `project-config.yaml`
2. Configure agents in `agents/` directory
3. Tell JARVIS: "JARVIS, help me set up agents for {project_name}"

## Documentation

- JARVIS Framework: `Shared-Outputs/framework/multi-agent-prd.md`
- Project Template: `Integrations/project-template.yaml`
- Synchronization Engine: `Integrations/synchronization-engine/architecture.md`
"""
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    print(f"  ✓ Created {readme_path.relative_to(ROOT_DIR)}")

    print(f"\n✅ Project '{project_name}' initialized successfully!")
    print("\n📝 Next steps:")
    print(f"   1. Review {project_dir.relative_to(ROOT_DIR)}/project-config.yaml")
    print(f"   2. Tell JARVIS: 'JARVIS, help me set up agents for {project_name}'")
    print(f"   3. Start working in {project_dir.relative_to(ROOT_DIR)}/")


def main():
    parser = argparse.ArgumentParser(
        description="JARVIS Project Initialization Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 jarvis-project-init.py my-project
  python3 jarvis-project-init.py security-audit --domain security --description "Security audit project"
  python3 jarvis-project-init.py data-governance --domain data-governance --description "Data governance assessment"
        """
    )

    parser.add_argument(
        'project_name',
        help='Project name (alphanumeric, hyphens, underscores only)'
    )

    parser.add_argument(
        '--domain',
        default='security',
        choices=['security', 'data-governance', 'development', 'research'],
        help='Problem domain (default: security)'
    )

    parser.add_argument(
        '--description',
        default='JARVIS project',
        help='Project description (default: "JARVIS project")'
    )

    args = parser.parse_args()

    # Validate project name
    if not validate_project_name(args.project_name):
        print(f"❌ Error: Invalid project name '{args.project_name}'")
        print("   Project name must contain only alphanumeric characters, hyphens, and underscores")
        sys.exit(1)

    # Ensure Projects directory exists
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

    # Create project structure
    try:
        create_project_structure(args.project_name, args.domain, args.description)
    except Exception as e:
        print(f"❌ Error creating project: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
