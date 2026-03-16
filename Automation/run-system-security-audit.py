#!/usr/bin/env python3
"""
JARVIS System Security Audit — NIST CSF 2.0 GRC-aligned report generator.

Runs the system audit (Automation/run-system-security-audit.sh) or parses an existing
audit output directory to produce a NIST CSF 2.0–mapped report.

Tools aligned with NIST CSF 2.0:
  - Lynis: host hardening (IDENTIFY, PROTECT, DETECT)
  - rkhunter: rootkit detection (DETECT)
  - chkrootkit: rootkit detection (DETECT)

Usage:
  python3 Automation/run-system-security-audit.py
  python3 Automation/run-system-security-audit.py --audit-dir Shared-Outputs/system-security-audit/20260131-120000
  python3 Automation/run-system-security-audit.py --run-audit --quick
  python3 Automation/run-system-security-audit.py --project-name My-System-Assessment --run-audit

Outputs:
  With --project-name P: ~/Cursor_Projects/Projects/P/
  Otherwise: <audit-dir>/system-security-report.json, system-security-report.md
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
AUDIT_SCRIPT = JARVIS_ROOT / "Automation" / "run-system-security-audit.sh"
SHARED_AUDIT = JARVIS_ROOT / "Shared-Outputs" / "system-security-audit"
PROJECTS_ROOT = Path.home() / "Cursor_Projects" / "Projects"

# NIST CSF 2.0 mapping for Lynis suggestions/warnings
NIST_CSF_2_CATEGORIES = {
    "GV": "GOVERN",
    "ID": "IDENTIFY",
    "PR": "PROTECT",
    "DE": "DETECT",
    "RS": "RESPOND",
    "RC": "RECOVER",
}


def parse_lynis_report(report_path: Path) -> dict[str, Any]:
    """Parse Lynis report .dat (key=value) into a dict and extract NIST-relevant sections."""
    data: dict[str, Any] = {
        "lynis_version": "",
        "hardening_index": 0,
        "warnings": [],
        "suggestions": [],
        "by_nist": {"IDENTIFY": [], "PROTECT": [], "DETECT": [], "RESPOND": [], "RECOVER": [], "GOVERN": []},
    }
    if not report_path.exists():
        return data

    raw: dict[str, str] = {}
    with open(report_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if "=" in line:
                k, _, v = line.partition("=")
                raw[k.strip()] = v.strip()

    data["lynis_version"] = raw.get("lynis_version", "")
    try:
        data["hardening_index"] = int(raw.get("hardening_index", 0))
    except ValueError:
        data["hardening_index"] = 0

    # Lynis report sections: suggestions[], warnings[]
    for key, val in raw.items():
        if key.startswith("suggestion["):
            data["suggestions"].append(val)
        elif key.startswith("warning["):
            data["warnings"].append(val)

    # Map common Lynis themes to NIST CSF 2.0
    for s in data["suggestions"] + data["warnings"]:
        s_lower = s.lower()
        if "kernel" in s_lower or "boot" in s_lower or "package" in s_lower or "inventory" in s_lower:
            data["by_nist"]["IDENTIFY"].append(s)
        elif "ssh" in s_lower or "sudo" in s_lower or "permission" in s_lower or "auth" in s_lower or "firewall" in s_lower or "password" in s_lower:
            data["by_nist"]["PROTECT"].append(s)
        elif "log" in s_lower or "audit" in s_lower or "monitor" in s_lower:
            data["by_nist"]["DETECT"].append(s)
        elif "backup" in s_lower or "recovery" in s_lower:
            data["by_nist"]["RECOVER"].append(s)
        elif "policy" in s_lower or "compliance" in s_lower:
            data["by_nist"]["GOVERN"].append(s)
        else:
            data["by_nist"]["PROTECT"].append(s)

    return data


def build_report(audit_dir: Path) -> dict[str, Any]:
    """Build NIST CSF 2.0–mapped system security report from audit dir."""
    lynis_report = audit_dir / "lynis-report.dat"
    lynis_data = parse_lynis_report(lynis_report)

    report = {
        "workflow": "system-security-audit",
        "nist_csf_2_alignment": ["IDENTIFY", "PROTECT", "DETECT"],
        "audit_dir": str(audit_dir),
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "tools": {
            "lynis": {
                "report_present": lynis_report.exists(),
                "hardening_index": lynis_data["hardening_index"],
                "lynis_version": lynis_data["lynis_version"],
                "warnings_count": len(lynis_data["warnings"]),
                "suggestions_count": len(lynis_data["suggestions"]),
            },
            "rkhunter": {"log_present": (audit_dir / "rkhunter.log").exists()},
            "chkrootkit": {"log_present": (audit_dir / "chkrootkit.log").exists()},
        },
        "findings": {
            "warnings": lynis_data["warnings"],
            "suggestions": lynis_data["suggestions"],
            "by_nist_function": lynis_data["by_nist"],
        },
        "summary": {
            "hardening_index": lynis_data["hardening_index"],
            "total_warnings": len(lynis_data["warnings"]),
            "total_suggestions": len(lynis_data["suggestions"]),
        },
    }
    return report


def write_md_report(report: dict[str, Any], md_path: Path) -> None:
    """Write human-readable Markdown report."""
    lines = [
        "# System Security Audit — NIST CSF 2.0",
        "",
        f"**Generated:** {report.get('generated_at', '')}",
        f"**Audit directory:** `{report.get('audit_dir', '')}`",
        "",
        "## Summary",
        "",
        f"- **Lynis hardening index:** {report.get('summary', {}).get('hardening_index', 0)}",
        f"- **Warnings:** {report.get('summary', {}).get('total_warnings', 0)}",
        f"- **Suggestions:** {report.get('summary', {}).get('total_suggestions', 0)}",
        "",
        "## NIST CSF 2.0 alignment",
        "",
        "| Function | Findings |",
        "|----------|----------|",
    ]
    by_nist = report.get("findings", {}).get("by_nist_function", {})
    for func in ["GOVERN", "IDENTIFY", "PROTECT", "DETECT", "RESPOND", "RECOVER"]:
        items = by_nist.get(func, [])
        lines.append(f"| {func} | {len(items)} |")
    lines.extend([
        "",
        "## Warnings (Lynis)",
        "",
    ])
    for w in report.get("findings", {}).get("warnings", [])[:50]:
        lines.append(f"- {w}")
    if len(report.get("findings", {}).get("warnings", [])) > 50:
        lines.append(f"- ... and {len(report['findings']['warnings']) - 50} more")
    lines.extend([
        "",
        "## Suggestions by NIST function",
        "",
    ])
    for func in ["IDENTIFY", "PROTECT", "DETECT", "RECOVER", "GOVERN"]:
        items = by_nist.get(func, [])
        if items:
            lines.append(f"### {func}")
            lines.append("")
            for s in items[:20]:
                lines.append(f"- {s}")
            if len(items) > 20:
                lines.append(f"- ... and {len(items) - 20} more")
            lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="JARVIS System Security Audit — NIST CSF 2.0 report from Lynis (and optional rkhunter/chkrootkit)."
    )
    parser.add_argument("--audit-dir", metavar="DIR", help="Existing audit output directory to parse")
    parser.add_argument("--run-audit", action="store_true", help="Run Automation/run-system-security-audit.sh first")
    parser.add_argument("--quick", action="store_true", help="Pass --quick to Lynis (faster, fewer checks)")
    parser.add_argument("--no-rkhunter", action="store_true", help="Skip rkhunter when running audit")
    parser.add_argument("--project-name", metavar="NAME", help="Assessment project name; outputs to ~/Cursor_Projects/Projects/<NAME>/")
    args = parser.parse_args()

    audit_dir: Optional[Path] = None
    if args.run_audit:
        cmd = [str(AUDIT_SCRIPT)]
        if args.quick:
            cmd.append("--quick")
        if args.no_rkhunter:
            cmd.append("--no-rkhunter")
        if args.project_name:
            out = PROJECTS_ROOT / args.project_name.strip() / "system-security-audit"
            out.mkdir(parents=True, exist_ok=True)
            cmd.extend(["--output-dir", str(out)])
        r = subprocess.run(cmd, cwd=str(JARVIS_ROOT), timeout=1800)
        if r.returncode != 0:
            print("Audit script finished with non-zero exit; continuing to generate report from output.", file=sys.stderr)
        # Audit output dir: when --project-name we passed --output-dir (no timestamp subdir)
        if args.project_name:
            audit_dir = PROJECTS_ROOT / args.project_name.strip() / "system-security-audit"
        else:
            subdirs = sorted(SHARED_AUDIT.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True) if SHARED_AUDIT.exists() else []
            audit_dir = subdirs[0] if subdirs and subdirs[0].is_dir() else (SHARED_AUDIT / datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S"))
    elif args.audit_dir:
        audit_dir = Path(args.audit_dir).expanduser().resolve()
        if not audit_dir.is_dir():
            print(f"Error: Not a directory: {audit_dir}", file=sys.stderr)
            return 1
    else:
        # Default: use latest under Shared-Outputs/system-security-audit
        if not SHARED_AUDIT.exists():
            print("Error: No audit dir. Use --audit-dir DIR or --run-audit", file=sys.stderr)
            return 1
        subdirs = sorted(SHARED_AUDIT.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
        if not subdirs or not subdirs[0].is_dir():
            print("Error: No audit run found. Use --run-audit", file=sys.stderr)
            return 1
        audit_dir = subdirs[0]

    report = build_report(audit_dir)
    out_dir = (PROJECTS_ROOT / args.project_name.strip()) if args.project_name else audit_dir
    if args.project_name:
        out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "system-security-report.json"
    md_path = out_dir / "system-security-report.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    write_md_report(report, md_path)
    print(f"Report JSON: {json_path}")
    print(f"Report MD:   {md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
