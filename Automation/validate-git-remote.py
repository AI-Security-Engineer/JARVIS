#!/usr/bin/env python3
"""
Pre-push hook: Validate git remote is set to personal GitHub
Ensures all commits default to personal GitHub account
"""

import sys
import subprocess

# Personal GitHub account (default)
PERSONAL_GITHUB = "AI-Business-Consulting"
PERSONAL_GITHUB_URL = f"https://github.com/{PERSONAL_GITHUB}"

# Work GitHub account (for work-specific repos only)
WORK_GITHUB = "dfh-digital-insight"  # Update if different


def get_remote_url(remote_name="origin"):
    """Get the URL of the specified remote"""
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", remote_name],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return None


def validate_remote():
    """Validate that remote is set to personal GitHub"""
    remote_url = get_remote_url("origin")

    if not remote_url:
        print("⚠️  Warning: No 'origin' remote configured")
        return True  # Allow push, but warn

    # Check if it's personal GitHub
    if PERSONAL_GITHUB.lower() in remote_url.lower():
        return True

    # Check if it's work GitHub (allow but warn)
    if WORK_GITHUB.lower() in remote_url.lower():
        print("=" * 70)
        print("⚠️  WORK REPOSITORY DETECTED")
        print("=" * 70)
        print(f"\nRemote URL: {remote_url}")
        print(f"\nThis appears to be a work repository ({WORK_GITHUB}).")
        print("For personal projects, use personal GitHub:")
        print(f"   git remote set-url origin {PERSONAL_GITHUB_URL}/<repo-name>.git")
        print("\nContinuing with push to work repository...")
        print("=" * 70)
        return True

    # Unknown remote - warn but allow
    print("=" * 70)
    print("⚠️  UNKNOWN REMOTE DETECTED")
    print("=" * 70)
    print(f"\nRemote URL: {remote_url}")
    print(f"\nExpected personal GitHub: {PERSONAL_GITHUB_URL}/<repo-name>.git")
    print("\nIf this is intentional, push will proceed.")
    print("To set personal GitHub as default:")
    print(f"   git remote set-url origin {PERSONAL_GITHUB_URL}/<repo-name>.git")
    print("=" * 70)

    # Ask for confirmation (in interactive mode)
    if sys.stdin.isatty():
        response = input("\nContinue with push? (y/N): ").strip().lower()
        if response != 'y':
            return False

    return True


def main():
    """Main validation"""
    if not validate_remote():
        print("\n❌ Push cancelled")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
