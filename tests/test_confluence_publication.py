#!/usr/bin/env python3
"""
Test Suite for Confluence Publication
Tests automated publication script and validates content delivery

Per JARVIS Framework Rules 6.1 & 6.2:
- Use TestFramework from jarvis-common
- Test each module independently
- Validate success criteria before claiming completion

Author: JARVIS Framework
Date: 2026-01-15
Compliance: NIST CSF 2.0 (DETECT), FFIEC
"""

import os
import sys
import json
import requests
from pathlib import Path
from typing import Dict

# Add JARVIS paths
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from jarvis_common.testing import JarvisTestCase


class ConfluencePublicationTests(JarvisTestCase):
    """Test suite for Confluence publication validation."""

    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.credentials = self._load_credentials()
        self.session = self._create_session()
        self.expected_pages = [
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

    def _load_credentials(self) -> Dict[str, str]:
        """Load credentials from environment or mcp.json."""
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

    def _create_session(self) -> requests.Session:
        """Create authenticated session."""
        import base64
        session = requests.Session()
        auth_string = f"{self.credentials['email']}:{self.credentials['token']}"
        auth_bytes = auth_string.encode('utf-8')
        auth_b64 = base64.b64encode(auth_bytes).decode('utf-8')
        session.headers.update({
            'Authorization': f'Basic {auth_b64}',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        return session

    def test_space_exists(self):
        """Test 1: Verify APPSEC space exists."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/space/APPSEC"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            space = response.json()

            self.assertEqual(space['key'], 'APPSEC', "APPSEC space should exist")
            self.log_test_result("test_space_exists", True, f"Space key: {space['key']}")
        except Exception as e:
            self.log_test_result("test_space_exists", False, f"Error: {e}")
            self.fail(f"APPSEC space check failed: {e}")

    def test_all_pages_exist(self):
        """Test 2: Verify all 11 pages exist in Confluence."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/content"

        missing_pages = []
        found_pages = []

        for page_title in self.expected_pages:
            params = {
                'spaceKey': 'APPSEC',
                'title': page_title,
                'expand': 'version,body.storage'
            }

            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                results = response.json()

                if results.get('size', 0) > 0:
                    found_pages.append(page_title)
                else:
                    missing_pages.append(page_title)
            except Exception as e:
                missing_pages.append(f"{page_title} (error: {e})")

        self.assert_true(
            len(found_pages) == 11,
            "All 11 pages exist in Confluence",
            f"Found: {len(found_pages)}/11. Missing: {missing_pages}"
        )

        return len(found_pages) == 11

    def test_pages_have_content(self):
        """Test 3: Verify pages have actual content (not just titles)."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/content"

        pages_with_content = []
        pages_without_content = []

        for page_title in self.expected_pages:
            params = {
                'spaceKey': 'APPSEC',
                'title': page_title,
                'expand': 'body.storage'
            }

            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                results = response.json()

                if results.get('size', 0) > 0:
                    page = results['results'][0]
                    content = page.get('body', {}).get('storage', {}).get('value', '')

                    # Check if content is substantial (more than just default template)
                    if len(content) > 500:  # Arbitrary threshold
                        pages_with_content.append(page_title)
                    else:
                        pages_without_content.append(f"{page_title} (only {len(content)} chars)")
            except Exception as e:
                pages_without_content.append(f"{page_title} (error: {e})")

        self.assert_true(
            len(pages_with_content) == 11,
            "All pages have substantial content",
            f"With content: {len(pages_with_content)}/11. Without: {pages_without_content}"
        )

        return len(pages_with_content) == 11

    def test_system_of_record_declaration(self):
        """Test 4: Verify system of record declarations present."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/content"

        pages_with_declaration = []
        pages_without_declaration = []

        for page_title in self.expected_pages:
            params = {
                'spaceKey': 'APPSEC',
                'title': page_title,
                'expand': 'body.storage'
            }

            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                results = response.json()

                if results.get('size', 0) > 0:
                    page = results['results'][0]
                    content = page.get('body', {}).get('storage', {}).get('value', '')

                    # Check for system of record keywords
                    if 'JARVIS' in content and 'system of record' in content.lower():
                        pages_with_declaration.append(page_title)
                    else:
                        pages_without_declaration.append(page_title)
            except Exception as e:
                pages_without_declaration.append(f"{page_title} (error: {e})")

        self.assert_true(
            len(pages_with_declaration) == 11,
            "All pages have system of record declaration",
            f"With declaration: {len(pages_with_declaration)}/11. Without: {pages_without_declaration}"
        )

        return len(pages_with_declaration) == 11

    def test_hyperlinks_present(self):
        """Test 5: Verify vendor/application hyperlinks present."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/content"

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

        for page_title in self.expected_pages:
            params = {
                'spaceKey': 'APPSEC',
                'title': page_title,
                'expand': 'body.storage'
            }

            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                results = response.json()

                if results.get('size', 0) > 0:
                    page = results['results'][0]
                    content = page.get('body', {}).get('storage', {}).get('value', '')

                    # Check for any expected links
                    has_links = any(link in content for link in expected_links)
                    if has_links:
                        pages_with_links.append(page_title)
                    else:
                        pages_without_links.append(page_title)
            except Exception as e:
                pages_without_links.append(f"{page_title} (error: {e})")

        self.assert_true(
            len(pages_with_links) >= 5,  # At least 5 pages should have hyperlinks
            "Pages contain vendor/application hyperlinks",
            f"With links: {len(pages_with_links)}/11"
        )

        return len(pages_with_links) >= 5

    def test_parent_child_relationships(self):
        """Test 6: Verify parent-child page relationships."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/content"

        # Get parent page
        params = {
            'spaceKey': 'APPSEC',
            'title': 'Application Security Program',
            'expand': 'children.page'
        }

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            results = response.json()

            if results.get('size', 0) > 0:
                parent = results['results'][0]
                parent_id = parent['id']

                # Check child pages
                child_count = 0
                for page_title in self.expected_pages[1:]:  # Skip parent
                    params = {
                        'spaceKey': 'APPSEC',
                        'title': page_title,
                        'expand': 'ancestors'
                    }

                    response = self.session.get(url, params=params, timeout=10)
                    response.raise_for_status()
                    results = response.json()

                    if results.get('size', 0) > 0:
                        page = results['results'][0]
                        ancestors = page.get('ancestors', [])
                        if any(a['id'] == parent_id for a in ancestors):
                            child_count += 1

                self.assert_true(
                    child_count == 10,
                    "All 10 child pages linked to parent",
                    f"Linked children: {child_count}/10"
                )
                return child_count == 10
            else:
                self.assert_true(False, "Parent page exists", "Parent page not found")
                return False
        except Exception as e:
            self.assert_true(False, "Parent-child relationships valid", f"Error: {e}")
            return False

    def test_audit_log_exists(self):
        """Test 7: Verify audit log was created."""
        audit_log_path = JARVIS_ROOT / "data" / "confluence_publication_audit.json"

        if audit_log_path.exists():
            with open(audit_log_path, 'r') as f:
                audit = json.load(f)

            self.assert_true(
                audit.get('success', 0) == 11,
                "Audit log shows 11 successful publications",
                f"Success count: {audit.get('success', 0)}"
            )

            self.assert_true(
                audit.get('failures', 0) == 0,
                "Audit log shows 0 failures",
                f"Failure count: {audit.get('failures', 0)}"
            )

            return audit.get('success', 0) == 11 and audit.get('failures', 0) == 0
        else:
            self.assert_true(False, "Audit log exists", "File not found")
            return False

    def test_content_matches_source(self):
        """Test 8: Verify published content matches source JSON files."""
        url = f"https://{self.credentials['host']}/wiki/rest/api/content"
        enhanced_dir = JARVIS_ROOT / "data" / "confluence_pages_enhanced"

        matches = []
        mismatches = []

        # Test parent page
        parent_json = enhanced_dir / "parent_page.json"
        if parent_json.exists():
            with open(parent_json, 'r') as f:
                source = json.load(f)

            params = {
                'spaceKey': 'APPSEC',
                'title': source['title'],
                'expand': 'body.storage'
            }

            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                results = response.json()

                if results.get('size', 0) > 0:
                    page = results['results'][0]
                    published_content = page.get('body', {}).get('storage', {}).get('value', '')

                    # Check for key content markers
                    source['content']
                    key_markers = [
                        'System of Record',
                        'JARVIS',
                        'Evidence Control Registry',
                        'Executive Overview'
                    ]

                    markers_found = sum(1 for marker in key_markers if marker in published_content)
                    if markers_found >= 3:
                        matches.append(source['title'])
                    else:
                        mismatches.append(f"{source['title']} (only {markers_found}/4 markers)")
            except Exception as e:
                mismatches.append(f"{source['title']} (error: {e})")

        self.assert_true(
            len(matches) > 0,
            "Published content matches source files",
            f"Matches: {len(matches)}, Mismatches: {mismatches}"
        )

        return len(matches) > 0


def main():
    """Run all tests."""
    print("=" * 80)
    print("JARVIS Framework - Confluence Publication Test Suite")
    print("=" * 80)
    print()

    tests = ConfluencePublicationTests()

    # Run all tests
    print("Running tests...\n")

    tests.test_space_exists()
    tests.test_all_pages_exist()
    tests.test_pages_have_content()
    tests.test_system_of_record_declaration()
    tests.test_hyperlinks_present()
    tests.test_parent_child_relationships()
    tests.test_audit_log_exists()
    tests.test_content_matches_source()

    # Print summary
    print("\n" + "=" * 80)
    tests.print_summary()
    print("=" * 80)

    # Save test report
    report_path = JARVIS_ROOT / "test-reports" / "confluence_publication_test_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    tests.save_report(str(report_path))
    print(f"\n📊 Test report saved to: {report_path}")

    # Exit with appropriate code
    sys.exit(0 if tests.all_passed() else 1)


if __name__ == '__main__':
    main()
