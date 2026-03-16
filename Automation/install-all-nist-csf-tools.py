#!/usr/bin/env python3
"""
JARVIS: Install all NIST CSF 2.0 tools from full inventory.
Reads config/nist-csf-tool-inventory.yaml; installs via apt (and optionally gem).
Skips: install_method none, binary (document only). Option: --skip-heavy (OpenVAS, ClamAV, etc.).
Outputs: install log and status JSON for test-all and compare scripts.

Note: apt install may require elevated privileges (run with sudo if needed).
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

JARVIS_ROOT = Path(__file__).resolve().parent.parent
INVENTORY_YAML = JARVIS_ROOT / "config" / "nist-csf-tool-inventory.yaml"
OUT_DIR = JARVIS_ROOT / "Shared-Outputs" / "nist-csf-tool-runs"
RESULTS_JSON = OUT_DIR / "install_results.json"


def load_inventory():
    import yaml
    with open(INVENTORY_YAML, encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_apt_install(packages: list, dry_run: bool) -> tuple[bool, str]:
    if not packages:
        return True, ""
    cmd = ["apt-get", "update", "-qq"] if not dry_run else []
    if cmd:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return False, r.stderr or r.stdout or ""
    for pkg in packages:
        cmd = ["apt-get", "install", "-y", "-qq", pkg] if not dry_run else ["echo", f"Would install {pkg}"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if r.returncode != 0 and not dry_run:
            return False, r.stderr or r.stdout or f"apt install {pkg} failed"
    return True, ""


def run_gem_install(package: str, dry_run: bool) -> tuple[bool, str]:
    cmd = ["gem", "install", package] if not dry_run else ["echo", f"Would gem install {package}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0 and not dry_run:
        return False, r.stderr or r.stdout or ""
    return True, ""


def main():
    ap = argparse.ArgumentParser(description="Install all NIST CSF 2.0 tools from inventory")
    ap.add_argument("--dry-run", action="store_true", help="Print what would be installed")
    ap.add_argument("--skip-heavy", action="store_true", help="Skip high-impact tools (openvas, clamav)")
    ap.add_argument("--apt-only", action="store_true", help="Only apt; skip gem/binary")
    args = ap.parse_args()

    if not INVENTORY_YAML.exists():
        print(f"Inventory not found: {INVENTORY_YAML}", file=sys.stderr)
        sys.exit(2)

    inv = load_inventory()
    tools = inv.get("tools", {})
    skip_tools = {"openvas", "clamav"} if args.skip_heavy else set()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = {"timestamp": datetime.now(timezone.utc).isoformat(), "tools": {}, "dry_run": args.dry_run}

    for key, t in tools.items():
        if key in skip_tools:
            results["tools"][key] = {"status": "skipped", "reason": "skip_heavy"}
            continue
        method = t.get("install_method") or "none"
        if method == "none":
            results["tools"][key] = {"status": "skipped", "reason": "no_install"}
            continue
        if method == "binary" or (method == "binary_or_existing" and args.apt_only):
            results["tools"][key] = {"status": "skipped", "reason": "binary_or_apt_only"}
            continue

        if method == "apt":
            packages = t.get("packages") or []
            ok, err = run_apt_install(packages, args.dry_run)
            results["tools"][key] = {"status": "installed" if ok else "failed", "detail": err or None}
        elif method == "gem" and not args.apt_only:
            pkg = (t.get("packages") or ["inspec"])[0]
            ok, err = run_gem_install(pkg, args.dry_run)
            results["tools"][key] = {"status": "installed" if ok else "failed", "detail": err or None}
        else:
            results["tools"][key] = {"status": "skipped", "reason": f"method_{method}"}

    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Install results: {RESULTS_JSON}")
    failed = sum(1 for v in results["tools"].values() if v.get("status") == "failed")
    if failed:
        sys.exit(1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
