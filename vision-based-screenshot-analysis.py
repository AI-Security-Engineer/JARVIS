#!/usr/bin/env python3
"""
Vision-Based Screenshot Analysis using Cursor's Built-in Capabilities

This script creates a structured analysis template that can be filled in
by reading screenshots with Cursor's vision capabilities.

The agent will:
1. Read each screenshot
2. Extract visible metadata
3. Update assessment files with extracted data
"""

import yaml
import json
from pathlib import Path
from datetime import datetime

# Paths
ASSESSMENTS_DIR = Path("/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-Organization-Security/reports/assessments")
SCREENSHOTS_DIR = Path("/tmp/cursor/screenshots")
DUPLICATE_REPORT = Path("/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-Organization-Security/reports/screenshot-duplicates-report.yaml")
OUTPUT_DIR = Path("/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-Organization-Security/reports/vision-analysis")

def load_yaml(file_path):
    """Load YAML file"""
    with open(file_path, 'r') as f:
        return yaml.safe_load(f)

def save_yaml(file_path, data):
    """Save YAML file"""
    with open(file_path, 'w') as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)

def save_json(file_path, data):
    """Save JSON file"""
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)

def get_unique_screenshots():
    """Get list of unique (non-duplicate) screenshots"""
    duplicate_data = load_yaml(DUPLICATE_REPORT)
    duplicate_groups = duplicate_data.get('duplicate_groups', [])

    # Build set of all duplicate files
    duplicate_files = set()
    for group in duplicate_groups:
        files = group.get('files', [])
        duplicate_files.update(files)

    # Get all screenshot files
    all_screenshots = list(SCREENSHOTS_DIR.glob("repo-*.png"))

    # Filter to unique only
    unique_screenshots = []
    for screenshot in all_screenshots:
        if screenshot.name not in duplicate_files:
            unique_screenshots.append(screenshot)

    return unique_screenshots, duplicate_files

def create_analysis_template():
    """Create template for vision-based analysis"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    unique_screenshots, duplicate_files = get_unique_screenshots()

    print("=" * 80)
    print("Vision-Based Screenshot Analysis - Template Generator")
    print("=" * 80)
    print("\n📊 Screenshot Status:")
    print(f"  - Total screenshots: {len(list(SCREENSHOTS_DIR.glob('repo-*.png')))}")
    print(f"  - Duplicate screenshots: {len(duplicate_files)}")
    print(f"  - Unique screenshots: {len(unique_screenshots)}")

    # Create analysis queue for unique screenshots
    analysis_queue = {
        'generated': datetime.now().isoformat(),
        'total_unique_screenshots': len(unique_screenshots),
        'analysis_method': 'cursor_vision',
        'screenshots_to_analyze': []
    }

    for screenshot in sorted(unique_screenshots):
        repo_name = screenshot.stem.replace('repo-', '')

        # Find corresponding assessment file
        assessment_file = ASSESSMENTS_DIR / f"dfh-swt-banking-DRYRUN_{repo_name}_assessment.yaml"

        if assessment_file.exists():
            analysis_item = {
                'repository_name': repo_name,
                'screenshot_path': str(screenshot),
                'assessment_file': str(assessment_file),
                'status': 'pending',
                'analyzed': False
            }
            analysis_queue['screenshots_to_analyze'].append(analysis_item)

    # Save analysis queue
    queue_file = OUTPUT_DIR / "vision-analysis-queue.json"
    save_json(queue_file, analysis_queue)

    print(f"\n✅ Analysis queue created: {queue_file}")
    print(f"\n📋 Ready to analyze {len(analysis_queue['screenshots_to_analyze'])} unique screenshots")
    print("\n" + "=" * 80)
    print("Extraction Template (per screenshot):")
    print("=" * 80)
    print("""
From each screenshot, extract:

1. Repository Basics:
   - Visibility (Public/Private/Internal)
   - Description
   - Topics/Tags
   - Default branch
   - Branch count
   - Tag count
   - Commit count
   - Last commit date

2. Languages:
   - Primary language and percentage
   - Secondary languages and percentages

3. Repository Metrics:
   - Stars
   - Watchers
   - Forks

4. Content Indicators:
   - README present (yes/no)
   - License file visible
   - Security policy visible
   - Contributing guidelines visible

5. Activity Indicators:
   - Recent activity (commits, PRs, issues)
   - Archive status
   - Last update date

6. Security Indicators (if visible):
   - Branch protection indicators
   - Security tab presence
   - Dependabot alerts
   - Code scanning alerts
    """)
    print("=" * 80)

    return analysis_queue

def main():
    analysis_queue = create_analysis_template()

    print("\n📝 Next Steps:")
    print("  1. Agent will read each screenshot using Cursor vision")
    print("  2. Extract metadata according to template")
    print("  3. Update assessment YAML files with extracted data")
    print("  4. Mark each screenshot as 'analyzed' in queue")
    print(f"\n⏱️  Estimated time: {len(analysis_queue['screenshots_to_analyze']) * 0.5:.1f} minutes")

if __name__ == "__main__":
    main()
