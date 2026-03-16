#!/usr/bin/env python3
"""
Extract Cursor Usage Data and Generate Top 10 Users Report
Uses existing JARVIS tools: jarvis_access_cursor_dashboard (upgraded) and GenericReportGenerator
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Automation.generate_cursor_usage_report import CursorUsageAnalyzer, generate_markdown_report
from Automation.report_generators.generic_report_generator import GenericReportGenerator


def main():
    """Main execution - uses existing tools"""
    print("=" * 80)
    print("Cursor Usage Report - Top 10 Users")
    print("Using Existing JARVIS Tools")
    print("=" * 80)

    print("\n📋 Using upgraded jarvis_access_cursor_dashboard tool")
    print("   with page='analytics/usage' to extract user statistics")
    print("\n📊 Will use existing GenericReportGenerator for report generation")

    # Check for data file (will be populated by browser automation)
    data_file = Path(__file__).parent.parent / 'data' / 'cursor_dashboard_data.json'

    if not data_file.exists():
        print(f"\n⚠️  Data file not found: {data_file}")
        print("\nTo extract data:")
        print("1. Use upgraded jarvis_access_cursor_dashboard with:")
        print("   - page='analytics/usage'")
        print("   - use_browser_session=true")
        print("   - extract_stats=true")
        print("2. Execute browser automation orchestration plan")
        print("3. Extract user usage statistics from the page")
        print("4. Save to:", data_file)
        return 1

    # Load data
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            dashboard_data = json.load(f)
    except Exception as e:
        print(f"\n❌ Error loading data: {e}")
        return 1

    if not dashboard_data.get('users'):
        print("\n⚠️  No user data found in dashboard data")
        print("Please ensure user usage statistics were extracted from Analytics > Usage page")
        return 1

    print(f"\n✅ Loaded data for {len(dashboard_data['users'])} users")

    # Analyze using existing CursorUsageAnalyzer
    print("🔍 Analyzing and categorizing users...")
    analyzer = CursorUsageAnalyzer()
    analyzer.load_dashboard_data(dashboard_data)
    analyzer.categorize_users()
    report_data = analyzer.generate_report_data()

    # Generate reports using existing GenericReportGenerator
    print("📝 Generating reports using existing GenericReportGenerator...")
    output_dir = Path(__file__).parent.parent / 'Shared-Outputs' / 'reports'
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Markdown report
    md_path = output_dir / f'cursor_usage_report_top10_{timestamp}.md'
    generate_markdown_report(report_data, str(md_path))
    print(f"✅ Markdown report: {md_path}")

    # JSON report
    json_path = output_dir / f'cursor_usage_report_top10_{timestamp}.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2, default=str)
    print(f"✅ JSON report: {json_path}")

    # Use existing GenericReportGenerator for Excel/Word
    try:
        generator = GenericReportGenerator(
            report_name="Cursor Usage Report - Top 10 Users",
            report_period="Current",
            data_source="cursor_dashboard_analytics"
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
        print(f"⚠️  Could not generate Excel/Word: {e}")

    # Print summary
    print("\n" + "=" * 80)
    print("TOP 10 USERS BY CURSOR USAGE")
    print("=" * 80)
    for user in report_data['top_10_users']:
        print(f"\n{user['rank']}. {user['name']} ({user['email']})")
        print(f"   Usage Score: {user['usage_score']:,.0f}")
        print(f"   Agent Edits: {user['agent_edits']:,.0f} | Messages: {user['messages']:,.0f}")
        print(f"   Lines of Code: {user['lines_code']:,.0f} | AI %: {user['ai_percentage']}%")

    print("\n📊 Categories:")
    print(f"   High Usage: {len(report_data['categories']['high_usage'])} users")
    print(f"   Moderate Usage: {len(report_data['categories']['moderate_usage'])} users")
    print(f"   Low Usage: {len(report_data['categories']['low_usage'])} users")
    print(f"   AI-Heavy: {len(report_data['categories']['ai_heavy_users'])} users")

    print("\n" + "=" * 80)
    print("✅ Report generation complete using existing JARVIS tools!")
    print("=" * 80)

    return 0


if __name__ == '__main__':
    sys.exit(main())
