#!/usr/bin/env python3
"""
Quick repository count verification script.
Checks current repository count across all organizations without full scan.
"""

import os
import sys
from github import Github
from datetime import datetime

def get_repository_count():
    """Get current repository count from GitHub API."""

    # Token from single source: jarvis-credentials/credentials.env (source Automation/load-credentials.sh)
    token = (
        os.environ.get('GITHUB_WORK_TOKEN')
        or os.environ.get('GITHUB_ENTERPRISE_ADMIN_TOKEN')
        or os.environ.get('GITHUB_PERSONAL_ACCESS_TOKEN')
        or os.environ.get('GITHUB_TOKEN')
    )
    if not token:
        print("❌ Error: GitHub token not set. Set in jarvis-credentials/credentials.env and source Automation/load-credentials.sh")
        return None

    try:
        # Initialize GitHub client
        g = Github(token)

        # Get enterprise organizations
        # Note: This requires enterprise admin access
        orgs = [
            'candescent-mulesoft',
            'dfh-corp-it',
            'dfh-digital-insight',
            'dfh-swt-banking-DRYRUN',
            'dfh-swt-sre-DRYRUN',
            'dfh-it-cio',
            'dfh-swt-ett',
            'dfh-swt-appsec',
            'dfh-swt-sit',
            'dfh-swt-banking-CLEAN-DRYRUN',
            'dfh-swt-banking-CLEAN-RUN',
            'dfh-swt-sre-dryrun2',
            'dfh-swt-sre-dryrun3',
            'dfh-swt-banking',
            'dfh-swt-sre',
            'dfh-ciso2',
            'dfh-candescent-ui',
            'dfh-swt-banking-misc',
            'IT-Infrastructure-and-InfoSec',
            'dfh-sre',
            'dfh-ps-banking',
            'dfh-ps-automation',
            'dfh-admin-experience',
            'dfh-sales-onboarding',
            'dfh-itce',
            'dfh-itai'
        ]

        total_repos = 0
        org_counts = {}

        print(f"🔍 Checking repository counts as of {datetime.now().isoformat()}")
        print(f"   Scanning {len(orgs)} organizations...\n")

        for org_name in orgs:
            try:
                org = g.get_organization(org_name)
                repos = org.get_repos(type='all')  # all = public + private
                repo_count = repos.totalCount
                org_counts[org_name] = repo_count
                total_repos += repo_count
                print(f"   ✅ {org_name}: {repo_count} repositories")
            except Exception as e:
                print(f"   ⚠️  {org_name}: Error - {str(e)}")
                org_counts[org_name] = 0

        print("\n📊 Summary:")
        print(f"   Total Repositories: {total_repos}")
        print("   Previous Count (Dec 30): 9,018")
        print(f"   Difference: {total_repos - 9018:+d}")

        if total_repos != 9018:
            print("\n⚠️  WARNING: Repository count has changed!")
            if total_repos > 9018:
                print(f"   {total_repos - 9018} new repositories detected")
            else:
                print(f"   {9018 - total_repos} repositories removed/archived")
        else:
            print("\n✅ Repository count matches previous scan (9,018)")

        return {
            'current_count': total_repos,
            'previous_count': 9018,
            'difference': total_repos - 9018,
            'org_counts': org_counts,
            'check_date': datetime.now().isoformat()
        }

    except Exception as e:
        print(f"❌ Error connecting to GitHub API: {e}")
        return None

if __name__ == '__main__':
    result = get_repository_count()
    if result:
        print("\n✅ Verification complete")
        print(f"   Check date: {result['check_date']}")
    else:
        print("\n❌ Verification failed")
        sys.exit(1)
