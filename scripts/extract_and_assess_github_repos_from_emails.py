#!/usr/bin/env python3
"""
Extract GitHub repository URLs from emails and assess them using GitHub API.
Uses GitHub Work token for work account access.

Enhancements (Safe, Non-Breaking):
- Better error messages
- Optional --input-file flag for custom email folders
- --resume flag to continue from saved progress
- Configuration file support (optional)
"""

import mailbox
import email.header
import os
import json
import re
import requests
import argparse
from datetime import datetime
from typing import Dict, List, Optional

# Optional YAML support for configuration files
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

# Default Configuration (preserved for backward compatibility)
DEFAULT_THUNDERBIRD_PROFILE = os.path.expanduser("~/.thunderbird/adsauhs7.default-default")
DEFAULT_IMAP_BASE = os.path.join(DEFAULT_THUNDERBIRD_PROFILE, "ImapMail", "outlook.office365.com")
DEFAULT_OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"

# GitHub API Configuration
GITHUB_API_BASE = "https://api.github.com"
GITHUB_ORG = "IT-Infrastructure-and-InfoSec"  # Work organization

def load_config(config_file: Optional[str] = None) -> Dict:
    """
    Load configuration from file or use defaults.
    Safe, non-breaking: Falls back to defaults if config file doesn't exist.
    """
    defaults = {
        'thunderbird_profile': DEFAULT_THUNDERBIRD_PROFILE,
        'imap_base': DEFAULT_IMAP_BASE,
        'output_dir': DEFAULT_OUTPUT_DIR,
        'email_limit': 200,
        'priority_folders': [
            ("AppSec", os.path.join(DEFAULT_IMAP_BASE, "AppSec-1")),
            ("INBOX", os.path.join(DEFAULT_IMAP_BASE, "INBOX")),
            ("Security_CursorAI_Membership", os.path.join(DEFAULT_IMAP_BASE, "Security_CursorAI_Membership-1")),
        ]
    }

    if config_file and os.path.exists(config_file):
        if not YAML_AVAILABLE:
            print("⚠️  Warning: YAML not available. Install PyYAML to use config files: pip install pyyaml")
            print("   Using default configuration.")
            return defaults
        try:
            with open(config_file, 'r') as f:
                user_config = yaml.safe_load(f) or {}
                # Merge user config with defaults
                if 'thunderbird_profile' in user_config:
                    defaults['thunderbird_profile'] = user_config['thunderbird_profile']
                    defaults['imap_base'] = os.path.join(
                        user_config['thunderbird_profile'],
                        "ImapMail",
                        user_config.get('imap_server', "outlook.office365.com")
                    )
                if 'imap_base' in user_config:
                    defaults['imap_base'] = user_config['imap_base']
                if 'output_dir' in user_config:
                    defaults['output_dir'] = user_config['output_dir']
                if 'email_limit' in user_config:
                    defaults['email_limit'] = user_config['email_limit']
                if 'priority_folders' in user_config:
                    defaults['priority_folders'] = [
                        (name, path) for name, path in user_config['priority_folders']
                    ]
        except Exception as e:
            print(f"⚠️  Warning: Could not load config file {config_file}: {e}")
            print("   Using default configuration.")

    return defaults

def load_progress(progress_file: str) -> Dict:
    """
    Load previous progress if exists.
    Safe, non-breaking: Returns empty dict if file doesn't exist.
    """
    if os.path.exists(progress_file):
        try:
            with open(progress_file, 'r') as f:
                progress = json.load(f)
                print(f"✅ Loaded progress from: {progress_file}")
                print(f"   Previously assessed: {len(progress.get('assessed_repos', []))} repositories")
                return progress
        except Exception as e:
            print(f"⚠️  Warning: Could not load progress file {progress_file}: {e}")
            print("   Starting fresh.")
    return {
        'assessed_repos': [],
        'completed_repos': set(),
        'last_updated': None
    }

