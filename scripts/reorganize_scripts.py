#!/usr/bin/env python3
"""
Script Reorganization Tool
Moves scripts to appropriate locations and consolidates similar functionality
"""

import json
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent

# Script reorganization rules
REORGANIZATION_RULES = {
    # Project-specific scripts that should be in their project's scripts folder
    'project_specific': {
        'jira_reports': {
            'pattern': ['generate.*jira', 'jira.*report', 'query.*jira'],
            'current_locations': ['Projects/GitHub-MCP-Server/repository-inventory'],
            'target': 'Projects/GitHub-MCP-Server/repository-inventory/scripts',
            'keep_generic': ['generate_jira_security_vulnerability_report.py'],  # Keep generic in root
        },
        'github_reports': {
            'pattern': ['generate.*github', 'github.*report', 'repository.*report'],
            'current_locations': ['scripts', 'Projects/GitHub-MCP-Server'],
            'target': 'Projects/GitHub-MCP-Server/scripts',
        },
        'security_reviews': {
            'pattern': ['security.*review', 'appsec', 'comprehensive.*security'],
            'current_locations': ['scripts'],
            'target': 'Projects/GitHub-Organization-Security/scripts',
        },
    },

    # Reusable scripts that should be in Automation/ or scripts/
    'reusable': {
        'document_converters': {
            'pattern': ['convert.*word', 'convert.*md'],
            'current_locations': ['Automation'],
            'target': 'Automation',  # Already correct, but consolidate
            'consolidate_into': 'jarvis_convert_markdown_to_word',  # MCP tool
        },
        'report_generators': {
            'pattern': ['generate.*report', 'generate.*kpi'],
            'current_locations': ['scripts'],
            'target': 'Automation/report_generators',  # New consolidated location
        },
        'analysis_tools': {
            'pattern': ['analyze.*', 'check.*'],
            'current_locations': ['scripts', 'Automation'],
            'target': 'Automation/analysis_tools',  # New consolidated location
        },
    },
}

def find_scripts_matching_pattern(pattern: str, scripts: list) -> list:
    """Find scripts matching a pattern"""
    import re
    matching = []
    for script in scripts:
        path = script['path'].lower()
        if re.search(pattern, path, re.IGNORECASE):
            matching.append(script)
    return matching

def analyze_reorganization_needs():
    """Analyze what needs to be reorganized"""
    inventory_file = JARVIS_ROOT / 'Shared-Outputs' / 'system' / 'scripts_and_tools_inventory.json'

    if not inventory_file.exists():
        print("ERROR: Run inventory_scripts_and_tools.py first")
        return None

    with open(inventory_file, 'r') as f:
        data = json.load(f)

    scripts = data.get('scripts', [])

    reorganization_plan = {
        'moves': [],
        'consolidations': [],
        'deprecations': [],
    }

    # Analyze project-specific scripts
    for category, rules in REORGANIZATION_RULES['project_specific'].items():
        for pattern in rules['pattern']:
            matching = find_scripts_matching_pattern(pattern, scripts)
            for script in matching:
                path = Path(script['path'])
                str(path.parent)

                # Check if already in correct location
                if 'scripts' in path.parts:
                    continue

                # Check if it's a generic tool that should stay
                if 'keep_generic' in rules:
                    if any(keep in path.name for keep in rules['keep_generic']):
                        continue

                target_dir = JARVIS_ROOT / rules['target']
                target_path = target_dir / path.name

                reorganization_plan['moves'].append({
                    'from': script['path'],
                    'to': str(target_path.relative_to(JARVIS_ROOT)),
                    'reason': f'Project-specific script for {category}',
                    'type': 'project_specific',
                })

    # Analyze reusable scripts for consolidation
    for category, rules in REORGANIZATION_RULES['reusable'].items():
        matching = []
        for pattern in rules['pattern']:
            matching.extend(find_scripts_matching_pattern(pattern, scripts))

        # Group similar scripts
        if len(matching) > 1:
            reorganization_plan['consolidations'].append({
                'category': category,
                'scripts': [s['path'] for s in matching],
                'target': rules['target'],
                'consolidate_into': rules.get('consolidate_into'),
                'count': len(matching),
            })

    return reorganization_plan

def generate_reorganization_report(plan: dict):
    """Generate human-readable reorganization report"""
    report_lines = []
    report_lines.append("# Script Reorganization Plan")
    report_lines.append("")
    report_lines.append(f"**Generated:** {Path(__file__).stat().st_mtime}")
    report_lines.append("")
    report_lines.append("## Summary")
    report_lines.append("")
    report_lines.append(f"- **Scripts to Move:** {len(plan['moves'])}")
    report_lines.append(f"- **Consolidation Opportunities:** {len(plan['consolidations'])}")
    report_lines.append("")

    if plan['moves']:
        report_lines.append("## Scripts to Move")
        report_lines.append("")
        for move in plan['moves']:
            report_lines.append(f"### {Path(move['from']).name}")
            report_lines.append(f"- **From:** `{move['from']}`")
            report_lines.append(f"- **To:** `{move['to']}`")
            report_lines.append(f"- **Reason:** {move['reason']}")
            report_lines.append("")

    if plan['consolidations']:
        report_lines.append("## Consolidation Opportunities")
        report_lines.append("")
        for cons in plan['consolidations']:
            report_lines.append(f"### {cons['category']}")
            report_lines.append(f"- **Scripts:** {cons['count']}")
            report_lines.append(f"- **Target:** `{cons['target']}`")
            if cons.get('consolidate_into'):
                report_lines.append(f"- **Consolidate Into:** {cons['consolidate_into']}")
            report_lines.append("")
            for script in cons['scripts'][:5]:
                report_lines.append(f"  - `{script}`")
            if len(cons['scripts']) > 5:
                report_lines.append(f"  - ... and {len(cons['scripts']) - 5} more")
            report_lines.append("")

    return '\n'.join(report_lines)

def main():
    """Main execution"""
    print("=" * 80)
    print("Script Reorganization Analysis")
    print("=" * 80)
    print()

    plan = analyze_reorganization_needs()
    if not plan:
        return

    # Generate report
    report = generate_reorganization_report(plan)

    output_file = JARVIS_ROOT / 'Shared-Outputs' / 'system' / 'SCRIPT_REORGANIZATION_PLAN.md'
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w') as f:
        f.write(report)

    # Also save JSON
    json_file = JARVIS_ROOT / 'Shared-Outputs' / 'system' / 'script_reorganization_plan.json'
    with open(json_file, 'w') as f:
        json.dump(plan, f, indent=2, default=str)

    print(f"✅ Reorganization plan saved to: {output_file}")
    print(f"✅ JSON plan saved to: {json_file}")
    print()
    print("Summary:")
    print(f"  Scripts to move: {len(plan['moves'])}")
    print(f"  Consolidation opportunities: {len(plan['consolidations'])}")

    if plan['moves']:
        print("\nTop moves:")
        for move in plan['moves'][:5]:
            print(f"  {Path(move['from']).name} → {move['to']}")

if __name__ == '__main__':
    main()
