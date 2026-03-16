#!/usr/bin/env python3
"""
JARVIS Framework: List all Contrast Security applications (for Snyk setup planning).

Uses get_contrast_credentials() and a single GET applications API call.
Output: application name, id, language, tags — suitable for deciding what to onboard to Snyk.

Usage:
  python3 Automation/contrast_list_applications.py
  python3 Automation/contrast_list_applications.py --output /path/to/apps.json
  python3 Automation/contrast_list_applications.py --json

References:
  Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md
  https://api.contrastsecurity.com/
"""
import argparse
import base64
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def build_headers(creds: Dict[str, str]) -> Dict[str, str]:
    """Build Contrast API headers (Basic prefix for username:service_key)."""
    base_headers = {"Accept": "application/json", "Content-Type": "application/json"}
    base_headers["API-Key"] = creds.get("api_key") or ""
    auth = creds.get("authorization_header")
    if auth:
        base_headers["Authorization"] = auth if auth.strip().lower().startswith("basic ") else f"Basic {auth}"
        return base_headers
    u, s = creds.get("username", ""), creds.get("service_key", "")
    if u and s:
        b64 = base64.b64encode(f"{u}:{s}".encode()).decode()
        base_headers["Authorization"] = f"Basic {b64}"
    return base_headers


def list_all_applications(creds: Dict[str, str]) -> Optional[List[Dict[str, Any]]]:
    """GET applications with expand=summary. Returns list of app dicts or None on error."""
    try:
        import requests
    except ImportError:
        print("Error: requests not installed.", file=sys.stderr)
        return None
    api_url = (creds.get("api_url") or "").rstrip("/")
    org_id = creds.get("org_id", "")
    if not api_url or not org_id:
        print("Error: api_url and org_id required.", file=sys.stderr)
        return None
    url = f"{api_url}/api/ng/{org_id}/applications?expand=summary"
    headers = build_headers(creds)
    r = requests.get(url, headers=headers, timeout=30)
    if r.status_code != 200:
        print(f"API error {r.status_code}: {r.text[:400]}", file=sys.stderr)
        return None
    data = r.json()
    if isinstance(data, dict) and "applications" in data:
        return data["applications"]
    if isinstance(data, list):
        return data
    return []


def summarize_for_snyk(app: Dict[str, Any]) -> Dict[str, Any]:
    """Extract fields useful for Snyk onboarding: name, id, language, tags, path hints."""
    app_id = app.get("app_id") or app.get("id") or ""
    name = app.get("name", "Unknown")
    lang = app.get("language") or (app.get("metadata", {}) or {}).get("language") if isinstance(app.get("metadata"), dict) else None
    tags = app.get("tags") or []
    tech = app.get("technologies") or []
    tech_names = [t.get("name", str(t)) for t in tech] if isinstance(tech, list) else []
    return {
        "name": name,
        "app_id": app_id,
        "language": lang,
        "tags": tags,
        "technologies": tech_names,
    }


def main() -> int:
    from Automation.contrast_credentials import get_contrast_credentials
    parser = argparse.ArgumentParser(description="List Contrast applications for Snyk setup planning")
    parser.add_argument("--output", "-o", type=Path, help="Write full JSON to file")
    parser.add_argument("--json", action="store_true", help="Print only JSON to stdout")
    parser.add_argument("--snyk-summary", action="store_true", default=True, help="Output Snyk-relevant summary (default)")
    args = parser.parse_args()
    creds = get_contrast_credentials()
    if not creds:
        print("No Contrast credentials. Set in jarvis-credentials/credentials.env or MCP env.", file=sys.stderr)
        print("See Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md", file=sys.stderr)
        return 1
    apps = list_all_applications(creds)
    if apps is None:
        return 1
    if args.json or args.output:
        out = {"total": len(apps), "applications": apps}
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with open(args.output, "w") as f:
                json.dump(out, f, indent=2)
            if not args.json:
                print(f"Wrote {len(apps)} applications to {args.output}")
        if args.json:
            print(json.dumps(out, indent=2))
        return 0
    # Human-readable table for Snyk planning
    print("Contrast applications (for Snyk setup)")
    print("=" * 80)
    summaries = [summarize_for_snyk(a) for a in apps]
    for s in summaries:
        print(f"  {s['name']}")
        print(f"    app_id: {s['app_id']}")
        if s.get("language"):
            print(f"    language: {s['language']}")
        if s.get("tags"):
            print(f"    tags: {', '.join(str(t) for t in s['tags'][:5])}")
        if s.get("technologies"):
            print(f"    technologies: {', '.join(s['technologies'][:5])}")
        print()
    print("=" * 80)
    print(f"Total: {len(apps)} applications")
    return 0


if __name__ == "__main__":
    sys.exit(main())
