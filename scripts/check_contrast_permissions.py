#!/usr/bin/env python3
"""
Check Contrast Security user permissions and access level

Usage:
    python3 scripts/check_contrast_permissions.py

Created: 2026-01-09
Author: JARVIS
"""

import base64
import requests
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List

# JARVIS root and Contrast credentials (single source: jarvis-credentials/credentials.env)
JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
from Automation.contrast_credentials import get_contrast_credentials

_creds = get_contrast_credentials()
if not _creds:
    print("Error: Contrast credentials not found. Set CONTRAST_* in jarvis-credentials/credentials.env", file=sys.stderr)
    sys.exit(1)
CONTRAST_HOST = _creds["host_name"]
CONTRAST_ORG_ID = _creds["org_id"]
CONTRAST_API_KEY = _creds["api_key"]
CONTRAST_USERNAME = _creds["username"]
CONTRAST_SERVICE_KEY = _creds["service_key"]
BASE_URL = f"https://{CONTRAST_HOST}/api/v4/organizations/{CONTRAST_ORG_ID}"


def get_auth_header() -> str:
    """Generate Basic Auth header for Contrast API"""
    credentials = f"{CONTRAST_USERNAME}:{CONTRAST_SERVICE_KEY}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"


def get_headers() -> Dict[str, str]:
    """Get headers for Contrast API requests"""
    return {
        "API-Key": CONTRAST_API_KEY,
        "Authorization": get_auth_header(),
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


def get_available_actions() -> Optional[List[str]]:
    """Get list of available actions for the organization"""
    url = f"{BASE_URL}/actions"

    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"⚠️  Status {response.status_code}: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return None


def check_user_access(username: str = None) -> Optional[Dict[str, Any]]:
    """Check user access using authorization query"""
    if username is None:
        username = CONTRAST_USERNAME

    # First, try to get user by username to get user ID
    user_url = f"{BASE_URL}/users/{username}"

    try:
        user_response = requests.get(user_url, headers=get_headers(), timeout=30)
        if user_response.status_code == 200:
            user_data = user_response.json()
            user_id = user_data.get("userId")

            # Now query authorization
            auth_url = f"{BASE_URL}/access-control-query/users/{user_id}"
            auth_response = requests.get(auth_url, headers=get_headers(), timeout=30)

            if auth_response.status_code == 200:
                return auth_response.json()
            else:
                print(f"⚠️  Authorization query status {auth_response.status_code}: {auth_response.text}")
                return None
        else:
            print(f"⚠️  User lookup status {user_response.status_code}: {user_response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return None


def main():
    print("=" * 70)
    print("CONTRAST SECURITY - PERMISSION CHECK")
    print("=" * 70)
    print(f"User: {CONTRAST_USERNAME}")
    print(f"Organization: {CONTRAST_ORG_ID}")
    print()

    # Check available actions
    print("Checking available actions...")
    actions = get_available_actions()
    if actions:
        print(f"✅ Available actions: {len(actions)}")
        print("\nKey permissions:")
        key_permissions = [
            "PLATFORM_ORG_MANAGE",
            "APPLICATION_VIEW",
            "APPLICATION_EDIT",
            "APPLICATION_ADMIN",
            "SAST_PROJECT_VIEW",
            "VIEW_AUDIT_LOGS"
        ]
        for perm in key_permissions:
            if perm in actions:
                print(f"  ✅ {perm}")
            else:
                print(f"  ❌ {perm} - NOT AVAILABLE")

        if "PLATFORM_ORG_MANAGE" in actions:
            print("\n✅ PLATFORM_ORG_MANAGE permission is available!")
        else:
            print("\n❌ PLATFORM_ORG_MANAGE permission is NOT available")
            print("   This permission is required for Access Control API")
    else:
        print("❌ Could not retrieve available actions")

    print("\n" + "=" * 70)
    print("Checking user access...")
    print("=" * 70)

    # Check user access
    access_data = check_user_access()
    if access_data:
        print("✅ User access query successful")
        access_list = access_data.get("accessList", [])
        print(f"\nFound {len(access_list)} access entries:")

        # Group by action
        actions_by_permission = {}
        for entry in access_list:
            action = entry.get("action")
            role_name = entry.get("roleName", "Unknown")
            user_access_group = entry.get("userAccessGroupName", "Unknown")

            if action not in actions_by_permission:
                actions_by_permission[action] = []
            actions_by_permission[action].append({
                "role": role_name,
                "group": user_access_group
            })

        print("\nPermissions by action:")
        for action, details in sorted(actions_by_permission.items()):
            print(f"\n  {action}:")
            for detail in details:
                print(f"    - Role: {detail['role']}, Group: {detail['group']}")
    else:
        print("⚠️  Could not retrieve user access information")
        print("   This may indicate insufficient permissions for authorization queries")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    if actions and "PLATFORM_ORG_MANAGE" in actions:
        print("✅ User has PLATFORM_ORG_MANAGE permission")
        print("   Access Control API should be available")
    else:
        print("❌ User does NOT have PLATFORM_ORG_MANAGE permission")
        print("   Access Control API requires Organization Administrator role")
        print("   Recommendation: Use Contrast Security UI for user management")
        print("   Or request Organization Administrator role from Contrast support")


if __name__ == "__main__":
    main()
