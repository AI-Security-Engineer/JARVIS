#!/usr/bin/env python3
"""
Upload Mermaid diagram images to Confluence page

Uses ConfluencePublisher attach_file method.
"""
import os
import sys
import json
from pathlib import Path

# Import ConfluencePublisher
sys.path.insert(0, str(Path(__file__).parent))
from publish_to_confluence_automated import ConfluencePublisher

def main():
    """Upload images to Confluence page."""
    print("=" * 80)
    print("Uploading Images to Confluence Page")
    print("=" * 80)

    # Try to get credentials from MCP config and set as environment variables
    # Check multiple possible config locations
    mcp_config_paths = [
        Path.home() / '.cursor' / 'mcp.json',
        Path.home() / '.config' / 'cursor' / 'mcp.json',
    ]

    credentials_found = False
    for mcp_config_path in mcp_config_paths:
        try:
            if mcp_config_path.exists():
                with open(mcp_config_path, 'r') as f:
                    mcp_config = json.load(f)
                # Try different config structures
                atlassian_config = None
                if 'mcpServers' in mcp_config:
                    atlassian_config = mcp_config.get('mcpServers', {}).get('atlassian', {}).get('env', {})
                elif 'atlassian' in mcp_config:
                    atlassian_config = mcp_config.get('atlassian', {}).get('env', {})

                if atlassian_config:
                    if atlassian_config.get('ATLASSIAN_HOST'):
                        os.environ['ATLASSIAN_HOST'] = atlassian_config['ATLASSIAN_HOST']
                    if atlassian_config.get('ATLASSIAN_EMAIL'):
                        os.environ['ATLASSIAN_EMAIL'] = atlassian_config['ATLASSIAN_EMAIL']
                    if atlassian_config.get('ATLASSIAN_API_TOKEN'):
                        os.environ['ATLASSIAN_API_TOKEN'] = atlassian_config['ATLASSIAN_API_TOKEN']
                    if all([os.getenv('ATLASSIAN_HOST'), os.getenv('ATLASSIAN_EMAIL'), os.getenv('ATLASSIAN_API_TOKEN')]):
                        print("✅ Credentials loaded from MCP config")
                        credentials_found = True
                        break
        except Exception:
            continue

    if not credentials_found:
        print("⚠️ Could not load credentials from MCP config")
        print("   Trying environment variables...")

    # Initialize publisher
    try:
        publisher = ConfluencePublisher(dry_run=False)
        print("✅ Confluence publisher initialized")
    except Exception as e:
        print(f"❌ Error initializing publisher: {e}")
        print("\nNote: This script requires Atlassian credentials")
        print("      Set ATLASSIAN_HOST, ATLASSIAN_EMAIL, and ATLASSIAN_API_TOKEN")
        return 1

    jarvis_root = Path(__file__).parent.parent
    page_id = "578258793"  # Security Tools Standardization Analysis

    # Images to upload
    images = [
        {
            "path": jarvis_root / "mermaid_images" / "security-tools-standardization-decision-flow.png",
            "comment": "Security Tools Standardization Decision Flow diagram"
        },
        {
            "path": jarvis_root / "mermaid_images" / "security-methodology-coverage-comparison.png",
            "comment": "Security Methodology Coverage Comparison diagram"
        }
    ]

    success_count = 0
    for image in images:
        print(f"\n{'=' * 80}")
        print(f"📎 Uploading: {image['path'].name}")
        try:
            result = publisher.attach_file(page_id, image["path"], image["comment"])
            print(f"✅ Successfully uploaded: {result.get('title', image['path'].name)}")
            print(f"   Attachment ID: {result.get('id')}")
            success_count += 1
        except Exception as e:
            print(f"❌ Error uploading {image['path'].name}: {e}")
        print(f"{'=' * 80}")

    print(f"\n{'=' * 80}")
    print(f"✅ Upload complete: {success_count}/{len(images)} files uploaded")
    print(f"{'=' * 80}")
    print(f"\nPage URL: https://{publisher.credentials['host']}/wiki/spaces/APPSEC/pages/{page_id}")

    return 0 if success_count == len(images) else 1

if __name__ == "__main__":
    sys.exit(main())
