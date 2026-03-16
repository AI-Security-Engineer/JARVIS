#!/usr/bin/env python3
"""
Update Confluence AppSec Pages with Snyk vs Contrast Findings

Uses JARVIS Framework credential resolution (Automation/atlassian_credentials.py).
"""
import json
import requests
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlassian_credentials import get_atlassian_credentials, basic_auth_header

creds = get_atlassian_credentials()
if not creds:
    print("ERROR: Atlassian credentials not found")
    print("   JARVIS Framework: ~/.cursor/mcp.json → mcpServers.atlassian.env or env ATLASSIAN_*")
    sys.exit(1)

host = creds["host"]
headers = {
    "Authorization": basic_auth_header(creds),
    "Accept": "application/json",
    "Content-Type": "application/json",
}

# Read updated page content
jarvis_root = Path(__file__).parent.parent
page1_file = jarvis_root / "data" / "confluence_pages" / "child_page_4_security_tools_and_integration_updated.json"
page2_file = jarvis_root / "data" / "confluence_pages" / "child_page_2_secure_development_lifecycle_(sdlc)_updated.json"

# Page IDs
PAGE_IDS = {
    "security_tools": "546341005",
    "sdlc": "546340986"
}

def update_page(page_id: str, title: str, content_wiki: str) -> dict:
    """Update a Confluence page."""
    # Step 1: Get current page to get version
    print(f"📄 Getting current page version for {title}...")
    get_url = f"https://{host}/wiki/rest/api/content/{page_id}?expand=version"
    response = requests.get(get_url, headers=headers)
    response.raise_for_status()
    current_page = response.json()
    current_version = current_page['version']['number']
    print(f"✅ Current version: {current_version}")

    # Step 2: Convert wiki to storage format
    print("🔄 Converting wiki markup to storage format...")
    convert_url = f"https://{host}/wiki/rest/api/contentbody/convert/storage"
    convert_response = requests.post(
        convert_url,
        json={
            "value": content_wiki,
            "representation": "wiki"
        },
        headers=headers
    )
    convert_response.raise_for_status()
    content_storage = convert_response.json()['value']
    print("✅ Conversion successful")

    # Step 3: Update page
    print("📝 Updating page...")
    update_url = f"https://{host}/wiki/rest/api/content/{page_id}"
    update_data = {
        "version": {"number": current_version + 1},
        "type": "page",
        "title": title,
        "body": {
            "storage": {
                "value": content_storage,
                "representation": "storage"
            }
        }
    }

    update_response = requests.put(update_url, json=update_data, headers=headers)
    update_response.raise_for_status()
    updated_page = update_response.json()

    print("✅ Page updated successfully!")
    print(f"   Page ID: {updated_page['id']}")
    print(f"   Title: {updated_page['title']}")
    print(f"   Version: {updated_page['version']['number']}")
    print(f"   URL: https://{host}/wiki{updated_page['_links']['webui']}")

    return updated_page

def main():
    """Main execution."""
    print("=" * 80)
    print("Updating Confluence AppSec Pages with Snyk vs Contrast Findings")
    print("=" * 80)

    # Update Security Tools & Integration page
    print("\n" + "=" * 80)
    print("Page 1: Security Tools & Integration")
    print("=" * 80)
    try:
        with open(page1_file, 'r') as f:
            page1_data = json.load(f)

        result1 = update_page(
            page_id=PAGE_IDS["security_tools"],
            title=page1_data['title'],
            content_wiki=page1_data['content']
        )
        print(f"✅ Successfully updated: {result1['title']}")

    except Exception as e:
        print(f"❌ Error updating Security Tools & Integration page: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Update SDLC page
    print("\n" + "=" * 80)
    print("Page 2: Secure Development Lifecycle (SDLC)")
    print("=" * 80)
    try:
        with open(page2_file, 'r') as f:
            page2_data = json.load(f)

        result2 = update_page(
            page_id=PAGE_IDS["sdlc"],
            title=page2_data['title'],
            content_wiki=page2_data['content']
        )
        print(f"✅ Successfully updated: {result2['title']}")

    except Exception as e:
        print(f"❌ Error updating SDLC page: {e}")
        import traceback
        traceback.print_exc()
        return 1

    print("\n" + "=" * 80)
    print("✅ All pages updated successfully!")
    print("=" * 80)
    print("\nUpdated Pages:")
    print(f"  1. Security Tools & Integration: https://{host}/wiki/spaces/APPSEC/pages/{PAGE_IDS['security_tools']}")
    print(f"  2. Secure Development Lifecycle (SDLC): https://{host}/wiki/spaces/APPSEC/pages/{PAGE_IDS['sdlc']}")
    print("\nNext Step: Upload images to Security Tools Standardization Analysis page (578258793)")

    return 0

if __name__ == "__main__":
    sys.exit(main())
