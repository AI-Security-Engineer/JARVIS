#!/usr/bin/env python3
"""
Categorize files in Shared-Outputs and root level for migration planning.
"""
from pathlib import Path
from collections import defaultdict

JARVIS_ROOT = Path(__file__).parent.parent

# Framework files (stay in Shared-Outputs/framework/)
FRAMEWORK_PATTERNS = [
    'multi-agent-prd',
    'qa-validation-framework',
    'jarvis-identity-update',
    'time-awareness-guidelines',
    'model-selection-guidelines',
    'interruptibility-guidelines',
    'jarvis-grc-mandates-report',
]

# Project-specific patterns
PROJECT_PATTERNS = {
    'Moo-Chatbot': ['moo-'],
    'MCP-Integration-Test': ['mcp-'],
    'COMPASS': ['COMPASS-', 'compass-'],
    'Cursor_Remediation_Plan': ['cursor-', 'Cursor '],
    'Scholarship-AI-Agent': ['scholarship-', 'Scholarship-'],
    'Contrast-Security-Reports': ['contrast-', 'Contrast-'],
    'Doc-Intake-System': ['doc-intake-', 'Doc-Intake-'],
}

# Coordination files (stay in Shared-Outputs/coordination/)
COORDINATION_PATTERNS = [
    'agent-directory',
    'status-summary',
    'notification-protocol',
    'work-status-table',
    'weekly-status-report',
]

# System files (stay in Shared-Outputs/system/)
SYSTEM_PATTERNS = [
    'benchmark-',
    'model-benchmark',
    'model-comparison',
    'AI-Model-Comparison',
]

def categorize_file(filename):
    """Categorize a file based on its name."""
    filename_lower = filename.lower()

    # Check framework patterns
    for pattern in FRAMEWORK_PATTERNS:
        if pattern.lower() in filename_lower:
            return ('framework', None)

    # Check project patterns
    for project, patterns in PROJECT_PATTERNS.items():
        for pattern in patterns:
            if filename.startswith(pattern) or pattern.lower() in filename_lower:
                return ('project', project)

    # Check coordination patterns
    for pattern in COORDINATION_PATTERNS:
        if pattern.lower() in filename_lower:
            return ('coordination', None)

    # Check system patterns
    for pattern in SYSTEM_PATTERNS:
        if pattern.lower() in filename_lower:
            return ('system', None)

    # Check for JARVIS general files (framework)
    if filename_lower.startswith('jarvis-') and 'deployment' not in filename_lower:
        return ('framework', None)

    return ('unknown', None)

def analyze_directory():
    """Analyze Shared-Outputs and root level files."""
    results = {
        'framework': [],
        'project': defaultdict(list),
        'coordination': [],
        'system': [],
        'unknown': [],
    }

    # Analyze Shared-Outputs
    shared_outputs = JARVIS_ROOT / 'Shared-Outputs'
    if shared_outputs.exists():
        for file_path in shared_outputs.rglob('*'):
            if file_path.is_file() and file_path.suffix in ['.md', '.docx', '.json']:
                if file_path.parent.name == 'packages':
                    continue  # Skip packages directory
                rel_path = file_path.relative_to(shared_outputs)
                cat, project = categorize_file(file_path.name)
                if cat == 'project':
                    results['project'][project].append(str(rel_path))
                else:
                    results[cat].append(str(rel_path))

    # Analyze root level
    for file_path in JARVIS_ROOT.iterdir():
        if file_path.is_file() and file_path.suffix in ['.md', '.docx']:
            cat, project = categorize_file(file_path.name)
            if cat == 'project':
                results['project'][project].append(f"ROOT/{file_path.name}")
            else:
                results[cat].append(f"ROOT/{file_path.name}")

    return results

if __name__ == '__main__':
    results = analyze_directory()

    print("=" * 80)
    print("FILE CATEGORIZATION RESULTS")
    print("=" * 80)

    print(f"\nFRAMEWORK FILES ({len(results['framework'])}):")
    for f in sorted(results['framework'])[:20]:
        print(f"  - {f}")
    if len(results['framework']) > 20:
        print(f"  ... and {len(results['framework']) - 20} more")

    print(f"\nCOORDINATION FILES ({len(results['coordination'])}):")
    for f in sorted(results['coordination']):
        print(f"  - {f}")

    print(f"\nSYSTEM FILES ({len(results['system'])}):")
    for f in sorted(results['system']):
        print(f"  - {f}")

    print("\nPROJECT-SPECIFIC FILES:")
    for project, files in sorted(results['project'].items()):
        print(f"  {project}: {len(files)} files")
        for f in sorted(files)[:5]:
            print(f"    - {f}")
        if len(files) > 5:
            print(f"    ... and {len(files) - 5} more")

    print(f"\nUNKNOWN FILES ({len(results['unknown'])}):")
    for f in sorted(results['unknown'])[:20]:
        print(f"  - {f}")
    if len(results['unknown']) > 20:
        print(f"  ... and {len(results['unknown']) - 20} more")

    # Write detailed results to file
    output_file = JARVIS_ROOT / 'Shared-Outputs' / 'file-categorization-results.txt'
    with open(output_file, 'w') as f:
        f.write("FILE CATEGORIZATION FOR MIGRATION\n")
        f.write("=" * 80 + "\n\n")

        f.write(f"FRAMEWORK FILES ({len(results['framework'])}):\n")
        for file in sorted(results['framework']):
            f.write(f"  {file}\n")

        f.write(f"\nCOORDINATION FILES ({len(results['coordination'])}):\n")
        for file in sorted(results['coordination']):
            f.write(f"  {file}\n")

        f.write(f"\nSYSTEM FILES ({len(results['system'])}):\n")
        for file in sorted(results['system']):
            f.write(f"  {file}\n")

        f.write("\nPROJECT-SPECIFIC FILES:\n")
        for project, files in sorted(results['project'].items()):
            f.write(f"\n  {project} ({len(files)} files):\n")
            for file in sorted(files):
                f.write(f"    {file}\n")

        f.write(f"\nUNKNOWN FILES ({len(results['unknown'])}):\n")
        for file in sorted(results['unknown']):
            f.write(f"  {file}\n")

    print(f"\n\nDetailed results written to: {output_file}")
