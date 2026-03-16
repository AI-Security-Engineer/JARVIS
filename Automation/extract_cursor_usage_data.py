#!/usr/bin/env python3
"""
Extract Cursor Usage Data from Dashboard
Uses browser automation to navigate to Analytics > Usage and extract user statistics
"""

import json
from pathlib import Path
from datetime import datetime

# Instructions for manual browser automation or MCP tool usage
INSTRUCTIONS = """
To extract Cursor usage data, you need to:

1. Navigate to https://cursor.com/dashboard
2. Authenticate if required (SSO should handle this)
3. Navigate to Analytics > Usage section
4. Extract user usage data from the page

The data should include:
- User names/emails
- Agent edits count
- Messages sent count
- Tab completions count
- Lines of code committed
- AI percentage

You can use JARVIS browser automation tools:
- jarvis_browse_page with url="https://cursor.com/dashboard/analytics/usage"
- jarvis_browser_screenshot to capture the page
- jarvis_browser_interact to extract data

Or manually extract the data and save it to data/cursor_dashboard_data.json in this format:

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
  "extracted_at": "2026-01-22T17:00:00Z",
  "source": "cursor_dashboard_analytics"
}
"""

def create_sample_data_file():
    """Create a sample data file structure"""
    sample_data = {
        "users": [],
        "extracted_at": datetime.now().isoformat(),
        "source": "cursor_dashboard_analytics",
        "note": "This is a placeholder. Replace with actual extracted data from dashboard."
    }

    data_dir = Path(__file__).parent.parent / 'data'
    data_dir.mkdir(exist_ok=True)

    output_file = data_dir / 'cursor_dashboard_data.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, indent=2)

    print(f"✅ Created sample data file: {output_file}")
    print("\n" + "=" * 80)
    print("NEXT STEPS:")
    print("=" * 80)
    print(INSTRUCTIONS)
    print("\nOnce you have the data, run:")
    print(f"  python3 {Path(__file__).parent / 'generate_cursor_usage_report.py'}")


if __name__ == '__main__':
    print("=" * 80)
    print("Cursor Usage Data Extractor")
    print("=" * 80)
    print("\nThis script helps set up data extraction from Cursor dashboard.")
    print("\nSince the dashboard requires authentication, you'll need to:")
    print("1. Use browser automation tools to access the dashboard")
    print("2. Navigate to Analytics > Usage")
    print("3. Extract user usage statistics")
    print("4. Save the data to data/cursor_dashboard_data.json")

    create_sample_data_file()
