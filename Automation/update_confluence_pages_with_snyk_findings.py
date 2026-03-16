#!/usr/bin/env python3
"""
Update Confluence AppSec Pages with Snyk vs Contrast Findings

Uses the publish_to_confluence_automated.py pattern to update pages.
"""
import json
import sys
from pathlib import Path

# Import the ConfluencePublisher from publish_to_confluence_automated
sys.path.insert(0, str(Path(__file__).parent))
from publish_to_confluence_automated import ConfluencePublisher

# Read updated page content
jarvis_root = Path(__file__).parent.parent
page1_file = jarvis_root / "data" / "confluence_pages" / "child_page_4_security_tools_and_integration_updated.json"
page2_file = jarvis_root / "data" / "confluence_pages" / "child_page_2_secure_development_lifecycle_(sdlc)_updated.json"

# Page IDs
PAGE_IDS = {
    "security_tools": "546341005",
    "sdlc": "546340986"
}

def main():
    """Update Confluence pages with new content."""
    print("=" * 80)
    print("Updating Confluence AppSec Pages with Snyk vs Contrast Findings")
    print("=" * 80)

    # Initialize publisher
    try:
        publisher = ConfluencePublisher(dry_run=False)
        print("✅ Confluence publisher initialized")
    except Exception as e:
        print(f"❌ Error initializing publisher: {e}")
        print("\nNote: This script requires Atlassian credentials in MCP config")
        print("      or use manual update via Confluence UI")
        return 1

    # Update Security Tools & Integration page
    print("\n📄 Updating Security Tools & Integration page...")
    try:
        with open(page1_file, 'r') as f:
            page1_data = json.load(f)

        # Get current page to get version
        from pathlib import Path

        # Read MCP config for credentials
        mcp_config_path = Path.home() / '.cursor' / 'mcp.json'
        try:
            with open(mcp_config_path, 'r') as f:
                json.load(f)
        except:
            print("⚠️  Could not read MCP config, trying alternative method...")
            # Try using publisher's credentials
            pass

        # Use publisher's update method
        result1 = publisher.update_page(
            page_id=PAGE_IDS["security_tools"],
            title=page1_data['title'],
            content=page1_data['content'],
            version=None  # Will fetch current version
        )
        print("✅ Security Tools & Integration page updated")
        print(f"   Page ID: {result1.get('id', PAGE_IDS['security_tools'])}")
        print(f"   Version: {result1.get('version', {}).get('number', 'N/A')}")

    except Exception as e:
        print(f"❌ Error updating page 1: {e}")
        print("   Content file: child_page_4_security_tools_and_integration_updated.json")
        return 1

    # Update SDLC page
    print("\n📄 Updating Secure Development Lifecycle (SDLC) page...")
    try:
        with open(page2_file, 'r') as f:
            page2_data = json.load(f)

        result2 = publisher.update_page(
            page_id=PAGE_IDS["sdlc"],
            title=page2_data['title'],
            content=page2_data['content'],
            version=None  # Will fetch current version
        )
        print("✅ SDLC page updated")
        print(f"   Page ID: {result2.get('id', PAGE_IDS['sdlc'])}")
        print(f"   Version: {result2.get('version', {}).get('number', 'N/A')}")

    except Exception as e:
        print(f"❌ Error updating page 2: {e}")
        print("   Content file: child_page_2_secure_development_lifecycle_(sdlc)_updated.json")
        return 1

    print("\n" + "=" * 80)
    print("✅ All pages updated successfully!")
    print("=" * 80)
    return 0

if __name__ == "__main__":
    sys.exit(main())
