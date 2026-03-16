#!/usr/bin/env python3
"""
Update Security Tools & Integration Confluence Page with Snyk vs Contrast findings

Uses Atlassian MCP server to update the existing page.
"""
import json
import sys
import requests
import base64
from pathlib import Path

# Read MCP config
mcp_config_path = Path.home() / '.cursor' / 'mcp.json'
try:
    with open(mcp_config_path, 'r') as f:
        mcp_config = json.load(f)
except Exception as e:
    print(f"ERROR: Could not read MCP config: {e}")
    sys.exit(1)

# Get Atlassian credentials
atlassian_config = mcp_config.get('mcpServers', {}).get('atlassian', {}).get('env', {})
host = atlassian_config.get('ATLASSIAN_HOST')
email = atlassian_config.get('ATLASSIAN_EMAIL')
token = atlassian_config.get('ATLASSIAN_API_TOKEN')

if not all([host, email, token]):
    print("ERROR: Atlassian credentials not found in MCP config")
    print(f"   Host: {host}")
    print(f"   Email: {email}")
    print(f"   Token: {'***' if token else 'MISSING'}")
    sys.exit(1)

# Read updated page data
page_file = Path(__file__).parent.parent / "data" / "confluence_pages" / "child_page_4_security_tools_and_integration_updated.json"
with open(page_file, 'r') as f:
    page_data = json.load(f)

page_id = "546341005"
title = page_data['title']
content_wiki = page_data['content']

# Create auth header
credentials = f"{email}:{token}"
encoded = base64.b64encode(credentials.encode()).decode()
headers = {
    'Authorization': f'Basic {encoded}',
    'Accept': 'application/json',
    'Content-Type': 'application/json',
}

# Step 1: Get current page to get version
print("📄 Getting current page version...")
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

print("\n✅ Page updated successfully!")
print(f"   Page ID: {updated_page['id']}")
print(f"   Title: {updated_page['title']}")
print(f"   Version: {updated_page['version']['number']}")
print(f"   URL: https://{host}/wiki{updated_page['_links']['webui']}")
