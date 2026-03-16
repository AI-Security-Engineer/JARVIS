#!/usr/bin/env python3
"""
JARVIS: Assess all GitHub orgs/repos for members and contributors for GAS billing.

Uses ALL applicable GitHub credentials from jarvis-credentials/credentials.env
(GITHUB_ENTERPRISE_ADMIN_TOKEN, GITHUB_WORK_TOKEN, GITHUB_TOKEN,
GITHUB_ENTERPRISE_TOKEN, GITHUB_PERSONAL_ACCESS_TOKEN). Discovers orgs per token,
then for each org: lists repos, fetches org members, and repo contributors.
Produces a breakdown of users (org members) and contributors (committers) for
GitHub Advanced Security (GAS) billing estimates.

Output:
  - Shared-Outputs/gas-billing-assessment-{timestamp}.json (full detail)
  - Shared-Outputs/gas-billing-assessment-{timestamp}.csv (per-org summary)
  - Shared-Outputs/gas-billing-assessment-{timestamp}.xlsx (M365 Excel: Summary + Per-org)
  - Shared-Outputs/gas-billing-summary-{timestamp}.md (executive summary for GAS)

Usage:
  source Automation/load-credentials.sh
  python3 Automation/assess_github_members_contributors_gas.py
  python3 Automation/assess_github_members_contributors_gas.py --max-repos 100  # dry run
  python3 Automation/assess_github_members_contributors_gas.py --orgs org1,org2  # limit orgs

Rate limits: Respects X-RateLimit-Remaining; sleeps until reset when low.
Expect ~1 request per repo (contributors) + per-org (members, repos). ~9K repos ≈ 2–4 hours.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
from pathlib import Path
from datetime import datetime, timezone

JARVIS_ROOT = Path(__file__).resolve().parent.parent
GITHUB_TOKEN_VARS = [
    "GITHUB_ENTERPRISE_ADMIN_TOKEN",
    "GITHUB_WORK_TOKEN",
    "GITHUB_TOKEN",
    "GITHUB_ENTERPRISE_ADMIN_TOKEN_2",
    "GITHUB_ENTERPRISE_TOKEN",
    "GITHUB_PERSONAL_ACCESS_TOKEN",
]


def load_credentials_env(root: Path) -> dict[str, str]:
    creds_file = root / "jarvis-credentials" / "credentials.env"
    out = {}
    if not creds_file.exists():
        return out
    with open(creds_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", line)
            if m:
                key, val = m.group(1), m.group(2).strip().strip("'\"").strip()
                if val:
                    out[key] = val
    return out


def get_api_base(creds: dict) -> str:
    url = (creds.get("GITHUB_API_URL") or os.environ.get("GITHUB_API_URL") or "").rstrip("/")
    if not url:
        return "https://api.github.com"
    if "/api/v3" not in url:
        url = f"{url}/api/v3"
    return url.rstrip("/")


def get_tokens(creds: dict) -> list[tuple[str, str]]:
    """Return list of (token_var_name, token) for non-empty tokens."""
    out = []
    for var in GITHUB_TOKEN_VARS:
        token = (creds.get(var) or os.environ.get(var) or "").strip()
        if token:
            out.append((var, token))
    return out


def api_get(
    session,
    api_base: str,
    path: str,
    token: str,
    params: dict | None = None,
    timeout: int = 30,
) -> tuple[dict | list | None, int, dict]:
    """GET request; returns (json_data, status_code, headers). Handles rate limit by raising."""
    url = f"{api_base}{path}" if path.startswith("/") else f"{api_base}/{path}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}
    r = session.get(url, headers=headers, params=params or {}, timeout=timeout)
    headers_out = dict(r.headers) if r.headers else {}
    if r.status_code == 403 and "rate limit" in (r.text or "").lower():
        remaining = headers_out.get("X-RateLimit-Remaining", "")
        reset_ts = headers_out.get("X-RateLimit-Reset", "")
        if reset_ts:
            try:
                reset_at = int(reset_ts)
                sleep_sec = max(60, reset_at - int(time.time()))
                print(f"  [rate limit] sleeping {sleep_sec}s until reset", file=sys.stderr)
                time.sleep(sleep_sec)
                return api_get(session, api_base, path, token, params, timeout)
            except ValueError:
                time.sleep(60)
                return api_get(session, api_base, path, token, params, timeout)
    if r.status_code != 200:
        try:
            data = r.json() if r.content else None
        except Exception:
            data = None
        return data, r.status_code, headers_out
    try:
        return r.json(), r.status_code, headers_out
    except Exception:
        return None, r.status_code, headers_out


def check_rate_limit(session, api_base: str, token: str) -> None:
    """If X-RateLimit-Remaining < 100, sleep until reset."""
    data, _, headers = api_get(session, api_base, "/rate_limit", token)
    if not data or "resources" not in data:
        return
    core = data.get("resources", {}).get("core", {})
    remaining = core.get("remaining", 5000)
    if remaining < 100:
        reset = core.get("reset", 0)
        if reset:
            sleep_sec = max(60, reset - int(time.time()))
            print(f"  [rate limit] remaining={remaining}, sleeping {sleep_sec}s", file=sys.stderr)
            time.sleep(sleep_sec)


def fetch_orgs(session, api_base: str, token: str) -> list[str]:
    orgs = []
    page = 1
    while True:
        data, status, _ = api_get(
            session, api_base, "/user/orgs", token, {"per_page": 100, "page": page}
        )
        if status != 200 or not isinstance(data, list):
            break
        for o in data:
            login = o.get("login")
            if login:
                orgs.append(login)
        if len(data) < 100:
            break
        page += 1
    return orgs


def fetch_org_members(session, api_base: str, token: str, org: str) -> list[dict]:
    out = []
    page = 1
    while True:
        data, status, _ = api_get(
            session, api_base, f"/orgs/{org}/members", token, {"per_page": 100, "page": page}
        )
        if status != 200 or not isinstance(data, list):
            break
        for u in data:
            out.append({"login": u.get("login"), "id": u.get("id")})
        if len(data) < 100:
            break
        page += 1
    return out


def fetch_org_repos(session, api_base: str, token: str, org: str, repo_type: str = "all") -> list[dict]:
    out = []
    page = 1
    while True:
        data, status, _ = api_get(
            session, api_base, f"/orgs/{org}/repos", token,
            {"per_page": 100, "page": page, "type": repo_type}
        )
        if status != 200 or not isinstance(data, list):
            break
        for r in data:
            out.append({
                "name": r.get("name"),
                "full_name": r.get("full_name"),
                "private": r.get("private", False),
                "visibility": r.get("visibility", "private" if r.get("private") else "public"),
            })
        if len(data) < 100:
            break
        page += 1
    return out


def fetch_contributors(
    session, api_base: str, token: str, owner: str, repo: str, max_pages: int = 20
) -> list[dict]:
    out = []
    for page in range(1, max_pages + 1):
        data, status, _ = api_get(
            session, api_base, f"/repos/{owner}/{repo}/contributors", token,
            {"per_page": 100, "page": page}
        )
        if status != 200 or not isinstance(data, list):
            break
        for u in data:
            out.append({
                "login": u.get("login"),
                "id": u.get("id"),
                "contributions": u.get("contributions", 0),
            })
        if len(data) < 100:
            break
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Assess GitHub orgs/repos for members and contributors (GAS billing)"
    )
    parser.add_argument(
        "--orgs",
        default="",
        help="Comma-separated org logins to limit scope (default: all orgs from all tokens)",
    )
    parser.add_argument(
        "--max-repos",
        type=int,
        default=0,
        help="Max repos per org to process (0 = no limit, for dry run use e.g. 10)",
    )
    parser.add_argument(
        "--output-dir",
        default="",
        help="Output directory (default: Shared-Outputs)",
    )
    parser.add_argument(
        "--skip-contributors",
        action="store_true",
        help="Only fetch org members and repo list (faster; no contributor counts)",
    )
    args = parser.parse_args()

    try:
        import requests
    except ImportError:
        print("pip install requests", file=sys.stderr)
        return 1

    creds = load_credentials_env(JARVIS_ROOT)
    api_base = get_api_base(creds)
    tokens = get_tokens(creds)
    if not tokens:
        print("No GitHub tokens found. Set GITHUB_* in credentials.env or env.", file=sys.stderr)
        return 1

    out_dir = Path(args.output_dir).resolve() if args.output_dir else JARVIS_ROOT / "Shared-Outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")

    session = requests.Session()

    # Discover orgs from each token
    org_to_token: dict[str, str] = {}
    all_orgs_set = set()
    for var, token in tokens:
        try:
            orgs = fetch_orgs(session, api_base, token)
            for org in orgs:
                all_orgs_set.add(org)
                if org not in org_to_token:
                    org_to_token[org] = token
            print(f"  {var}: {len(orgs)} orgs", file=sys.stderr)
        except Exception as e:
            print(f"  {var}: error — {e}", file=sys.stderr)

    if args.orgs:
        filter_orgs = {o.strip() for o in args.orgs.split(",") if o.strip()}
        all_orgs_set = all_orgs_set & filter_orgs
    all_orgs = sorted(all_orgs_set)
    print(f"Total orgs to process: {len(all_orgs)}", file=sys.stderr)

    results = {
        "meta": {
            "api_base": api_base,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "orgs_count": len(all_orgs),
            "tokens_used": [v for v, _ in tokens],
        },
        "by_org": {},
        "global": {
            "unique_members": set(),
            "unique_contributors": set(),
            "total_repos": 0,
            "total_private_repos": 0,
        },
    }

    for idx, org in enumerate(all_orgs):
        token = org_to_token.get(org)
        if not token:
            continue
        print(f"[{idx+1}/{len(all_orgs)}] {org} ...", file=sys.stderr)
        check_rate_limit(session, api_base, token)

        members = fetch_org_members(session, api_base, token, org)
        member_logins = {m["login"] for m in members if m.get("login")}
        results["global"]["unique_members"].update(member_logins)

        repos = fetch_org_repos(session, api_base, token, org)
        if args.max_repos and len(repos) > args.max_repos:
            repos = repos[: args.max_repos]
            print(f"  (capped at {args.max_repos} repos)", file=sys.stderr)

        total_contributors_this_org: set[str] = set()
        repo_contributor_counts = []

        for r_idx, repo in enumerate(repos):
            name = repo.get("name") or ""
            full_name = repo.get("full_name") or f"{org}/{name}"
            if repo.get("private"):
                results["global"]["total_private_repos"] += 1
            results["global"]["total_repos"] += 1

            if not args.skip_contributors:
                check_rate_limit(session, api_base, token)
                contribs = fetch_contributors(session, api_base, token, org, name)
                logins = {c["login"] for c in contribs if c.get("login")}
                total_contributors_this_org.update(logins)
                repo_contributor_counts.append({"repo": full_name, "contributors": len(logins)})
                if (r_idx + 1) % 50 == 0:
                    print(f"    repos {r_idx+1}/{len(repos)}", file=sys.stderr)

        results["global"]["unique_contributors"].update(total_contributors_this_org)
        results["by_org"][org] = {
            "member_count": len(member_logins),
            "repo_count": len(repos),
            "private_repo_count": sum(1 for r in repos if r.get("private")),
            "unique_contributors": len(total_contributors_this_org),
            "members_sample": sorted(member_logins)[:50],
            "contributors_sample": sorted(total_contributors_this_org)[:50],
            "repo_contributor_counts": repo_contributor_counts[:100],
        }

    # Serialize (sets -> lists for JSON)
    results["global"]["unique_members"] = sorted(results["global"]["unique_members"])
    results["global"]["unique_contributors"] = sorted(results["global"]["unique_contributors"])
    results["global"]["unique_members_count"] = len(results["global"]["unique_members"])
    results["global"]["unique_contributors_count"] = len(results["global"]["unique_contributors"])

    json_path = out_dir / f"gas-billing-assessment-{ts}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"JSON: {json_path}", file=sys.stderr)

    csv_path = out_dir / f"gas-billing-assessment-{ts}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["org", "member_count", "repo_count", "private_repo_count", "unique_contributors"])
        for org in sorted(results["by_org"].keys()):
            o = results["by_org"][org]
            w.writerow([
                org,
                o["member_count"],
                o["repo_count"],
                o["private_repo_count"],
                o["unique_contributors"],
            ])
    print(f"CSV: {csv_path}", file=sys.stderr)

    # M365 Excel (openpyxl)
    xlsx_path = out_dir / f"gas-billing-assessment-{ts}.xlsx"
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        wb = openpyxl.Workbook()
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        thin = Side(style="thin")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        # Summary sheet
        ws_sum = wb.active
        ws_sum.title = "Summary"
        ws_sum.append(["Metric", "Count"])
        ws_sum.append(["Total repositories", results["global"]["total_repos"]])
        ws_sum.append(["Private repositories", results["global"]["total_private_repos"]])
        ws_sum.append(["Unique org members (users)", results["global"]["unique_members_count"]])
        ws_sum.append(["Unique contributors (committers)", results["global"]["unique_contributors_count"]])
        for c in range(1, 3):
            ws_sum.cell(row=1, column=c).fill = header_fill
            ws_sum.cell(row=1, column=c).font = header_font
            ws_sum.cell(row=1, column=c).border = border
        # Per-org sheet
        ws_org = wb.create_sheet("Per-org breakdown", 1)
        org_headers = ["Organization", "Members", "Repos", "Private repos", "Unique contributors"]
        ws_org.append(org_headers)
        for col in range(1, len(org_headers) + 1):
            ws_org.cell(row=1, column=col).fill = header_fill
            ws_org.cell(row=1, column=col).font = header_font
            ws_org.cell(row=1, column=col).border = border
        for org in sorted(results["by_org"].keys()):
            o = results["by_org"][org]
            ws_org.append([org, o["member_count"], o["repo_count"], o["private_repo_count"], o["unique_contributors"]])
        wb.save(xlsx_path)
        print(f"Excel: {xlsx_path}", file=sys.stderr)
    except ImportError:
        print("Excel skipped (pip install openpyxl)", file=sys.stderr)
    except Exception as e:
        print(f"Excel write failed: {e}", file=sys.stderr)

    summary_path = out_dir / f"gas-billing-summary-{ts}.md"
    summary = f"""# GitHub Advanced Security (GAS) — Billing Assessment Summary

