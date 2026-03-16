#!/usr/bin/env python3
"""
Upload Snyk PoV Documentation to Confluence AppSec Space

Creates a page "Snyk Proof of Value (PoV) Documentation" in APPSEC and attaches
the PoV .docx (and related) files. Uses JARVIS Framework credential resolution.
Per JARVIS rules: validates page and attachments exist via API before stating
success; reports only the verified canonical URL.

Usage:
    python3 Automation/upload_snyk_pov_to_confluence.py
    python3 Automation/upload_snyk_pov_to_confluence.py --page-id 607617218   # attach only to existing page
"""
import argparse
import requests
import sys
from pathlib import Path

# JARVIS Framework: auth from Framework only (Automation/atlassian_credentials.py)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlassian_credentials import get_atlassian_credentials, basic_auth_header

creds = get_atlassian_credentials()
if not creds:
    print("ERROR: Atlassian credentials not found")
    print("   JARVIS Framework sources (in order):")
    print("   1. ~/.cursor/mcp.json → mcpServers.atlassian.env or Jarvis_MCP.env")
    print("   2. JARVIS_ROOT/jarvis-credentials/credentials.env (ATLASSIAN_HOST, ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN)")
    print("   3. env: ATLASSIAN_HOST, ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN")
    sys.exit(1)

host = creds["host"]
headers = {
    "Authorization": basic_auth_header(creds),
    "Accept": "application/json",
    "Content-Type": "application/json",
}

# Paths (project folder per JARVIS rules)
POV_DOCS = Path.home() / "Cursor_Projects" / "Projects" / "Snyk-PoV-Requirements" / "documentation"
SPACE_KEY = "APPSEC"
PAGE_TITLE = "Snyk Proof of Value (PoV) Documentation"

# Body in Confluence storage format (HTML-like)
PAGE_BODY_STORAGE = """<p>This page holds the Snyk Proof of Value (PoV) documentation for vendor discussions and PoV scoping.</p>
<h2>Attachments</h2>
<ul>
<li><strong>Snyk-PoV-Requirements.docx</strong> — Business, functional, non-functional requirements and success criteria (M365-compatible). Primary reference for PoV.</li>
<li><strong>Confluence-Snyk-PoV-Update-Summary.docx</strong> — Summary of Confluence updates and how to publish the Snyk PoV section.</li>
<li><strong>SnykOverview26.pdf</strong> — Snyk vendor overview (What Snyk is doing today; AI Accelerated DevSecOps, MCP Server, evo by Snyk).</li>
</ul>
<h2>Related</h2>
<p>See also the <strong>Snyk Proof of Value (PoV) — Current Engagement</strong> section on the <a href="/wiki/spaces/APPSEC/pages/546341005">Security Tools &amp; Integration</a> page (Augustine working with Snyk; POCs Chad Lavine, Andrew Southard; next steps: meeting with Snyk AI team on MCP Harness/MCP Server).</p>
<p><em>Last updated: 2026-01-27. System of record: JARVIS.</em></p>"""


def get_page_by_title(space_key: str, title: str) -> dict | None:
    """Return page dict if found in space, else None. Uses Confluence REST search."""
    url = f"https://{host}/wiki/rest/api/content"
    params = {"title": title, "spaceKey": space_key, "expand": "version"}
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results") or []
    return results[0] if results else None


def create_page(space_key: str, title: str, body_storage: str, parent_id: str = None) -> dict:
    """Create a Confluence page in the given space."""
    print(f"📄 Creating Confluence page: {title} in space {space_key}...")
    url = f"https://{host}/wiki/rest/api/content"
    payload = {
        "type": "page",
        "title": title,
        "space": {"key": space_key},
        "body": {
            "storage": {"value": body_storage, "representation": "storage"}
        },
    }
    if parent_id:
        payload["ancestors"] = [{"id": parent_id}]
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    print(f"✅ Page created: ID {data['id']}")
    return data


def _content_type(path: Path) -> str:
    """Confluence expects explicit content-type for multipart uploads."""
    suf = (path.suffix or "").lower()
    if suf == ".pdf":
        return "application/pdf"
    if suf in (".docx", ".doc"):
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if suf == ".png":
        return "image/png"
    return "application/octet-stream"


def attach_file(page_id: str, file_path: Path) -> dict:
    """Attach a file to a Confluence page. Uses multipart/form-data with file + minorEdit per Confluence REST API."""
    if not file_path.exists():
        print(f"⚠️  Skip (not found): {file_path}")
        return {}
    name = file_path.name
    print(f"   Attaching {name}...")
    url = f"https://{host}/wiki/rest/api/content/{page_id}/child/attachment"
    req_headers = {
        "Authorization": headers["Authorization"],
        "Accept": "application/json",
        "X-Atlassian-Token": "no-check",
    }
    ct = _content_type(file_path)
    with open(file_path, "rb") as f:
        files = {"file": (name, f, ct)}
        data = {"minorEdit": "true"}
        resp = requests.post(url, headers=req_headers, files=files, data=data, timeout=90)
    resp.raise_for_status()
    result = resp.json()
    if not result.get("results"):
        raise RuntimeError(f"Confluence returned 200 but no results for {name}: {result}")
    print(f"   ✅ Attached {name} (id {result['results'][0].get('id', '')})")
    return result


