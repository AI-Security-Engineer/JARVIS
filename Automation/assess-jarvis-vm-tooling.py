#!/usr/bin/env python3
"""
JARVIS: Assess Jarvis VM (Kali) tooling for DAST and security workflows.

SSHs to the Jarvis VM (jarvis-credentials: KALI_SSH_HOST, KALI_SSH_USER) and inventories
installed security tools. Classifies each as CLI (batch-friendly), TUI (terminal UI), or GUI.
Preference for workflows: CLI first, then TUI (works well with Cursor/automation).

Output: JSON inventory + optional Markdown. Use output to drive tool→workflow plan
(Documentation/JARVIS-VM-TOOL-WORKFLOW-PLAN.md).

Usage:
  source Automation/load-credentials.sh   # or have KALI_SSH_* in env
  python3 Automation/assess-jarvis-vm-tooling.py
  python3 Automation/assess-jarvis-vm-tooling.py --output-dir ~/Cursor_Projects/Projects/Jarvis-VM-Assessment
  python3 Automation/assess-jarvis-vm-tooling.py --json-only

When SSH is unavailable (VM down): writes placeholder JSON with error; re-run when VM is up.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.kali_credentials import get_kali_credentials


# Tools we care about: (command_or_alternates, category, typical_interface, batch_notes)
TOOLS_TO_CHECK = [
    # DAST / web app
    ("nuclei", "DAST", "CLI", " -u URL -o out.txt; JSONL with -jsonl"),
    ("zap-baseline.py", "DAST", "CLI", " -t URL -r report.html; headless"),
    ("zap", "DAST", "CLI/GUI", " zap-baseline.py for CLI"),
    ("nikto", "DAST", "CLI", " -h host -o out.txt"),
    ("sqlmap", "DAST", "CLI", " -u URL --batch -o; non-interactive with --batch"),
    ("ffuf", "DAST", "CLI", " -u URL -o out.json; non-interactive"),
    ("gobuster", "DAST", "CLI", " dir -u URL -o out.txt"),
    ("whatweb", "DAST", "CLI", " URL -a 3 -l; output to stdout/file"),
    ("wpscan", "DAST", "CLI", " --url URL --format json -o out.json"),
    # Network / recon
    ("nmap", "RECON", "CLI", " -oA out; -sV -sC typical for service scan"),
    ("masscan", "RECON", "CLI", " -p ports -oJ out.json"),
    # Optional TUI (prefer CLI mode for automation)
    ("httpx", "DAST", "CLI", " -u URL -o out.txt; probe"),
    ("subfinder", "RECON", "CLI", " -d domain -o out.txt"),
    ("naabu", "RECON", "CLI", " -host domain -o out.txt"),
    # Evidence capture
    ("eyewitness", "EVIDENCE", "CLI", " --single URL -d out --no-prompt; use xvfb-run for headless"),
]


def ssh_run(host: str, user: str, command: str, key_path: str = "", timeout: int = 30) -> subprocess.CompletedProcess:
    """Run command on Jarvis VM via SSH."""
    cmd = [
        "ssh",
        "-o", "ConnectTimeout=10",
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "BatchMode=yes",
    ]
    if key_path and Path(key_path).expanduser().exists():
        cmd.extend(["-i", str(Path(key_path).expanduser())])
    cmd.extend([f"{user}@{host}", command])
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def check_tool(creds: dict, name: str, category: str, interface: str, batch_notes: str) -> dict[str, Any]:
    """Check if tool exists on VM and get version if possible."""
    host = creds["host"]
    user = creds["user"]
    key_path = creds.get("key_path") or ""

    # Try 'which name' or 'command -v name'; then try 'name --version' or 'name -v'
    r = ssh_run(host, user, f"which {name} 2>/dev/null || command -v {name} 2>/dev/null", key_path)
    path = (r.stdout or "").strip() if r.returncode == 0 else ""
    # Jarvis VM wrapper: zap-baseline.py at ~/bin (not always in non-interactive PATH)
    if not path and name == "zap-baseline.py":
        r2 = ssh_run(host, user, "[ -x $HOME/bin/zap-baseline.py ] && echo $HOME/bin/zap-baseline.py", key_path)
        path = (r2.stdout or "").strip() if r2.returncode == 0 else ""
    if not path:
        return {
            "tool": name,
            "category": category,
            "interface": interface,
            "batch_notes": batch_notes,
            "installed": False,
            "path": None,
            "version": None,
        }

    # Version: try --version, -v, -V
    ver_r = ssh_run(host, user, f"{path} --version 2>&1 || {path} -v 2>&1 || {path} -V 2>&1 || true", key_path)
    version_line = (ver_r.stdout or ver_r.stderr or "").strip().split("\n")[0][:120]
    return {
        "tool": name,
        "category": category,
        "interface": interface,
        "batch_notes": batch_notes,
        "installed": True,
        "path": path,
        "version": version_line or None,
    }


def run_assessment(creds: dict) -> dict[str, Any]:
    """Run full tool inventory on Jarvis VM."""
    # Fail fast if VM unreachable
    r = ssh_run(creds["host"], creds["user"], "echo OK", creds.get("key_path") or "", timeout=15)
    if r.returncode != 0:
        return {
            "error": f"SSH to {creds['host']} failed: {r.stderr or r.stdout or 'connection failed'}",
            "host": creds["host"],
            "user": creds["user"],
            "tools": [],
            "by_category": {},
        }
    results = []
    for name, category, interface, batch_notes in TOOLS_TO_CHECK:
        results.append(check_tool(creds, name, category, interface, batch_notes))

    installed = [r for r in results if r.get("installed")]
    by_category: dict[str, list] = {}
    for r in results:
        cat = r.get("category", "OTHER")
        by_category.setdefault(cat, []).append(r)

    return {
        "source": "assess-jarvis-vm-tooling",
        "host": creds["host"],
        "user": creds["user"],
        "tools_checked": len(results),
        "tools_installed": len(installed),
        "tools": results,
        "by_category": by_category,
        "preference": "Use CLI tools for Cursor/workflows; TUI tools work in terminal but prefer non-interactive flags.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Assess Jarvis VM (Kali) security tooling via SSH.")
    parser.add_argument("--output-dir", default=None, help="Write inventory.json and inventory.md here (default: stdout only for JSON)")
    parser.add_argument("--json-only", action="store_true", help="Print JSON to stdout only (no file write)")
    args = parser.parse_args()

    creds = get_kali_credentials()
    if not creds:
        out = {
            "error": "Jarvis VM credentials not found. Set KALI_SSH_HOST (and KALI_SSH_USER) in jarvis-credentials/credentials.env",
            "tools": [],
            "by_category": {},
        }
        if args.json_only:
            print(json.dumps(out, indent=2))
            return 1
        if args.output_dir:
            od = Path(args.output_dir).expanduser().resolve()
            od.mkdir(parents=True, exist_ok=True)
            (od / "inventory.json").write_text(json.dumps(out, indent=2))
            print(f"Wrote {od / 'inventory.json'} (no SSH; add credentials and re-run when VM is up).", file=sys.stderr)
        return 1

    # Run inventory (SSH might still fail if VM is down)
    try:
        report = run_assessment(creds)
    except Exception as e:
        report = {
            "error": str(e),
            "host": creds["host"],
            "user": creds["user"],
            "tools": [],
            "by_category": {},
        }

    if args.json_only:
        print(json.dumps(report, indent=2))
        return 0 if "error" not in report else 1

    if args.output_dir:
        od = Path(args.output_dir).expanduser().resolve()
        od.mkdir(parents=True, exist_ok=True)
        (od / "inventory.json").write_text(json.dumps(report, indent=2))
        # If output dir is JARVIS .cursor, also write for capability discovery
        jarvis_cursor = JARVIS_ROOT / ".cursor"
        if od == jarvis_cursor or od.resolve() == jarvis_cursor.resolve():
            (jarvis_cursor / "jarvis-kali-capabilities.json").write_text(json.dumps(report, indent=2))
            print(f"Wrote {jarvis_cursor / 'jarvis-kali-capabilities.json'} (for capability discovery)", file=sys.stderr)
        # Markdown summary
        md = ["# Jarvis VM tool inventory", ""]
        if report.get("error"):
            md.append(f"**Error:** {report['error']}\n")
        else:
            md.append(f"- Host: {report.get('host')} (user: {report.get('user')})")
            md.append(f"- Tools installed: {report.get('tools_installed', 0)} / {report.get('tools_checked', 0)}\n")
            md.append("## By category\n")
            for cat, items in report.get("by_category", {}).items():
                md.append(f"### {cat}\n")
                for t in items:
                    status = "✓" if t.get("installed") else "✗"
                    md.append(f"- {status} **{t.get('tool')}** — {t.get('interface')}")
                    if t.get("path"):
                        md.append(f"  - Path: `{t['path']}`")
                    if t.get("version"):
                        md.append(f"  - Version: `{t['version'][:80]}`")
                    md.append(f"  - Batch: {t.get('batch_notes', '')}")
                    md.append("")
        (od / "inventory.md").write_text("\n".join(md))
        print(f"Wrote {od / 'inventory.json'}, {od / 'inventory.md'}", file=sys.stderr)
    else:
        print(json.dumps(report, indent=2))

    return 0 if "error" not in report else 1


if __name__ == "__main__":
    sys.exit(main())
