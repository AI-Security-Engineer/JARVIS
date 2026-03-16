#!/usr/bin/env python3
"""
Update Confluence page for Project #7510 Security Assessment Report.

Reuses the exact pattern from update_snyk_pov_confluence_body.py:
- JARVIS atlassian_credentials (same source)
- Same GET version / PUT body Confluence REST flow
- Markdown → Confluence storage conversion (same logic)

Reads Project-7510-QuickBase-Report.md from Projects/Project-7510/deliverables/
and updates the Confluence page so content displays correctly (no em-dash encoding issues).

Usage:
    python3 Automation/update_project_7510_confluence.py --page-id <PAGE_ID>
    python3 Automation/update_project_7510_confluence.py   # if project-7510-confluence.json has confluence_page_id
"""
import argparse
import json
import re
import sys
from pathlib import Path

# JARVIS Framework auth (same as update_snyk_pov_confluence_body.py)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlassian_credentials import get_atlassian_credentials, basic_auth_header

try:
    import markdown
except ImportError:
    markdown = None

import requests

creds = get_atlassian_credentials()
if not creds:
    print("ERROR: Atlassian credentials not found. Use JARVIS Framework sources.")
    sys.exit(1)

host = creds["host"]
headers = {
    "Authorization": basic_auth_header(creds),
    "Accept": "application/json",
    "Content-Type": "application/json",
}

# Project 7510 path: OUTSIDE JARVIS per .cursorrules
PROJECT_7510_ROOT = Path.home() / "Cursor_Projects" / "Projects" / "Project-7510"
REPORT_PATH = PROJECT_7510_ROOT / "deliverables" / "Project-7510-QuickBase-Report.md"
CONFIG_PATH = PROJECT_7510_ROOT / "project-7510-confluence.json"
PAGE_TITLE = "Project 7510 - Security Assessment Report for QuickBase"


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _close_table(out: list, in_table: bool) -> None:
    if in_table:
        out.append("</tbody></table>")


def _md_to_html_basic(md: str) -> str:
    """Minimal MD→HTML (same logic as update_snyk_pov_confluence_body.py)."""
    lines = md.split("\n")
    out = []
    in_table = False
    table_first_row = True
    for line in lines:
        if line.startswith("# "):
            _close_table(out, in_table)
            in_table = False
            out.append(f"<h1>{_escape(line[2:])}</h1>")
        elif line.startswith("## "):
            _close_table(out, in_table)
            in_table = False
            out.append(f"<h2>{_escape(line[3:])}</h2>")
        elif line.startswith("### "):
            _close_table(out, in_table)
            in_table = False
            out.append(f"<h3>{_escape(line[4:])}</h3>")
        elif line.startswith("#### "):
            _close_table(out, in_table)
            in_table = False
            out.append(f"<h4>{_escape(line[5:])}</h4>")
        elif line.strip() == "---":
            _close_table(out, in_table)
            in_table = False
            out.append("<hr/>")
        elif "|" in line and line.strip().startswith("|"):
            if re.match(r"^\s*\|[\s\-:]+\|", line):
                continue
            if not in_table:
                in_table = True
                table_first_row = True
                out.append("<table><tbody>")
            cells = [c.strip() for c in line.split("|") if c.strip()]
            tag = "th" if table_first_row else "td"
            table_first_row = False
            out.append("<tr>" + "".join(f"<{tag}>{_escape(c)}</{tag}>" for c in cells) + "</tr>")
        else:
            if in_table:
                out.append("</tbody></table>")
                in_table = False
            s = line.strip()
            if not s:
                out.append("<p></p>")
            elif s.startswith("- "):
                out.append(f"<ul><li>{_escape(s[2:])}</li></ul>")
            else:
                s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
                s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
                out.append(f"<p>{s}</p>")
    if in_table:
        out.append("</tbody></table>")
    return "\n".join(out)


def md_to_confluence_storage(md_content: str) -> str:
    """Convert Markdown to Confluence storage format (same pattern as Snyk PoV script)."""
    if markdown:
        html = markdown.markdown(md_content, extensions=["tables", "nl2br"])
    else:
        html = _md_to_html_basic(md_content)
    html = html.replace("<thead>", "<tbody>").replace("</thead>", "")
    return html.strip()


def get_page_title(page_id: str) -> str | None:
    """Return current page title for validation."""
    try:
        r = requests.get(
            "https://{}/wiki/rest/api/content/{}".format(host, page_id),
            headers=headers,
            params={"expand": "version"},
            timeout=30,
        )
        r.raise_for_status()
        return r.json().get("title") or ""
    except Exception:
        return None


def get_page_and_version(page_id: str) -> tuple[dict, int]:
    """Return (page_obj, version_number). Same as update_snyk_pov_confluence_body.py."""
    r = requests.get(
        f"https://{host}/wiki/rest/api/content/{page_id}",
        headers=headers,
        params={"expand": "version,body.storage"},
        timeout=30,
    )
    r.raise_for_status()
    page = r.json()
    return page, page["version"]["number"]


