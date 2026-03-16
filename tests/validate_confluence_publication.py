#!/usr/bin/env python3
"""
Confluence Publication Validation Script
Per JARVIS Framework Rules 6.1 & 6.2

Validates that Confluence pages were published correctly with actual content.

Author: JARVIS Framework
Date: 2026-01-15
Compliance: NIST CSF 2.0 (DETECT), FFIEC
"""

import os
import sys
import json
import requests
import base64
from pathlib import Path
from datetime import datetime

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
REPORT_PATH = JARVIS_ROOT / "test-reports" / "confluence_validation_report.json"

# Expected pages
EXPECTED_PAGES = [
    "Application Security Program",
    "Security Framework & Compliance",
    "Secure Development Lifecycle (SDLC)",
    "Development Platforms & Tools",
    "Security Tools & Integration",
    "Development Team Checklists",
    "AI Coding & DevSecOps Practices",
    "Key Players & Responsibilities",
    "Technologies & Architecture",
    "Audit & Compliance Tracking",
    "Governance, Risk, and AI Control"
]


def load_credentials():
    """Load Atlassian credentials."""
    host = os.getenv('ATLASSIAN_HOST')
    email = os.getenv('ATLASSIAN_EMAIL')
    token = os.getenv('ATLASSIAN_API_TOKEN')

    if not all([host, email, token]):
        # Try loading from mcp.json
        mcp_path = Path.home() / ".cursor" / "mcp.json"
        if mcp_path.exists():
            with open(mcp_path, 'r') as f:
                mcp_config = json.load(f)
                atlassian = mcp_config.get('mcpServers', {}).get('atlassian', {}).get('env', {})
                host = atlassian.get('ATLASSIAN_HOST')
                email = atlassian.get('ATLASSIAN_EMAIL')
                token = atlassian.get('ATLASSIAN_API_TOKEN')

    if not all([host, email, token]):
        raise ValueError("Atlassian credentials not found")

    return {'host': host, 'email': email, 'token': token}


def create_session(credentials):
    """Create authenticated session."""
    session = requests.Session()
    auth_string = f"{credentials['email']}:{credentials['token']}"
    auth_bytes = auth_string.encode('utf-8')
    auth_b64 = base64.b64encode(auth_bytes).decode('utf-8')
    session.headers.update({
        'Authorization': f'Basic {auth_b64}',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    })
    return session


def test_space_exists(session, credentials):
    """Test 1: Verify APPSEC space exists."""
    url = f"https://{credentials['host']}/wiki/rest/api/space/APPSEC"

    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        space = response.json()
        return {
            'test': 'space_exists',
            'passed': space['key'] == 'APPSEC',
            'message': f"Space key: {space['key']}",
            'details': space
        }
    except Exception as e:
        return {
            'test': 'space_exists',
            'passed': False,
            'message': f"Error: {e}",
            'details': {}
        }


def test_all_pages_exist(session, credentials):
    """Test 2: Verify all 11 pages exist."""
    url = f"https://{credentials['host']}/wiki/rest/api/content"

    found_pages = []
    missing_pages = []

    for page_title in EXPECTED_PAGES:
        params = {
            'spaceKey': 'APPSEC',
            'title': page_title,
            'expand': 'version,body.storage'
        }

        try:
            response = session.get(url, params=params, timeout=10)
            response.raise_for_status()
            results = response.json()

            if results.get('size', 0) > 0:
                found_pages.append(page_title)
            else:
                missing_pages.append(page_title)
        except Exception as e:
            missing_pages.append(f"{page_title} (error: {e})")

    return {
        'test': 'all_pages_exist',
        'passed': len(found_pages) == 11,
        'message': f"Found: {len(found_pages)}/11",
        'details': {
            'found': found_pages,
            'missing': missing_pages
        }
    }


def test_pages_have_content(session, credentials):
    """Test 3: Verify pages have substantial content."""
    url = f"https://{credentials['host']}/wiki/rest/api/content"

    pages_with_content = []
    pages_without_content = []

    for page_title in EXPECTED_PAGES:
        params = {
            'spaceKey': 'APPSEC',
            'title': page_title,
            'expand': 'body.storage'
        }

        try:
            response = session.get(url, params=params, timeout=10)
            response.raise_for_status()
            results = response.json()

            if results.get('size', 0) > 0:
                page = results['results'][0]
                content = page.get('body', {}).get('storage', {}).get('value', '')
                content_length = len(content)

                if content_length > 500:  # Substantial content threshold
                    pages_with_content.append({
                        'title': page_title,
                        'content_length': content_length
                    })
                else:
                    pages_without_content.append({
                        'title': page_title,
                        'content_length': content_length
                    })
        except Exception as e:
            pages_without_content.append({
                'title': page_title,
                'error': str(e)
            })

    return {
        'test': 'pages_have_content',
        'passed': len(pages_with_content) == 11,
        'message': f"With content: {len(pages_with_content)}/11",
        'details': {
            'with_content': pages_with_content,
            'without_content': pages_without_content
        }
    }


