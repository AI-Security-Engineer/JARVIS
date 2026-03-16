#!/usr/bin/env python3
"""
JARVIS: Audit local tool coverage against Rule 08 mandated tools.

Checks ALL tools mandated by .cursor/rules/08-appsec-pipeline-and-risk-acceptance.md
on THIS host (not remote VM). Reports installed/missing, versions, and Rule 08 compliance.

Designed for Kali Linux hosts where Cursor + JARVIS runs.

Usage:
  python3 Automation/audit_local_tool_coverage.py
  python3 Automation/audit_local_tool_coverage.py --json-output .cursor/tool-inventory-local.json
  python3 Automation/audit_local_tool_coverage.py --markdown-output Documentation/TOOL-COVERAGE-REPORT.md

Output: tool-inventory-local.json with per-tool status, version, and compliance summary.

References:
  .cursor/rules/08-appsec-pipeline-and-risk-acceptance.md (Rule 08)
  .cursor/jarvis-kali-capabilities.json (remote Kali VM inventory - DAST/RECON only)
  Automation/run-security-scan-pipeline.py (current pipeline - uses 4 of 16+ tools)

Author: JARVIS Framework
Date: 2026-02-11
Compliance: NIST CSF 2.0, FFIEC, Rule 08
"""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Ensure common tool locations are on PATH
_home = Path.home()
_extra_paths = [
    str(_home / ".local" / "bin"),  # pipx, pip --user
    str(_home / "bin"),  # manual installs
    "/usr/local/bin",
    "/snap/bin",
    "/opt/homebrew/bin",
]
for p in _extra_paths:
    if p not in os.environ.get("PATH", ""):
        os.environ["PATH"] = p + os.pathsep + os.environ.get("PATH", "")

# Import sudo-aware tool runner if available
try:
    from Automation.tool_runner import find_tool as _tr_find_tool, check_sudo_available

    _HAS_TOOL_RUNNER = True
except ImportError:
    _HAS_TOOL_RUNNER = False


# ── Rule 08 mandated tools ──────────────────────────────────────────────────
# Each entry: (binary_name, category, rule08_requirement, install_hint)
# rule08_requirement: "required" = pipeline fails without it
#                     "recommended" = pipeline degrades gracefully
#                     "optional_dast" = DAST, only when target URL available
RULE_08_TOOLS = [
    # SAST
    ("semgrep", "SAST", "required", "uv tool install semgrep (or pipx/pip install semgrep)"),
    # SCA
    (
        "trivy",
        "SCA",
        "required",
        "curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b ~/bin",
    ),
    (
        "grype",
        "SCA",
        "recommended",
        "curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b ~/bin",
    ),
    (
        "osv-scanner",
        "SCA",
        "required",
        "go install github.com/google/osv-scanner/cmd/osv-scanner@latest"
        "  OR  download from GitHub releases",
    ),
    (
        "dependency-check",
        "SCA",
        "recommended",
        "Download from https://github.com/jeremylong/DependencyCheck/releases",
    ),
    # SBOM
    (
        "syft",
        "SBOM",
        "required",
        "curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh -s -- -b ~/bin",
    ),
    # DAST
    (
        "zap-baseline.py",
        "DAST",
        "optional_dast",
        "apt install zaproxy  OR  download from https://www.zaproxy.org/download/",
    ),
    ("nikto", "DAST", "optional_dast", "apt install nikto"),
    (
        "nuclei",
        "DAST",
        "optional_dast",
        "go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest  OR  apt install nuclei",
    ),
    # Container
    (
        "hadolint",
        "Container",
        "recommended",
        "wget -O ~/bin/hadolint https://github.com/hadolint/hadolint/releases/latest/download/"
        "hadolint-Linux-x86_64 && chmod +x ~/bin/hadolint",
    ),
    (
        "docker",
        "Container",
        "recommended",
        "apt install docker.io  OR  https://docs.docker.com/engine/install/",
    ),
    # Secrets
    (
        "gitleaks",
        "Secrets",
        "recommended",
        "go install github.com/gitleaks/gitleaks/v8@latest"
        "  OR  apt install gitleaks  OR  GitHub releases",
    ),
    (
        "trufflehog",
        "Secrets",
        "recommended",
        "curl -sSfL https://raw.githubusercontent.com/trufflesecurity/trufflehog/main/scripts/install.sh "
        "| sh -s -- -b ~/bin",
    ),
    # IaC
    ("checkov", "IaC", "recommended", "uv tool install checkov (or pipx/pip install checkov)"),
    (
        "tfsec",
        "IaC",
        "recommended",
        "go install github.com/aquasecurity/tfsec/cmd/tfsec@latest  OR  https://github.com/aquasecurity/tfsec/releases",
    ),
    # Posture (GitHub API — not a binary, just check token availability)
    # Handled separately below
    # Version Map (OSV API — not a binary, check osv-scanner which provides the API client)
    # Handled separately below
    # Supplementary Kali DAST/RECON (not Rule 08 mandated, but available on Kali)
    ("sqlmap", "DAST_supplementary", "optional_dast", "apt install sqlmap"),
    ("ffuf", "DAST_supplementary", "optional_dast", "apt install ffuf"),
    ("gobuster", "DAST_supplementary", "optional_dast", "apt install gobuster"),
    ("whatweb", "DAST_supplementary", "optional_dast", "apt install whatweb"),
    ("wpscan", "DAST_supplementary", "optional_dast", "apt install wpscan"),
    ("httpx", "DAST_supplementary", "optional_dast", "apt install httpx-toolkit"),
    ("nmap", "RECON", "optional_dast", "apt install nmap"),
    ("masscan", "RECON", "optional_dast", "apt install masscan"),
]


