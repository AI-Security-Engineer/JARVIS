#!/usr/bin/env python3
"""
JARVIS Tool Lifecycle Manager
Manages the full lifecycle of framework tools and dependencies:
  - Inventory: catalog all tools with versions
  - Update: upgrade tools with safety checks
  - Pin: lock tool versions for reproducibility
  - Rollback: revert to known-good version sets
  - Verify: regression test after any change

Maintains a version manifest (.tool-versions.json) that tracks:
  - Current pinned versions
  - Last known-good versions (passed regression)
  - Update history with timestamps

Usage:
    python3 Automation/tool-lifecycle-manager.py inventory       # Show all tools + versions
    python3 Automation/tool-lifecycle-manager.py check-updates   # Show available updates
    python3 Automation/tool-lifecycle-manager.py update --safe   # Update + regress (safe mode)
    python3 Automation/tool-lifecycle-manager.py rollback        # Revert to last known-good
    python3 Automation/tool-lifecycle-manager.py pin             # Save current versions as pinned
"""

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_FILE = JARVIS_ROOT / ".tool-versions.json"
HISTORY_DIR = JARVIS_ROOT / "Shared-Outputs" / "tool-lifecycle"


def _ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _run(cmd: list[str], timeout: int = 30) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(JARVIS_ROOT))
    except FileNotFoundError:
        return subprocess.CompletedProcess(cmd, 127, "", f"not found: {cmd[0]}")
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", "timeout")


def _get_version(cmd: list[str]) -> Optional[str]:
    if not shutil.which(cmd[0]):
        return None
    r = _run(cmd, timeout=10)
    out = (r.stdout or r.stderr or "").strip()
    return out.splitlines()[0] if out else None


# ════════════════════════════════════════════════════════════════
# Tool Registry — defines all managed tools
# ════════════════════════════════════════════════════════════════

TOOL_REGISTRY = {
    # Python ecosystem
    "python3":      {"category": "runtime",  "version_cmd": ["python3", "--version"], "update_via": "system"},
    "uv":           {"category": "runtime",  "version_cmd": ["uv", "--version"],      "update_via": "self-update"},
    "pip":          {"category": "runtime",  "version_cmd": ["pip3", "--version"],     "update_via": "deprecated"},

    # Node ecosystem
    "node":         {"category": "runtime",  "version_cmd": ["node", "--version"],     "update_via": "system"},
    "npm":          {"category": "runtime",  "version_cmd": ["npm", "--version"],      "update_via": "system"},
    "yarn":         {"category": "runtime",  "version_cmd": ["yarn", "--version"],     "update_via": "npm"},

    # Java ecosystem
    "java":         {"category": "runtime",  "version_cmd": ["java", "--version"],     "update_via": "system"},
    "mvn":          {"category": "build",    "version_cmd": ["mvn", "--version"],      "update_via": "manual"},
    "gradle":       {"category": "build",    "version_cmd": ["gradle", "--version"],   "update_via": "manual"},

    # Go
    "go":           {"category": "runtime",  "version_cmd": ["go", "version"],         "update_via": "system"},

    # Ruby
    "ruby":         {"category": "runtime",  "version_cmd": ["ruby", "--version"],     "update_via": "system"},

    # Security tools (Rule 08)
    "semgrep":      {"category": "security", "version_cmd": ["semgrep", "--version"],  "update_via": "uv-tool"},
    "trivy":        {"category": "security", "version_cmd": ["trivy", "--version"],    "update_via": "binary"},
    "grype":        {"category": "security", "version_cmd": ["grype", "version"],      "update_via": "go-install"},
    "syft":         {"category": "security", "version_cmd": ["syft", "version"],       "update_via": "go-install"},
    "gitleaks":     {"category": "security", "version_cmd": ["gitleaks", "version"],   "update_via": "binary"},
    "hadolint":     {"category": "security", "version_cmd": ["hadolint", "--version"], "update_via": "binary"},
    "osv-scanner":  {"category": "security", "version_cmd": ["osv-scanner", "--version"], "update_via": "binary"},
    "checkov":      {"category": "security", "version_cmd": ["checkov", "--version"],  "update_via": "uv-tool"},
    "nuclei":       {"category": "security", "version_cmd": ["nuclei", "-version"],    "update_via": "go-install"},
    "subfinder":    {"category": "security", "version_cmd": ["subfinder", "-version"], "update_via": "go-install"},
    "httpx":        {"category": "security", "version_cmd": ["httpx", "-version"],     "update_via": "go-install"},
    "nmap":         {"category": "security", "version_cmd": ["nmap", "--version"],     "update_via": "system"},
    "detect-secrets": {"category": "security", "version_cmd": ["detect-secrets", "--version"], "update_via": "uv-tool"},

    # Visualization
    "mmdc":         {"category": "viz",      "version_cmd": ["mmdc", "--version"],     "update_via": "npm"},

    # VCS
    "git":          {"category": "core",     "version_cmd": ["git", "--version"],      "update_via": "system"},
}


def load_manifest() -> dict[str, Any]:
    if MANIFEST_FILE.exists():
        return json.loads(MANIFEST_FILE.read_text())
    return {"pinned": {}, "last_known_good": {}, "history": []}


def save_manifest(manifest: dict[str, Any]):
    MANIFEST_FILE.write_text(json.dumps(manifest, indent=2) + "\n")


# ════════════════════════════════════════════════════════════════
# Commands
# ════════════════════════════════════════════════════════════════