def verify_page_and_attachments(page_id: str, expected_titles: list) -> dict:
    """
    Verify page exists and has expected attachments. Per JARVIS: do not state
    success until verified. Returns dict with page_exists, url, attachments, error.
    """
    base = f"https://{host}/wiki/rest/api/content"
    out = {"page_exists": False, "url": None, "attachments": [], "error": None}
    try:
        r = requests.get(f"{base}/{page_id}", headers=headers, params={"expand": "version,space"}, timeout=30)
        if r.status_code != 200:
            out["error"] = f"Page GET {r.status_code}"
            return out
        page = r.json()
        out["page_exists"] = True
        out["url"] = f"https://{host}/wiki" + page.get("_links", {}).get("webui", "")
    except Exception as e:
        out["error"] = str(e)
        return out
    try:
        r = requests.get(f"{base}/{page_id}/child/attachment", headers=headers, params={"limit": 50}, timeout=30)
        if r.status_code != 200:
            out["error"] = out["error"] or f"Attachments GET {r.status_code}"
            return out
        out["attachments"] = [a.get("title") for a in r.json().get("results", [])]
    except Exception as e:
        out["error"] = out["error"] or str(e)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload Snyk PoV docs to Confluence APPSEC")
    parser.add_argument("--page-id", type=str, default=None, help="Use existing page ID (attach-only mode)")
    args = parser.parse_args()

    print("=" * 70)
    print("Upload Snyk PoV Documentation to Confluence AppSec")
    print("=" * 70)

    if not POV_DOCS.exists():
        print(f"ERROR: PoV docs folder not found: {POV_DOCS}")
        return 1

    page_id = args.page_id

    if page_id:
        # Attach-only: use given page ID
        print(f"   Using existing page ID: {page_id}")
        r = requests.get(f"https://{host}/wiki/rest/api/content/{page_id}", headers=headers, params={"expand": "version"}, timeout=30)
        if r.status_code != 200:
            print(f"ERROR: Page {page_id} not found or inaccessible: {r.status_code}")
            return 1
        print(f"   Page found: {r.json().get('title')}")
    else:
        # 1) Create page in APPSEC (or use existing if create fails)
        try:
            page = create_page(SPACE_KEY, PAGE_TITLE, PAGE_BODY_STORAGE)
            page_id = str(page["id"])
            webui = page.get("_links", {}).get("webui", "")
            print(f"   URL: https://{host}/wiki{webui}")
        except requests.exceptions.HTTPError as e:
            # If page already exists (e.g. 400), look up by title and attach
            err_body = (e.response.text if e.response else "").lower()
            if (e.response and e.response.status_code == 400) or "already exists" in err_body or "duplicate" in err_body:
                print("   Page already exists; looking up by title in APPSEC...")
                existing = get_page_by_title(SPACE_KEY, PAGE_TITLE)
                if not existing:
                    print("   Could not find existing page. Use --page-id 607617218 to attach to the known page.")
                    return 1
                page_id = str(existing["id"])
                print(f"   Using existing page ID: {page_id}")
            else:
                raise

    # 2) Attach PoV docs
    to_attach = [
        POV_DOCS / "Snyk-PoV-Requirements.docx",
        POV_DOCS / "Confluence-Snyk-PoV-Update-Summary.docx",
        POV_DOCS / "SnykOverview26.pdf",
    ]
    attach_errors = []
    for fp in to_attach:
        try:
            attach_file(page_id, fp)
        except requests.exceptions.HTTPError as e:
            # 400 often means "attachment with this name already exists"
            attach_errors.append(fp.name)
            print(f"   ⚠ Attach {fp.name}: {e.response.status_code if e.response else '?'} (may already exist)")

    # Verification (JARVIS: validate completeness before stating success)
    expected = ["Snyk-PoV-Requirements.docx", "Confluence-Snyk-PoV-Update-Summary.docx", "SnykOverview26.pdf"]
    print("\nVerifying page and attachments...")
    v = verify_page_and_attachments(page_id, expected)
    if v.get("error"):
        print("=" * 70)
        print("❌ Verification failed (do not treat as complete):", v["error"])
        print(f"   Check in Confluence manually. Page ID: {page_id}")
        print("=" * 70)
        return 1
    if not v.get("page_exists"):
        print("=" * 70)
        print("❌ Verification failed: page not found.")
        print("=" * 70)
        return 1
    missing = [t for t in expected if t not in (v.get("attachments") or [])]
    if missing:
        print("=" * 70)
        print("❌ Verification failed: missing attachments:", missing)
        print("   Found:", v.get("attachments"))
        print("=" * 70)
        return 1

    print("=" * 70)
    print("✅ Verified: page and all attachments exist.")
    print("   Canonical URL (use this):", v.get("url") or f"https://{host}/wiki/spaces/{SPACE_KEY}/pages/{page_id}")
    print("   Attachments:", ", ".join(v.get("attachments", [])))
    if attach_errors:
        print("   (Some attach calls returned 400; verification shows all files are already on the page.)")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