def get_tool_version(binary_path: str, name: str) -> str:
    """Try to get tool version. Returns version string or 'unknown'."""
    version_flags = ["--version", "-V", "-v", "version"]
    for flag in version_flags:
        try:
            r = subprocess.run(
                [binary_path, flag],
                capture_output=True,
                text=True,
                timeout=15,
            )
            output = (r.stdout + r.stderr).strip()
            if output and len(output) < 500:
                # Take first meaningful line
                for line in output.splitlines():
                    line = line.strip()
                    if line and len(line) > 3:
                        return line[:200]
        except (subprocess.TimeoutExpired, OSError, PermissionError):
            continue
    return "unknown"


def _load_jarvis_credentials() -> dict[str, str]:
    """Load credentials from jarvis-credentials/credentials.env (JARVIS Framework pattern).

    Reads the single source of truth for all JARVIS credentials.
    Falls back gracefully if the file is not found.
    """
    creds: dict[str, str] = {}
    for root in [JARVIS_ROOT, Path.home() / "Cursor_Projects" / "JARVIS"]:
        creds_file = root / "jarvis-credentials" / "credentials.env"
        if not creds_file.exists():
            continue
        try:
            for line in creds_file.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip("'\"").strip()
                if v:
                    creds[k] = v
        except OSError:
            continue
        break
    return creds


def check_github_posture() -> dict[str, Any]:
    """Check GitHub API access (posture tool per Rule 08).

    Reads from jarvis-credentials/credentials.env first (JARVIS Framework pattern),
    then falls back to environment variables.
    """
    creds = _load_jarvis_credentials()
    token = (
        creds.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or creds.get("GITHUB_WORK_TOKEN")
        or creds.get("GITHUB_TOKEN")
        or creds.get("GITHUB_PERSONAL_ACCESS_TOKEN")
        or os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )
    return {
        "tool": "github-api",
        "category": "Posture",
        "rule08_requirement": "required",
        "installed": token is not None,
        "path": "jarvis-credentials/credentials.env",
        "version": "token present (credentials.env)"
        if token
        else "NO TOKEN - check jarvis-credentials/credentials.env",
        "install_hint": "Verify jarvis-credentials/credentials.env has GITHUB_ENTERPRISE_ADMIN_TOKEN",
        "notes": "Read from jarvis-credentials/credentials.env (JARVIS single source of truth)",
    }


