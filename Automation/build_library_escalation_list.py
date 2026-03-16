#!/usr/bin/env python3
"""
Build a library/code escalation list for any package or substring.

Scans JARVIS SBOM artifacts for repos that contain the given library (or any
package/code name substring), merges with repo ownership (artifacts/repo-ownership.json),
and optionally with Wiz issues (via Automation/wiz_credentials.py).

Credentials (JARVIS Framework): jarvis-credentials/credentials.env.
Proven workflow: source Automation/load-credentials.sh then run this script,
or run standalone (script loads credentials via wiz_credentials). See run-library-escalation.sh.

Use for: any library (e.g. jackson-databind, log4j, spring-core), EOL components,
or custom package name searches. Output: CSV and optionally Excel under Shared-Outputs/
  e.g. Shared-Outputs/library-escalation-<query>-YYYYMMDD.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent

# Optional JARVIS logging: Automation/logging_utility.py (JarvisLogger)
def _get_logger():
    try:
        if str(JARVIS_ROOT) not in sys.path:
            sys.path.insert(0, str(JARVIS_ROOT))
        from Automation.logging_utility import JarvisLogger, LogLevel
        return JarvisLogger(context_name="build_library_escalation_list"), LogLevel
    except Exception:
        return None, None


def _find_sbom_artifacts(artifacts_base: Path) -> list[tuple[Path, str]]:
    """Return list of (sbom_path, repo_identifier)."""
    found = []
    for sbom in artifacts_base.rglob("artifacts/sbom.syft.cyclonedx.json"):
        try:
            repo_dir = sbom.parent.parent
            repo_id = repo_dir.name
            found.append((sbom, repo_id))
        except Exception:
            continue
    for sbom in artifacts_base.rglob("artifacts/sbom.cyclonedx.json"):
        try:
            repo_dir = sbom.parent.parent
            repo_id = repo_dir.name
            if (sbom, repo_id) not in [(p, rid) for p, rid in found]:
                found.append((sbom, repo_id))
        except Exception:
            continue
    for sbom in artifacts_base.rglob("scan-results/sbom.syft.cyclonedx.json"):
        try:
            proj = sbom.parent.parent.name
            if proj.endswith("-Security-Assessment"):
                repo_id = proj.replace("-Security-Assessment", "").replace("DFH-", "dfh-digital-insight-")
            else:
                repo_id = proj
            if (sbom, repo_id) not in [(p, rid) for p, rid in found]:
                found.append((sbom, repo_id))
        except Exception:
            continue
    for sbom in artifacts_base.rglob("scan-results/sbom.cyclonedx.json"):
        try:
            proj = sbom.parent.parent.name
            if proj.endswith("-Security-Assessment"):
                repo_id = proj.replace("-Security-Assessment", "").replace("DFH-", "dfh-digital-insight-")
            else:
                repo_id = proj
            if (sbom, repo_id) not in [(p, rid) for p, rid in found]:
                found.append((sbom, repo_id))
        except Exception:
            continue
    return found


def _load_repo_ownership(artifacts_dir: Path) -> dict | None:
    """Load repo-ownership.json from artifacts dir if present."""
    path = artifacts_dir / "repo-ownership.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _owners_str(ownership: dict | None) -> str:
    """Format contributors and collaborators as a single string for CSV."""
    if not ownership:
        return ""
    logins = []
    for c in ownership.get("contributors") or []:
        login = c.get("login")
        if login:
            logins.append(login)
    for c in ownership.get("collaborators") or []:
        login = c.get("login")
        if login and login not in logins:
            logins.append(login)
    return "; ".join(logins) if logins else ""


def _trivy_dependency_type(artifacts_dir: Path, comp_name: str, version: str) -> str:
    """Resolve direct vs transitive from Trivy (FP validation workflow). Returns 'direct', 'transitive', or ''."""
    try:
        from false_positive_validator import get_trivy_package_relationship_map
    except ImportError:
        return ""
    m = get_trivy_package_relationship_map(artifacts_dir)
    if not m:
        return ""
    comp_name = comp_name or ""
    version = version or "?"
    short = comp_name.split(":")[-1] if ":" in comp_name else comp_name
    info = (
        m.get(f"{comp_name}:{version}")
        or m.get(comp_name)
        or m.get(f"{short}:{version}")
        or m.get(short)
    )
    if not info:
        return ""
    return "transitive" if info.get("indirect") else "direct"


def _collect_jarvis_rows(
    artifacts_bases: list[Path],
    query: str,
) -> list[dict]:
    """Collect repos that contain the given library/package (substring match on name/purl). Uses Trivy (when present) for direct vs transitive."""
    sbom_list = []
    for ab in artifacts_bases:
        ab = Path(ab).expanduser()
        if not ab.is_absolute():
            ab = (JARVIS_ROOT / ab).resolve()
        if ab.exists():
            sbom_list.extend(_find_sbom_artifacts(ab))
    q = query.strip().lower()
    rows = []
    seen = set()
    for sbom_path, repo_id in sbom_list:
        try:
            data = json.loads(sbom_path.read_text())
        except Exception:
            continue
        artifacts_dir = sbom_path.parent
        project_dir = artifacts_dir.parent
        ownership = _load_repo_ownership(artifacts_dir)
        owners = _owners_str(ownership)
        for c in data.get("components") or []:
            name = (c.get("name") or "").lower()
            purl = (c.get("purl") or "").lower()
            if q not in name and q not in purl:
                continue
            version = c.get("version") or "?"
            key = (repo_id, version)
            if key in seen:
                continue
            seen.add(key)
            lib_name = c.get("name") or query
            if "/" in lib_name or ".jar" in lib_name or "\\" in lib_name:
                lib_name = query
            dependency_type = _trivy_dependency_type(artifacts_dir, lib_name, version)
            rows.append({
                "asset_type": "repo",
                "identifier": repo_id,
                "location": str(project_dir),
                "library": lib_name,
                "version": version,
                "owners_contacts": owners,
                "source": "JARVIS",
                "severity": "",
                "status": "",
                "dependency_type": dependency_type,
                "wiz_issue_name": "",
                "wiz_issue_description": "",
            })
    return rows


def _search_terms_for_library(library_query: str) -> list[str]:
    """Build multiple search terms so we match Wiz issue name/description variants (e.g. jackson-databind, Jackson Databind, group:artifact)."""
    q = library_query.strip()
    if not q:
        return []
    terms = [q.lower()]
    # Add common variants
    if "-" in q:
        terms.append(q.replace("-", "_").lower())
        terms.append(q.replace("-", " ").lower())
    if ":" in q:
        # e.g. com.fasterxml.jackson.core:jackson-databind -> add artifact part
        parts = q.split(":")
        if len(parts) == 2:
            terms.append(parts[1].lower())
    if q.lower() not in terms:
        terms.append(q.lower())
    return list(dict.fromkeys(terms))  # dedupe, preserve order


def _fetch_wiz_issues_for_library(library_query: str, max_pages: int = 20, verbose: bool = True) -> list[dict]:
    """Fetch Wiz issues with pagination; filter client-side by name/description containing library query (or any variant). Returns list of escalation rows. Uses wiz_credentials (JARVIS Framework: jarvis-credentials/credentials.env or source load-credentials.sh)."""
    try:
        import requests
    except ImportError:
        if verbose:
            print("Wiz: requests not installed (pip install requests). Skipping Wiz.", file=sys.stderr)
        return []
    try:
        from wiz_credentials import get_wiz_credentials
    except ImportError:
        from Automation.wiz_credentials import get_wiz_credentials
    creds = get_wiz_credentials()
    if not creds:
        if verbose:
            print("Wiz: credentials not found. Set WIZ_CLIENT_ID and WIZ_CLIENT_SECRET in jarvis-credentials/credentials.env or run: source Automation/load-credentials.sh", file=sys.stderr)
        return []
    client_id = creds["client_id"]
    client_secret = creds["client_secret"]
    auth_url = creds["auth_url"]
    api_url = creds["api_url"]
    if verbose:
        print("Wiz: authenticating...", file=sys.stderr)
    r = requests.post(
        auth_url,
        data={"grant_type": "client_credentials", "client_id": client_id, "client_secret": client_secret},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    if r.status_code != 200 or not r.json().get("access_token"):
        if verbose:
            print(f"Wiz: auth failed (status={r.status_code}). Check WIZ_AUTH_URL and credentials.", file=sys.stderr)
        return []
    token = r.json()["access_token"]
    # Query with optional filter: some Wiz tenants support IssueFilter.search / .searchPhrase
    query_gql = """
    query Issues($first: Int, $after: String, $filter: IssueFilter) {
      issues(first: $first, after: $after, filter: $filter) {
        nodes { id name severity status description }
        pageInfo { hasNextPage endCursor }
      }
    }
    """
    search_terms = _search_terms_for_library(library_query)
    filter_var = None
    if search_terms:
        # Try server-side search if API supports it (searchPhrase / search / query - schema varies by tenant)
        for key in ("searchPhrase", "search", "query", "nameContains"):
            filter_var = {key: library_query.strip()}
            break
    all_nodes = []
    after = None
    page_size = 100
    for _ in range(max_pages):
        variables = {"first": page_size, "after": after, "filter": filter_var}
        r = requests.post(
            api_url,
            json={"query": query_gql, "variables": variables},
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            timeout=30,
        )
        if r.status_code != 200:
            if verbose and not all_nodes:
                print(f"Wiz: GraphQL request failed (status={r.status_code}). Trying without filter.", file=sys.stderr)
            if filter_var is not None and not all_nodes:
                filter_var = None
                after = None
                continue
            break
        data = r.json()
        errs = data.get("errors")
        if errs:
            if verbose and not all_nodes and filter_var is not None:
                print("Wiz: GraphQL filter not supported, fetching all issues and filtering client-side.", file=sys.stderr)
            if filter_var is not None and not all_nodes:
                filter_var = None
                after = None
                continue
            elif filter_var is None:
                break
        issues = (data.get("data") or {}).get("issues") or {}
        if isinstance(issues, dict):
            nodes = issues.get("nodes") or []
            page_info = issues.get("pageInfo") or {}
        else:
            nodes = []
            page_info = {}
        if not isinstance(nodes, list):
            nodes = []
        all_nodes.extend(nodes)
        if not page_info.get("hasNextPage") or not page_info.get("endCursor"):
            break
        after = page_info["endCursor"]
    if verbose:
        print(f"Wiz: fetched {len(all_nodes)} raw issue(s) from API.", file=sys.stderr)
    # Match if any search term appears in name or description
    rows = []
    for n in all_nodes:
        if not isinstance(n, dict):
            continue
        name = (n.get("name") or "") + " " + (n.get("description") or "")
        name_lower = name.lower()
        if not any(term in name_lower for term in search_terms):
            continue
        wiz_name = str(n.get("name") or "")
        wiz_desc = str(n.get("description") or "")
        rows.append({
            "asset_type": "wiz_issue",
            "identifier": n.get("id", ""),
            "location": "",
            "library": library_query.strip(),
            "version": "",
            "owners_contacts": "",
            "source": "Wiz",
            "severity": str(n.get("severity") or ""),
            "status": str(n.get("status") or ""),
            "dependency_type": "",
            "wiz_issue_name": wiz_name,
            "wiz_issue_description": wiz_desc,
        })
    if verbose:
        print(f"Wiz: {len(rows)} issue(s) match library query '{library_query.strip()}' (terms: {search_terms}).", file=sys.stderr)
    return rows


def _sanitize_query_for_filename(query: str, max_len: int = 40) -> str:
    """Sanitize query for use in output filename (alphanumeric and dashes)."""
    s = re.sub(r"[^\w\-.]", "-", query.strip())
    s = re.sub(r"-+", "-", s).strip("-")
    return s[:max_len] if len(s) > max_len else s or "query"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build escalation list for any library/package/code: scan SBOMs, merge repo ownership and optional Wiz."
    )
    parser.add_argument("query", nargs="?", default=None, help="Library or package name substring to search for (e.g. jackson-databind, log4j)")
    parser.add_argument("--artifacts-base", type=Path, action="append", dest="artifacts_bases", help="Base path(s) to scan for SBOMs (default: Shared-Outputs, Projects)")
    parser.add_argument("--output-dir", type=Path, default=JARVIS_ROOT / "Shared-Outputs", help="Output directory for CSV/Excel")
    parser.add_argument("--no-wiz", action="store_true", help="Skip Wiz API fetch even if credentials set")
    parser.add_argument("--excel", action="store_true", help="Also write Excel (.xlsx)")
    args = parser.parse_args()

    if not args.query:
        parser.error("query is required: pass a library/package name substring (e.g. jackson-databind, log4j, spring-core)")
    query = args.query.strip()

    logger, LogLevel = _get_logger()
    if logger and LogLevel:
        logger.log(LogLevel.INFO, "start", f"query={query!r}", {"query": query}, category="operations")

    bases = args.artifacts_bases or [
        JARVIS_ROOT / "Shared-Outputs",
        Path(os.environ.get("JARVIS_PROJECTS_DIR", Path.home() / "Cursor_Projects" / "Projects")),
    ]
    rows = _collect_jarvis_rows(bases, query)
    if not args.no_wiz:
        wiz_rows = _fetch_wiz_issues_for_library(query)
        rows.extend(wiz_rows)

    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    safe_query = _sanitize_query_for_filename(query)
    out_dir = Path(args.output_dir).expanduser()
    if not out_dir.is_absolute():
        out_dir = (JARVIS_ROOT / out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"library-escalation-{safe_query}-{date_str}.csv"

    fieldnames = ["asset_type", "identifier", "location", "library", "version", "owners_contacts", "source", "severity", "status", "dependency_type", "wiz_issue_name", "wiz_issue_description"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {csv_path}")
    if logger and LogLevel:
        logger.log(LogLevel.INFO, "output", f"Wrote {len(rows)} rows to {csv_path}", {"rows": len(rows), "path": str(csv_path)}, category="operations")

    if args.excel:
        try:
            import openpyxl
        except ImportError:
            print("openpyxl required for --excel: pip install openpyxl", file=sys.stderr)
        else:
            xlsx_path = out_dir / f"library-escalation-{safe_query}-{date_str}.xlsx"
            wb = openpyxl.Workbook()
            jarvis_rows = [r for r in rows if r.get("source") == "JARVIS"]
            wiz_rows = [r for r in rows if r.get("source") == "Wiz"]

            def _write_sheet(ws, sheet_rows: list[dict], title: str) -> None:
                ws.title = title
                for ci, h in enumerate(fieldnames, 1):
                    ws.cell(row=1, column=ci, value=h)
                for ri, row in enumerate(sheet_rows, 2):
                    for ci, h in enumerate(fieldnames, 1):
                        ws.cell(row=ri, column=ci, value=row.get(h, ""))

            _write_sheet(wb.active, rows, "All")
            ws_jarvis = wb.create_sheet("JARVIS (Repos)", 1)
            _write_sheet(ws_jarvis, jarvis_rows, "JARVIS (Repos)")
            ws_wiz = wb.create_sheet("Wiz (Issues)", 2)
            _write_sheet(ws_wiz, wiz_rows, "Wiz (Issues)")

            wb.save(xlsx_path)
            print(f"Wrote Excel to {xlsx_path} (sheets: All, JARVIS (Repos), Wiz (Issues))")

    if not rows:
        msg = "No rows found. Add --artifacts-base pointing to project folders with SBOMs, or configure Wiz (WIZ_CLIENT_ID, WIZ_CLIENT_SECRET)."
        print(msg, file=sys.stderr)
        if logger and LogLevel:
            logger.log(LogLevel.WARN, "no_rows", msg, {"query": query}, category="operations")
    return 0


if __name__ == "__main__":
    sys.exit(main())
