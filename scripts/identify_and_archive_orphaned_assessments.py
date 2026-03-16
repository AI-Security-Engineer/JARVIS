#!/usr/bin/env python3
"""
Identify and Archive Orphaned Assessment Files

Identifies assessment files for repositories that:
1. Don't exist in the JSON report (deleted repos)
2. Return 404 from GitHub API (confirmed deleted)

Archives them to an 'orphaned' directory for review.
"""

import json
import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict

try:
    from github import Github
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False
    print("⚠️  Warning: PyGithub not available. Will only check against JSON report.")
    print("   Install with: pip install PyGithub")

class OrphanedAssessmentFinder:
    """Find and archive orphaned assessment files."""

    def __init__(self, json_report_path: str, assessments_dir: str, archive_dir: str = None):
        self.json_report_path = Path(json_report_path)
        self.assessments_dir = Path(assessments_dir)
        self.archive_dir = Path(archive_dir) if archive_dir else self.assessments_dir / 'orphaned'
        self.archive_dir.mkdir(parents=True, exist_ok=True)

        self.json_data = None
        self.github_client = None
        self.orphaned_files = []

    def initialize_github(self):
        """Initialize GitHub API client."""
        if not GITHUB_AVAILABLE:
            return False

        token = (
            os.environ.get('GITHUB_WORK_TOKEN')
            or os.environ.get('GITHUB_PERSONAL_ACCESS_TOKEN')
            or os.environ.get('GITHUB_ENTERPRISE_ADMIN_TOKEN')
            or os.environ.get('GITHUB_TOKEN')
        )
        if not token:
            print("⚠️  GitHub token not found. Will only check against JSON report.")
            return False

        try:
            self.github_client = Github(token)
            return True
        except Exception as e:
            print(f"⚠️  Failed to initialize GitHub client: {e}")
            return False

    def load_json_report(self):
        """Load JSON report to get list of valid repositories."""
        if not self.json_report_path.exists():
            raise FileNotFoundError(f"JSON report not found: {self.json_report_path}")

        with open(self.json_report_path) as f:
            self.json_data = json.load(f)

        # Build set of valid repo identifiers
        json_repos = self.json_data.get('repositories', {}).get('list', [])
        valid_repos = set()

        for repo in json_repos:
            org = repo.get('organization', '')
            name = repo.get('name', '')
            if org and name:
                # Format: org_repo
                valid_repos.add(f"{org}_{name}")

        print(f"Loaded {len(valid_repos):,} valid repositories from JSON report")
        return valid_repos

    def find_orphaned_files(self, verify_with_api: bool = True) -> List[Dict]:
        """Find orphaned assessment files."""
        print("\n" + "="*80)
        print("IDENTIFYING ORPHANED ASSESSMENT FILES")
        print("="*80)

        # Load valid repos
        valid_repos = self.load_json_report()

        # Get all assessment files
        assessment_files = list(self.assessments_dir.glob("*_assessment.yaml"))
        print(f"Total assessment files: {len(assessment_files):,}")

        orphaned = []

        for assessment_file in assessment_files:
            # Extract repo identifier from filename
            # Format: {org}_{repo}_assessment.yaml
            stem = assessment_file.stem.replace('_assessment', '')

            if stem not in valid_repos:
                # Not in JSON report - check if it's a deleted repo
                orphan_info = {
                    'file': str(assessment_file),
                    'filename': assessment_file.name,
                    'repo_identifier': stem,
                    'reason': 'not_in_json',
                    'verified_404': False
                }

                # Verify against API if available
                if verify_with_api and self.github_client:
                    parts = stem.split('_', 1)
                    if len(parts) == 2:
                        org, repo_name = parts
                        try:
                            self.github_client.get_repo(f"{org}/{repo_name}")
                            # Repo exists - may be naming mismatch
                            orphan_info['reason'] = 'naming_mismatch'
                            orphan_info['api_status'] = 'exists'
                        except Exception as e:
                            error_str = str(e)
                            if '404' in error_str or 'Not Found' in error_str:
                                orphan_info['verified_404'] = True
                                orphan_info['api_status'] = '404_not_found'
                            else:
                                orphan_info['api_status'] = f'error: {str(e)[:50]}'
                else:
                    orphan_info['api_status'] = 'not_verified'

                orphaned.append(orphan_info)

        print(f"\nOrphaned files found: {len(orphaned):,}")

        # Count by reason
        by_reason = {}
        for orphan in orphaned:
            reason = orphan.get('reason', 'unknown')
            by_reason[reason] = by_reason.get(reason, 0) + 1

        print("\nBreakdown by reason:")
        for reason, count in sorted(by_reason.items(), key=lambda x: x[1], reverse=True):
            print(f"   {reason}: {count}")

        # Count verified 404s
        verified_404s = [o for o in orphaned if o.get('verified_404')]
        if verified_404s:
            print(f"\nVerified as 404 (confirmed deleted): {len(verified_404s):,}")

        self.orphaned_files = orphaned
        return orphaned

    def archive_orphaned_files(self, dry_run: bool = True) -> Dict:
        """Archive orphaned files to orphaned directory."""
        print("\n" + "="*80)
        print("ARCHIVING ORPHANED FILES")
        print("="*80)

        if not self.orphaned_files:
            print("No orphaned files to archive")
            return {'archived': 0, 'skipped': 0}

        archived = 0
        skipped = 0
        errors = 0

        # Create archive subdirectory with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        archive_subdir = self.archive_dir / f'archive_{timestamp}'

        if not dry_run:
            archive_subdir.mkdir(parents=True, exist_ok=True)
            print(f"Archive directory: {archive_subdir}")
        else:
            print(f"[DRY RUN] Would archive to: {archive_subdir}")

        for orphan in self.orphaned_files:
            source_file = Path(orphan['file'])

            if not source_file.exists():
                skipped += 1
                continue

            dest_file = archive_subdir / source_file.name

            try:
                if not dry_run:
                    shutil.move(str(source_file), str(dest_file))
                    archived += 1
                    print(f"   ✅ Archived: {source_file.name}")
                else:
                    print(f"   [DRY RUN] Would archive: {source_file.name}")
            except Exception as e:
                errors += 1
                print(f"   ❌ Error archiving {source_file.name}: {e}")

        result = {
            'archived': archived,
            'skipped': skipped,
            'errors': errors,
            'total_orphaned': len(self.orphaned_files),
            'archive_dir': str(archive_subdir) if not dry_run else f"[DRY RUN] {archive_subdir}"
        }

        print("\nSummary:")
        print(f"   Archived: {archived}")
        print(f"   Skipped: {skipped}")
        print(f"   Errors: {errors}")

        return result

    def generate_report(self, output_file: str = None):
        """Generate report of orphaned files."""
        if not output_file:
            output_file = self.archive_dir / f'orphaned_assessments_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

        report = {
            'timestamp': datetime.now().isoformat(),
            'json_report': str(self.json_report_path),
            'assessments_dir': str(self.assessments_dir),
            'total_orphaned': len(self.orphaned_files),
            'orphaned_files': self.orphaned_files
        }

        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\nReport saved to: {output_file}")
        return output_file


