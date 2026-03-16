#!/usr/bin/env python3
"""
Get Cursor Usage Report - Complete Workflow
Uses JARVIS MCP tools to access Cursor dashboard and generate top 10 users report
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from Automation.generate_cursor_usage_report import CursorUsageAnalyzer, generate_markdown_report

def extract_usage_data_via_browser():
    """
    Instructions for using JARVIS browser automation to extract data
    Returns the steps needed
    """
    return {
        "method": "JARVIS Browser Automation",
        "steps": [
            {
                "step": 1,
                "tool": "jarvis_browser_automation",
                "action": "Navigate to Analytics > Usage",
                "url": "https://cursor.com/dashboard/analytics/usage",
                "description": "Navigate to the Usage analytics page which contains user statistics"
            },
            {
                "step": 2,
                "tool": "jarvis_browser_screenshot",
                "action": "Capture page",
                "description": "Take screenshot of the usage page"
            },
            {
                "step": 3,
                "tool": "jarvis_browser_interact",
                "action": "Extract user data",
                "description": "Extract user usage statistics from the page",
                "data_points": [
                    "User names/emails",
                    "Agent edits per user",
                    "Messages sent per user",
                    "Tab completions per user",
                    "Lines of code per user",
                    "AI percentage per user"
                ]
            }
        ],
        "note": "Since authentication is available via JARVIS Framework, the browser automation should work automatically with SSO"
    }

def main():
    """Main execution"""
    print("=" * 80)
    print("Cursor Usage Report - Top 10 Users")
    print("=" * 80)
    print("\nThis script uses JARVIS Framework tools to:")
    print("1. Access Cursor dashboard Analytics > Usage")
    print("2. Extract user usage statistics")
    print("3. Generate categorized report")

    # Check for existing data
    data_file = Path(__file__).parent.parent / 'data' / 'cursor_dashboard_data.json'

    if not data_file.exists() or not json.load(open(data_file)).get('users'):
        print("\n📋 Browser Automation Steps Required:")
        print("=" * 80)
        steps = extract_usage_data_via_browser()
        for step in steps['steps']:
            print(f"\nStep {step['step']}: {step['action']}")
            print(f"  Tool: {step['tool']}")
            print(f"  Description: {step['description']}")

        print("\n" + "=" * 80)
        print("Please use JARVIS browser automation tools to extract the data,")
        print("then save it to:", data_file)
        print("=" * 80)
        return 1

    # Load and process data
    print("\n📊 Loading usage data...")
    with open(data_file, 'r') as f:
        dashboard_data = json.load(f)

    print(f"✅ Loaded data for {len(dashboard_data.get('users', []))} users")

    # Analyze
    print("🔍 Analyzing and categorizing users...")
    analyzer = CursorUsageAnalyzer()
    analyzer.load_dashboard_data(dashboard_data)
    analyzer.categorize_users()
    report_data = analyzer.generate_report_data()

    # Generate reports
    print("📝 Generating reports...")
    output_dir = Path(__file__).parent.parent / 'Shared-Outputs' / 'reports'
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Markdown
    md_path = output_dir / f'cursor_usage_report_top10_{timestamp}.md'
    generate_markdown_report(report_data, str(md_path))
    print(f"✅ Markdown report: {md_path}")

    # JSON
    json_path = output_dir / f'cursor_usage_report_top10_{timestamp}.json'
    with open(json_path, 'w') as f:
        json.dump(report_data, f, indent=2, default=str)
    print(f"✅ JSON report: {json_path}")

    # Print summary
    print("\n" + "=" * 80)
    print("TOP 10 USERS BY CURSOR USAGE")
    print("=" * 80)
    for user in report_data['top_10_users']:
        print(f"\n{user['rank']}. {user['name']} ({user['email']})")
        print(f"   Usage Score: {user['usage_score']:,.0f}")
        print(f"   Agent Edits: {user['agent_edits']:,.0f} | Messages: {user['messages']:,.0f}")
        print(f"   Lines of Code: {user['lines_code']:,.0f} | AI %: {user['ai_percentage']}%")

    print("\n" + "=" * 80)
    print("✅ Report generation complete!")
    print("=" * 80)

    return 0

if __name__ == '__main__':
    sys.exit(main())