**Generated:** {results['meta']['timestamp']}
**API:** {results['meta']['api_base']}
**Orgs assessed:** {results['meta']['orgs_count']}

## Totals (for GAS billing estimate)

| Metric | Count |
|--------|-------|
| **Total repositories** | {results['global']['total_repos']} |
| **Private repositories** | {results['global']['total_private_repos']} |
| **Unique org members (users)** | {results['global']['unique_members_count']} |
| **Unique contributors (committers)** | {results['global']['unique_contributors_count']} |

GAS billing typically uses **unique committers** (contributors) as the licensed user count. Use **unique_contributors_count** above for seat-based estimates.

## Per-organization breakdown

| Organization | Members | Repos | Private repos | Unique contributors |
|--------------|---------|-------|---------------|---------------------|
"""
    for org in sorted(results["by_org"].keys()):
        o = results["by_org"][org]
        summary += f"| {org} | {o['member_count']} | {o['repo_count']} | {o['private_repo_count']} | {o['unique_contributors']} |\n"
    summary += f"""
## Output files

- **Full JSON:** `{json_path.name}` (members/contributors samples, repo-level detail)
- **CSV:** `{csv_path.name}` (per-org summary)
- **Excel (M365):** `gas-billing-assessment-{ts}.xlsx` (Summary + Per-org breakdown)
- **This summary:** `{summary_path.name}` (convert to Word via JARVIS: jarvis_convert_to_word)

## Notes

- Members = organization members (GET /orgs/{{org}}/members).
- Contributors = unique logins with commits (GET /repos/{{owner}}/{{repo}}/contributors).
- Same person in multiple orgs counts once in global unique counts.
- For exact GAS pricing, share **unique_contributors_count** and **total_repos** (or private repo count) with GitHub.
"""
    summary_path.write_text(summary, encoding="utf-8")
    print(f"Summary: {summary_path}", file=sys.stderr)

    print(f"\nUnique contributors (GAS billing): {results['global']['unique_contributors_count']}", file=sys.stderr)
    print(f"Unique members: {results['global']['unique_members_count']}", file=sys.stderr)
    print(f"Total repos: {results['global']['total_repos']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
