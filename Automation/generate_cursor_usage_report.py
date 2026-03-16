#!/usr/bin/env python3
"""
Cursor Usage Report Generator
Extracts user usage data from Cursor dashboard and generates categorized reports
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from Automation.report_generators.generic_report_generator import GenericReportGenerator
except ImportError:
    print("Warning: GenericReportGenerator not found, using basic report generation")


class CursorUsageAnalyzer:
    """Analyze and categorize Cursor usage data"""

    def __init__(self):
        self.users = []
        self.categories = {
            'high_usage': [],
            'moderate_usage': [],
            'low_usage': [],
            'ai_heavy': [],
            'code_heavy': [],
            'message_heavy': []
        }

    def load_dashboard_data(self, dashboard_data: Dict[str, Any]) -> None:
        """Load data from Cursor dashboard extraction"""
        # Extract user data from dashboard
        # This will be populated from browser automation results
        if 'users' in dashboard_data:
            self.users = dashboard_data['users']
        elif 'members' in dashboard_data:
            self.users = dashboard_data['members']
        elif 'analytics' in dashboard_data and 'usage' in dashboard_data['analytics']:
            self.users = dashboard_data['analytics']['usage'].get('users', [])
        else:
            # Fallback: try to extract from activity or statistics
            self.users = self._extract_users_from_stats(dashboard_data)

    def _extract_users_from_stats(self, data: Dict[str, Any]) -> List[Dict]:
        """Extract user data from statistics if direct user list not available"""
        users = []

        # Check for leaderboard data
        if 'leaderboard' in data:
            users = data['leaderboard']
        elif 'statistics' in data and 'by_user' in data['statistics']:
            users = data['statistics']['by_user']

        return users

    def categorize_users(self) -> Dict[str, List[Dict]]:
        """Categorize users by usage patterns"""
        if not self.users:
            return self.categories

        # Calculate usage scores for each user
        for user in self.users:
            # Extract metrics (normalize different possible field names)
            agent_edits = self._get_metric(user, ['agent_edits', 'edits', 'agentEdits', 'agent_edits_count'], 0)
            messages = self._get_metric(user, ['messages', 'messages_sent', 'messagesSent', 'chat_messages'], 0)
            tab_completions = self._get_metric(user, ['tab_completions', 'completions', 'tabCompletions'], 0)
            lines_code = self._get_metric(user, ['lines_code', 'lines_of_code', 'linesCode', 'commits'], 0)
            ai_percentage = self._get_metric(user, ['ai_percentage', 'ai_share', 'aiPercentage', 'ai_share_pct'], 0)

            # Calculate total usage score
            usage_score = (
                agent_edits * 0.3 +
                messages * 0.2 +
                tab_completions * 0.1 +
                lines_code * 0.4
            )

            user['usage_score'] = usage_score
            user['agent_edits'] = agent_edits
            user['messages'] = messages
            user['tab_completions'] = tab_completions
            user['lines_code'] = lines_code
            user['ai_percentage'] = ai_percentage

        # Sort by usage score
        sorted_users = sorted(self.users, key=lambda x: x.get('usage_score', 0), reverse=True)

        # Get top 10
        top_10 = sorted_users[:10]

        # Categorize top 10
        if top_10:
            # Calculate thresholds
            max_score = top_10[0].get('usage_score', 0)
            top_10[-1].get('usage_score', 0) if len(top_10) > 1 else 0

            high_threshold = max_score * 0.7
            moderate_threshold = max_score * 0.3

            for user in top_10:
                score = user.get('usage_score', 0)

                # Usage level categories
                if score >= high_threshold:
                    self.categories['high_usage'].append(user)
                elif score >= moderate_threshold:
                    self.categories['moderate_usage'].append(user)
                else:
                    self.categories['low_usage'].append(user)

                # Pattern-based categories
                ai_pct = user.get('ai_percentage', 0)
                if ai_pct >= 30:
                    self.categories['ai_heavy'].append(user)

                if user.get('lines_code', 0) > user.get('messages', 0) * 10:
                    self.categories['code_heavy'].append(user)

                if user.get('messages', 0) > user.get('lines_code', 0) / 10:
                    self.categories['message_heavy'].append(user)

        return self.categories

    def _get_metric(self, user: Dict, field_names: List[str], default: Any = 0) -> Any:
        """Get metric value using multiple possible field names"""
        for field in field_names:
            if field in user:
                value = user[field]
                # Handle string numbers (e.g., "1.3M" -> 1300000)
                if isinstance(value, str):
                    value = self._parse_number_string(value)
                return value
        return default

    def _parse_number_string(self, value: str) -> float:
        """Parse number strings like '1.3M', '2.1K', etc."""
        value = value.strip().upper()
        multipliers = {
            'K': 1000,
            'M': 1000000,
            'B': 1000000000
        }

        for suffix, multiplier in multipliers.items():
            if value.endswith(suffix):
                num_str = value[:-1]
                try:
                    return float(num_str) * multiplier
                except ValueError:
                    return 0

        try:
            return float(value)
        except ValueError:
            return 0

    def generate_report_data(self) -> Dict[str, Any]:
        """Generate structured report data"""
        top_10 = sorted(self.users, key=lambda x: x.get('usage_score', 0), reverse=True)[:10]

        return {
            'metadata': {
                'report_name': 'Cursor Usage Report - Top 10 Users',
                'generated': datetime.now().isoformat(),
                'total_users_analyzed': len(self.users),
                'report_period': 'Current'
            },
            'top_10_users': [
                {
                    'rank': idx + 1,
                    'name': user.get('name', user.get('email', 'Unknown')),
                    'email': user.get('email', 'N/A'),
                    'usage_score': round(user.get('usage_score', 0), 2),
                    'agent_edits': user.get('agent_edits', 0),
                    'messages': user.get('messages', 0),
                    'tab_completions': user.get('tab_completions', 0),
                    'lines_code': user.get('lines_code', 0),
                    'ai_percentage': round(user.get('ai_percentage', 0), 1)
                }
                for idx, user in enumerate(top_10)
            ],
            'categories': {
                'high_usage': [
                    {
                        'name': u.get('name', u.get('email', 'Unknown')),
                        'usage_score': round(u.get('usage_score', 0), 2)
                    }
                    for u in self.categories['high_usage']
                ],
                'moderate_usage': [
                    {
                        'name': u.get('name', u.get('email', 'Unknown')),
                        'usage_score': round(u.get('usage_score', 0), 2)
                    }
                    for u in self.categories['moderate_usage']
                ],
                'low_usage': [
                    {
                        'name': u.get('name', u.get('email', 'Unknown')),
                        'usage_score': round(u.get('usage_score', 0), 2)
                    }
                    for u in self.categories['low_usage']
                ],
                'ai_heavy_users': [
                    {
                        'name': u.get('name', u.get('email', 'Unknown')),
                        'ai_percentage': round(u.get('ai_percentage', 0), 1)
                    }
                    for u in self.categories['ai_heavy']
                ],
                'code_heavy_users': [
                    {
                        'name': u.get('name', u.get('email', 'Unknown')),
                        'lines_code': u.get('lines_code', 0)
                    }
                    for u in self.categories['code_heavy']
                ],
                'message_heavy_users': [
                    {
                        'name': u.get('name', u.get('email', 'Unknown')),
                        'messages': u.get('messages', 0)
                    }
                    for u in self.categories['message_heavy']
                ]
            },
            'summary_statistics': {
                'total_agent_edits': sum(u.get('agent_edits', 0) for u in top_10),
                'total_messages': sum(u.get('messages', 0) for u in top_10),
                'total_tab_completions': sum(u.get('tab_completions', 0) for u in top_10),
                'total_lines_code': sum(u.get('lines_code', 0) for u in top_10),
                'average_ai_percentage': round(
                    sum(u.get('ai_percentage', 0) for u in top_10) / len(top_10) if top_10 else 0,
                    1
                )
            }
        }


def generate_markdown_report(report_data: Dict[str, Any], output_path: str) -> str:
    """Generate Markdown report"""
    md_content = f"""# {report_data['metadata']['report_name']}

