#!/usr/bin/env python3
"""
Fetch Confluence page content using Atlassian API
Part of JARVIS framework for Confluence integration
"""

import os
import sys
import json
import base64
import requests
from pathlib import Path
from typing import Optional, Dict, Any

# JARVIS: prefer framework credential module (reads jarvis-credentials/credentials.env)
JARVIS_ROOT = Path(__file__).resolve().parent.parent
if str(JARVIS_ROOT) not in sys.path:
    sys.path.insert(0, str(JARVIS_ROOT))
try:
    from Automation.atlassian_credentials import get_atlassian_credentials as _get_creds
    _framework_creds = _get_creds
except ImportError:
    _framework_creds = None


def get_atlassian_credentials() -> Dict[str, Optional[str]]:
    """Get Atlassian credentials from JARVIS credentials.env or environment."""
    if _framework_creds:
        c = _framework_creds()
        if c:
            return c
    return {
        'host': os.getenv('ATLASSIAN_HOST') or os.getenv('JIRA_HOST'),
        'email': os.getenv('ATLASSIAN_EMAIL') or os.getenv('JIRA_EMAIL'),
        'token': os.getenv('ATLASSIAN_API_TOKEN') or os.getenv('JIRA_API_TOKEN'),
    }

def create_auth_header(email: str, token: str) -> str:
    """Create Basic Auth header for Atlassian API"""
    credentials = f"{email}:{token}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"

def fetch_confluence_page(
    page_id: str,
    host: str,
    email: str,
    token: str,
    export_format: str = "storage"
) -> Dict[str, Any]:
    """
    Fetch Confluence page content using Atlassian REST API

    Args:
        page_id: Confluence page ID
        host: Atlassian host (e.g., 'candescentco.atlassian.net')
        email: Atlassian account email
        token: Atlassian API token
        export_format: Export format ('wiki', 'storage', or 'view')

    Returns:
        Dictionary with page data
    """
    url = f"https://{host}/wiki/rest/api/content/{page_id}"
    headers = {
        'Authorization': create_auth_header(email, token),
        'Accept': 'application/json',
        'Content-Type': 'application/json',
    }
    params = {
        'expand': f'body.{export_format},version,space,ancestors'
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching Confluence page: {e}", file=sys.stderr)
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response status: {e.response.status_code}", file=sys.stderr)
            print(f"Response body: {e.response.text}", file=sys.stderr)
        raise

def convert_storage_to_markdown(storage_content: str) -> str:
    """
    Basic conversion from Confluence storage format to Markdown
    This is a simplified converter - full conversion would require parsing the storage format
    """
    # This is a placeholder - full conversion would need to parse Confluence storage format
    # For now, return the raw content with a note
    return f"""# Confluence Page Content (Storage Format)

**Note**: This content is in Confluence storage format. Full markdown conversion would require parsing the storage format.

---

{storage_content}
"""

def main():
    """Main function. Supports CLI: page_id [output_dir]. Credentials from jarvis-credentials/credentials.env or ATLASSIAN_* env."""
    import argparse
    parser = argparse.ArgumentParser(description="Fetch Confluence page by ID")
    parser.add_argument("page_id", nargs="?", default="191467342", help="Confluence page ID (default: 191467342)")
    parser.add_argument("--output-dir", "-o", help="Output directory (default: Shared-Outputs/confluence-extracts)")
    args = parser.parse_args()
    page_id = args.page_id
    space_key = "DIDS"
    page_title = ""

    # Get credentials (JARVIS: jarvis-credentials/credentials.env via load-credentials.sh or ATLASSIAN_*)
    creds = get_atlassian_credentials()

    if not all([creds['host'], creds['email'], creds['token']]):
        print("Error: Atlassian credentials not configured", file=sys.stderr)
        print("Set ATLASSIAN_HOST, ATLASSIAN_EMAIL, and ATLASSIAN_API_TOKEN environment variables", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching Confluence page {page_id} from {creds['host']}...")

    try:
        # Fetch page content
        page_data = fetch_confluence_page(
            page_id=page_id,
            host=creds['host'],
            email=creds['email'],
            token=creds['token'],
            export_format="storage"
        )

        # Extract key information
        title = page_data.get('title', page_title)
        space_name = page_data.get('space', {}).get('name', space_key)
        version = page_data.get('version', {}).get('number', 'unknown')
        body_content = page_data.get('body', {}).get('storage', {}).get('value', '')
        page_url = f"https://{creds['host']}/wiki{page_data.get('_links', {}).get('webui', '')}"

        # Create output structure
        output = {
            'metadata': {
                'page_id': page_id,
                'title': title,
                'space': space_name,
                'space_key': space_key,
                'version': version,
                'url': page_url,
                'exported_at': str(Path(__file__).parent.parent / 'Shared-Outputs' / 'confluence-extracts'),
            },
            'content': {
                'storage_format': body_content,
            }
        }

        # Print summary
        print("\n✓ Successfully fetched page:")
        print(f"  Title: {title}")
        print(f"  Space: {space_name}")
        print(f"  Version: {version}")
        print(f"  URL: {page_url}")
        print(f"  Content length: {len(body_content)} characters")

        # Save to JSON
        output_dir = Path(args.output_dir) if args.output_dir else (Path(__file__).parent.parent / 'Shared-Outputs' / 'confluence-extracts')
        output_dir = output_dir.resolve()
        output_dir.mkdir(parents=True, exist_ok=True)

        json_file = output_dir / f"confluence-page-{page_id}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved JSON to: {json_file}")

        # Save markdown version
        md_file = output_dir / f"confluence-page-{page_id}.md"
        md_content = f"""# {title}

**Space**: {space_name} ({space_key})
**Page ID**: {page_id}
**Version**: {version}
**URL**: {page_url}
**Exported**: {output['metadata'].get('exported_at', 'unknown')}

---

## Page Content

{body_content}
"""
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        print(f"✓ Saved Markdown to: {md_file}")

        return output

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
