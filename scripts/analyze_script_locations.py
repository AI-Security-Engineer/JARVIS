#!/usr/bin/env python3
"""
Analyze script locations and categorize by scope
Identifies which scripts should be project-specific vs. reusable
"""

import json
from pathlib import Path
from collections import defaultdict

JARVIS_ROOT = Path(__file__).parent.parent

def analyze_script_scope(script_path: str) -> dict:
    """Determine if script is project-specific or reusable"""
    path = Path(script_path)
    parts = path.parts

    scope = {
        'is_project_specific': False,
        'project_name': None,
        'should_be_in_project': False,
        'should_be_reusable': False,
        'current_location': parts[0] if parts else 'root',
        'recommended_location': None,
    }

    # Check if in Projects/ directory
    if 'Projects' in parts:
        project_idx = parts.index('Projects')
        if project_idx + 1 < len(parts):
            scope['project_name'] = parts[project_idx + 1]
            scope['is_project_specific'] = True
            scope['should_be_in_project'] = True
            # Check if it's in a scripts folder within the project
            if 'scripts' not in parts[project_idx + 2:]:
                scope['recommended_location'] = f"Projects/{scope['project_name']}/scripts/{path.name}"
            else:
                scope['recommended_location'] = script_path  # Already in right place

    # Check if in Automation/ or scripts/ (reusable)
    elif parts[0] in ['Automation', 'scripts']:
        scope['should_be_reusable'] = True
        scope['recommended_location'] = script_path  # Already in right place

    # Check if it's a common pattern that should be reusable
    elif any(pattern in path.name.lower() for pattern in ['convert', 'generate', 'analyze', 'migrate']):
        # If it's not date-specific and not project-specific, should be reusable
        if not any(date in path.name.lower() for date in ['2025', '2024', 'november', 'december']):
            scope['should_be_reusable'] = True
            scope['recommended_location'] = f"Automation/{path.name}"

    return scope

def main():
    """Main analysis"""
    inventory_file = JARVIS_ROOT / 'Shared-Outputs' / 'system' / 'scripts_and_tools_inventory.json'

    if not inventory_file.exists():
        print("ERROR: Inventory file not found. Run inventory_scripts_and_tools.py first.")
        return

    with open(inventory_file, 'r') as f:
        data = json.load(f)

    scripts = data.get('scripts', [])

    # Analyze each script
    analysis = {
        'project_specific_misplaced': [],
        'reusable_misplaced': [],
        'correctly_placed': [],
        'consolidation_candidates': defaultdict(list),
    }

    for script in scripts:
        path = script['path']
        scope = analyze_script_scope(path)

        # Check if misplaced
        if scope['should_be_in_project'] and scope['current_location'] not in ['Projects']:
            analysis['project_specific_misplaced'].append({
                'path': path,
                'current': scope['current_location'],
                'recommended': scope['recommended_location'],
                'project': scope['project_name'],
            })
        elif scope['should_be_reusable'] and scope['current_location'] not in ['Automation', 'scripts']:
            analysis['reusable_misplaced'].append({
                'path': path,
                'current': scope['current_location'],
                'recommended': scope['recommended_location'],
            })
        else:
            analysis['correctly_placed'].append(path)

        # Group by function for consolidation
        if script.get('type') == 'python_script':
            funcs = script.get('functions', [])
            for func in funcs:
                if func not in ['main', '__init__']:
                    analysis['consolidation_candidates'][func].append(path)

    # Generate report
    report = {
        'summary': {
            'total_scripts': len(scripts),
            'project_specific_misplaced': len(analysis['project_specific_misplaced']),
            'reusable_misplaced': len(analysis['reusable_misplaced']),
            'correctly_placed': len(analysis['correctly_placed']),
            'consolidation_opportunities': len([k for k, v in analysis['consolidation_candidates'].items() if len(v) > 1]),
        },
        'project_specific_misplaced': analysis['project_specific_misplaced'][:20],
        'reusable_misplaced': analysis['reusable_misplaced'][:20],
        'consolidation_candidates': {
            func: paths[:5]
            for func, paths in list(analysis['consolidation_candidates'].items())[:20]
            if len(paths) > 1
        },
    }

    # Save report
    output_file = JARVIS_ROOT / 'Shared-Outputs' / 'system' / 'script_location_analysis.json'
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)

    print("=" * 80)
    print("Script Location Analysis")
    print("=" * 80)
    print(f"\nTotal Scripts: {report['summary']['total_scripts']}")
    print(f"Project-Specific Misplaced: {report['summary']['project_specific_misplaced']}")
    print(f"Reusable Misplaced: {report['summary']['reusable_misplaced']}")
    print(f"Correctly Placed: {report['summary']['correctly_placed']}")
    print(f"Consolidation Opportunities: {report['summary']['consolidation_opportunities']}")

    if report['project_specific_misplaced']:
        print("\n⚠️  Project-Specific Scripts in Wrong Location:")
        for item in report['project_specific_misplaced'][:10]:
            print(f"  {item['path']}")
            print(f"    Current: {item['current']}")
            print(f"    Should be: {item['recommended']}")

    if report['reusable_misplaced']:
        print("\n⚠️  Reusable Scripts in Wrong Location:")
        for item in report['reusable_misplaced'][:10]:
            print(f"  {item['path']}")
            print(f"    Current: {item['current']}")
            print(f"    Should be: {item['recommended']}")

    print(f"\n✅ Report saved to: {output_file}")

if __name__ == '__main__':
    main()