**Generated:** {report_data['metadata']['generated']}
**Total Users Analyzed:** {report_data['metadata']['total_users_analyzed']}

---

## Top 10 Users by Cursor Usage

| Rank | Name | Email | Usage Score | Agent Edits | Messages | Tab Completions | Lines of Code | AI % |
|------|------|-------|-------------|-------------|-----------|-----------------|---------------|------|
"""

    for user in report_data['top_10_users']:
        md_content += f"| {user['rank']} | {user['name']} | {user['email']} | {user['usage_score']:,.0f} | {user['agent_edits']:,.0f} | {user['messages']:,.0f} | {user['tab_completions']:,.0f} | {user['lines_code']:,.0f} | {user['ai_percentage']}% |\n"

    md_content += """
---

## Usage Categories

### High Usage Users
"""
    for user in report_data['categories']['high_usage']:
        md_content += f"- **{user['name']}**: Usage Score {user['usage_score']:,.0f}\n"

    md_content += "\n### Moderate Usage Users\n"
    for user in report_data['categories']['moderate_usage']:
        md_content += f"- **{user['name']}**: Usage Score {user['usage_score']:,.0f}\n"

    md_content += "\n### Low Usage Users\n"
    for user in report_data['categories']['low_usage']:
        md_content += f"- **{user['name']}**: Usage Score {user['usage_score']:,.0f}\n"

    md_content += "\n### AI-Heavy Users (AI % ≥ 30%)\n"
    for user in report_data['categories']['ai_heavy_users']:
        md_content += f"- **{user['name']}**: {user['ai_percentage']}% AI-generated code\n"

    md_content += "\n### Code-Heavy Users\n"
    for user in report_data['categories']['code_heavy_users']:
        md_content += f"- **{user['name']}**: {user['lines_code']:,.0f} lines of code\n"

    md_content += "\n### Message-Heavy Users\n"
    for user in report_data['categories']['message_heavy_users']:
        md_content += f"- **{user['name']}**: {user['messages']:,.0f} messages\n"

    md_content += f"""
