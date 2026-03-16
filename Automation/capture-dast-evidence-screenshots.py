#!/usr/bin/env python3
"""
JARVIS: Capture DAST evidence screenshots using Playwright.

Uses existing Playwright setup (see Automation/github-oauth-playwright.py).
Captures: (1) target URL full-page screenshot, (2) ZAP report HTML screenshot.
Saves to project dast/screenshots/ with dated filenames for evidence.

Usage:
  python3 Automation/capture-dast-evidence-screenshots.py --url https://example.com --output-dir ~/Cursor_Projects/Projects/MyProject/dast
  python3 Automation/capture-dast-evidence-screenshots.py --url https://example.com --output-dir ~/Cursor_Projects/Projects/MyProject/dast --zap-report ~/Cursor_Projects/Projects/MyProject/dast/zap-baseline-report.html

Requires: pip install playwright && playwright install chromium
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright not installed. pip install playwright && playwright install chromium", file=sys.stderr)
    sys.exit(1)


def capture_url(url: str, out_path: Path, full_page: bool = True) -> bool:
    """Capture full-page screenshot of URL; save to out_path. Returns True on success."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.screenshot(path=str(out_path), full_page=full_page)
            return out_path.exists()
        finally:
            browser.close()
    return False


def capture_file(file_path: Path, out_path: Path, full_page: bool = True) -> bool:
    """Capture screenshot of local HTML file (e.g. ZAP report). file_path must be absolute."""
    abs_path = file_path.resolve()
    if not abs_path.exists():
        return False
    uri = abs_path.as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            page.goto(uri, wait_until="domcontentloaded", timeout=15000)
            page.screenshot(path=str(out_path), full_page=full_page)
            return out_path.exists()
        finally:
            browser.close()
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture DAST evidence screenshots with Playwright.")
    parser.add_argument("--url", required=True, help="Target URL to capture (e.g. https://example.com)")
    parser.add_argument("--output-dir", required=True, help="Project dast dir (e.g. ~/Cursor_Projects/Projects/MyProject/dast)")
    parser.add_argument("--zap-report", default=None, help="Path to ZAP HTML report to capture (optional)")
    parser.add_argument("--date", default=None, help="Date suffix for filenames (default: YYYY-MM-DD)")
    args = parser.parse_args()

    out_dir = Path(args.output_dir).expanduser().resolve()
    screenshots_dir = out_dir / "screenshots"
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    date_suffix = args.date or datetime.now().strftime("%Y-%m-%d")
    captured = []

    # 1. Target URL
    target_path = screenshots_dir / f"target-url-{date_suffix}.png"
    print(f"Capturing target URL: {args.url} -> {target_path}", file=sys.stderr)
    if capture_url(args.url, target_path):
        captured.append(("Target URL", target_path.name))
    else:
        print("Warning: failed to capture target URL", file=sys.stderr)

    # 2. ZAP report (if provided)
    if args.zap_report:
        zap_path = Path(args.zap_report).expanduser().resolve()
        zap_out = screenshots_dir / f"zap-report-{date_suffix}.png"
        print(f"Capturing ZAP report: {zap_path} -> {zap_out}", file=sys.stderr)
        if capture_file(zap_path, zap_out):
            captured.append(("ZAP report", zap_out.name))
        else:
            print("Warning: failed to capture ZAP report (file missing or error)", file=sys.stderr)
    else:
        # Auto-detect ZAP report in output-dir
        zap_candidate = out_dir / "zap-baseline-report.html"
        if zap_candidate.exists():
            zap_out = screenshots_dir / f"zap-report-{date_suffix}.png"
            print(f"Capturing ZAP report: {zap_candidate} -> {zap_out}", file=sys.stderr)
            if capture_file(zap_candidate, zap_out):
                captured.append(("ZAP report", zap_out.name))

    if not captured:
        print("No screenshots captured.", file=sys.stderr)
        return 1
    print(f"Captured {len(captured)} screenshot(s) in {screenshots_dir}", file=sys.stderr)
    for label, name in captured:
        print(f"  - {label}: screenshots/{name}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
