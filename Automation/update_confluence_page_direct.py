#!/usr/bin/env python3
"""
Update Confluence Page directly using JARVIS Framework credentials.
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

# Read page data
page_file = Path(__file__).parent.parent / "data" / "confluence_pages" / "child_page_4_security_tools_and_integration.json"
with open(page_file, "r") as f:
    page_data = json.load(f)

page_id = "546341005"
title = page_data["title"]
content_wiki = page_data["content"]

# Step 1: Get current page to get version
print("Getting current page version...")
get_url = f"https://{host}/wiki/rest/api/content/{page_id}?expand=version"
response = requests.get(get_url, headers=headers)
response.raise_for_status()
current_page = response.json()
current_version = current_page['version']['number']
print(f"Current version: {current_version}")

# Step 2: Convert wiki to storage format
print("Converting wiki markup to storage format...")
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
print("Conversion successful")

# Step 3: Update page
print("Updating page...")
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