---

## Summary Statistics

- **Total Agent Edits (Top 10):** {report_data['summary_statistics']['total_agent_edits']:,.0f}
- **Total Messages (Top 10):** {report_data['summary_statistics']['total_messages']:,.0f}
- **Total Tab Completions (Top 10):** {report_data['summary_statistics']['total_tab_completions']:,.0f}
- **Total Lines of Code (Top 10):** {report_data['summary_statistics']['total_lines_code']:,.0f}
- **Average AI Percentage (Top 10):** {report_data['summary_statistics']['average_ai_percentage']}%

---

*Report generated using JARVIS Framework*
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    return output_path


def main():
    """Main execution"""
    print("=" * 80)
    print("Cursor Usage Report Generator")
    print("=" * 80)

    # Check for dashboard data file
    dashboard_data_file = Path(__file__).parent.parent / 'data' / 'cursor_dashboard_data.json'

    if not dashboard_data_file.exists():
        print("\n⚠️  Dashboard data file not found.")
        print("Please run browser automation to extract dashboard data first.")
        print("\nTo extract data:")
        print("1. Use JARVIS browser automation to access https://cursor.com/dashboard")
        print("2. Navigate to Analytics > Usage section")
        print("3. Extract user usage data and save to data/cursor_dashboard_data.json")
        print("\nAlternatively, you can provide dashboard data via command line argument.")
        return 1

    # Load dashboard data
    try:
        with open(dashboard_data_file, 'r', encoding='utf-8') as f:
            dashboard_data = json.load(f)
    except Exception as e:
        print(f"\n❌ Error loading dashboard data: {e}")
        return 1

    # Analyze usage
    analyzer = CursorUsageAnalyzer()
    analyzer.load_dashboard_data(dashboard_data)
    analyzer.categorize_users()

    # Generate report data
    report_data = analyzer.generate_report_data()

    # Generate reports
    output_dir = Path(__file__).parent.parent / 'Shared-Outputs' / 'reports'
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Markdown report
    md_path = output_dir / f'cursor_usage_report_{timestamp}.md'
    generate_markdown_report(report_data, str(md_path))
    print(f"\n✅ Markdown report generated: {md_path}")

    # JSON report
    json_path = output_dir / f'cursor_usage_report_{timestamp}.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2, default=str)
    print(f"✅ JSON report generated: {json_path}")

    # Try to generate Excel/Word using GenericReportGenerator
    try:
        generator = GenericReportGenerator(
            report_name="Cursor Usage Report - Top 10 Users",
            report_period="Current",
            data_source="cursor_dashboard"
        )

        # Convert report data to list format for generator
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
                'AI Percentage': user['ai_percentage']
            })

        results = generator.generate(report_list, formats=['excel', 'word'], output_directory=str(output_dir))

        for format_type, file_path in results.items():
            if file_path:
                print(f"✅ {format_type.upper()} report generated: {file_path}")
    except Exception as e:
        print(f"⚠️  Could not generate Excel/Word reports: {e}")

    print("\n" + "=" * 80)
    print("Report generation complete!")
    print("=" * 80)

    return 0


if __name__ == '__main__':
    sys.exit(main())
