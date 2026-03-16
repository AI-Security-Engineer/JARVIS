#!/usr/bin/env python3
"""
Update Confluence Snyk PoV page with full requirements content and PDF/docx links.

Reads Snyk-PoV-Requirements.md, converts to Confluence storage format, updates
page 607617218 body, adds a Downloads section with attachment links, and ensures
the three PoV files are attached. Uses JARVIS Framework credentials.

Usage:
    python3 Automation/update_snyk_pov_confluence_body.py
    python3 Automation/update_snyk_pov_confluence_body.py --page-id 607617218
"""
import argparse
import re
import sys
from pathlib import Path

# JARVIS Framework auth
sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlassian_credentials import get_atlassian_credentials, basic_auth_header

try:
    import markdown
except ImportError:
    markdown = None  # fallback to basic converter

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

POV_DOCS = Path.home() / "Cursor_Projects" / "Projects" / "Snyk-PoV-Requirements" / "documentation"
PAGE_ID_DEFAULT = "607617218"
SPACE_KEY = "APPSEC"
PAGE_TITLE = "Snyk Proof of Value (PoV) Documentation"

# Confluence storage attachment link template (relative to page)
def attachment_link_storage(filename: str, label: str) -> str:
    return (
        '<ac:link>'
        f'<ri:attachment ri:filename="{filename}"/>'
        '<ac:plain-text-link-body><![CDATA[' + (label or filename) + ']]></ac:plain-text-link-body>'
        '</ac:link>'
    )


def md_to_confluence_storage(md_content: str) -> str:
    """Convert Markdown to Confluence storage format (XHTML-like)."""
    # Replace mermaid code blocks with a short placeholder so Confluence body stays valid
    md_content = re.sub(
        r'```mermaid\n.*?```',
        '\n*Requirements-to-tools flowchart: Snyk ~86%, Gap ~14% (RASP–Contrast, Artifacts–JFrog). See source doc for diagram.*\n',
        md_content,
        flags=re.DOTALL,
    )
    # Other code blocks -> pre/code
    if markdown:
        html = markdown.markdown(md_content, extensions=["tables", "nl2br"])
    else:
        html = _md_to_html_basic(md_content)
    # Confluence storage expects <tbody> in tables; markdown may emit <thead><tbody>
    html = html.replace("<thead>", "<tbody>").replace("</thead>", "")
    return html.strip()


def _md_to_html_basic(md: str) -> str:
    """Minimal MD→HTML when markdown lib is missing."""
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
            # Skip markdown table separator (|---|---|)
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
                out.append(f"<p>{s}</p>")
    if in_table:
        out.append("</tbody></table>")
    return "\n".join(out)


def _close_table(out: list, in_table: bool) -> None:
    if in_table:
        out.append("</tbody></table>")


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def build_downloads_section(page_id: str) -> str:
    """Build Confluence storage fragment for Downloads with attachment links."""
    links = [
        ('Snyk-PoV-Requirements.docx', 'Snyk PoV Requirements (docx) — business, functional, non-functional requirements and success criteria'),
        ('Confluence-Snyk-PoV-Update-Summary.docx', 'Confluence Snyk PoV Update Summary (docx)'),
        ('SnykOverview26.pdf', 'Snyk Overview (PDF) — vendor overview, AI Accelerated DevSecOps, MCP Server, evo by Snyk'),
    ]
    parts = [
        '<h2>Downloads</h2>',
        '<p>Primary PoV artifacts attached to this page:</p>',
        '<ul>',
    ]
    for filename, label in links:
        parts.append(f'<li>{attachment_link_storage(filename, label)}</li>')
    parts.append('</ul>')
    parts.append(
        '<p>See also the <strong>Snyk Proof of Value (PoV) — Current Engagement</strong> section on the '
        '<a href="/wiki/spaces/APPSEC/pages/546341005">Security Tools &amp; Integration</a> page.</p>'
    )
    parts.append('<p><em>Last updated: 2026-01-27. System of record: JARVIS.</em></p>')
    return "\n".join(parts)


def get_page_and_version(page_id: str) -> tuple[dict, int]:
    """Return (page_obj, version_number). Raises on failure."""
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
    """PUT page body. Requires current version; fetches it internally."""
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


def attach_file(page_id: str, file_path: Path, req_headers: dict) -> bool:
    """Attach one file. Returns True if attached or already exists (suppress 400)."""
    if not file_path.exists():
        print(f"   ⚠ Skip (not found): {file_path}")
        return False
    name = file_path.name
    url = f"https://{host}/wiki/rest/api/content/{page_id}/child/attachment"
    headers_attach = {
        **req_headers,
        "X-Atlassian-Token": "no-check",
    }
    ct = "application/pdf" if file_path.suffix.lower() == ".pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if file_path.suffix.lower() not in (".pdf", ".docx", ".doc"):
        ct = "application/octet-stream"
    try:
        with open(file_path, "rb") as f:
            files = {"file": (name, f, ct)}
            data = {"minorEdit": "true"}
            r = requests.post(url, headers=headers_attach, files=files, data=data, timeout=90)
        r.raise_for_status()
        print(f"   ✅ Attached {name}")
        return True
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 400:
            print(f"   ⚠ {name}: already on page or skipped (400)")
            return True
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Update Snyk PoV Confluence page with full content and attachments")
    parser.add_argument("--page-id", type=str, default=PAGE_ID_DEFAULT, help="Confluence page ID")
    parser.add_argument("--content-only", action="store_true", help="Only update body; do not attach files")
    args = parser.parse_args()
    page_id = args.page_id

    md_path = POV_DOCS / "Snyk-PoV-Requirements.md"
    if not md_path.exists():
        print(f"ERROR: {md_path} not found")
        return 1

    print("=" * 70)
    print("Update Snyk PoV Confluence page with requirements + PDF/docx links")
    print("=" * 70)

    # 1) Load and convert content
    print("Reading Snyk-PoV-Requirements.md...")
    md = md_path.read_text(encoding="utf-8")
    body_html = md_to_confluence_storage(md)
    downloads = build_downloads_section(page_id)
    full_body = body_html + "\n\n" + downloads

    # 2) Update page
    print(f"Updating page {page_id}...")
    try:
        updated = update_page_body(page_id, full_body)
        print(f"✅ Page body updated (version {updated['version']['number']})")
    except requests.exceptions.HTTPError as e:
        print(f"❌ Update failed: {e}")
        if e.response is not None:
            print(e.response.text[:500])
        return 1

    # 3) Ensure attachments
    if not args.content_only:
        req_headers = {"Authorization": headers["Authorization"], "Accept": "application/json"}
        for name in ["Snyk-PoV-Requirements.docx", "Confluence-Snyk-PoV-Update-Summary.docx", "SnykOverview26.pdf"]:
            attach_file(page_id, POV_DOCS / name, req_headers)

    url = f"https://{host}/wiki/spaces/{SPACE_KEY}/pages/{page_id}/{PAGE_TITLE.replace(' ', '+')}"
    print("=" * 70)
    print("Done. Open in Confluence:")
    print(f"   {url}")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