def test_system_of_record_declaration(session, credentials):
    """Test 4: Verify system of record declarations."""
    url = f"https://{credentials['host']}/wiki/rest/api/content"

    pages_with_declaration = []
    pages_without_declaration = []

    for page_title in EXPECTED_PAGES:
        params = {
            'spaceKey': 'APPSEC',
            'title': page_title,
            'expand': 'body.storage'
        }

        try:
            response = session.get(url, params=params, timeout=10)
            response.raise_for_status()
            results = response.json()

            if results.get('size', 0) > 0:
                page = results['results'][0]
                content = page.get('body', {}).get('storage', {}).get('value', '')

                has_jarvis = 'JARVIS' in content
                has_sor = 'system of record' in content.lower()

                if has_jarvis and has_sor:
                    pages_with_declaration.append(page_title)
                else:
                    pages_without_declaration.append({
                        'title': page_title,
                        'has_jarvis': has_jarvis,
                        'has_sor': has_sor
                    })
        except Exception as e:
            pages_without_declaration.append({
                'title': page_title,
                'error': str(e)
            })

    return {
        'test': 'system_of_record_declaration',
        'passed': len(pages_with_declaration) == 11,
        'message': f"With declaration: {len(pages_with_declaration)}/11",
        'details': {
            'with_declaration': pages_with_declaration,
            'without_declaration': pages_without_declaration
        }
    }


def test_hyperlinks_present(session, credentials):
    """Test 5: Verify vendor/application hyperlinks."""
    url = f"https://{credentials['host']}/wiki/rest/api/content"

    expected_links = [
        'github.com',
        'gitlab.com',
        'contrastsecurity.com',
        'mend.io',
        'blackduck.com',
        'nist.gov'
    ]

    pages_with_links = []
    pages_without_links = []

    for page_title in EXPECTED_PAGES:
        params = {
            'spaceKey': 'APPSEC',
            'title': page_title,
            'expand': 'body.storage'
        }

        try:
            response = session.get(url, params=params, timeout=10)
            response.raise_for_status()
            results = response.json()

            if results.get('size', 0) > 0:
                page = results['results'][0]
                content = page.get('body', {}).get('storage', {}).get('value', '')

                found_links = [link for link in expected_links if link in content]

                if found_links:
                    pages_with_links.append({
                        'title': page_title,
                        'links_found': found_links
                    })
                else:
                    pages_without_links.append(page_title)
        except Exception as e:
            pages_without_links.append(f"{page_title} (error: {e})")

    return {
        'test': 'hyperlinks_present',
        'passed': len(pages_with_links) >= 5,
        'message': f"Pages with links: {len(pages_with_links)}/11",
        'details': {
            'with_links': pages_with_links,
            'without_links': pages_without_links
        }
    }


def test_audit_log_exists():
    """Test 6: Verify audit log was created."""
    audit_log_path = JARVIS_ROOT / "data" / "confluence_publication_audit.json"

    if audit_log_path.exists():
        with open(audit_log_path, 'r') as f:
            audit = json.load(f)

        success_count = audit.get('success', 0)
        failure_count = audit.get('failures', 0)

        return {
            'test': 'audit_log_exists',
            'passed': success_count == 11 and failure_count == 0,
            'message': f"Success: {success_count}, Failures: {failure_count}",
            'details': audit
        }
    else:
        return {
            'test': 'audit_log_exists',
            'passed': False,
            'message': "Audit log file not found",
            'details': {}
        }


def main():
    """Run all validation tests."""
    print("=" * 80)
    print("JARVIS Framework - Confluence Publication Validation")
    print("=" * 80)
    print()

    # Load credentials
    try:
        credentials = load_credentials()
        session = create_session(credentials)
        print("✅ Credentials loaded")
        print(f"   Host: {credentials['host']}")
        print()
    except Exception as e:
        print(f"❌ Failed to load credentials: {e}")
        sys.exit(1)

    # Run tests
    results = []

    print("Running validation tests...\n")

    tests = [
        ("Space Exists", lambda: test_space_exists(session, credentials)),
        ("All Pages Exist", lambda: test_all_pages_exist(session, credentials)),
        ("Pages Have Content", lambda: test_pages_have_content(session, credentials)),
        ("System of Record Declaration", lambda: test_system_of_record_declaration(session, credentials)),
        ("Hyperlinks Present", lambda: test_hyperlinks_present(session, credentials)),
        ("Audit Log Exists", test_audit_log_exists)
    ]

    passed_count = 0
    failed_count = 0

    for test_name, test_func in tests:
        print(f"Running: {test_name}...", end=" ")
        try:
            result = test_func()
            results.append(result)

            if result['passed']:
                print(f"✅ PASSED - {result['message']}")
                passed_count += 1
            else:
                print(f"❌ FAILED - {result['message']}")
                failed_count += 1
        except Exception as e:
            print(f"❌ ERROR - {e}")
            results.append({
                'test': test_name,
                'passed': False,
                'message': f"Exception: {e}",
                'details': {}
            })
            failed_count += 1

    # Generate report
    report = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'total_tests': len(tests),
        'passed': passed_count,
        'failed': failed_count,
        'success_rate': round(passed_count / len(tests) * 100, 2) if len(tests) > 0 else 0,
        'results': results
    }

    # Save report
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Print summary
    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    print(f"Total Tests: {len(tests)}")
    print(f"✅ Passed: {passed_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"Success Rate: {report['success_rate']}%")
    print()
    print(f"📊 Report saved to: {REPORT_PATH}")
    print("=" * 80)

    # Exit with appropriate code
    sys.exit(0 if failed_count == 0 else 1)


if __name__ == '__main__':
    main()
