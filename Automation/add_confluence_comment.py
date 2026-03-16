#!/usr/bin/env python3
"""
Add a comment to a Confluence page using JARVIS credentials (atlassian_credentials).
Uses Confluence REST API: POST /wiki/rest/api/content with type=comment.

Usage:
  python3 Automation/add_confluence_comment.py <page_id> "Comment text here"
  python3 Automation/add_confluence_comment.py --page-title "Page title" --comment "Comment text"
  echo "Comment text" | python3 Automation/add_confluence_comment.py <page_id> --

Credentials: ATLASSIAN_HOST, ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN from jarvis-credentials or MCP env.
"""
import argparse
import sys
from pathlib import Path

# JARVIS: credentials from Automation/atlassian_credentials.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
import requests
from atlassian_credentials import get_atlassian_credentials, basic_auth_header


def escape_html(text: str) -> str:
    """Escape HTML for Confluence storage (basic)."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def add_comment(page_id: str, comment_body_plain: str, host: str, headers: dict) -> dict:
    """Add a comment to a Confluence page. comment_body_plain is plain text; we wrap in <p>."""
    # Confluence storage format: wrap in <p> for simple text
    value = "<p>" + escape_html(comment_body_plain).replace("\n", "</p><p>") + "</p>"
    get_url = f"https://{host}/wiki/rest/api/content/{page_id}?expand=space"
    r = requests.get(get_url, headers=headers, timeout=15)
    if r.status_code != 200:
        return {"success": False, "error": f"Page not found or no access: {r.status_code}"}
    page = r.json()
    container = {"id": page["id"], "type": page["type"]}
    if "space" in page and page.get("space"):
        # Include space key for container
        sk = page["space"].get("key") if isinstance(page["space"], dict) else None
        if sk:
            container["space"] = {"key": sk}
    payload = {
        "type": "comment",
        "container": container,
        "body": {
            "storage": {
                "value": value,
                "representation": "storage",
            }
        },
    }
    post_url = f"https://{host}/wiki/rest/api/content"
    r2 = requests.post(post_url, json=payload, headers=headers, timeout=15)
    if r2.status_code not in (200, 201):
        return {
            "success": False,
            "error": f"Failed to add comment: {r2.status_code}",
            "detail": r2.text[:500],
        }
    data = r2.json()
    return {
        "success": True,
        "comment_id": data.get("id"),
        "url": f"https://{host}/wiki{data.get('_links', {}).get('webui', '')}",
    }


def main():
    ap = argparse.ArgumentParser(description="Add a comment to a Confluence page (JARVIS)")
    ap.add_argument("page_id", nargs="?", help="Confluence page ID")
    ap.add_argument("comment", nargs="?", help="Comment text (or use --comment or stdin with --)")
    ap.add_argument("--page-title", help="Find page by title (CQL search); requires --space-key or search")
    ap.add_argument("--space-key", help="Space key when using --page-title")
    ap.add_argument("--comment", "-c", dest="comment_opt", help="Comment text")
    ap.add_argument("--stdin", action="store_true", help="Read comment from stdin")
    args = ap.parse_args()

    creds = get_atlassian_credentials()
    if not creds:
        print("ERROR: Atlassian credentials not found. Set in jarvis-credentials/credentials.env or MCP.", file=sys.stderr)
        sys.exit(1)

    host = creds["host"]
    headers = {
        "Authorization": basic_auth_header(creds),
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    page_id = args.page_id
    if args.page_title and not page_id:
        # Resolve page by title (CQL)
        cql = f'title = "{args.page_title}"'
        if args.space_key:
            cql = f'space = {args.space_key} AND {cql}'
        search_url = f"https://{host}/wiki/rest/api/content/search"
        sr = requests.get(search_url, headers=headers, params={"cql": cql, "limit": 1}, timeout=15)
        if sr.status_code != 200 or not sr.json().get("results"):
            print("ERROR: Page not found for title:", args.page_title, file=sys.stderr)
            sys.exit(1)
        page_id = sr.json()["results"][0]["id"]

    if not page_id:
        print("ERROR: Provide page_id or --page-title (and optionally --space-key)", file=sys.stderr)
        sys.exit(1)

    if getattr(args, "stdin", False):
        comment_text = sys.stdin.read().strip()
    else:
        comment_text = args.comment_opt or args.comment or ""
    if not comment_text:
        print("ERROR: Provide comment via --comment, -c, or stdin (with --)", file=sys.stderr)
        sys.exit(1)

    result = add_comment(page_id, comment_text, host, headers)
    if not result.get("success"):
        print("ERROR:", result.get("error", "Unknown error"), file=sys.stderr)
        if result.get("detail"):
            print(result["detail"], file=sys.stderr)
        sys.exit(1)
    print("Comment added successfully.")
    print("  Comment ID:", result.get("comment_id"))
    print("  URL:", result.get("url", ""))


if __name__ == "__main__":
    main()