def save_progress(progress_file: str, progress: Dict):
    """
    Save current progress.
    Safe, non-breaking: Creates directory if needed.
    """
    try:
        os.makedirs(os.path.dirname(progress_file) or '.', exist_ok=True)
        # Convert set to list for JSON serialization
        progress_to_save = progress.copy()
        if 'completed_repos' in progress_to_save and isinstance(progress_to_save['completed_repos'], set):
            progress_to_save['completed_repos'] = list(progress_to_save['completed_repos'])
        progress_to_save['last_updated'] = datetime.now().isoformat()

        with open(progress_file, 'w') as f:
            json.dump(progress_to_save, f, indent=2)
    except Exception as e:
        print(f"⚠️  Warning: Could not save progress to {progress_file}: {e}")

def get_github_token() -> Optional[str]:
    """
    Get GitHub token from environment. Single source: jarvis-credentials/credentials.env
    (caller should source Automation/load-credentials.sh or credentials.env).
    """
    token = (
        os.getenv('GITHUB_WORK_TOKEN')
        or os.getenv('GITHUB_PERSONAL_ACCESS_TOKEN')
        or os.getenv('GITHUB_TOKEN')
    )
    if not token or token in ("YOUR_GITHUB_WORK_TOKEN_HERE", ""):
        return None
    return token

def print_token_error():
    """
    Print helpful error messages for token configuration.
    Enhanced error messages (non-breaking change).
    """
    print("\n" + "="*70)
    print("⚠️  GITHUB TOKEN NOT CONFIGURED")
    print("="*70)
    print("\nThe script requires a GitHub token to assess repositories.")
    print("Without a token, the script will only extract repository URLs from emails.")
    print("\nTo configure a token, use the JARVIS single source (no redundancy):")
    print("   Edit jarvis-credentials/credentials.env and set one or more of:")
    print("   GITHUB_PERSONAL_ACCESS_TOKEN, GITHUB_WORK_TOKEN, GITHUB_ENTERPRISE_ADMIN_TOKEN")
    print("   Then: source JARVIS_ROOT/Automation/load-credentials.sh")
    print("\n" + "="*70)
    print("Continuing with extraction only (no assessment)...")
    print("="*70 + "\n")

def decode_mime_header(header_value):
    """Decode MIME-encoded email headers."""
    if not header_value:
        return ""
    decoded_parts = email.header.decode_header(header_value)
    decoded = []
    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            try:
                decoded.append(part.decode(encoding or 'utf-8', errors='ignore'))
            except:
                decoded.append(part.decode('utf-8', errors='ignore'))
        else:
            decoded.append(part)
    return " ".join(decoded)

