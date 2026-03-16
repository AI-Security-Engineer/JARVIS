#!/usr/bin/env python3
"""
Extract Cursor Usage Data and Generate Report
Uses JARVIS browser automation to access Cursor dashboard Analytics > Usage
and generate categorized top 10 users report
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# This script will be called after browser automation extracts the data
# The browser automation should navigate to:
# https://cursor.com/dashboard/analytics/usage
# and extract user usage statistics

def main():
    """Main execution - expects data from browser automation"""
    print("=" * 80)
    print("Cursor Usage Report Generator")
    print("=" * 80)

    # Import the report generator
    sys.path.insert(0, str(Path(__file__).parent))
    from generate_cursor_usage_report import CursorUsageAnalyzer, generate_markdown_report

    data_file = Path(__file__).parent.parent / 'data' / 'cursor_dashboard_data.json'

    if not data_file.exists():
        print(f"\n⚠️  Data file not found: {data_file}")
        print("\nPlease use browser automation to extract data from:")
        print("https://cursor.com/dashboard/analytics/usage")
        return 1

    # Load data
    with open(data_file, 'r') as f:
        dashboard_data = json.load(f)

    # Analyze
    analyzer = CursorUsageAnalyzer()
    analyzer.load_dashboard_data(dashboard_data)
    analyzer.categorize_users()
    report_data = analyzer.generate_report_data()

    # Generate reports
    output_dir = Path(__file__).parent.parent / 'Shared-Outputs' / 'reports'
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    md_path = output_dir / f'cursor_usage_report_top10_{timestamp}.md'
    generate_markdown_report(report_data, str(md_path))

    print(f"\n✅ Report generated: {md_path}")
    return 0

if __name__ == '__main__':
    sys.exit(main())
