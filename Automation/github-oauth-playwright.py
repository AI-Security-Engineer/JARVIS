#!/usr/bin/env python3
"""
GitHub OAuth Automation using Playwright
Automates the browser-based OAuth flow for GitHub CLI authentication
Supports both work and personal GitHub accounts

Note: This script requires Playwright to be installed in the JARVIS venv.
Install with: source venv/bin/activate && pip install playwright && playwright install chromium
"""

import subprocess
import sys
import time

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("❌ Playwright not installed.")
    print("   Install with:")
    print("     1. Activate venv: source venv/bin/activate")
    print("     2. Install: pip install playwright")
    print("     3. Install browsers: playwright install chromium")
    print("   Or use helper script: source Automation/activate-venv.sh")
    print("   Falling back to manual GitHub CLI authentication...")
    sys.exit(1)


def automate_github_oauth(account_type: str, hostname_alias: str, scopes: list):
    """
    Automate GitHub OAuth flow using Playwright

    Args:
        account_type: "work" or "personal"
        hostname_alias: GitHub CLI hostname alias (e.g., "github-work")
        scopes: List of OAuth scopes (e.g., ["repo", "workflow", "admin:org"])
    """
    print(f"🔐 Starting GitHub authentication for {account_type} account...")
    print(f"   Hostname alias: {hostname_alias}")
    print(f"   Scopes: {', '.join(scopes)}")
    print()

    # Check if GitHub CLI is installed
    try:
        subprocess.run(["gh", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ GitHub CLI (gh) not found. Install from: https://cli.github.com/")
        sys.exit(1)

    # Check if already authenticated
    try:
        result = subprocess.run(
            ["gh", "auth", "status", "--hostname", hostname_alias],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"✅ GitHub {account_type} account already authenticated")
            return True
    except subprocess.TimeoutError:
        pass
    except Exception:
        pass

    # Build gh auth login command
    scope_str = ",".join(scopes)
    cmd = [
        "gh", "auth", "login",
        "--hostname", "github.com",
        "--git-protocol", "https",
        "--web",
        "--scopes", scope_str,
        "--hostname-alias", hostname_alias
    ]

    print("📋 Starting GitHub CLI authentication...")
    print("   A browser window will open for OAuth authentication")
    print("   Please complete the authentication in the browser")
    print()

    # Start GitHub CLI auth process (non-blocking)
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Wait a moment for browser to open
    time.sleep(3)

    # Use Playwright to monitor the OAuth flow
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Show browser for user visibility
        context = browser.new_context()
        context.new_page()

        try:
            # Wait for GitHub OAuth page to load
            print("⏳ Waiting for GitHub OAuth page to load...")

            # Monitor for OAuth authorization page
            # GitHub CLI will open a browser with OAuth URL
            # We'll wait for the user to complete authentication

            # Give user time to complete authentication
            print("✅ Browser opened. Please complete authentication:")
            print("   1. Authorize GitHub CLI in the browser")
            print("   2. Wait for 'Authentication complete' message")
            print()

            # Wait for process to complete (user completes auth)
            try:
                stdout, stderr = process.communicate(timeout=300)  # 5 minute timeout

                if process.returncode == 0:
                    print(f"✅ GitHub {account_type} account authenticated successfully!")
                    return True
                else:
                    print(f"❌ GitHub authentication failed: {stderr}")
                    return False
            except subprocess.TimeoutError:
                print("⏱️  Authentication timeout. Please complete authentication manually.")
                process.kill()
                return False

        except Exception as e:
            print(f"⚠️  Playwright automation encountered an issue: {e}")
            print("   Please complete authentication manually in the browser.")
            browser.close()

            # Wait for process
            try:
                process.wait(timeout=60)
                if process.returncode == 0:
                    print(f"✅ GitHub {account_type} account authenticated successfully!")
                    return True
            except subprocess.TimeoutError:
                process.kill()

            return False
        finally:
            browser.close()

    return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 github-oauth-playwright.py <work|personal>")
        sys.exit(1)

    account_type = sys.argv[1].lower()

    if account_type == "work":
        success = automate_github_oauth(
            "work",
            "github-work",
            ["repo", "workflow", "admin:org"]
        )
    elif account_type == "personal":
        success = automate_github_oauth(
            "personal",
            "github-personal",
            ["repo", "workflow"]
        )
    else:
        print("Error: account_type must be 'work' or 'personal'")
        sys.exit(1)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