def get_email_body(msg):
    """Extract email body text."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        body += payload.decode(charset, errors='ignore')
                except:
                    pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or 'utf-8'
                body += payload.decode(charset, errors='ignore')
        except:
            pass
    return body

def extract_github_repo_urls(text: str) -> List[Dict[str, str]]:
    """
    Extract GitHub repository URLs from text.
    Returns list of dicts with 'url', 'owner', 'repo', 'full_name'
    """
    # Pattern for GitHub URLs
    # https://github.com/owner/repo
    # https://github.com/owner/repo/path/to/file
    # github.com/owner/repo
    pattern = r'https?://(?:www\.)?github\.com/([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+)(?:/.*?)?(?=\s|"|\'|\)|,|\.|$|</)'

    matches = re.findall(pattern, text, re.IGNORECASE)

    repos = []
    seen = set()

    for owner, repo in matches:
        # Clean up repo name (remove trailing paths, etc.)
        repo = repo.split('/')[0].split('.')[0]  # Remove paths and .git
        full_name = f"{owner}/{repo}"

        if full_name.lower() not in seen:
            seen.add(full_name.lower())
            repos.append({
                'url': f"https://github.com/{owner}/{repo}",
                'owner': owner,
                'repo': repo,
                'full_name': full_name
            })

    return repos

def assess_github_repo(owner: str, repo: str, token: str) -> Dict:
    """
    Assess a GitHub repository using GitHub API.
    Returns assessment data including security, compliance, and metadata.
    """
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json',
        'X-GitHub-Api-Version': '2022-11-28'
    }

    assessment = {
        'full_name': f"{owner}/{repo}",
        'url': f"https://github.com/{owner}/{repo}",
        'exists': False,
        'accessible': False,
        'error': None,
        'metadata': {},
        'security': {},
        'compliance': {}
    }

    try:
        # Get repository information
        repo_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}"
        response = requests.get(repo_url, headers=headers, timeout=10)

        if response.status_code == 404:
            assessment['error'] = f'Repository not found: {owner}/{repo} may not exist or may be private'
            return assessment

        if response.status_code == 403:
            error_detail = 'Access forbidden'
            try:
                rate_limit = response.headers.get('X-RateLimit-Remaining', 'unknown')
                if rate_limit == '0':
                    error_detail += ' (API rate limit exceeded - wait before retrying)'
                else:
                    error_detail += ' (may need different token, check token permissions, or repository may be private)'
            except:
                error_detail += ' (may need different token or permissions)'
            assessment['error'] = error_detail
            return assessment

        if response.status_code == 401:
            assessment['error'] = 'Authentication failed - token may be invalid or expired'
            return assessment

        if response.status_code != 200:
            try:
                error_data = response.json()
                error_msg = error_data.get('message', f'API error: {response.status_code}')
            except:
                error_msg = f'API error: {response.status_code}'
            assessment['error'] = error_msg
            return assessment

        repo_data = response.json()
        assessment['exists'] = True
        assessment['accessible'] = True

        # Extract metadata
        assessment['metadata'] = {
            'name': repo_data.get('name'),
            'full_name': repo_data.get('full_name'),
            'description': repo_data.get('description'),
            'private': repo_data.get('private'),
            'archived': repo_data.get('archived'),
            'default_branch': repo_data.get('default_branch'),
            'created_at': repo_data.get('created_at'),
            'updated_at': repo_data.get('updated_at'),
            'pushed_at': repo_data.get('pushed_at'),
            'language': repo_data.get('language'),
            'topics': repo_data.get('topics', []),
            'stargazers_count': repo_data.get('stargazers_count', 0),
            'forks_count': repo_data.get('forks_count', 0),
            'open_issues_count': repo_data.get('open_issues_count', 0),
            'has_issues': repo_data.get('has_issues'),
            'has_projects': repo_data.get('has_projects'),
            'has_wiki': repo_data.get('has_wiki'),
            'has_pages': repo_data.get('has_pages')
        }

        # Security assessment
        security_checks = {
            'has_security_policy': False,
            'has_codeowners': False,
            'has_dependabot': False,
            'has_secret_scanning': False,
            'has_code_scanning': False,
            'branch_protection_enabled': False,
            'vulnerability_alerts_enabled': False
        }

        # Check for SECURITY.md or .github/SECURITY.md
        try:
            security_policy_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/SECURITY.md"
            sec_response = requests.get(security_policy_url, headers=headers, timeout=5)
            if sec_response.status_code == 200:
                security_checks['has_security_policy'] = True
        except:
            pass

        try:
            github_security_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/.github/SECURITY.md"
            sec_response = requests.get(github_security_url, headers=headers, timeout=5)
            if sec_response.status_code == 200:
                security_checks['has_security_policy'] = True
        except:
            pass

        # Check for CODEOWNERS
        try:
            codeowners_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/.github/CODEOWNERS"
            co_response = requests.get(codeowners_url, headers=headers, timeout=5)
            if co_response.status_code == 200:
                security_checks['has_codeowners'] = True
        except:
            pass

        # Check branch protection (for default branch)
        default_branch = repo_data.get('default_branch', 'main')
        try:
            branch_protection_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/branches/{default_branch}/protection"
            bp_response = requests.get(branch_protection_url, headers=headers, timeout=5)
            if bp_response.status_code == 200:
                security_checks['branch_protection_enabled'] = True
        except:
            pass

        # Check for Dependabot (via .github/dependabot.yml)
        try:
            dependabot_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/.github/dependabot.yml"
            dep_response = requests.get(dependabot_url, headers=headers, timeout=5)
            if dep_response.status_code == 200:
                security_checks['has_dependabot'] = True
        except:
            pass

        assessment['security'] = security_checks

        # Compliance assessment
        compliance_score = 0
        compliance_items = []

        if security_checks['has_security_policy']:
            compliance_score += 1
            compliance_items.append('Security policy present')
        else:
            compliance_items.append('⚠️ Missing security policy')

        if security_checks['has_codeowners']:
            compliance_score += 1
            compliance_items.append('CODEOWNERS file present')
        else:
            compliance_items.append('⚠️ Missing CODEOWNERS')

        if security_checks['branch_protection_enabled']:
            compliance_score += 1
            compliance_items.append('Branch protection enabled')
        else:
            compliance_items.append('⚠️ Branch protection not enabled')

        if security_checks['has_dependabot']:
            compliance_score += 1
            compliance_items.append('Dependabot configured')
        else:
            compliance_items.append('⚠️ Dependabot not configured')

        assessment['compliance'] = {
            'score': compliance_score,
            'max_score': 4,
            'percentage': (compliance_score / 4) * 100,
            'items': compliance_items
        }

    except requests.exceptions.Timeout:
        assessment['error'] = f'Request timeout - GitHub API did not respond in time for {owner}/{repo}'
    except requests.exceptions.ConnectionError:
        assessment['error'] = 'Connection error - could not reach GitHub API (check internet connection)'
    except requests.exceptions.RequestException as e:
        assessment['error'] = f'Request error for {owner}/{repo}: {str(e)}'
    except json.JSONDecodeError as e:
        assessment['error'] = f'Invalid JSON response from GitHub API for {owner}/{repo}: {str(e)}'
    except Exception as e:
        assessment['error'] = f'Unexpected error assessing {owner}/{repo}: {str(e)}'

    return assessment

def search_emails_for_github_repos(folder_path: str, folder_name: str, limit: Optional[int] = None) -> List[Dict]:
    """Search emails in a folder for GitHub repository URLs."""
    if not os.path.exists(folder_path):
        print(f"⚠️  Warning: Email folder not found: {folder_path}")
        print(f"   Skipping folder: {folder_name}")
        print("   Tip: Check if Thunderbird profile path is correct")
        return []

    print(f"\n{'='*70}")
    print(f"Searching folder: {folder_name}")
    print(f"Path: {folder_path}")
    print(f"{'='*70}")

    try:
        mbox = mailbox.mbox(folder_path)
        total_emails = len(mbox)
        print(f"Total emails: {total_emails}")

        emails_with_repos = []
        emails_to_check = list(mbox)[-limit:] if limit else list(mbox)

        for i, msg in enumerate(emails_to_check):
            try:
                subject = decode_mime_header(msg.get("Subject", ""))
                from_addr = msg.get("From", "")
                date = msg.get("Date", "")
                body = get_email_body(msg)

                # Extract GitHub repo URLs
                repos = extract_github_repo_urls(f"{subject} {body}")

                if repos:
                    emails_with_repos.append({
                        'subject': subject,
                        'from': from_addr,
                        'date': date,
                        'folder': folder_name,
                        'repos': repos,
                        'body_preview': body[:500]
                    })

                    print(f"\n✅ Found {len(repos)} repo(s) in email:")
                    print(f"   Subject: {subject[:80]}")
                    print(f"   From: {from_addr[:60]}")
                    print(f"   Date: {date}")
                    for repo in repos:
                        print(f"   - {repo['full_name']}")

                if (i + 1) % 100 == 0:
                    print(f"  Processed {i + 1}/{len(emails_to_check)} emails...")

            except Exception as e:
                print(f"  Error processing email {i}: {e}")
                continue

        print(f"\n📊 Summary for {folder_name}:")
        print(f"   Total emails checked: {len(emails_to_check)}")
        print(f"   Emails with GitHub repos: {len(emails_with_repos)}")

        return emails_with_repos

    except PermissionError as e:
        print(f"❌ Permission denied reading folder {folder_path}: {e}")
        print(f"   Check file permissions for: {folder_path}")
        return []
    except Exception as e:
        print(f"❌ Error reading folder {folder_path}: {e}")
        print(f"   Error type: {type(e).__name__}")
        return []

def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Extract GitHub repository URLs from emails and assess them using GitHub API',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage (uses defaults):
  python3 extract_and_assess_github_repos_from_emails.py

  # Use custom email folder:
  python3 extract_and_assess_github_repos_from_emails.py --input-file /path/to/folder

  # Resume from previous progress:
  python3 extract_and_assess_github_repos_from_emails.py --resume

  # Use configuration file:
  python3 extract_and_assess_github_repos_from_emails.py --config config.yaml
        """
    )
    parser.add_argument(
        '--input-file',
        type=str,
        help='Custom email folder path (optional, uses default if not specified)'
    )
    parser.add_argument(
        '--resume',
        action='store_true',
        help='Resume from saved progress (skips already assessed repositories)'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to YAML configuration file (optional)'
    )
    parser.add_argument(
        '--limit',
        type=int,
        help='Limit number of emails to check per folder (default: 200)'
    )
    return parser.parse_args()

