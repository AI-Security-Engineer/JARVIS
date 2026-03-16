#!/usr/bin/env python3
"""
Enhanced Validation Script with API Verification
Addresses all issues identified in the critique:
1. Data freshness check (reject data >24 hours old)
2. Live API verification (compare JSON vs GitHub API)
3. Orphaned assessment file detection
4. Duplicate detection verification
5. Random spot-checks against live API
"""

import json
import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from collections import Counter
import random
from typing import Dict, Optional

try:
    from github import Github
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False

# Check for GitHub CLI as fallback
GH_CLI_AVAILABLE = False
try:
    result = subprocess.run(['gh', '--version'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        GH_CLI_AVAILABLE = True
except (FileNotFoundError, subprocess.TimeoutExpired):
    pass

if not GITHUB_AVAILABLE and not GH_CLI_AVAILABLE:
    print("⚠️  Warning: Neither PyGithub nor GitHub CLI available. API verification will be skipped.")
    print("   Install PyGithub: pip install PyGithub")
    print("   Or install GitHub CLI: https://cli.github.com/")

class EnhancedValidator:
    """Enhanced validation with API verification and comprehensive checks."""

    def __init__(self, json_report_path: str, assessments_dir: str, output_dir: str = None):
        self.json_report_path = Path(json_report_path)
        self.assessments_dir = Path(assessments_dir)
        self.output_dir = Path(output_dir) if output_dir else Path.cwd()
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.json_data = None
        self.github_client = None
        self.api_method = None  # 'pygithub', 'gh_cli', or None
        self.validation_results = {
            'timestamp': datetime.now().isoformat(),
            'checks': {},
            'issues': [],
            'warnings': [],
            'passed': []
        }

    def initialize_github(self):
        """Initialize GitHub API client (PyGithub) or fallback to GitHub CLI."""
        # Try PyGithub first
        if GITHUB_AVAILABLE:
            token = (
                os.environ.get('GITHUB_WORK_TOKEN')
                or os.environ.get('GITHUB_PERSONAL_ACCESS_TOKEN')
                or os.environ.get('GITHUB_ENTERPRISE_ADMIN_TOKEN')
                or os.environ.get('GITHUB_TOKEN')
            )
            if token:
                try:
                    self.github_client = Github(token)
                    self.api_method = 'pygithub'
                    return True
                except Exception as e:
                    self.validation_results['warnings'].append(
                        f"Failed to initialize PyGithub: {e}"
                    )

        # Fallback to GitHub CLI
        if GH_CLI_AVAILABLE:
            try:
                # Check if gh is authenticated
                # Note: gh auth status returns exit code 1 but outputs to stderr when authenticated
                result = subprocess.run(['gh', 'auth', 'status'],
                                      capture_output=True, text=True, timeout=5)
                # Check for "Logged in" in either stdout or stderr
                output = result.stdout + result.stderr
                if 'Logged in' in output or '✓' in output:
                    self.api_method = 'gh_cli'
                    print("✅ Using GitHub CLI for API verification")
                    return True
                else:
                    self.validation_results['warnings'].append(
                        "GitHub CLI not authenticated. Run: gh auth login"
                    )
            except Exception as e:
                self.validation_results['warnings'].append(
                    f"GitHub CLI check failed: {e}"
                )

        # No API method available
        self.validation_results['warnings'].append(
            "Neither PyGithub nor GitHub CLI available. API verification will be skipped."
        )
        return False

    def _gh_api_call(self, endpoint: str) -> Optional[Dict]:
        """Make GitHub API call using gh CLI."""
        if self.api_method != 'gh_cli':
            return None

        try:
            result = subprocess.run(
                ['gh', 'api', endpoint],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                return json.loads(result.stdout)
            return None
        except Exception:
            return None

    def _gh_get_org_repo_count(self, org_name: str) -> Optional[int]:
        """Get repository count for organization using gh CLI."""
        if self.api_method != 'gh_cli':
            return None

        # Get org metadata which includes owned_private_repos (most accurate)
        try:
            result = subprocess.run(
                ['gh', 'api', f'orgs/{org_name}', '--jq', '.owned_private_repos // 0'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0 and result.stdout.strip():
                count = int(result.stdout.strip())
                if count > 0:
                    return count
        except Exception:
            pass

        # Fallback: count repos with pagination (slower but works for all orgs)
        try:
            result = subprocess.run(
                ['gh', 'api', f'orgs/{org_name}/repos', '--paginate', '--jq', '.[].name'],
                capture_output=True,
                text=True,
                timeout=120  # Longer timeout for large orgs
            )
            if result.returncode == 0:
                # Count lines (each repo name is one line)
                lines = [line for line in result.stdout.strip().split('\n') if line]
                return len(lines)
        except Exception:
            pass

        return None

    def _gh_check_repo_exists(self, full_name: str) -> Optional[bool]:
        """Check if repository exists using gh CLI."""
        if self.api_method != 'gh_cli':
            return None

        try:
            result = subprocess.run(
                ['gh', 'api', f'repos/{full_name}'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                return True
            elif '404' in result.stderr or 'Not Found' in result.stderr:
                return False
        except Exception:
            pass

        return None

    def check_data_freshness(self) -> bool:
        """Check if JSON report data is fresh (<24 hours old)."""
        print("\n" + "="*80)
        print("CHECK 1: Data Freshness")
        print("="*80)

        if not self.json_report_path.exists():
            self.validation_results['issues'].append(
                f"JSON report file not found: {self.json_report_path}"
            )
            return False

        # Load JSON to get discovery date
        with open(self.json_report_path) as f:
            self.json_data = json.load(f)

        # Check file modification time
        file_mtime = datetime.fromtimestamp(self.json_report_path.stat().st_mtime)
        age = datetime.now() - file_mtime
        age_hours = age.total_seconds() / 3600

        print(f"File: {self.json_report_path}")
        print(f"Last Modified: {file_mtime.isoformat()}")
        print(f"Age: {age_hours:.1f} hours ({age.days} days)")

        # Check metadata for discovery date
        discovery_date_str = None
        if 'metadata' in self.json_data:
            discovery_date_str = self.json_data['metadata'].get('discovery_date') or \
                                self.json_data['metadata'].get('generated_at')

        if discovery_date_str:
            try:
                discovery_date = datetime.fromisoformat(discovery_date_str.replace('Z', '+00:00'))
                discovery_age = datetime.now(discovery_date.tzinfo) - discovery_date
                discovery_age_hours = discovery_age.total_seconds() / 3600
                print(f"Discovery Date: {discovery_date.isoformat()}")
                print(f"Discovery Age: {discovery_age_hours:.1f} hours ({discovery_age.days} days)")
            except Exception as e:
                print(f"⚠️  Could not parse discovery date: {e}")

        # Check if data is fresh (<24 hours)
        if age_hours > 24:
            issue = {
                'check': 'data_freshness',
                'severity': 'critical',
                'message': f"Data is {age_hours:.1f} hours old (>24 hours threshold)",
                'age_hours': age_hours,
                'age_days': age.days
            }
            self.validation_results['issues'].append(issue)
            self.validation_results['checks']['data_freshness'] = {
                'passed': False,
                'age_hours': age_hours,
                'threshold_hours': 24
            }
            print(f"❌ FAIL: Data is stale ({age_hours:.1f} hours old)")
            return False
        else:
            self.validation_results['checks']['data_freshness'] = {
                'passed': True,
                'age_hours': age_hours
            }
            self.validation_results['passed'].append("Data freshness check passed")
            print(f"✅ PASS: Data is fresh ({age_hours:.1f} hours old)")
            return True

    def verify_against_live_api(self) -> bool:
        """Verify repository count against live GitHub API."""
        print("\n" + "="*80)
        print("CHECK 2: Live API Verification")
        print("="*80)

        if not hasattr(self, 'api_method') or not self.api_method:
            print("⚠️  Skipping: No API method available (PyGithub or GitHub CLI)")
            self.validation_results['checks']['api_verification'] = {
                'passed': False,
                'reason': 'No API method available'
            }
            return False

        print(f"Using API method: {self.api_method}")

        if not self.json_data:
            self.validation_results['issues'].append("JSON data not loaded")
            return False

        # Get JSON count
        json_repos = self.json_data.get('repositories', {}).get('list', [])
        json_count = len(json_repos)
        print(f"JSON Report Count: {json_count:,}")

        # Get live API counts
        orgs = self.json_data.get('organizations', {}).get('summary', [])
        live_counts = {}
        live_total = 0

        print("\nChecking organizations against live API...")
        for org_info in orgs:
            org_name = org_info.get('name', '')
            if not org_name:
                continue

            live_count = None

            if self.api_method == 'pygithub' and self.github_client:
                try:
                    org = self.github_client.get_organization(org_name)
                    repos = org.get_repos(type='all')
                    live_count = repos.totalCount
                except Exception as e:
                    print(f"   ⚠️  {org_name}: Error - {str(e)[:100]}")
                    live_counts[org_name] = None
                    continue
            elif self.api_method == 'gh_cli':
                live_count = self._gh_get_org_repo_count(org_name)
                if live_count is None:
                    print(f"   ⚠️  {org_name}: Could not get count via gh CLI")
                    live_counts[org_name] = None
                    continue

            if live_count is not None:
                live_counts[org_name] = live_count
                live_total += live_count

                json_org_count = org_info.get('total_repos', 0)
                diff = live_count - json_org_count

                if diff != 0:
                    status = "⚠️" if abs(diff) <= 5 else "❌"
                    print(f"   {status} {org_name}: JSON={json_org_count}, Live={live_count}, Diff={diff:+d}")
                else:
                    print(f"   ✅ {org_name}: {live_count} (matches)")

        print(f"\nLive API Total: {live_total:,}")
        print(f"JSON Report Total: {json_count:,}")
        diff = live_total - json_count

        if diff != 0:
            issue = {
                'check': 'api_verification',
                'severity': 'critical' if abs(diff) > 10 else 'warning',
                'message': f"Repository count mismatch: JSON={json_count}, Live={live_total}, Difference={diff:+d}",
                'json_count': json_count,
                'live_count': live_total,
                'difference': diff,
                'org_breakdown': {k: v for k, v in live_counts.items() if v is not None}
            }
            self.validation_results['issues'].append(issue)
            self.validation_results['checks']['api_verification'] = {
                'passed': False,
                'json_count': json_count,
                'live_count': live_total,
                'difference': diff
            }
            print(f"❌ FAIL: Count mismatch ({diff:+d} repositories)")
            return False
        else:
            self.validation_results['checks']['api_verification'] = {
                'passed': True,
                'count': json_count
            }
            self.validation_results['passed'].append("API verification passed - counts match")
            print("✅ PASS: Counts match")
            return True

    def detect_orphaned_assessments(self) -> Dict:
        """Detect orphaned assessment files (files for repos not in JSON)."""
        print("\n" + "="*80)
        print("CHECK 3: Orphaned Assessment Files")
        print("="*80)

        if not self.json_data:
            return {}

        # Get all repos from JSON
        json_repos = self.json_data.get('repositories', {}).get('list', [])
        json_repo_set = set()
        for repo in json_repos:
            org = repo.get('organization', '')
            name = repo.get('name', '')
            if org and name:
                json_repo_set.add(f"{org}_{name}")

        print(f"Repositories in JSON: {len(json_repo_set):,}")

        # Get all assessment files
        assessment_files = list(self.assessments_dir.glob("*_assessment.yaml"))
        print(f"Assessment files found: {len(assessment_files):,}")

        # Extract repo identifiers from filenames
        orphaned_files = []
        valid_files = []

        for assessment_file in assessment_files:
            # Filename format: {org}_{repo}_assessment.yaml
            stem = assessment_file.stem.replace('_assessment', '')
            if stem in json_repo_set:
                valid_files.append(assessment_file)
            else:
                orphaned_files.append({
                    'file': str(assessment_file),
                    'filename': assessment_file.name,
                    'repo_identifier': stem
                })

        print(f"Valid assessment files: {len(valid_files):,}")
        print(f"Orphaned assessment files: {len(orphaned_files):,}")

        if orphaned_files:
            # Verify orphans against API (sample check)
            verified_orphans = []
            if self.github_client:
                print("\nVerifying orphaned files against GitHub API (sample of 10)...")
                sample = orphaned_files[:10]
                for orphan in sample:
                    parts = orphan['repo_identifier'].split('_', 1)
                    if len(parts) == 2:
                        org, repo_name = parts
                        try:
                            repo = self.github_client.get_repo(f"{org}/{repo_name}")
                            # If we get here, repo exists (shouldn't be orphaned)
                            print(f"   ⚠️  {orphan['repo_identifier']}: EXISTS (may be naming mismatch)")
                        except Exception as e:
                            if '404' in str(e) or 'Not Found' in str(e):
                                verified_orphans.append(orphan)
                                print(f"   ✅ {orphan['repo_identifier']}: 404 (confirmed orphan)")
                            else:
                                print(f"   ⚠️  {orphan['repo_identifier']}: Error - {str(e)[:50]}")

            issue = {
                'check': 'orphaned_assessments',
                'severity': 'warning',
                'message': f"Found {len(orphaned_files)} orphaned assessment files",
                'orphaned_count': len(orphaned_files),
                'orphaned_files': orphaned_files[:20],  # First 20
                'verified_404_count': len(verified_orphans) if self.github_client else 0
            }
            self.validation_results['issues'].append(issue)
            self.validation_results['checks']['orphaned_assessments'] = {
                'passed': False,
                'orphaned_count': len(orphaned_files),
                'total_assessments': len(assessment_files),
                'valid_assessments': len(valid_files)
            }
            print(f"❌ FAIL: {len(orphaned_files)} orphaned files found")
        else:
            self.validation_results['checks']['orphaned_assessments'] = {
                'passed': True,
                'total_assessments': len(assessment_files)
            }
            self.validation_results['passed'].append("No orphaned assessment files")
            print("✅ PASS: No orphaned files")

        return {
            'orphaned': orphaned_files,
            'valid': valid_files,
            'total': len(assessment_files)
        }

    def check_duplicates(self) -> bool:
        """Check for duplicate repositories across owner reports."""
        print("\n" + "="*80)
        print("CHECK 4: Duplicate Detection")
        print("="*80)

        if not self.json_data:
            return False

        # Get all repos from JSON
        json_repos = self.json_data.get('repositories', {}).get('list', [])
        all_full_names = [repo.get('full_name', '') for repo in json_repos if repo.get('full_name')]

        # Count occurrences
        name_counts = Counter(all_full_names)
        duplicates = {name: count for name, count in name_counts.items() if count > 1}

        print(f"Total repositories: {len(all_full_names):,}")
        print(f"Unique repositories: {len(name_counts):,}")
        print(f"Duplicates found: {len(duplicates):,}")

        if duplicates:
            print("\nDuplicate repositories:")
            for name, count in list(duplicates.items())[:10]:
                print(f"   ❌ {name}: appears {count} times")

            issue = {
                'check': 'duplicates',
                'severity': 'critical',
                'message': f"Found {len(duplicates)} duplicate repositories",
                'duplicate_count': len(duplicates),
                'duplicates': list(duplicates.items())[:20]
            }
            self.validation_results['issues'].append(issue)
            self.validation_results['checks']['duplicates'] = {
                'passed': False,
                'duplicate_count': len(duplicates)
            }
            print(f"❌ FAIL: {len(duplicates)} duplicates found")
            return False
        else:
            self.validation_results['checks']['duplicates'] = {
                'passed': True
            }
            self.validation_results['passed'].append("No duplicates found")
            print("✅ PASS: No duplicates")
            return True

    def spot_check_repos(self, sample_size: int = 20) -> bool:
        """Spot-check random repositories against live API."""
        print("\n" + "="*80)
        print("CHECK 5: Random Spot-Check")
        print("="*80)

        if not hasattr(self, 'api_method') or not self.api_method:
            print("⚠️  Skipping: No API method available")
            return False

        print(f"Using API method: {self.api_method}")

        if not self.json_data:
            return False

        json_repos = self.json_data.get('repositories', {}).get('list', [])
        if len(json_repos) < sample_size:
            sample_size = len(json_repos)

        sample = random.sample(json_repos, sample_size)
        print(f"Spot-checking {sample_size} random repositories...")

        verified = 0
        not_found = 0
        errors = 0

        for repo in sample:
            full_name = repo.get('full_name', '')
            if not full_name:
                continue

            exists = None

            if self.api_method == 'pygithub' and self.github_client:
                try:
                    self.github_client.get_repo(full_name)
                    exists = True
                except Exception as e:
                    error_str = str(e)
                    if '404' in error_str or 'Not Found' in error_str:
                        exists = False
                    else:
                        errors += 1
                        print(f"   ⚠️  {full_name}: Error - {str(e)[:50]}")
            elif self.api_method == 'gh_cli':
                exists = self._gh_check_repo_exists(full_name)
                if exists is None:
                    errors += 1
                    print(f"   ⚠️  {full_name}: Could not verify via gh CLI")

            if exists is True:
                verified += 1
                print(f"   ✅ {full_name}")
            elif exists is False:
                not_found += 1
                print(f"   ❌ {full_name}: 404 Not Found")

        print(f"\nResults: {verified} verified, {not_found} not found, {errors} errors")

        if not_found > 0:
            issue = {
                'check': 'spot_check',
                'severity': 'warning',
                'message': f"{not_found} of {sample_size} sampled repos not found on GitHub",
                'sample_size': sample_size,
                'verified': verified,
                'not_found': not_found,
                'errors': errors
            }
            self.validation_results['issues'].append(issue)
            self.validation_results['checks']['spot_check'] = {
                'passed': False,
                'verified': verified,
                'not_found': not_found,
                'sample_size': sample_size
            }
            print(f"❌ FAIL: {not_found} repos not found")
            return False
        else:
            self.validation_results['checks']['spot_check'] = {
                'passed': True,
                'verified': verified,
                'sample_size': sample_size
            }
            self.validation_results['passed'].append(f"Spot-check passed ({verified}/{sample_size})")
            print(f"✅ PASS: All {verified} repos verified")
            return True

    def run_all_checks(self):
        """Run all validation checks."""
        print("="*80)
        print("ENHANCED VALIDATION WITH API VERIFICATION")
        print("="*80)
        print(f"Timestamp: {self.validation_results['timestamp']}")
        print(f"JSON Report: {self.json_report_path}")
        print(f"Assessments Dir: {self.assessments_dir}")

        # Initialize GitHub
        self.initialize_github()

        # Run checks
        checks_passed = 0
        checks_total = 5

        if self.check_data_freshness():
            checks_passed += 1

        if self.verify_against_live_api():
            checks_passed += 1

        orphan_info = self.detect_orphaned_assessments()
        if orphan_info.get('orphaned_count', 0) == 0:
            checks_passed += 1

        if self.check_duplicates():
            checks_passed += 1

        if self.spot_check_repos():
            checks_passed += 1

        # Summary
        print("\n" + "="*80)
        print("VALIDATION SUMMARY")
        print("="*80)
        print(f"Checks Passed: {checks_passed}/{checks_total}")
        print(f"Issues Found: {len(self.validation_results['issues'])}")
        print(f"Warnings: {len(self.validation_results['warnings'])}")

        if checks_passed == checks_total:
            print("\n✅ ALL CHECKS PASSED")
            self.validation_results['overall_status'] = 'PASSED'
        else:
            print(f"\n⚠️  {checks_total - checks_passed} CHECK(S) FAILED")
            self.validation_results['overall_status'] = 'FAILED'

        # Save results
        results_file = self.output_dir / 'validation-results.json'
        with open(results_file, 'w') as f:
            json.dump(self.validation_results, f, indent=2, default=str)

        print(f"\nResults saved to: {results_file}")

        return self.validation_results


def main():
    """Main execution."""
    import argparse

    parser = argparse.ArgumentParser(description='Enhanced validation with API verification')
    parser.add_argument('--json-report',
                       default='/home/augustine/Cursor_Projects/JARVIS/REPOSITORY-REPORT-FOR-AGENT.json',
                       help='Path to JSON repository report')
    parser.add_argument('--assessments',
                       default='/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-Organization-Security/reports/assessments',
                       help='Path to assessments directory')
    parser.add_argument('--output',
                       default='/home/augustine/Cursor_Projects/JARVIS',
                       help='Output directory for validation results')

    args = parser.parse_args()

    validator = EnhancedValidator(
        json_report_path=args.json_report,
        assessments_dir=args.assessments,
        output_dir=args.output
    )

    results = validator.run_all_checks()

    # Exit with appropriate code
    if results['overall_status'] == 'PASSED':
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