def update_page_body(page_id: str, body_storage: str) -> dict:
    """PUT page body. Same as update_snyk_pov_confluence_body.py."""
    page, ver = get_page_and_version(page_id)
    r = requests.put(
        f"https://{host}/wiki/rest/api/content/{page_id}",
        headers=headers,
        json={
            "id": page_id,
            "type": "page",
            "title": page["title"],
            "version": {"number": ver + 1},
            "body": {"storage": {"value": body_storage, "representation": "storage"}},
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()


def get_page_by_title(space_key: str, title: str) -> str | None:
    """Return page ID if found in space (same pattern as upload_snyk_pov_to_confluence.py)."""
    try:
        r = requests.get(
            "https://{}/wiki/rest/api/content".format(host),
            headers=headers,
            params={"title": title, "spaceKey": space_key, "expand": "version"},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
        results = data.get("results") or []
        if results:
            return str(results[0]["id"])
    except Exception:
        pass
    return None


def get_page_id_from_config() -> str | None:
    """Read confluence_page_id from Project-7510/project-7510-confluence.json if present."""
    if not CONFIG_PATH.exists():
        return None
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return data.get("confluence_page_id") or None
    except Exception:
        return None


def search_confluence_for_project_7510() -> str | None:
    """Search Confluence by title/text for Project 7510 page. Returns page_id or None."""
    # Prefer pages with "Project 7510" or "7510" + "Security"/"Assessment" in title
    for cql in [
        'type = page AND title ~ "Project 7510"',
        'type = page AND title ~ "7510" AND title ~ "Security"',
        'type = page AND title ~ "7510" AND title ~ "Assessment"',
        'type = page AND title ~ "7510"',
        'type = page AND text ~ "Project 7510" AND text ~ "Security Assessment"',
    ]:
        try:
            r = requests.get(
                "https://{}/wiki/rest/api/content/search".format(host),
                headers=headers,
                params={"cql": cql, "limit": 10},
                timeout=30,
            )
            r.raise_for_status()
            data = r.json()
            results = data.get("results") or []
            for item in results:
                if item.get("type") == "page":
                    return str(item["id"])
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 400:
                continue  # try next CQL
        except Exception:
            continue
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Update Confluence page for Project #7510 Security Assessment (same method as Snyk PoV script)"
    )
    parser.add_argument(
        "--page-id",
        type=str,
        default=None,
        help="Confluence page ID (or set in Project-7510/project-7510-confluence.json)",
    )
    parser.add_argument(
        "--search",
        action="store_true",
        help="Look up page by title then CQL search for Project 7510",
    )
    parser.add_argument(
        "--create-if-missing",
        action="store_true",
        help="If page not found, create it in APPSEC with report content (then save page_id to config)",
    )
    args = parser.parse_args()

    page_id = args.page_id or get_page_id_from_config()
    if not page_id and (args.search or args.create_if_missing):
        print("Looking up Confluence page by title...")
        for space in ("APPSEC", "SDEV"):
            page_id = get_page_by_title(space, PAGE_TITLE)
            if page_id:
                print(f"   Found in {space}: {page_id}")
                break
        if not page_id:
            print("Searching Confluence (CQL) for Project 7510 page...")
            candidate = search_confluence_for_project_7510()
            if candidate:
                title = get_page_title(candidate)
                if title and ("Project 7510" in title or "7510" in title) and ("Security" in title or "Assessment" in title):
                    page_id = candidate
                    print(f"   Found page ID: {page_id} ({title})")
                else:
                    print(f"   Skipped non-matching page: {candidate} ({title})")
    if not page_id and args.create_if_missing:
        # Create new page in APPSEC (same pattern as upload_snyk_pov_to_confluence.create_page)
        print("Page not found. Creating Confluence page in APPSEC...")
        md = REPORT_PATH.read_text(encoding="utf-8")
        body_storage = md_to_confluence_storage(md)
        try:
            r = requests.post(
                "https://{}/wiki/rest/api/content".format(host),
                headers=headers,
                json={
                    "type": "page",
                    "title": PAGE_TITLE,
                    "space": {"key": "APPSEC"},
                    "body": {"storage": {"value": body_storage, "representation": "storage"}},
                },
                timeout=60,
            )
            r.raise_for_status()
            created = r.json()
            page_id = str(created["id"])
            print(f"   Created page ID: {page_id}")
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            CONFIG_PATH.write_text(json.dumps({"confluence_page_id": page_id}, indent=2), encoding="utf-8")
            print(f"   Saved to {CONFIG_PATH}")
            webui = created.get("_links", {}).get("webui", "")
            print(f"   URL: https://{host}/wiki{webui}")
            print("=" * 70)
            return 0
        except requests.exceptions.HTTPError as e:
            print(f"   Create failed: {e}")
            if e.response is not None:
                print(e.response.text[:500])
            return 1

    if not page_id:
        print("ERROR: Confluence page ID required.")
        print("  Use: python3 Automation/update_project_7510_confluence.py --page-id <PAGE_ID>")
        print("  Or:  python3 Automation/update_project_7510_confluence.py --search")
        print("  Or:  python3 Automation/update_project_7510_confluence.py --search --create-if-missing")
        print("  Or create Project-7510/project-7510-confluence.json with: {\"confluence_page_id\": \"<PAGE_ID>\"}")
        return 1

    if not REPORT_PATH.exists():
        print(f"ERROR: Report not found: {REPORT_PATH}")
        return 1

    print("=" * 70)
    print("Update Project #7510 Confluence page (JARVIS Automation)")
    print("=" * 70)
    print(f"Report: {REPORT_PATH}")
    print(f"Page ID: {page_id}")

    md = REPORT_PATH.read_text(encoding="utf-8")
    body_storage = md_to_confluence_storage(md)

    print("Updating Confluence page...")
    try:
        updated = update_page_body(page_id, body_storage)
        print(f"✅ Page updated (version {updated['version']['number']})")
        webui = updated.get("_links", {}).get("webui", "")
        print(f"   URL: https://{host}/wiki{webui}")
    except requests.exceptions.HTTPError as e:
        print(f"❌ Update failed: {e}")
        if e.response is not None:
            print(e.response.text[:500])
        return 1

    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