def main():
    """Main execution."""
    import argparse

    parser = argparse.ArgumentParser(description='Identify and archive orphaned assessment files')
    parser.add_argument('--json-report',
                       default='/home/augustine/Cursor_Projects/JARVIS/REPOSITORY-REPORT-FOR-AGENT.json',
                       help='Path to JSON repository report')
    parser.add_argument('--assessments',
                       default='/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-Organization-Security/reports/assessments',
                       help='Path to assessments directory')
    parser.add_argument('--archive-dir',
                       default=None,
                       help='Directory to archive orphaned files (default: assessments/orphaned)')
    parser.add_argument('--dry-run',
                       action='store_true',
                       help='Dry run - don\'t actually move files')
    parser.add_argument('--no-api-verify',
                       action='store_true',
                       help='Skip API verification (faster)')

    args = parser.parse_args()

    finder = OrphanedAssessmentFinder(
        json_report_path=args.json_report,
        assessments_dir=args.assessments,
        archive_dir=args.archive_dir
    )

    # Initialize GitHub if not skipping API verification
    if not args.no_api_verify:
        finder.initialize_github()

    # Find orphaned files
    orphaned = finder.find_orphaned_files(verify_with_api=not args.no_api_verify)

    # Generate report
    finder.generate_report()

    # Archive files
    if orphaned:
        result = finder.archive_orphaned_files(dry_run=args.dry_run)

        if args.dry_run:
            print("\n⚠️  DRY RUN - No files were actually moved")
            print("   Run without --dry-run to archive files")
        else:
            print(f"\n✅ Archived {result['archived']} orphaned files")
    else:
        print("\n✅ No orphaned files found")


if __name__ == '__main__':
    main()
