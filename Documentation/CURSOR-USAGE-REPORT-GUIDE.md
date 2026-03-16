# Cursor Usage Report Guide

## Overview

This guide explains how to extract Cursor usage data from the dashboard and generate categorized reports showing the top 10 users by usage.

## Quick Start

1. **Extract Data**: Use browser automation to access the Cursor dashboard and extract user usage statistics
2. **Generate Report**: Run the report generator script to create categorized reports

## Step-by-Step Instructions

### Step 1: Extract Usage Data from Dashboard

#### Option A: Using JARVIS Browser Automation

1. Navigate to the Cursor dashboard Analytics > Usage page:
   ```
   https://cursor.com/dashboard/analytics/usage
   ```

2. Authenticate if required (SSO should handle this automatically)

3. Extract user usage data. Look for:
   - User names/emails
   - Agent edits count
   - Messages sent count
   - Tab completions count
   - Lines of code committed
   - AI percentage

4. Save the data to: `data/cursor_dashboard_data.json`

#### Option B: Manual Extraction

1. Open https://cursor.com/dashboard/analytics/usage in your browser
2. Authenticate if needed
3. Copy user usage statistics from the page
4. Format as JSON and save to `data/cursor_dashboard_data.json`

### Step 2: Data Format

The data file should follow this structure:

```json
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
```

**Note**: Metric values can be:
- Numbers (e.g., `1000000`)
- String numbers (e.g., `"1.3M"` will be parsed as 1,300,000)
- The script will automatically parse and normalize these values

### Step 3: Generate Report

Run the workflow script:

```bash
python3 Automation/cursor_usage_report_workflow.py
```

This will:
1. Load the usage data
2. Analyze and categorize users
3. Generate reports in multiple formats:
   - Markdown (`.md`)
   - JSON (`.json`)
   - Excel (`.xlsx`) - if available
   - Word (`.docx`) - if available

Reports are saved to: `Shared-Outputs/reports/`

## Report Contents

### Top 10 Users Table
- Rank
- Name
- Email
- Usage Score (calculated metric)
- Agent Edits
- Messages
- Tab Completions
- Lines of Code
- AI Percentage

### Usage Categories

1. **High Usage Users**: Top 30% of usage scores
2. **Moderate Usage Users**: Middle 30-70% of usage scores
3. **Low Usage Users**: Bottom 30% of usage scores
4. **AI-Heavy Users**: Users with AI percentage ≥ 30%
5. **Code-Heavy Users**: Users with high lines of code relative to messages
6. **Message-Heavy Users**: Users with high message count relative to code

### Summary Statistics
- Total metrics across top 10 users
- Average AI percentage

## Usage Score Calculation

The usage score is calculated as:
```
Usage Score = (Agent Edits × 0.3) + (Messages × 0.2) +
              (Tab Completions × 0.1) + (Lines of Code × 0.4)
```

This weighted formula emphasizes code production while accounting for AI interaction patterns.

## Scripts

### Main Workflow
- `Automation/cursor_usage_report_workflow.py` - Complete workflow script

### Components
- `Automation/generate_cursor_usage_report.py` - Report generator with analyzer
- `Automation/extract_cursor_usage_data.py` - Data extraction helper

## Troubleshooting

### No Data File Found
- Ensure you've extracted data from the dashboard
- Check that `data/cursor_dashboard_data.json` exists
- Verify the JSON format is correct

### No Users in Data
- Check that the `users` array in the JSON file contains user objects
- Verify user objects have the required fields

### Authentication Issues
- Use browser automation tools with SSO
- Ensure you're logged into Cursor in your browser
- Check that you have access to the Analytics > Usage section

## Output Files

Reports are generated with timestamps:
- `cursor_usage_report_top10_YYYYMMDD_HHMMSS.md`
- `cursor_usage_report_top10_YYYYMMDD_HHMMSS.json`
- `cursor_usage_report_top10_YYYYMMDD_HHMMSS.xlsx` (if available)
- `cursor_usage_report_top10_YYYYMMDD_HHMMSS.docx` (if available)

## Framework Compliance

This solution follows JARVIS Framework standards:
- ✅ Uses existing report generator patterns
- ✅ M365-compatible output formats
- ✅ Professional formatting
- ✅ Reuses framework components
- ✅ Follows project organization rules

## Next Steps

1. Extract current usage data from dashboard
2. Run the report generator
3. Review categorized top 10 users
4. Use insights for resource planning and optimization
