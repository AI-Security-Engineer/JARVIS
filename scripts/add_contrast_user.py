#!/usr/bin/env python3
"""
Add user to Contrast Security organization via REST API

Usage:
    python3 scripts/add_contrast_user.py --email "SaurabhKumar.Rai@candescent.com" --first-name "Saurabh" --last-name "Kumar Rai"

Created: 2026-01-08
Author: JARVIS
"""

import argparse
import base64
import requests
import sys
from pathlib import Path
from typing import Dict, Any, Optional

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
    """Generate Basic Auth header for Contrast API

    Contrast API uses username:service_key for Basic Auth
    """
    credentials = f"{CONTRAST_USERNAME}:{CONTRAST_SERVICE_KEY}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"


def get_auth_header_alternative() -> str:
    """Alternative: Use service key directly as Authorization"""
    return CONTRAST_SERVICE_KEY


def get_headers(use_alternative_auth: bool = False) -> Dict[str, str]:
    """Get headers for Contrast API requests

    Args:
        use_alternative_auth: If True, use service key directly instead of Basic Auth
    """
    headers = {
        "API-Key": CONTRAST_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    if use_alternative_auth:
        # Some Contrast API endpoints use service key directly
        headers["Authorization"] = get_auth_header_alternative()
    else:
        # Standard Basic Auth
        headers["Authorization"] = get_auth_header()

    return headers


def get_current_user() -> Optional[Dict[str, Any]]:
    """Get current user information to verify access level

    Uses Access Control API v4 to get user by username
    """
    # Use Access Control API v4 - get user by username
    url = f"{BASE_URL}/users/{CONTRAST_USERNAME}"

    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 403:
            print("⚠️  403 Forbidden - Missing PLATFORM_ORG_MANAGE permission")
            print("   Access Control API requires Organization Administrator role")
            return None
        elif response.status_code == 404:
            print(f"⚠️  User not found: {CONTRAST_USERNAME}")
            return None
        else:
            print(f"Error: API returned status {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error getting current user: {e}")
        return None


def list_users() -> Optional[list]:
    """List all users in the organization"""
    url = f"{BASE_URL}/users"

    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("users", [])
    except requests.exceptions.RequestException as e:
        print(f"Error listing users: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
        return None


def add_user(email: str, first_name: str, last_name: str,
             restrict_ui_access: bool = False,
             access_group: str = "basic",
             timezone: str = "America/Los_Angeles") -> Optional[Dict[str, Any]]:
    """
    Add a new user to Contrast Security organization using Access Control API v4

    Args:
        email: User email address (username)
        first_name: User first name
        last_name: User last name
        restrict_ui_access: If True, user can only access API (apiOnly=true)
        access_group: EAC organization role (view, edit, rules_admin, admin)
        timezone: User timezone (default: America/Los_Angeles)

    Returns:
        User data if successful, None otherwise
    """
    url = f"{BASE_URL}/users"

    # Access Control API v4 CreateUserRequest format
    payload = {
        "firstName": first_name,
        "lastName": last_name,
        "username": email,
        "dateTimePreferences": {
            "dateFormat": "MM/dd/yyyy",
            "timeFormat": "12",
            "timeZone": timezone
        },
        "enabled": True,
        "apiOnly": restrict_ui_access,
        "role": access_group  # EAC role: view, edit, rules_admin, admin
    }

    try:
        response = requests.post(url, headers=get_headers(), json=payload, timeout=30)

        if response.status_code in [200, 201]:
            # 200 = user already exists, 201 = user created
            return response.json()
        elif response.status_code == 403:
            print("❌ 403 Forbidden - Missing PLATFORM_ORG_MANAGE permission")
            print("   Access Control API requires Organization Administrator role")
            print(f"   Response: {response.text}")
            return None
        else:
            response.raise_for_status()
            return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error adding user: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response status: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Add user to Contrast Security organization")
    parser.add_argument("--email", help="User email address (required for adding user)")
    parser.add_argument("--first-name", help="User first name (required for adding user)")
    parser.add_argument("--last-name", help="User last name (required for adding user)")
    parser.add_argument("--restrict-ui", action="store_true",
                       help="Restrict user to API access only (no UI)")
    parser.add_argument("--access-group", default="view",
                       choices=["view", "edit", "rules_admin", "admin"],
                       help="EAC organization role (default: view)")
    parser.add_argument("--timezone", default="America/Los_Angeles",
                       help="User timezone (default: America/Los_Angeles)")
    parser.add_argument("--verify-access", action="store_true",
                       help="Verify current user access level")
    parser.add_argument("--list-users", action="store_true",
                       help="List all users in organization")

    args = parser.parse_args()

    # If adding user, require email, first-name, and last-name
    if not args.verify_access and not args.list_users:
        if not args.email or not args.first_name or not args.last_name:
            parser.error("--email, --first-name, and --last-name are required when adding a user")

    # Verify current user access
    if args.verify_access or args.list_users:
        print("=" * 70)
        print("VERIFYING CURRENT USER ACCESS")
        print("=" * 70)

        current_user = get_current_user()
        if current_user:
            print(f"\n✅ Current User: {current_user.get('email', 'Unknown')}")
            print(f"   Name: {current_user.get('first_name', '')} {current_user.get('last_name', '')}")
            print(f"   Access Level: {current_user.get('access_level', 'Unknown')}")
            print(f"   Roles: {', '.join(current_user.get('roles', []))}")
            print(f"   Organization Admin: {current_user.get('organization_admin', False)}")
            print(f"   Super Admin: {current_user.get('super_admin', False)}")
        else:
            print("\n❌ Failed to get current user information")
            print("   Check API credentials and permissions")
            sys.exit(1)

        if args.list_users:
            print("\n" + "=" * 70)
            print("LISTING ALL USERS")
            print("=" * 70)

            users = list_users()
            if users:
                print(f"\nFound {len(users)} users:")
                for user in users:
                    print(f"  - {user.get('email', 'Unknown')} ({user.get('first_name', '')} {user.get('last_name', '')})")
                    print(f"    Access: {user.get('access_level', 'Unknown')}, Admin: {user.get('organization_admin', False)}")
            else:
                print("\n❌ Failed to list users")
                sys.exit(1)

        if not args.email:
            # Just verifying/listing, exit
            sys.exit(0)

    # Add user
    print("\n" + "=" * 70)
    print("ADDING NEW USER")
    print("=" * 70)
    print(f"Email: {args.email}")
    print(f"Name: {args.first_name} {args.last_name}")
    print(f"Access Group: {args.access_group}")
    print(f"Restrict UI Access: {args.restrict_ui}")

    result = add_user(
        email=args.email,
        first_name=args.first_name,
        last_name=args.last_name,
        restrict_ui_access=args.restrict_ui,
        access_group=args.access_group,
        timezone=args.timezone
    )

    if result:
        print("\n✅ User added successfully!")
        print(f"   User ID: {result.get('user_id', 'Unknown')}")
        print(f"   Email: {result.get('email', 'Unknown')}")
        print(f"   Status: {result.get('status', 'Unknown')}")
        print("\n📧 An activation email will be sent to the user.")
    else:
        print("\n❌ Failed to add user")
        print("   Check API credentials, permissions, and user details")
        sys.exit(1)


if __name__ == "__main__":
    main()