def check_osv_api() -> dict[str, Any]:
    """Check OSV API availability (Version Map tool per Rule 08).

    The OSV API is accessed via osv-scanner or direct HTTP to api.osv.dev.
    We check both osv-scanner binary and basic API reachability.
    """
    osv_bin = shutil.which("osv-scanner")
    # Also check if we can reach the OSV API (lightweight check)
    api_reachable = False
    try:
        import urllib.request

        req = urllib.request.Request(
            "https://api.osv.dev/v1",
            method="GET",
        )
        req.add_header("User-Agent", "jarvis-audit/1.0")
        resp = urllib.request.urlopen(req, timeout=5)
        api_reachable = resp.status < 500
    except Exception:
        pass

    installed = osv_bin is not None or api_reachable
    details = []
    if osv_bin:
        details.append("osv-scanner binary present")
    if api_reachable:
        details.append("api.osv.dev reachable")

    return {
        "tool": "osv-api",
        "category": "VersionMap",
        "rule08_requirement": "required",
        "installed": installed,
        "path": osv_bin or "https://api.osv.dev/v1",
        "version": "; ".join(details) if details else "NOT AVAILABLE",
        "install_hint": "Install osv-scanner OR ensure network access to api.osv.dev",
        "notes": "Framework-level CVE cross-check via Google OSV database",
    }


def check_cursor_subagent(tool_name: str) -> bool:
    """Check if a Cursor subagent exists for this tool."""
    agents_dir = JARVIS_ROOT / ".cursor" / "agents"
    # Map tool names to agent file names
    agent_map = {
        "semgrep": "tool-semgrep.md",
        "trivy": "tool-trivy.md",
        "grype": "tool-grype.md",
        "osv-scanner": "tool-osv-scanner.md",
        "syft": "tool-syft.md",
        "gitleaks": "tool-gitleaks.md",
        "checkov": "tool-checkov.md",
        "tfsec": "tool-tfsec.md",
        "nuclei": "tool-nuclei.md",
        "zap-baseline.py": "tool-owasp-zap.md",
        "dependency-check": "tool-dependency-check.md",
        "hadolint": None,  # No subagent
        "trufflehog": None,
        "docker": None,
    }
    agent_file = agent_map.get(tool_name)
    if agent_file:
        return (agents_dir / agent_file).exists()
    return False


def check_pipeline_usage(tool_name: str) -> bool:
    """Check if tool is currently used in run-security-scan-pipeline.py."""
    pipeline_tools = {"semgrep", "trivy", "osv-scanner", "syft"}
    return tool_name in pipeline_tools


def audit_tools() -> dict[str, Any]:
    """Audit all Rule 08 tools on this host (sudo-aware)."""
    results = []
    for name, category, requirement, install_hint in RULE_08_TOOLS:
        needs_sudo = False
        if _HAS_TOOL_RUNNER:
            info = _tr_find_tool(name)
            binary_path = info.get("path")
            installed = info.get("installed", False)
            version = info.get("version")
            needs_sudo = info.get("needs_sudo", False)
        else:
            binary_path = shutil.which(name)
            installed = binary_path is not None
            version = get_tool_version(binary_path, name) if installed else None

        results.append(
            {
                "tool": name,
                "category": category,
                "rule08_requirement": requirement,
                "installed": installed,
                "path": binary_path,
                "version": version,
                "needs_sudo": needs_sudo,
                "install_hint": install_hint if not installed else None,
                "has_cursor_subagent": check_cursor_subagent(name),
                "used_in_pipeline": check_pipeline_usage(name),
            }
        )

    # Add GitHub API posture check
    results.append(check_github_posture())

    # Add OSV API version map check (Rule 08: Version Map)
    results.append(check_osv_api())

    return results