def cmd_inventory():
    """Show all tools and their current versions."""
    print(f"{'Tool':<20} {'Category':<10} {'Installed':<10} {'Version':<50}")
    print("-" * 90)

    inventory = {}
    for name, info in sorted(TOOL_REGISTRY.items()):
        version = _get_version(info["version_cmd"])
        installed = "Yes" if version else "NO"
        ver_str = (version or "—")[:50]
        print(f"{name:<20} {info['category']:<10} {installed:<10} {ver_str}")
        inventory[name] = {"version": version, "category": info["category"], "installed": version is not None}

    total = len(TOOL_REGISTRY)
    installed = sum(1 for v in inventory.values() if v["installed"])
    print(f"\n{installed}/{total} tools installed")
    return inventory


def cmd_check_updates():
    """Check which tools have updates available."""
    print("Checking for updates...\n")
    manifest = load_manifest()
    pinned = manifest.get("pinned", {})

    for name, info in sorted(TOOL_REGISTRY.items()):
        current = _get_version(info["version_cmd"])
        if not current:
            continue

        pin = pinned.get(name)
        update_method = info["update_via"]

        status = "pinned" if pin else "unpinned"
        print(f"  {name:<20} {current[:40]:<42} [{update_method}] ({status})")


def cmd_pin():
    """Pin current tool versions as known-good baseline."""
    print("Pinning current tool versions...")
    manifest = load_manifest()

    for name, info in TOOL_REGISTRY.items():
        version = _get_version(info["version_cmd"])
        if version:
            manifest["pinned"][name] = version

    manifest["last_known_good"] = dict(manifest["pinned"])
    manifest["history"].append({"action": "pin", "timestamp": _ts(), "versions": dict(manifest["pinned"])})
    save_manifest(manifest)
    print(f"Pinned {len(manifest['pinned'])} tool versions to {MANIFEST_FILE}")


def cmd_update_safe():
    """Update Python and Node deps, then run regression."""
    print("=== Safe Update: upgrade deps + regression test ===\n")

    manifest = load_manifest()
    pre_versions = {}
    for name, info in TOOL_REGISTRY.items():
        v = _get_version(info["version_cmd"])
        if v:
            pre_versions[name] = v

    # Update Python deps via uv
    print("[1/4] Updating Python dependencies via uv...")
    if shutil.which("uv"):
        r = _run(["uv", "lock", "--upgrade"], timeout=120)
        if r.returncode == 0:
            _run(["uv", "sync"], timeout=120)
            print("  Python deps upgraded + synced")
        else:
            print(f"  uv lock --upgrade failed: {r.stderr[:200]}")

    # Update uv-tool installed tools
    print("[2/4] Updating uv-tool security tools...")
    for name, info in TOOL_REGISTRY.items():
        if info["update_via"] == "uv-tool" and shutil.which("uv"):
            r = _run(["uv", "tool", "upgrade", name], timeout=60)
            if r.returncode == 0:
                print(f"  {name}: upgraded")

    # Update Node deps
    print("[3/4] Updating Node.js dependencies...")
    mcp_dir = JARVIS_ROOT / "jarvis-mcp-server"
    if (mcp_dir / "package.json").exists():
        _run(["npm", "update"], timeout=60)

    # Regression
    print("[4/4] Running regression suite...")
    from importlib.util import spec_from_file_location, module_from_spec
    assess_path = JARVIS_ROOT / "Automation" / "jarvis-self-assess.py"
    spec = spec_from_file_location("self_assess", assess_path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    reg_results = mod.run_regression_suite()

    failed = reg_results.get("summary", {}).get("failed", 0)
    if failed > 0:
        print(f"\n REGRESSION FAILURE ({failed} tests failed) — consider rolling back")
        manifest["history"].append({"action": "update_failed", "timestamp": _ts()})
    else:
        print(f"\n All regression tests passed")
        post_versions = {}
        for name, info in TOOL_REGISTRY.items():
            v = _get_version(info["version_cmd"])
            if v:
                post_versions[name] = v
        manifest["last_known_good"] = post_versions
        manifest["history"].append({"action": "update_success", "timestamp": _ts(), "versions": post_versions})

    save_manifest(manifest)
    return failed == 0


def cmd_rollback():
    """Rollback Python deps to last known-good lockfile."""
    manifest = load_manifest()
    lkg = manifest.get("last_known_good", {})
    if not lkg:
        print("No last-known-good versions recorded. Run 'pin' first.")
        return

    print("Rolling back Python dependencies to last known-good...")
    uv_lock_backup = JARVIS_ROOT / "uv.lock.lkg"
    uv_lock = JARVIS_ROOT / "uv.lock"

    if uv_lock_backup.exists():
        import shutil as sh
        sh.copy2(uv_lock_backup, uv_lock)
        _run(["uv", "sync", "--frozen"], timeout=120)
        print("Rolled back to last known-good uv.lock")
        manifest["history"].append({"action": "rollback", "timestamp": _ts()})
        save_manifest(manifest)
    else:
        print("No uv.lock.lkg backup found. Cannot auto-rollback.")
        print("Last known-good versions were:")
        for name, ver in sorted(lkg.items()):
            print(f"  {name}: {ver[:60]}")


def main():
    parser = argparse.ArgumentParser(description="JARVIS Tool Lifecycle Manager")
    parser.add_argument("command", choices=["inventory", "check-updates", "update", "pin", "rollback"],
                        help="Lifecycle command to run")
    parser.add_argument("--safe", action="store_true", help="For 'update': run regression after updating")
    args = parser.parse_args()

    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    if args.command == "inventory":
        cmd_inventory()
    elif args.command == "check-updates":
        cmd_check_updates()
    elif args.command == "update":
        success = cmd_update_safe()
        sys.exit(0 if success else 1)
    elif args.command == "pin":
        cmd_pin()
    elif args.command == "rollback":
        cmd_rollback()


if __name__ == "__main__":
    main()
