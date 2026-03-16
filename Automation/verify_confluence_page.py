#!/usr/bin/env python3
"""
Verify a Confluence page exists and list its attachments.

Uses JARVIS Framework credential resolution. Per JARVIS rules: validate
that something is complete before stating it is complete.

Usage:
    python3 Automation/verify_confluence_page.py [page_id]
    (default page_id: 607617218)
"""
import json
import requests
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlassian_credentials import get_atlassian_credentials, basic_auth_header


def verify_page_and_attachments(host: str, headers: dict, page_id: str) -> dict:
    """GET page and its child attachments; return verification result."""
    result = {"page_id": page_id, "page_exists": False, "title": None, "url": None, "attachments": [], "error": None}
    base = f"https://{host}/wiki"

    # 1) GET page
    try:
        r = requests.get(
            f"{base}/rest/api/content/{page_id}",
            headers=headers,
            params={"expand": "version,space"},
            timeout=30,
        )
        if r.status_code != 200:
            result["error"] = f"Page GET failed: {r.status_code} {r.text[:200]}"
            return result
        page = r.json()
        result["page_exists"] = True
        result["title"] = page.get("title")
        result["url"] = base + page.get("_links", {}).get("webui", "")
    except Exception as e:
        result["error"] = str(e)
        return result

    # 2) GET child attachments
    try:
        r = requests.get(
            f"{base}/rest/api/content/{page_id}/child/attachment",
            headers=headers,
            params={"limit": 50},
            timeout=30,
        )
        if r.status_code != 200:
            result["attachments_error"] = f"{r.status_code} {r.text[:200]}"
            return result
        data = r.json()
        result["attachments"] = [
            {"id": a.get("id"), "title": a.get("title"), "extensions": a.get("extensions", {}).get("mediaType")}
            for a in data.get("results", [])
        ]
    except Exception as e:
        result["attachments_error"] = str(e)

    return result


def main() -> int:
    page_id = (sys.argv[1] if len(sys.argv) > 1 else "607617218").strip()

    creds = get_atlassian_credentials()
    if not creds:
        print("ERROR: Atlassian credentials not found. Use JARVIS Framework sources.", file=sys.stderr)
        return 1

    host = creds["host"]
    headers = {
        "Authorization": basic_auth_header(creds),
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    out = verify_page_and_attachments(host, headers, page_id)
    print(json.dumps(out, indent=2))

    if out.get("error"):
        print("VERIFICATION FAILED: " + out["error"], file=sys.stderr)
        return 1
    if not out.get("page_exists"):
        print("VERIFICATION FAILED: Page not found.", file=sys.stderr)
        return 1

    print("\nPage URL (if exists):", out.get("url") or "(none)")
    print("Attachments count:", len(out.get("attachments", [])))
    for a in out.get("attachments", []):
        print("  -", a.get("title"), a.get("extensions") or "")

    return 0


if __name__ == "__main__":
    sys.exit(main())