def build_inventory(tool_results: list[dict]) -> dict[str, Any]:
    """Build full inventory with summary and compliance metrics."""
    [t for t in tool_results if t["rule08_requirement"] in ("required", "recommended")]
    rule08_required = [t for t in tool_results if t["rule08_requirement"] == "required"]
    rule08_recommended = [t for t in tool_results if t["rule08_requirement"] == "recommended"]

    installed_required = [t for t in rule08_required if t["installed"]]
    installed_recommended = [t for t in rule08_recommended if t["installed"]]

    tools_with_subagent = [t for t in tool_results if t.get("has_cursor_subagent")]
    tools_in_pipeline = [t for t in tool_results if t.get("used_in_pipeline")]
    tools_needing_sudo = [t for t in tool_results if t.get("needs_sudo")]

    # Sudo environment info
    sudo_info = (
        check_sudo_available()
        if _HAS_TOOL_RUNNER
        else {
            "sudo_available": shutil.which("sudo") is not None,
            "passwordless_sudo": False,
            "sudo_mode": "unknown",
        }
    )

    # Categorize gaps
    gaps = []
    for t in tool_results:
        if not t["installed"] and t["rule08_requirement"] in ("required", "recommended"):
            gaps.append(
                {
                    "tool": t["tool"],
                    "category": t["category"],
                    "requirement": t["rule08_requirement"],
                    "install_hint": t.get("install_hint"),
                    "impact": _gap_impact(t),
                }
            )

    # Tools installed but NOT in pipeline
    installed_not_in_pipeline = [
        t
        for t in tool_results
        if t["installed"]
        and not t.get("used_in_pipeline")
        and t["category"] not in ("DAST_supplementary", "RECON", "Posture")
    ]

    # Correlation coverage
    sca_tools_installed = [t for t in tool_results if t["category"] == "SCA" and t["installed"]]
    secret_tools_installed = [
        t for t in tool_results if t["category"] == "Secrets" and t["installed"]
    ]
    iac_tools_installed = [t for t in tool_results if t["category"] == "IaC" and t["installed"]]

    inventory = {
        "audit_metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hostname": platform.node(),
            "os": f"{platform.system()} {platform.release()}",
            "jarvis_root": str(JARVIS_ROOT),
            "audit_script": "Automation/audit_local_tool_coverage.py",
            "rule08_path": ".cursor/rules/08-appsec-pipeline-and-risk-acceptance.md",
        },
        "summary": {
            "total_tools_checked": len(tool_results),
            "total_installed": sum(1 for t in tool_results if t["installed"]),
            "rule08_required_count": len(rule08_required),
            "rule08_required_installed": len(installed_required),
            "rule08_recommended_count": len(rule08_recommended),
            "rule08_recommended_installed": len(installed_recommended),
            "rule08_compliance_pct": round(
                len(installed_required) / max(len(rule08_required), 1) * 100, 1
            ),
            "tools_in_pipeline": len(tools_in_pipeline),
            "tools_with_subagent": len(tools_with_subagent),
            "installed_not_in_pipeline": len(installed_not_in_pipeline),
            "tools_needing_sudo": len(tools_needing_sudo),
        },
        "sudo_environment": sudo_info,
        "correlation_readiness": {
            "sca_tools": len(sca_tools_installed),
            "sca_correlation_possible": len(sca_tools_installed) >= 2,
            "sca_full_correlation": len(sca_tools_installed) >= 3,
            "secret_tools": len(secret_tools_installed),
            "secret_correlation_possible": len(secret_tools_installed) >= 2,
            "iac_tools": len(iac_tools_installed),
            "iac_correlation_possible": len(iac_tools_installed) >= 2,
        },
        "tools": tool_results,
        "gaps": gaps,
        "installed_not_in_pipeline": [
            {
                "tool": t["tool"],
                "category": t["category"],
                "has_subagent": t.get("has_cursor_subagent", False),
            }
            for t in installed_not_in_pipeline
        ],
    }
    return inventory


