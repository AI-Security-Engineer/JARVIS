#!/usr/bin/env python3
"""
JARVIS Date Validation Script
Identifies documents with potentially incorrect dates
"""

import re
import subprocess
from pathlib import Path
from datetime import datetime
import sys

def get_current_date():
    """Get current date"""
    result = subprocess.run(
        [sys.executable, 'Automation/get_current_time.py', 'date'],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent
    )
    return result.stdout.strip()

def find_date_patterns(file_path):
    """Find date patterns in a file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Common date patterns
        patterns = [
            (r'(\*\*Created:\*\*|Created:|created:)\s*(\d{4}-\d{2}-\d{2})', 'Created'),
            (r'(\*\*Updated:\*\*|Updated:|updated:)\s*(\d{4}-\d{2}-\d{2})', 'Updated'),
            (r'(\*\*Date:\*\*|Date:|date:)\s*(\d{4}-\d{2}-\d{2})', 'Date'),
            (r'created:\s*["\']?(\d{4}-\d{2}-\d{2})', 'Created (YAML)'),
            (r'updated:\s*["\']?(\d{4}-\d{2}-\d{2})', 'Updated (YAML)'),
        ]

        found_dates = []
        for pattern, label in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                date_str = match.group(2) if len(match.groups()) >= 2 else match.group(1)
                line_num = content[:match.start()].count('\n') + 1
                found_dates.append({
                    'label': label,
                    'date': date_str,
                    'line': line_num,
                    'context': content[max(0, match.start()-30):match.end()+30]
                })

        return found_dates
    except Exception:
        return []

def validate_date(date_str, current_date):
    """Validate if a date is suspicious"""
    try:
        file_date = datetime.strptime(date_str, '%Y-%m-%d')
        current = datetime.strptime(current_date, '%Y-%m-%d')

        # Flag future dates
        if file_date > current:
            return 'FUTURE', 'Date is in the future'

        # Flag placeholder dates (common ones)
        placeholder_dates = ['2025-01-27', '2025-01-01', '2024-01-01']
        if date_str in placeholder_dates and file_date < current:
            return 'PLACEHOLDER', f'Common placeholder date: {date_str}'

        # Flag dates more than 1 year old for "Updated" fields
        # (This is a heuristic - adjust as needed)

        return 'OK', None
    except (ValueError, TypeError, IndexError):
        return 'INVALID', 'Invalid date format'

def scan_directory(directory, current_date):
    """Scan directory for date issues"""
    issues = []
    directory = Path(directory)

    for file_path in directory.rglob('*.md'):
        if '.jarvis' in str(file_path) or 'node_modules' in str(file_path):
            continue

        dates = find_date_patterns(file_path)
        for date_info in dates:
            status, message = validate_date(date_info['date'], current_date)
            if status != 'OK':
                issues.append({
                    'file': str(file_path.relative_to(directory)),
                    'label': date_info['label'],
                    'date': date_info['date'],
                    'line': date_info['line'],
                    'status': status,
                    'message': message,
                    'context': date_info['context']
                })

    # Also check YAML files
    for file_path in directory.rglob('*.yaml'):
        if '.jarvis' in str(file_path):
            continue

        dates = find_date_patterns(file_path)
        for date_info in dates:
            status, message = validate_date(date_info['date'], current_date)
            if status != 'OK':
                issues.append({
                    'file': str(file_path.relative_to(directory)),
                    'label': date_info['label'],
                    'date': date_info['date'],
                    'line': date_info['line'],
                    'status': status,
                    'message': message,
                    'context': date_info['context']
                })

    return issues

def main():
    """Main function"""
    workspace = Path(__file__).parent.parent
    current_date = get_current_date()

    print(f"Current date: {current_date}")
    print(f"Scanning: {workspace}")
    print("=" * 80)

    issues = scan_directory(workspace, current_date)

    if not issues:
        print("✅ No date issues found!")
        return 0

    print(f"\n⚠️  Found {len(issues)} potential date issues:\n")

    # Group by status
    by_status = {}
    for issue in issues:
        status = issue['status']
        if status not in by_status:
            by_status[status] = []
        by_status[status].append(issue)

    for status, status_issues in by_status.items():
        print(f"\n{status} ({len(status_issues)} issues):")
        print("-" * 80)
        for issue in status_issues[:10]:  # Show first 10
            print(f"  {issue['file']}:{issue['line']}")
            print(f"    {issue['label']}: {issue['date']} - {issue['message']}")
            print(f"    Context: ...{issue['context']}...")
            print()

        if len(status_issues) > 10:
            print(f"  ... and {len(status_issues) - 10} more")

    return len(issues)

if __name__ == "__main__":
    sys.exit(main())
