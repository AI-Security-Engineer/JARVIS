#!/usr/bin/env python3
"""
JARVIS Framework: Probe Contrast API with current credentials.

Tries multiple endpoints and auth header formats to see what works with the
tokens in jarvis-credentials/credentials.env (last Contrast block).
- Main API (NG): applications, applications/summary, profile
- Scan API: GET projects (read-only), POST project (create)
Prints status code and short response for each attempt.
No secrets in output; run locally to see what the tokens can do.

Usage:
  python3 Automation/contrast_probe_api.py
"""
import base64
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def get_creds():
    from Automation.contrast_credentials import get_contrast_credentials
    return get_contrast_credentials()


def build_headers(creds: Dict[str, str], auth_style: str = "default") -> Dict[str, str]:
    """auth_style: default | basic_prefix | api_key_only."""
    base_headers = {"Accept": "application/json", "Content-Type": "application/json"}
    api_key = creds.get("api_key") or ""
    base_headers["API-Key"] = api_key

    if auth_style == "api_key_only":
        return base_headers

    auth_raw = creds.get("authorization_header")
    if auth_raw:
        if auth_style == "basic_prefix" and not auth_raw.strip().lower().startswith("basic "):
            base_headers["Authorization"] = f"Basic {auth_raw}"
        else:
            base_headers["Authorization"] = auth_raw
        return base_headers

    username = creds.get("username") or ""
    service_key = creds.get("service_key") or ""
    if not username or not service_key:
        return base_headers
    b64 = base64.b64encode(f"{username}:{service_key}".encode()).decode()
    if auth_style == "basic_prefix":
        base_headers["Authorization"] = f"Basic {b64}"
    else:
        base_headers["Authorization"] = b64
    return base_headers


def probe(
    method: str,
    url: str,
    headers: Dict[str, str],
    json_body: Optional[Dict] = None,
    timeout: int = 12,
) -> Tuple[int, str, str]:
    """Returns (status_code, reason, body_preview)."""
    try:
        import requests
        if method.upper() == "GET":
            r = requests.get(url, headers=headers, timeout=timeout)
        elif method.upper() == "POST":
            r = requests.post(url, headers=headers, json=json_body or {}, timeout=timeout)
        else:
            return (0, "unsupported", "")
        body = (r.text or "")[:400]
        if body and (r.headers.get("Content-Type") or "").find("json") >= 0:
            try:
                _ = json.loads(r.text)
                body = body[:200] + "..." if len(r.text) > 200 else body
            except Exception:
                pass
        return (r.status_code, r.reason or "", body)
    except Exception as e:
        return (0, str(e), "")


def main() -> int:
    creds = get_creds()
    if not creds:
        print("No Contrast credentials (jarvis-credentials/credentials.env or env).")
        return 1

    api_url = creds.get("api_url") or f"https://{creds.get('host_name', '')}/Contrast"
    org_id = creds.get("org_id") or ""
    if not org_id:
        print("Missing org_id in credentials.")
        return 1

    base_ng = f"{api_url}/api/ng/{org_id}"
    scan_base = f"{api_url}/api/scan/v1"

    attempts: List[Tuple[str, str, Dict[str, str], Optional[Dict], int, str, str]] = []

    for auth_label, auth_style in [
        ("default", "default"),
        ("Basic prefix", "basic_prefix"),
    ]:
        headers = build_headers(creds, auth_style)

        # Main API read-only
        for path, method in [
            (f"{base_ng}/applications/", "GET"),
            (f"{base_ng}/applications/summary", "GET"),
            (f"{api_url}/api/ng/profile", "GET"),
        ]:
            status, reason, body = probe(method, path, headers)
            attempts.append((auth_label, f"{method} {path}", headers, None, status, reason, body))

        # Scan API: GET projects (read)
        status, reason, body = probe("GET", f"{scan_base}/projects", headers)
        attempts.append((auth_label, f"GET {scan_base}/projects", headers, None, status, reason, body))

        # Scan API: POST project (write) - minimal name
        status, reason, body = probe(
            "POST",
            f"{scan_base}/projects",
            headers,
            {"name": "probe-check", "language": "JAVASCRIPT", "archived": False},
        )
        attempts.append((auth_label, f"POST {scan_base}/projects", headers, None, status, reason, body))

    print("Contrast API probe (current credentials)")
    print("-" * 60)
    for auth_label, label, _h, _b, status, reason, body in attempts:
        status_s = f"{status} {reason}" if status else f"ERR {reason}"
        print(f"  [{auth_label}] {label}")
        print(f"    -> {status_s}")
        if body:
            print(f"    -> {body[:180]!r}")
    print("-" * 60)

    # Summary: what works (index: 0=auth_label, 1=label, 4=status)
    ok_main = any(a[4] == 200 and "applications" in (a[1] or "") for a in attempts)
    ok_scan_get = any(a[4] == 200 and "GET" in (a[1] or "") and "projects" in (a[1] or "") for a in attempts)
    ok_scan_post = any(a[4] in (200, 201) and "POST" in (a[1] or "") and "projects" in (a[1] or "") for a in attempts)
    print("Summary:")
    print(f"  Main API (applications): {'OK' if ok_main else 'no 200'}")
    print(f"  Scan API GET projects:  {'OK' if ok_scan_get else 'no 200'}")
    print(f"  Scan API POST project:  {'OK' if ok_scan_post else 'no 200/201'}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