def _gap_impact(tool: dict) -> str:
    """Describe the impact of a missing tool."""
    impacts = {
        "semgrep": "No SAST scanning; static code analysis disabled",
        "trivy": "No primary SCA, secrets, or misconfiguration scanning",
        "osv-scanner": "No SCA cross-validation with OSV database",
        "grype": "SCA correlation limited to 2 tools (Trivy + OSV); Rule 08 requires 3",
        "syft": "No dedicated SBOM generation; Trivy CycloneDX fallback only",
        "gitleaks": "No dedicated secret scanning; Trivy secret scanner only (less coverage)",
        "trufflehog": "No multi-source secret detection; reduces secrets correlation",
        "checkov": "No IaC policy scanning; Terraform/CloudFormation/Kubernetes gaps",
        "tfsec": "No Terraform-specific security scanning",
        "hadolint": "No Dockerfile linting; container security gaps",
        "docker": "No container image scanning via Docker Scout",
        "dependency-check": "No OWASP Dependency-Check SCA; reduces SCA correlation",
        "zap-baseline.py": "No OWASP ZAP DAST scanning",
        "nikto": "No web server configuration scanning",
        "nuclei": "No template-based vulnerability scanning",
    }
    return impacts.get(tool["tool"], f"Reduced {tool['category']} coverage")


