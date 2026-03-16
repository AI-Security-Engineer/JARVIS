#!/usr/bin/env python3
"""
Generate a comprehensive repository report in JSON format optimized for cursor-agent ingestion.
"""

import yaml
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

def load_repository_inventory(inventory_path):
    """Load the repository inventory YAML file."""
    with open(inventory_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def generate_agent_report(inventory_data):
    """Generate a comprehensive report optimized for AI agent ingestion."""

    # Extract statistics
    stats = inventory_data.get('statistics', {})
    orgs = inventory_data.get('organizations', {})
    repos = inventory_data.get('repositories', [])

    # Build organization summary
    org_summary = []
    for org_name, org_data in orgs.items():
        org_summary.append({
            'name': org_name,
            'total_repos': org_data.get('total', 0),
            'active_repos': org_data.get('active', 0),
            'archived_repos': org_data.get('archived', 0),
            'private_repos': org_data.get('private', 0),
            'internal_repos': org_data.get('internal', 0)
        })

    # Build repository list with key metadata
    repo_list = []
    for repo in repos:
        repo_entry = {
            'name': repo.get('name', ''),
            'full_name': repo.get('full_name', ''),
            'organization': repo.get('full_name', '').split('/')[0] if '/' in repo.get('full_name', '') else '',
            'url': f"https://github.com/{repo.get('full_name', '')}",
            'archived': repo.get('archived', False),
            'private': repo.get('private', True),
            'visibility': repo.get('visibility', 'private'),
            'language': repo.get('language', ''),
            'default_branch': repo.get('default_branch', 'main'),
            'description': repo.get('description', ''),
            'topics': repo.get('topics', []),
            'created_at': repo.get('created_at', ''),
            'updated_at': repo.get('updated_at', ''),
            'pushed_at': repo.get('pushed_at', ''),
            'has_issues': repo.get('has_issues', False),
            'has_projects': repo.get('has_projects', False),
            'has_wiki': repo.get('has_wiki', False),
            'stargazers_count': repo.get('stargazers_count', 0),
            'forks_count': repo.get('forks_count', 0),
            'disabled': repo.get('disabled', False),
            'fork': repo.get('fork', False)
        }
        repo_list.append(repo_entry)

    # Calculate additional statistics
    language_distribution = defaultdict(int)
    archived_count = 0
    active_count = 0
    internal_count = 0

    for repo in repos:
        lang = repo.get('language', 'None')
        language_distribution[lang] += 1
        if repo.get('archived', False):
            archived_count += 1
        else:
            active_count += 1
        if repo.get('visibility') == 'internal':
            internal_count += 1

    # Build the comprehensive report
    report = {
        'metadata': {
            'report_generated': datetime.now().isoformat(),
            'source_file': 'enterprise-repository-inventory.yaml',
            'discovery_date': inventory_data.get('discovery_date', ''),
            'token_account': inventory_data.get('token_account', ''),
            'access_level': inventory_data.get('access_level', '')
        },
        'summary_statistics': {
            'total_repositories': stats.get('total_repos', 0),
            'total_organizations': stats.get('total_orgs', 0),
            'active_repositories': stats.get('active_repos', 0),
            'archived_repositories': stats.get('archived_repos', 0),
            'private_repositories': stats.get('private_repos', 0),
            'internal_repositories': stats.get('internal_repos', 0),
            'public_repositories': stats.get('public_repos', 0),
            'discovery_errors': stats.get('discovery_errors', [])
        },
        'language_distribution': dict(sorted(language_distribution.items(), key=lambda x: x[1], reverse=True)),
        'organizations': {
            'count': len(org_summary),
            'summary': sorted(org_summary, key=lambda x: x['total_repos'], reverse=True),
            'by_name': {org['name']: org for org in org_summary}
        },
        'repositories': {
            'count': len(repo_list),
            'list': repo_list,
            'by_organization': {},
            'by_language': {},
            'by_status': {
                'active': [r for r in repo_list if not r['archived']],
                'archived': [r for r in repo_list if r['archived']],
                'internal': [r for r in repo_list if r['visibility'] == 'internal'],
                'private': [r for r in repo_list if r['visibility'] == 'private']
            }
        }
    }

    # Organize repositories by organization
    for repo in repo_list:
        org = repo['organization']
        if org not in report['repositories']['by_organization']:
            report['repositories']['by_organization'][org] = []
        report['repositories']['by_organization'][org].append(repo)

    # Organize repositories by language
    for repo in repo_list:
        lang = repo['language'] or 'None'
        if lang not in report['repositories']['by_language']:
            report['repositories']['by_language'][lang] = []
        report['repositories']['by_language'][lang].append(repo)

    return report

def main():
    """Main execution function."""
    # Paths
    inventory_path = Path('/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-Organization-Security/reports/enterprise-repository-inventory.yaml')
    output_path = Path('/home/augustine/Cursor_Projects/JARVIS/REPOSITORY-REPORT-FOR-AGENT.json')

    print(f"Loading repository inventory from: {inventory_path}")
    inventory_data = load_repository_inventory(inventory_path)

    print("Generating agent-optimized report...")
    report = generate_agent_report(inventory_data)

    print(f"Writing report to: {output_path}")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("\n✅ Report generated successfully!")
    print(f"   Total repositories: {report['summary_statistics']['total_repositories']}")
    print(f"   Total organizations: {report['summary_statistics']['total_organizations']}")
    print(f"   Active repositories: {report['summary_statistics']['active_repositories']}")
    print(f"   Archived repositories: {report['summary_statistics']['archived_repositories']}")
    print(f"\n   Report saved to: {output_path}")

if __name__ == '__main__':
    main()
