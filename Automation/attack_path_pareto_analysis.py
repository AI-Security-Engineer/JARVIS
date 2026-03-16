#!/usr/bin/env python3
"""
JARVIS Attack Path Pareto Analysis
Reads Wiz attack path / issues CSV and produces 80/20 Pareto summary and stats.
Output: summary dict, category counts, cumulative %, and Mermaid-safe labels.

Optional: --wiz-api fetches issues from Wiz GraphQL API (when WIZ_CLIENT_ID and
WIZ_CLIENT_SECRET are set), writes a temp CSV, and runs Pareto on it. CSV remains
the default input.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def _get_logger():
    """Optional JARVIS logging (Automation/logging_utility.py)."""
    try:
        if str(JARVIS_ROOT) not in sys.path:
            sys.path.insert(0, str(JARVIS_ROOT))
        from Automation.logging_utility import JarvisLogger, LogLevel
        return JarvisLogger(context_name="attack_path_pareto_analysis"), LogLevel
    except Exception:
        return None, None


def _normalize_title(row: dict) -> str:
    """Map issue title to a short category for Pareto grouping."""
    t = (row.get("Title") or "").strip()
    if not t:
        return "Unknown"
    if "Publicly exposed VM/serverless with high privileges" in t:
        return "VM/Serverless high priv + init"
    if "Publicly exposed VM/serverless with initial access" in t:
        return "VM/Serverless initial access"
    if "Externally validated unauthorized access" in t:
        return "Unauthorized access (external)"
    if "CVE-2023-46604" in t:
        return "CVE-2023-46604 (critical)"
    if "CVE-2024-23897" in t:
        return "CVE-2024-23897 (critical)"
    if "Publicly readable" in t and ("blob" in t.lower() or "bucket" in t.lower()):
        return "Blob/bucket public read"
    if "Spring Boot Actuator heapdump" in t:
        return "Actuator heapdump exposed"
    if "CVE-2023-28252" in t:
        return "CVE-2023-28252"
    if "CVE-2023-36884" in t:
        return "CVE-2023-36884"
    return t[:45] if len(t) > 45 else t


def run_pareto(csv_path: str | Path, rows: list[dict] | None = None) -> dict:
    """Load CSV (or use provided rows) and return Pareto summary."""
    if rows is not None:
        pass  # use provided rows
    else:
        path = Path(csv_path)
        if not path.exists():
            return {"error": f"File not found: {path}", "total": 0}
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            rows = list(csv.DictReader(f))

    total = len(rows)
    if total == 0:
        return {"total": 0, "categories": [], "cumulative": []}

    cat_counts = Counter(_normalize_title(r) for r in rows)
    cumulative = []
    cum = 0
    for name, count in cat_counts.most_common():
        cum += count
        pct = 100 * count / total
        cum_pct = 100 * cum / total
        cumulative.append(
            {"category": name, "count": count, "pct": round(pct, 1), "cum_pct": round(cum_pct, 1)}
        )

    severity = Counter(r.get("Severity") or "N/A" for r in rows)
    platform = Counter(r.get("Resource Platform") or "N/A" for r in rows)

    return {
        "total": total,
        "categories": dict(cat_counts.most_common()),
        "cumulative": cumulative,
        "severity": dict(severity),
        "platform": dict(platform),
    }


def _fetch_wiz_issues_via_api(severity: str | None = None, first: int = 200) -> list[dict] | None:
    """Fetch issues from Wiz GraphQL API. Returns list of dicts with Title, Severity, Resource Platform; or None if not configured."""
    try:
        import requests
    except ImportError:
        print("Optional: pip install requests to use --wiz-api", file=sys.stderr)
        return None
    client_id = os.environ.get("WIZ_CLIENT_ID", "").strip()
    client_secret = os.environ.get("WIZ_CLIENT_SECRET", "").strip()
    auth_url = os.environ.get("WIZ_AUTH_URL", "https://auth.app.wiz.io/oauth/token").strip()
    api_url = os.environ.get("WIZ_API_URL", "https://api.app.wiz.io/graphql").strip()
    if not client_id or not client_secret:
        print("Wiz API not configured. Set WIZ_CLIENT_ID and WIZ_CLIENT_SECRET (e.g. source Automation/load-credentials.sh). Using CSV only.", file=sys.stderr)
        return None
    # OAuth token
    r = requests.post(
        auth_url,
        data={"grant_type": "client_credentials", "client_id": client_id, "client_secret": client_secret},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    if r.status_code != 200 or not r.json().get("access_token"):
        print(f"Wiz auth failed: {r.status_code} {r.text[:200]}", file=sys.stderr)
        return None
    token = r.json()["access_token"]
    # GraphQL: issues query (schema may vary by tenant)
    query = """
    query Issues($filter: IssueFilter, $first: Int) {
      issues(filter: $filter, first: $first) {
        nodes { id name severity status description createdAt }
      }
    }
    """
    variables = {"first": first}
    if severity:
        variables["filter"] = {"severity": [severity]}
    r = requests.post(
        api_url,
        json={"query": query, "variables": variables},
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        timeout=30,
    )
    if r.status_code != 200:
        print(f"Wiz GraphQL failed: {r.status_code} {r.text[:300]}", file=sys.stderr)
        return None
    data = r.json()
    if data.get("errors"):
        print(f"Wiz GraphQL errors: {data['errors']}", file=sys.stderr)
        return None
    nodes = (data.get("data") or {}).get("issues") or {}
    if isinstance(nodes, dict):
        nodes = nodes.get("nodes") or []
    if not isinstance(nodes, list):
        nodes = []
    rows = []
    for n in nodes:
        if isinstance(n, dict):
            rows.append({
                "Title": n.get("name") or n.get("description") or str(n.get("id", "")),
                "Severity": n.get("severity") or "N/A",
                "Resource Platform": n.get("cloudPlatform") or n.get("resourceType") or "N/A",
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description="Wiz attack path Pareto analysis (CSV or Wiz API)")
    parser.add_argument("csv_path", nargs="?", help="Path to Wiz issues CSV")
    parser.add_argument("--wiz-api", action="store_true", help="Fetch issues from Wiz API instead of CSV (requires WIZ_CLIENT_ID, WIZ_CLIENT_SECRET)")
    parser.add_argument("--wiz-severity", type=str, help="Filter Wiz issues by severity when using --wiz-api")
    parser.add_argument("--wiz-first", type=int, default=200, help="Max issues to fetch from Wiz API (default 200)")
    parser.add_argument("--wiz-csv-out", type=Path, help="Write fetched Wiz issues to this CSV path when using --wiz-api")
    args = parser.parse_args()

    rows = None
    csv_path = args.csv_path

    logger, LogLevel = _get_logger()
    if args.wiz_api:
        if logger and LogLevel:
            logger.log(LogLevel.INFO, "wiz_api", "Fetching issues from Wiz API", {}, category="operations")
        rows = _fetch_wiz_issues_via_api(severity=args.wiz_severity, first=args.wiz_first)
        if rows is None:
            if logger and LogLevel:
                logger.log(LogLevel.WARN, "wiz_api", "Wiz API not configured or request failed", {}, category="operations")
            sys.exit(3)
        if args.wiz_csv_out:
            args.wiz_csv_out.parent.mkdir(parents=True, exist_ok=True)
            with open(args.wiz_csv_out, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["Title", "Severity", "Resource Platform"], extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
            print(f"Wrote {len(rows)} issues to {args.wiz_csv_out}", file=sys.stderr)
        else:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["Title", "Severity", "Resource Platform"], extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
                csv_path = f.name
    else:
        if not csv_path:
            print("Usage: attack_path_pareto_analysis.py <path-to-wiz-issues.csv> | attack_path_pareto_analysis.py --wiz-api", file=sys.stderr)
            sys.exit(1)

    result = run_pareto(csv_path or "", rows=rows)
    if result.get("error"):
        print(result["error"], file=sys.stderr)
        sys.exit(2)
    for line in result["cumulative"]:
        print(f"{line['category']}\t{line['count']}\t{line['pct']}%\t{line['cum_pct']}%")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
