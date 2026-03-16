#!/usr/bin/env python3
"""
Update Security Tools & Integration Confluence Page with Snyk vs Contrast findings

Uses Atlassian MCP server to update the existing page.
"""
import json
from pathlib import Path

# Read updated page content
page_file = Path(__file__).parent.parent / "data" / "confluence_pages" / "child_page_4_security_tools_and_integration_updated.json"
with open(page_file, 'r') as f:
    page_data = json.load(f)

# Page ID from publication state
page_id = "546341005"

print("📄 Updating Confluence page:")
print(f"   Page ID: {page_id}")
print(f"   Title: {page_data['title']}")
print(f"   Space: {page_data['space_key']}")
print(f"   Content length: {len(page_data['content'])} characters")
print("\n✅ Page content prepared for update")
print("\n📋 To update, use Atlassian MCP tool:")
print("   atlassian_update_confluence_page")
print(f"     page_id: {page_id}")
print(f"     title: {page_data['title']}")
print("     content: [content from file]")
print("     content_format: wiki")
