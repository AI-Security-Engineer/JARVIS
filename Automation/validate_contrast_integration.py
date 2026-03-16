#!/usr/bin/env python3
"""
JARVIS Framework: Validate Contrast integration (credentials + Scan script).

Per JARVIS Script Development (Step 3.1): validation script for Contrast integration.
- Resolves credentials from jarvis-credentials/credentials.env (no hardcoded secrets)
- Runs contrast_scan_create_project dry-run
- Optionally tests main API GET applications (integration) when credentials present
- Exit 0 if validation passes, 1 otherwise
- Output suitable for logs; test results can be written to test-reports/

Official documentation: Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md
"""

import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def main() -> int:
    from Automation.contrast_credentials import get_contrast_credentials
    from Automation.contrast_scan_create_project import get_headers, create_scan_project

    print("Contrast integration validation (JARVIS Framework)")
    print("-" * 50)

    # 1) Credential resolution
    creds = get_contrast_credentials()
    if not creds:
        print("FAIL: Could not resolve Contrast credentials from jarvis-credentials/credentials.env or env")
        return 1
    print("OK: Credentials resolved (host_name, api_key, org_id present)")

    # 2) Dry-run Scan create project
    result = create_scan_project("validate-test-project", language="JAVASCRIPT", dry_run=True)
    if not result or not result.get("dry_run"):
        print("FAIL: contrast_scan_create_project dry-run did not return expected structure")
        return 1
    print("OK: Scan create project dry-run returned url and body")

    # 3) Optional: main API GET (integration)
    try:
        import requests
        url = f"{creds['api_url']}/api/ng/{creds['org_id']}/applications/"
        r = requests.get(url, headers=get_headers(creds), timeout=10)
        if r.status_code == 200:
            print("OK: Main API GET applications returned 200")
        else:
            print(f"WARN: Main API GET applications returned {r.status_code} (auth or permissions)")
    except Exception as e:
        print(f"WARN: Main API check skipped: {e}")

    print("-" * 50)
    print("Validation complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
