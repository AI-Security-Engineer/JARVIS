#!/usr/bin/env python3
"""
JARVIS Framework: Create a Contrast Scan (SAST) project via API

Uses JARVIS Contrast credentials only (Automation/contrast_credentials.py).
Use this script to add a repo as a Contrast Scan project in a framework-first way.
After the project exists, connecting the GitHub repo may require Contrast UI or
additional API steps depending on your Contrast setup.

Official documentation (validate assumptions from these):
  Contrast REST API for SAST (Scan): https://api.contrastsecurity.com/scan/v1
  View your API keys: https://docs.contrastsecurity.com/en/personal-keys-287425.html
  JARVIS reference: Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md

Usage:
    python3 Automation/contrast_scan_create_project.py --name dx-docs [--language JAVASCRIPT]
    python3 Automation/contrast_scan_create_project.py --name dfh-digital-insight/dx-docs --language JAVASCRIPT
    python3 Automation/contrast_scan_create_project.py --name my-app --language JAVA --dry-run

References:
    Documentation/CONTRAST-ADD-REPO-DX-DOCS-JARVIS-RULES.md
    Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md
    Automation/contrast_credentials.py
"""

import argparse
import base64
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# JARVIS root
JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.contrast_credentials import get_contrast_credentials


def get_auth_header(username: str, service_key: str) -> str:
    """Basic Auth for Contrast API (username:service_key)."""
    credentials = f"{username}:{service_key}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"


def get_headers(creds: Dict[str, str]) -> Dict[str, str]:
    """
    Headers for Contrast API requests.
    Matches sample: Authorization: <raw base64>, API-Key: <api_key>, Accept: application/json.
    When creds has authorization_header (from CONTRAST_AUTHORIZATION_HEADER), use it as the
    Authorization value; otherwise build Basic from username:service_key.
    """
    if creds.get("authorization_header"):
        auth_value = creds["authorization_header"]
    else:
        auth_value = get_auth_header(creds["username"], creds["service_key"])
    return {
        "API-Key": creds["api_key"],
        "Authorization": auth_value,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def scan_base_url(creds: Dict[str, str]) -> str:
    """
    Base URL for Contrast Scan API.
    If your Contrast instance uses a different Scan API path, set CONTRAST_SCAN_API_URL
    in jarvis-credentials/credentials.env (e.g. https://cs001.contrastsecurity.com/Contrast/api/scan/v1).
    """
    import os
    env_url = os.getenv("CONTRAST_SCAN_API_URL")
    if env_url:
        return env_url.rstrip("/")
    # Default: same host as main API, common Scan path
    api_url = creds.get("api_url") or f"https://{creds['host_name']}/Contrast"
    return f"{api_url}/api/scan/v1"


def create_scan_project(
    name: str,
    language: str = "JAVASCRIPT",
    archived: bool = False,
    dry_run: bool = False,
) -> Optional[Dict[str, Any]]:
    """
    Create a Contrast Scan (SAST) project using JARVIS credentials.

    Returns the created project dict on success, None on failure.
    If the Scan API endpoint returns 404/405, verify CONTRAST_SCAN_API_URL or
    Contrast's current Scan API docs for your version.
    """
    creds = get_contrast_credentials()
    if not creds:
        print(
            "Error: Contrast credentials not found. Configure jarvis-credentials/credentials.env or MCP contrast env.",
            file=sys.stderr,
        )
        return None

    base = scan_base_url(creds)
    org_id = creds.get("org_id") or ""
    if not org_id:
        print("Error: Contrast org_id not found in credentials.", file=sys.stderr)
        return None
    url = f"{base}/organizations/{org_id}/projects"
    headers = get_headers(creds)
    body = {
        "name": name,
        "language": language.upper(),
        "archived": archived,
    }

    if dry_run:
        print("Dry run: would POST", url, "with body:", json.dumps(body, indent=2))
        return {"dry_run": True, "url": url, "body": body}

    try:
        import requests
    except ImportError:
        print("Error: requests not installed. pip install requests (required for non-dry-run).", file=sys.stderr)
        return None

    try:
        resp = requests.post(url, headers=headers, json=body, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        print("Created Contrast Scan project:", data.get("name") or name)
        return data
    except requests.exceptions.HTTPError as e:
        if e.response.status_code in (404, 405):
            print(
                "Note: Scan API endpoint may differ for your Contrast version. "
                "Set CONTRAST_SCAN_API_URL in credentials.env or see Contrast Scan API docs.",
                file=sys.stderr,
            )
        print("Error creating Scan project:", e.response.status_code, e.response.text, file=sys.stderr)
        return None
    except Exception as e:
        print("Error:", e, file=sys.stderr)
        return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a Contrast Scan (SAST) project using JARVIS credentials."
    )
    parser.add_argument("--name", "-n", required=True, help="Project name (e.g. dx-docs or owner/repo)")
    parser.add_argument(
        "--language",
        "-l",
        default="JAVASCRIPT",
        help="Language (e.g. JAVASCRIPT, JAVA, PYTHON, UNKNOWN). Default: JAVASCRIPT",
    )
    parser.add_argument("--archived", action="store_true", help="Create project as archived")
    parser.add_argument("--dry-run", action="store_true", help="Print request only, do not POST")
    args = parser.parse_args()

    result = create_scan_project(
        name=args.name,
        language=args.language,
        archived=args.archived,
        dry_run=args.dry_run,
    )
    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
