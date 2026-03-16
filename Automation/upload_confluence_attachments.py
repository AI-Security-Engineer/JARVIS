#!/usr/bin/env python3
"""
Upload attachments/images to Confluence pages

Uses JARVIS Framework credential resolution (Automation/atlassian_credentials.py).
"""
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
_auth_header = basic_auth_header(creds)

def upload_attachment(page_id: str, file_path: str, comment: str = None):
    """Upload a file attachment to a Confluence page."""
    file_path_obj = Path(file_path)
    if not file_path_obj.exists():
        print(f"ERROR: File not found: {file_path}")
        return False

    print(f"📎 Uploading: {file_path_obj.name}")
    print(f"   To page: {page_id}")

    url = f"https://{host}/wiki/rest/api/content/{page_id}/child/attachment"

    headers = {
        "Authorization": _auth_header,
        "X-Atlassian-Token": "no-check",
    }

    with open(file_path_obj, 'rb') as f:
        files = {'file': (file_path_obj.name, f, 'image/png')}
        data = {}
        if comment:
            data['comment'] = comment

        try:
            response = requests.post(url, headers=headers, files=files, data=data)
            response.raise_for_status()
            result = response.json()

            if result.get('results'):
                attachment = result['results'][0]
                print(f"✅ Successfully uploaded: {attachment.get('title', file_path_obj.name)}")
                print(f"   Attachment ID: {attachment.get('id')}")
                print(f"   Download URL: https://{host}/wiki{attachment.get('_links', {}).get('download', '')}")
                return True
            else:
                print("⚠️ Upload completed but no attachment returned")
                return True

        except requests.exceptions.RequestException as e:
            print(f"❌ Error uploading file: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"   Response: {e.response.text}")
            return False

def main():
    """Main execution."""
    print("=" * 80)
    print("Uploading Images to Confluence Page")
    print("=" * 80)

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
        if upload_attachment(page_id, str(image["path"]), image["comment"]):
            success_count += 1
        print(f"{'=' * 80}")

    print(f"\n{'=' * 80}")
    print(f"✅ Upload complete: {success_count}/{len(images)} files uploaded")
    print(f"{'=' * 80}")
    print(f"\nPage URL: https://{host}/wiki/spaces/APPSEC/pages/{page_id}")

    return 0 if success_count == len(images) else 1

if __name__ == "__main__":
    sys.exit(main())