def format_markdown(inventory: dict) -> str:
    """Format inventory as Markdown report."""
    s = inventory["summary"]
    cr = inventory["correlation_readiness"]
    lines = [
        "# JARVIS Local Tool Coverage Report",
        "",
        f"**Date:** {inventory['audit_metadata']['timestamp']}",
        f"**Host:** {inventory['audit_metadata']['hostname']}",
        f"**OS:** {inventory['audit_metadata']['os']}",
        "",
        "## Summary",
        "",
        f"- **Tools checked:** {s['total_tools_checked']}",
        f"- **Tools installed:** {s['total_installed']}",
        f"- **Rule 08 required:** {s['rule08_required_installed']}/{s['rule08_required_count']}",
        f"- **Rule 08 recommended:** {s['rule08_recommended_installed']}/{s['rule08_recommended_count']}",
        f"- **Rule 08 compliance:** {s['rule08_compliance_pct']}%",
        f"- **Tools in pipeline:** {s['tools_in_pipeline']} (of {s['total_installed']} installed)",
        f"- **Installed but NOT in pipeline:** {s['installed_not_in_pipeline']}",
        "",
        "## Correlation Readiness",
        "",
        f"- **SCA tools:** {cr['sca_tools']} installed (need 2 for correlation, 3 for full Rule 08 compliance)",
        f"  - Correlation possible: {'YES' if cr['sca_correlation_possible'] else 'NO'}",
        f"  - Full correlation (3 tools): {'YES' if cr['sca_full_correlation'] else 'NO'}",
        f"- **Secret scanning tools:** {cr['secret_tools']} installed (need 2 for correlation)",
        f"  - Correlation possible: {'YES' if cr['secret_correlation_possible'] else 'NO'}",
        f"- **IaC tools:** {cr['iac_tools']} installed (need 2 for correlation)",
        f"  - Correlation possible: {'YES' if cr['iac_correlation_possible'] else 'NO'}",
        "",
        "## Tool Inventory",
        "",
        "| Tool | Category | Req | Installed | Sudo | In Pipeline | Subagent | Version |",
        "|------|----------|-----|-----------|------|-------------|----------|---------|",
    ]
    for t in inventory["tools"]:
        req = t["rule08_requirement"][:3].upper()
        inst = "YES" if t["installed"] else "**NO**"
        sudo = "YES" if t.get("needs_sudo") else "-"
        pipe = "YES" if t.get("used_in_pipeline") else "-"
        agent = "YES" if t.get("has_cursor_subagent") else "-"
        ver = (t.get("version") or "-")[:60]
        lines.append(
            f"| {t['tool']} | {t['category']} | {req} | {inst} | {sudo} | {pipe} | {agent} | {ver} |"
        )

    if inventory["gaps"]:
        lines.extend(
            [
                "",
                "## Gaps (Missing Rule 08 Tools)",
                "",
                "| Tool | Category | Requirement | Impact | Install |",
                "|------|----------|-------------|--------|---------|",
            ]
        )
        for g in inventory["gaps"]:
            lines.append(
                f"| {g['tool']} | {g['category']} | {g['requirement']} | {g['impact']} | `{g['install_hint']}` |"
            )

    if inventory["installed_not_in_pipeline"]:
        lines.extend(
            [
                "",
                "## Installed But Not In Pipeline",
                "",
                "These tools are installed but `run-security-scan-pipeline.py` does not invoke them:",
                "",
            ]
        )
        for t in inventory["installed_not_in_pipeline"]:
            agent_note = " (has Cursor subagent)" if t["has_subagent"] else ""
            lines.append(f"- **{t['tool']}** ({t['category']}){agent_note}")

    lines.extend(
        [
            "",
            f"*Generated by audit_local_tool_coverage.py on {inventory['audit_metadata']['timestamp']}*",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Audit local tool coverage against Rule 08")
    parser.add_argument(
        "--json-output",
        default=".cursor/tool-inventory-local.json",
        help="Path for JSON output (default: .cursor/tool-inventory-local.json)",
    )
    parser.add_argument(
        "--markdown-output", default=None, help="Path for Markdown report (optional)"
    )
    parser.add_argument("--quiet", action="store_true", help="Suppress console output")
    args = parser.parse_args()

    if not args.quiet:
        print("=" * 72)
        print("JARVIS Local Tool Coverage Audit (Rule 08 Compliance)")
        print("=" * 72)

    # Audit tools
    tool_results = audit_tools()
    inventory = build_inventory(tool_results)

    # Console output
    if not args.quiet:
        s = inventory["summary"]
        cr = inventory["correlation_readiness"]
        print(f"\nTools checked: {s['total_tools_checked']}")
        print(f"Tools installed: {s['total_installed']}")
        print(f"Rule 08 required: {s['rule08_required_installed']}/{s['rule08_required_count']}")
        print(
            f"Rule 08 recommended: {s['rule08_recommended_installed']}/{s['rule08_recommended_count']}"
        )
        print(f"Rule 08 compliance: {s['rule08_compliance_pct']}%")
        print(
            f"In pipeline: {s['tools_in_pipeline']} | Installed but NOT in pipeline: {s['installed_not_in_pipeline']}"
        )
        print(
            f"\nCorrelation: SCA={cr['sca_tools']} tools, "
            f"Secrets={cr['secret_tools']} tools, IaC={cr['iac_tools']} tools"
        )

        if inventory["gaps"]:
            print(f"\nGAPS ({len(inventory['gaps'])} missing Rule 08 tools):")
            for g in inventory["gaps"]:
                print(f"  - {g['tool']} ({g['category']}, {g['requirement']}): {g['impact']}")
                print(f"    Install: {g['install_hint']}")

        if inventory["installed_not_in_pipeline"]:
            print(
                f"\nInstalled but NOT in pipeline ({len(inventory['installed_not_in_pipeline'])}):"
            )
            for t in inventory["installed_not_in_pipeline"]:
                print(f"  - {t['tool']} ({t['category']})")

    # Write JSON
    json_path = Path(args.json_output)
    if not json_path.is_absolute():
        json_path = JARVIS_ROOT / json_path
    json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(json_path, "w") as f:
        json.dump(inventory, f, indent=2, default=str)
    if not args.quiet:
        print(f"\nJSON: {json_path}")

    # Write Markdown
    if args.markdown_output:
        md_path = Path(args.markdown_output)
        if not md_path.is_absolute():
            md_path = JARVIS_ROOT / md_path
        md_path.parent.mkdir(parents=True, exist_ok=True)
        with open(md_path, "w") as f:
            f.write(format_markdown(inventory))
        if not args.quiet:
            print(f"Markdown: {md_path}")

    # Exit code: non-zero if any required tool missing
    missing_required = [g for g in inventory["gaps"] if g["requirement"] == "required"]
    if missing_required:
        if not args.quiet:
            print(
                f"\nWARNING: {len(missing_required)} REQUIRED tools missing. Pipeline will not have full coverage."
            )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
