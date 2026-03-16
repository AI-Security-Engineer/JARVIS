#!/usr/bin/env python3
"""
Cursor Usage Report Workflow
Complete workflow to extract Cursor usage data and generate categorized reports
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Automation.generate_cursor_usage_report import CursorUsageAnalyzer, generate_markdown_report


def extract_via_browser_automation():
    """
    Instructions for using browser automation to extract data
    Returns orchestration plan
    """
    print("\n" + "=" * 80)
    print("BROWSER AUTOMATION INSTRUCTIONS")
    print("=" * 80)
    print("""
To extract Cursor usage data, follow these steps:

1. Use JARVIS browser automation to navigate to:
   https://cursor.com/dashboard/analytics/usage

2. After authentication, look for:
   - User list/leaderboard
   - Usage statistics per user
   - Metrics: Agent Edits, Messages, Tab Completions, Lines of Code, AI %

3. Extract the data and save to: data/cursor_dashboard_data.json

4. The data format should be:
   {
     "users": [
       {
         "name": "User Name",
         "email": "user@example.com",
         "agent_edits": 1000000,
         "messages": 5000,
         "tab_completions": 2000,
         "lines_code": 50000,
         "ai_percentage": 25.5
       }
     ],
     "extracted_at": "2026-01-22T17:00:00Z"
   }

Alternatively, you can use the Cursor dashboard API if available, or manually
copy the data from the dashboard and format it as JSON.
""")

    return {
        "steps": [
            {
                "step": 1,
                "action": "Navigate to Analytics > Usage",
                "url": "https://cursor.com/dashboard/analytics/usage",
                "description": "Navigate to the Usage analytics page"
            },
            {
                "step": 2,
                "action": "Extract user data",
                "description": "Extract user usage statistics from the page",
                "data_points": [
                    "User names/emails",
                    "Agent edits count",
                    "Messages sent",
                    "Tab completions",
                    "Lines of code",
                    "AI percentage"
                ]
            },
            {
                "step": 3,
                "action": "Save to JSON",
                "file": "data/cursor_dashboard_data.json",
                "description": "Save extracted data to JSON file"
            }
        ]
    }


def main():
    """Main workflow execution"""
    print("=" * 80)
    print("Cursor Usage Report Workflow")
    print("=" * 80)

    data_file = Path(__file__).parent.parent / 'data' / 'cursor_dashboard_data.json'

    # Check if data exists
    if not data_file.exists():
        print("\n⚠️  Dashboard data file not found.")
        print(f"Expected location: {data_file}")

        # Show extraction instructions
        extract_via_browser_automation()

        # Create sample structure
        sample_data = {
            "users": [],
            "extracted_at": datetime.now().isoformat(),
            "source": "cursor_dashboard_analytics",
            "note": "Replace this with actual extracted data"
        }

        data_file.parent.mkdir(parents=True, exist_ok=True)
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, indent=2)

        print(f"\n✅ Created sample data file: {data_file}")
        print("\nPlease extract data from the dashboard and update this file, then run this script again.")
        return 1

    # Load and validate data
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            dashboard_data = json.load(f)

        if not dashboard_data.get('users') or len(dashboard_data.get('users', [])) == 0:
            print("\n⚠️  No user data found in dashboard data file.")
            print("Please extract user usage data from the dashboard and update the file.")
            return 1

        print(f"\n✅ Loaded data for {len(dashboard_data['users'])} users")

    except Exception as e:
        print(f"\n❌ Error loading dashboard data: {e}")
        return 1

    # Analyze and generate report
    print("\n📊 Analyzing usage data...")
    analyzer = CursorUsageAnalyzer()
    analyzer.load_dashboard_data(dashboard_data)
    analyzer.categorize_users()

    print("📝 Generating report data...")
    report_data = analyzer.generate_report_data()

    # Generate reports
    output_dir = Path(__file__).parent.parent / 'Shared-Outputs' / 'reports'
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Markdown report
    md_path = output_dir / f'cursor_usage_report_top10_{timestamp}.md'
    generate_markdown_report(report_data, str(md_path))
    print(f"\n✅ Markdown report: {md_path}")

    # JSON report
    json_path = output_dir / f'cursor_usage_report_top10_{timestamp}.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2, default=str)
    print(f"✅ JSON report: {json_path}")

    # Try Excel/Word generation
    try:
        from Automation.report_generators.generic_report_generator import GenericReportGenerator

        generator = GenericReportGenerator(
            report_name="Cursor Usage Report - Top 10 Users",
            report_period="Current",
            data_source="cursor_dashboard"
        )

        # Convert to list format
        report_list = []
        for user in report_data['top_10_users']:
            report_list.append({
                'Rank': user['rank'],
                'Name': user['name'],
                'Email': user['email'],
                'Usage Score': user['usage_score'],
                'Agent Edits': user['agent_edits'],
                'Messages': user['messages'],
                'Tab Completions': user['tab_completions'],
                'Lines of Code': user['lines_code'],
                'AI Percentage': f"{user['ai_percentage']}%"
            })

        results = generator.generate(
            report_list,
            formats=['excel', 'word'],
            output_directory=str(output_dir)
        )

        for format_type, file_path in results.items():
            if file_path:
                print(f"✅ {format_type.upper()} report: {file_path}")

    except Exception as e:
        print(f"⚠️  Could not generate Excel/Word reports: {e}")
        print("   Markdown and JSON reports are available.")

    # Print summary
    print("\n" + "=" * 80)
    print("REPORT SUMMARY")
    print("=" * 80)
    print("\nTop 10 Users by Usage Score:")
    for user in report_data['top_10_users'][:5]:
        print(f"  {user['rank']}. {user['name']} - Score: {user['usage_score']:,.0f}")

    print("\n📊 Categories:")
    print(f"  High Usage: {len(report_data['categories']['high_usage'])} users")
    print(f"  Moderate Usage: {len(report_data['categories']['moderate_usage'])} users")
    print(f"  Low Usage: {len(report_data['categories']['low_usage'])} users")
    print(f"  AI-Heavy: {len(report_data['categories']['ai_heavy_users'])} users")

    print("\n" + "=" * 80)
    print("✅ Report generation complete!")
    print("=" * 80)

    return 0


if __name__ == '__main__':
    sys.exit(main())