def main():
    """Main execution."""
    args = parse_arguments()

    # Load configuration
    config = load_config(args.config)

    # Use command-line arguments if provided, otherwise use config
    thunderbird_profile = config['thunderbird_profile']
    imap_base = config['imap_base']
    output_dir = config['output_dir']
    email_limit = args.limit or config['email_limit']
    priority_folders = config['priority_folders']

    # Handle custom input file
    if args.input_file:
        if os.path.isdir(args.input_file):
            # Single folder provided
            folder_name = os.path.basename(args.input_file)
            priority_folders = [(folder_name, args.input_file)]
        elif os.path.isfile(args.input_file):
            # Single mbox file provided
            folder_name = os.path.basename(args.input_file)
            priority_folders = [(folder_name, args.input_file)]
        else:
            print(f"❌ Error: Input file/folder not found: {args.input_file}")
            return None, None

    print("="*70)
    print("GITHUB REPOSITORY EXTRACTION AND ASSESSMENT FROM EMAILS")
    print("="*70)
    print(f"Thunderbird profile: {thunderbird_profile}")
    print(f"IMAP base: {imap_base}")
    print(f"Output directory: {output_dir}")
    if args.config:
        print(f"Configuration file: {args.config}")
    if args.resume:
        print("Resume mode: ENABLED")
    print("="*70)

    # Get GitHub token with enhanced error messages
    github_token = get_github_token()
    if not github_token:
        print_token_error()
        assess_repos = False
    else:
        print("\n✅ GitHub token configured")
        assess_repos = True

    print("\nSearching emails for GitHub repository URLs...\n")

    all_emails_with_repos = []
    all_repos = {}  # full_name -> repo info

    # Load progress if resuming
    progress = {}
    progress_file = None
    if args.resume:
        progress_file = os.path.join(output_dir, 'assessment_progress.json')
        progress = load_progress(progress_file)
        completed_repos = set(progress.get('completed_repos', []))
        print(f"   Will skip {len(completed_repos)} already assessed repositories\n")

    # Search priority folders
    for folder_name, folder_path in priority_folders:
        emails = search_emails_for_github_repos(folder_path, folder_name, limit=email_limit)
        all_emails_with_repos.extend(emails)

        # Collect unique repos
        for email_data in emails:
            for repo in email_data['repos']:
                full_name = repo['full_name'].lower()
                if full_name not in all_repos:
                    all_repos[full_name] = repo

    # Print summary
    print("\n" + "="*70)
    print("EXTRACTION SUMMARY")
    print("="*70)
    print(f"Total emails with GitHub repos: {len(all_emails_with_repos)}")
    print(f"Unique repositories found: {len(all_repos)}")

    if all_repos:
        print("\n📦 UNIQUE REPOSITORIES FOUND:")
        for full_name, repo_info in sorted(all_repos.items()):
            print(f"   - {repo_info['full_name']}: {repo_info['url']}")

        # Assess repositories if token is available
        if assess_repos:
            print("\n" + "="*70)
            print("ASSESSING REPOSITORIES")
            print("="*70)

            assessments = []
            completed_repos = set(progress.get('completed_repos', [])) if args.resume else set()
            repos_to_assess = [
                (full_name, repo_info)
                for full_name, repo_info in sorted(all_repos.items())
                if not args.resume or full_name not in completed_repos
            ]

            if args.resume and len(completed_repos) > 0:
                skipped = len(all_repos) - len(repos_to_assess)
                print(f"Skipping {skipped} already assessed repositories...\n")

            for full_name, repo_info in repos_to_assess:
                print(f"\n🔍 Assessing: {full_name}...")
                assessment = assess_github_repo(
                    repo_info['owner'],
                    repo_info['repo'],
                    github_token
                )
                assessments.append(assessment)
                completed_repos.add(full_name)

                if assessment['exists']:
                    print("   ✅ Repository exists and is accessible")
                    print(f"   📊 Compliance Score: {assessment['compliance']['score']}/{assessment['compliance']['max_score']} ({assessment['compliance']['percentage']:.1f}%)")
                    for item in assessment['compliance']['items']:
                        print(f"      {item}")
                elif assessment['error']:
                    print(f"   ⚠️  {assessment['error']}")

            # Save progress if resuming
            if args.resume and progress_file:
                progress['completed_repos'] = completed_repos
                progress['assessed_repos'] = [a['full_name'] for a in assessments]
                save_progress(progress_file, progress)

            # Save assessments
            os.makedirs(output_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = os.path.join(output_dir, f"github_repo_assessments_{timestamp}.json")

            report = {
                'extraction_timestamp': datetime.now().isoformat() + 'Z',
                'total_emails_with_repos': len(all_emails_with_repos),
                'unique_repos_found': len(all_repos),
                'repos_assessed': len(assessments),
                'emails': all_emails_with_repos,
                'assessments': assessments
            }

            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)

            print(f"\n✅ Assessment report saved to: {report_file}")

            # Generate summary
            accessible_repos = [a for a in assessments if a.get('accessible')]
            if accessible_repos:
                print("\n" + "="*70)
                print("ASSESSMENT SUMMARY")
                print("="*70)
                print(f"Accessible repositories: {len(accessible_repos)}")

                # Compliance statistics
                high_compliance = [a for a in accessible_repos if a['compliance']['percentage'] >= 75]
                medium_compliance = [a for a in accessible_repos if 50 <= a['compliance']['percentage'] < 75]
                low_compliance = [a for a in accessible_repos if a['compliance']['percentage'] < 50]

                print("\n📊 Compliance Breakdown:")
                print(f"   High (≥75%): {len(high_compliance)}")
                print(f"   Medium (50-74%): {len(medium_compliance)}")
                print(f"   Low (<50%): {len(low_compliance)}")

                if low_compliance:
                    print("\n⚠️  Repositories Needing Attention:")
                    for repo in low_compliance:
                        print(f"   - {repo['full_name']}: {repo['compliance']['percentage']:.1f}%")
                        for item in repo['compliance']['items']:
                            if '⚠️' in item:
                                print(f"     {item}")
        else:
            # Save extraction only
            os.makedirs(output_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = os.path.join(output_dir, f"github_repos_extracted_{timestamp}.json")

            report = {
                'extraction_timestamp': datetime.now().isoformat() + 'Z',
                'total_emails_with_repos': len(all_emails_with_repos),
                'unique_repos_found': len(all_repos),
                'emails': all_emails_with_repos,
                'repos': list(all_repos.values())
            }

            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)

            print(f"\n✅ Extraction report saved to: {report_file}")
    else:
        print("\n❌ No GitHub repositories found in emails")

    return all_emails_with_repos, all_repos

if __name__ == "__main__":
    main()
