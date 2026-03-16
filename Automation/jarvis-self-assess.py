#!/usr/bin/env python3
"""
JARVIS Self-Assessment Module
Scans the JARVIS Framework's own code for vulnerabilities, outdated dependencies,
security issues, and enhancement opportunities.

"Physician, heal thyself."

This module runs the same security tools JARVIS uses on external repos against
its own codebase, then produces an actionable report with auto-fix suggestions.

Usage:
    python3 Automation/jarvis-self-assess.py                    # Full assessment
    python3 Automation/jarvis-self-assess.py --quick            # Deps + secrets only
    python3 Automation/jarvis-self-assess.py --fix-deps         # Auto-update safe deps
    python3 Automation/jarvis-self-assess.py --regression       # Run regression suite after update
    python3 Automation/jarvis-self-assess.py --report-only      # Generate report from cached results
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

JARVIS_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = JARVIS_ROOT / "Shared-Outputs" / "self-assessment"
ARTIFACTS_DIR = REPORT_DIR / "artifacts"
HISTORY_FILE = REPORT_DIR / "assessment-history.jsonl"


def _ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _run(cmd: list[str], timeout: int = 300, capture: bool = True) -> subprocess.CompletedProcess:
    """Run a command with timeout, returning result."""
    try:
        return subprocess.run(
            cmd, capture_output=capture, text=True, timeout=timeout, cwd=str(JARVIS_ROOT)
        )
    except FileNotFoundError:
        return subprocess.CompletedProcess(cmd, returncode=127, stdout="", stderr=f"Tool not found: {cmd[0]}")
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, returncode=124, stdout="", stderr=f"Timeout after {timeout}s")


def _tool_available(name: str) -> bool:
    return shutil.which(name) is not None


# ════════════════════════════════════════════════════════════════
# Assessment Checks
# ════════════════════════════════════════════════════════════════

def check_python_deps() -> dict[str, Any]:
    """Scan Python dependencies for known vulnerabilities."""
    print("  [1/8] Scanning Python dependencies...")
    results = {"tool": "pip-audit/osv", "findings": [], "status": "skipped"}

    uv_lock = JARVIS_ROOT / "uv.lock"
    if not uv_lock.exists():
        results["status"] = "no_lockfile"
        return results

    if _tool_available("osv-scanner"):
        r = _run(["osv-scanner", "--lockfile", f"uv.lock"], timeout=120)
        output_file = ARTIFACTS_DIR / "python-deps-osv.json"
        r2 = _run(["osv-scanner", "--lockfile", "uv.lock", "--format", "json"], timeout=120)
        if r2.stdout:
            output_file.write_text(r2.stdout)
        results["status"] = "completed"
        results["exit_code"] = r.returncode
        if r.returncode != 0:
            for line in r.stdout.splitlines():
                if "GHSA-" in line or "CVE-" in line or "PYSEC-" in line:
                    results["findings"].append(line.strip())

    if _tool_available("grype"):
        sbom_cmd = ["syft", "dir:.", "-o", "cyclonedx-json"]
        if _tool_available("syft"):
            sbom_result = _run(sbom_cmd, timeout=120)
            if sbom_result.stdout:
                sbom_file = ARTIFACTS_DIR / "jarvis-sbom.cdx.json"
                sbom_file.write_text(sbom_result.stdout)
                r = _run(["grype", f"sbom:{sbom_file}", "--only-fixed", "-o", "json"], timeout=120)
            else:
                r = _run(["grype", "dir:jarvis-common", "--only-fixed", "-o", "json"], timeout=120)
        else:
            r = _run(["grype", "dir:jarvis-common", "--only-fixed", "-o", "json"], timeout=120)

        if r.stdout:
            (ARTIFACTS_DIR / "grype-self-scan.json").write_text(r.stdout)
            try:
                data = json.loads(r.stdout)
                matches = data.get("matches", [])
                results["grype_vuln_count"] = len(matches)
                for m in matches[:20]:
                    vuln = m.get("vulnerability", {})
                    pkg = m.get("artifact", {}).get("name", "?")
                    results["findings"].append(
                        f"{vuln.get('id', '?')} ({vuln.get('severity', '?')}) in {pkg}"
                    )
            except json.JSONDecodeError:
                pass

    return results


def check_node_deps() -> dict[str, Any]:
    """Scan Node.js dependencies for known vulnerabilities."""
    print("  [2/8] Scanning Node.js dependencies...")
    results = {"tool": "npm-audit", "findings": [], "status": "skipped"}

    mcp_pkg = JARVIS_ROOT / "jarvis-mcp-server" / "package-lock.json"
    if not mcp_pkg.exists():
        mcp_pkg = JARVIS_ROOT / "jarvis-mcp-server" / "package.json"
        if not mcp_pkg.exists():
            results["status"] = "no_package_json"
            return results

    r = _run(["npm", "audit", "--json"], timeout=60)
    if r.stdout:
        (ARTIFACTS_DIR / "npm-audit-mcp.json").write_text(r.stdout)
        try:
            data = json.loads(r.stdout)
            vulns = data.get("vulnerabilities", {})
            for name, info in vulns.items():
                sev = info.get("severity", "unknown")
                results["findings"].append(f"{name}: {sev}")
        except json.JSONDecodeError:
            pass

    results["status"] = "completed"
    results["exit_code"] = r.returncode
    return results


def check_secrets() -> dict[str, Any]:
    """Scan for accidentally committed secrets."""
    print("  [3/8] Scanning for exposed secrets...")
    results = {"tool": "gitleaks", "findings": [], "status": "skipped"}

    if _tool_available("gitleaks"):
        output = ARTIFACTS_DIR / "gitleaks-self.json"
        r = _run(["gitleaks", "detect", "--source", ".", "--report-format", "json",
                   "--report-path", str(output), "--no-git"], timeout=120)
        results["status"] = "completed"
        results["exit_code"] = r.returncode
        if output.exists():
            try:
                data = json.loads(output.read_text())
                if isinstance(data, list):
                    results["secret_count"] = len(data)
                    for finding in data[:10]:
                        results["findings"].append(
                            f"{finding.get('RuleID', '?')}: {finding.get('File', '?')}:{finding.get('StartLine', '?')}"
                        )
            except json.JSONDecodeError:
                pass
    return results


def check_sast() -> dict[str, Any]:
    """Run SAST (Semgrep) against JARVIS's own Python code."""
    print("  [4/8] Running SAST on framework code...")
    results = {"tool": "semgrep", "findings": [], "status": "skipped"}

    if _tool_available("semgrep"):
        output = ARTIFACTS_DIR / "semgrep-self.json"
        r = _run([
            "semgrep", "scan",
            "--config", "auto",
            "--json", "--output", str(output),
            "--exclude", "node_modules",
            "--exclude", "Archives",
            "--exclude", ".venv",
            "Automation/", "jarvis-common/",
        ], timeout=300)
        results["status"] = "completed"
        results["exit_code"] = r.returncode
        if output.exists():
            try:
                data = json.loads(output.read_text())
                for finding in data.get("results", [])[:20]:
                    sev = finding.get("extra", {}).get("severity", "?")
                    rule = finding.get("check_id", "?").split(".")[-1]
                    path = finding.get("path", "?")
                    line = finding.get("start", {}).get("line", "?")
                    results["findings"].append(f"{sev}: {rule} in {path}:{line}")
            except json.JSONDecodeError:
                pass
    return results


def check_iac() -> dict[str, Any]:
    """Scan Dockerfile and docker-compose for misconfigurations."""
    print("  [5/8] Scanning IaC (Dockerfile, docker-compose)...")
    results = {"tool": "hadolint+checkov", "findings": [], "status": "skipped"}

    dockerfile = JARVIS_ROOT / "Dockerfile"
    if dockerfile.exists() and _tool_available("hadolint"):
        r = _run(["hadolint", "--format", "json", str(dockerfile)], timeout=30)
        if r.stdout:
            (ARTIFACTS_DIR / "hadolint-self.json").write_text(r.stdout)
            try:
                data = json.loads(r.stdout)
                for item in data[:10]:
                    results["findings"].append(
                        f"DL{item.get('code', '?')}: {item.get('message', '?')[:80]}"
                    )
            except json.JSONDecodeError:
                pass
        results["status"] = "completed"

    if _tool_available("checkov"):
        r = _run(["checkov", "-d", ".", "--framework", "dockerfile",
                   "-o", "json", "--quiet"], timeout=120)
        if r.stdout:
            (ARTIFACTS_DIR / "checkov-self.json").write_text(r.stdout)
    return results


def check_dockerfile_best_practices() -> dict[str, Any]:
    """Check Dockerfile for pinned versions and reproducibility."""
    print("  [6/8] Checking Dockerfile version pinning...")
    results = {"tool": "version-pin-check", "findings": [], "status": "completed"}

    dockerfile = JARVIS_ROOT / "Dockerfile"
    if not dockerfile.exists():
        results["status"] = "no_dockerfile"
        return results

    content = dockerfile.read_text()
    lines = content.splitlines()

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("RUN") and "@latest" in stripped:
            results["findings"].append(
                f"Line {i}: Uses @latest (not pinned) — {stripped[:80]}"
            )
        if stripped.startswith("FROM") and ":latest" in stripped:
            results["findings"].append(
                f"Line {i}: FROM uses :latest tag — {stripped}"
            )
        if "curl" in stripped and "| sh" in stripped and "checksum" not in stripped.lower():
            results["findings"].append(
                f"Line {i}: curl-pipe-sh without checksum verification — {stripped[:80]}"
            )
    return results


def check_framework_health() -> dict[str, Any]:
    """Check JARVIS framework internal health: broken imports, missing files, stale configs."""
    print("  [7/8] Checking framework health...")
    results = {"tool": "framework-health", "findings": [], "status": "completed"}

    required_files = [
        "pyproject.toml", "uv.lock", ".cursorrules", "CLAUDE.md",
        "Dockerfile", "docker-compose.yml", ".dockerignore", ".gitignore",
        "jarvis-common/jarvis_common/environment.py",
        "jarvis-common/jarvis_common/node_awareness.py",
        "Automation/capability-discovery.py",
        "Automation/jarvis-tool-bootstrap.py",
    ]
    for f in required_files:
        if not (JARVIS_ROOT / f).exists():
            results["findings"].append(f"MISSING: {f}")

    env_module = JARVIS_ROOT / "jarvis-common" / "jarvis_common" / "environment.py"
    if env_module.exists():
        content = env_module.read_text()
        if "/home/augustine" in content or "/Users/augustine" in content:
            results["findings"].append("HARDCODED PATH in environment.py")

    cursorrules = JARVIS_ROOT / ".cursorrules"
    if cursorrules.exists():
        content = cursorrules.read_text()
        import re
        hardcoded = re.findall(r'/home/[a-z]+/', content)
        unique = set(hardcoded)
        for path in unique:
            results["findings"].append(f"HARDCODED USER PATH in .cursorrules: {path}")

    return results


def check_tool_versions() -> dict[str, Any]:
    """Inventory all installed tools and their versions for regression tracking."""
    print("  [8/8] Building tool inventory...")
    results = {"tool": "version-inventory", "findings": [], "status": "completed", "inventory": {}}

    tools = {
        "python3": ["python3", "--version"],
        "node": ["node", "--version"],
        "npm": ["npm", "--version"],
        "java": ["java", "--version"],
        "mvn": ["mvn", "--version"],
        "gradle": ["gradle", "--version"],
        "go": ["go", "version"],
        "ruby": ["ruby", "--version"],
        "uv": ["uv", "--version"],
        "git": ["git", "--version"],
        "semgrep": ["semgrep", "--version"],
        "trivy": ["trivy", "--version"],
        "grype": ["grype", "version"],
        "syft": ["syft", "version"],
        "gitleaks": ["gitleaks", "version"],
        "hadolint": ["hadolint", "--version"],
        "osv-scanner": ["osv-scanner", "--version"],
        "checkov": ["checkov", "--version"],
        "nuclei": ["nuclei", "-version"],
        "subfinder": ["subfinder", "-version"],
        "nmap": ["nmap", "--version"],
        "mmdc": ["mmdc", "--version"],
    }

    for name, cmd in tools.items():
        if _tool_available(cmd[0]):
            r = _run(cmd, timeout=10)
            version_str = (r.stdout or r.stderr or "").strip().splitlines()[0] if (r.stdout or r.stderr) else "unknown"
            results["inventory"][name] = {"installed": True, "version": version_str}
        else:
            results["inventory"][name] = {"installed": False, "version": None}
            results["findings"].append(f"NOT INSTALLED: {name}")

    (ARTIFACTS_DIR / "tool-inventory.json").write_text(
        json.dumps(results["inventory"], indent=2)
    )
    return results


# ════════════════════════════════════════════════════════════════
# Auto-fix: safe dependency updates
# ════════════════════════════════════════════════════════════════

def auto_fix_deps(dry_run: bool = True) -> dict[str, Any]:
    """Update Python and Node dependencies, respecting version constraints."""
    results = {"actions": [], "status": "completed"}

    if _tool_available("uv"):
        if dry_run:
            r = _run(["uv", "lock", "--upgrade", "--dry-run"], timeout=60)
            results["actions"].append({"tool": "uv", "action": "dry-run upgrade", "output": r.stdout[:500]})
        else:
            r = _run(["uv", "lock", "--upgrade"], timeout=120)
            if r.returncode == 0:
                r2 = _run(["uv", "sync"], timeout=120)
                results["actions"].append({
                    "tool": "uv", "action": "upgraded + synced",
                    "lock_exit": r.returncode, "sync_exit": r2.returncode
                })
            else:
                results["actions"].append({"tool": "uv", "action": "upgrade failed", "stderr": r.stderr[:300]})

    mcp_dir = JARVIS_ROOT / "jarvis-mcp-server"
    if (mcp_dir / "package.json").exists():
        if dry_run:
            r = _run(["npm", "outdated", "--json"], timeout=30)
            results["actions"].append({"tool": "npm", "action": "outdated check", "output": r.stdout[:500]})
        else:
            r = _run(["npm", "update"], timeout=120)
            results["actions"].append({"tool": "npm", "action": "updated", "exit_code": r.returncode})

    return results


# ════════════════════════════════════════════════════════════════
# Regression Testing
# ════════════════════════════════════════════════════════════════

def run_regression_suite() -> dict[str, Any]:
    """Run the JARVIS regression test suite after an update."""
    print("\n=== Running Regression Tests ===")
    results = {"tests": [], "status": "completed"}

    # 1. Environment detection still works
    print("  [reg-1] Environment detection...")
    r = _run(["python3", "-c",
              "from jarvis_common.environment import detect_environment; e=detect_environment(); "
              "assert e.jarvis_root.exists(); assert e.platform.value in ('linux','macos','windows'); "
              "print('PASS: environment detection')"], timeout=15)
    results["tests"].append({"name": "environment_detection", "passed": r.returncode == 0, "output": r.stdout.strip()})

    # 2. Node awareness still works
    print("  [reg-2] Node awareness...")
    r = _run(["python3", "-c",
              "from jarvis_common.node_awareness import get_current_hostname; "
              "h = get_current_hostname(); assert len(h) > 0; "
              "print(f'PASS: node awareness (hostname={h})')"], timeout=15)
    results["tests"].append({"name": "node_awareness", "passed": r.returncode == 0, "output": r.stdout.strip()})

    # 3. MCP server can start (syntax check)
    print("  [reg-3] MCP server syntax...")
    mcp_index = JARVIS_ROOT / "jarvis-mcp-server" / "index.ts"
    if mcp_index.exists() and _tool_available("npx"):
        r = _run(["npx", "tsx", "--eval",
                   f"import('{mcp_index}').then(() => process.exit(0)).catch(() => process.exit(1))"],
                  timeout=15)
        results["tests"].append({"name": "mcp_server_syntax", "passed": r.returncode == 0})
    else:
        results["tests"].append({"name": "mcp_server_syntax", "passed": None, "output": "skipped"})

    # 4. Key automation scripts import cleanly
    print("  [reg-4] Automation script imports...")
    scripts_to_check = [
        "Automation/capability-discovery.py",
        "Automation/jarvis-tool-bootstrap.py",
    ]
    for script in scripts_to_check:
        script_path = JARVIS_ROOT / script
        if script_path.exists():
            r = _run(["python3", "-c", f"import ast; ast.parse(open('{script_path}').read())"], timeout=10)
            results["tests"].append({
                "name": f"syntax_{Path(script).name}",
                "passed": r.returncode == 0,
            })

    # 5. pytest suite (if available)
    print("  [reg-5] pytest suite...")
    tests_dir = JARVIS_ROOT / "tests"
    if tests_dir.is_dir() and _tool_available("pytest"):
        r = _run(["python3", "-m", "pytest", "tests/", "-v", "--tb=short", "-q"], timeout=120)
        results["tests"].append({"name": "pytest_suite", "passed": r.returncode == 0, "output": r.stdout[-500:]})
    else:
        results["tests"].append({"name": "pytest_suite", "passed": None, "output": "skipped — no tests/ dir"})

    passed = sum(1 for t in results["tests"] if t["passed"] is True)
    failed = sum(1 for t in results["tests"] if t["passed"] is False)
    skipped = sum(1 for t in results["tests"] if t["passed"] is None)
    results["summary"] = {"passed": passed, "failed": failed, "skipped": skipped}
    return results


# ════════════════════════════════════════════════════════════════
# Report Generation
# ════════════════════════════════════════════════════════════════

def generate_report(results: dict[str, Any]) -> Path:
    """Generate a markdown self-assessment report."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    report_path = REPORT_DIR / f"self-assessment-{ts}.md"

    total_findings = sum(len(r.get("findings", [])) for r in results.values() if isinstance(r, dict))

    lines = [
        f"# JARVIS Framework Self-Assessment Report",
        f"",
        f"**Date:** {_ts()}",
        f"**JARVIS Root:** {JARVIS_ROOT}",
        f"**Total Findings:** {total_findings}",
        f"",
        f"---",
        f"",
    ]

    section_order = [
        ("python_deps", "Python Dependency Vulnerabilities"),
        ("node_deps", "Node.js Dependency Vulnerabilities"),
        ("secrets", "Secret/Credential Exposure"),
        ("sast", "Static Analysis (SAST)"),
        ("iac", "Infrastructure as Code"),
        ("dockerfile_pins", "Dockerfile Version Pinning"),
        ("framework_health", "Framework Health"),
        ("tool_versions", "Tool Inventory"),
    ]

    for key, title in section_order:
        section = results.get(key, {})
        if not isinstance(section, dict):
            continue
        findings = section.get("findings", [])
        status = section.get("status", "skipped")
        tool = section.get("tool", "unknown")

        emoji = "PASS" if not findings and status == "completed" else "WARN" if findings else "SKIP"
        lines.append(f"## {emoji}: {title}")
        lines.append(f"")
        lines.append(f"**Tool:** {tool} | **Status:** {status} | **Findings:** {len(findings)}")
        lines.append(f"")

        if findings:
            for f in findings:
                lines.append(f"- {f}")
            lines.append(f"")

        inventory = section.get("inventory")
        if inventory:
            lines.append(f"| Tool | Installed | Version |")
            lines.append(f"|------|-----------|---------|")
            for tname, info in sorted(inventory.items()):
                installed = "Yes" if info["installed"] else "**NO**"
                ver = info.get("version", "—") or "—"
                lines.append(f"| {tname} | {installed} | {ver[:60]} |")
            lines.append(f"")

    if "regression" in results:
        reg = results["regression"]
        lines.append(f"## Regression Test Results")
        lines.append(f"")
        summary = reg.get("summary", {})
        lines.append(f"**Passed:** {summary.get('passed', 0)} | "
                      f"**Failed:** {summary.get('failed', 0)} | "
                      f"**Skipped:** {summary.get('skipped', 0)}")
        lines.append(f"")
        for t in reg.get("tests", []):
            status_str = "PASS" if t["passed"] else ("FAIL" if t["passed"] is False else "SKIP")
            lines.append(f"- [{status_str}] {t['name']}")
        lines.append(f"")

    report_path.write_text("\n".join(lines))

    history_entry = {
        "timestamp": _ts(),
        "total_findings": total_findings,
        "sections": {k: len(v.get("findings", [])) for k, v in results.items() if isinstance(v, dict)},
    }
    with open(HISTORY_FILE, "a") as f:
        f.write(json.dumps(history_entry) + "\n")

    return report_path


# ════════════════════════════════════════════════════════════════
# CLI
# ════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="JARVIS Framework Self-Assessment")
    parser.add_argument("--quick", action="store_true", help="Quick scan (deps + secrets only)")
    parser.add_argument("--fix-deps", action="store_true", help="Auto-update safe dependencies")
    parser.add_argument("--fix-deps-dry-run", action="store_true", help="Show what would be updated")
    parser.add_argument("--regression", action="store_true", help="Run regression test suite")
    parser.add_argument("--report-only", action="store_true", help="Generate report from cached artifacts")
    args = parser.parse_args()

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"=== JARVIS Self-Assessment ({_ts()}) ===")
    print(f"JARVIS Root: {JARVIS_ROOT}")
    print(f"Report Dir:  {REPORT_DIR}")
    print()

    results: dict[str, Any] = {}

    if args.fix_deps or args.fix_deps_dry_run:
        print("=== Dependency Update ===")
        results["fix_deps"] = auto_fix_deps(dry_run=args.fix_deps_dry_run)
        if not args.fix_deps_dry_run:
            print("\n=== Post-Update Regression ===")
            results["regression"] = run_regression_suite()
    elif args.regression:
        results["regression"] = run_regression_suite()
    elif not args.report_only:
        print("=== Security Assessment ===")
        results["python_deps"] = check_python_deps()
        results["node_deps"] = check_node_deps()
        results["secrets"] = check_secrets()

        if not args.quick:
            results["sast"] = check_sast()
            results["iac"] = check_iac()
            results["dockerfile_pins"] = check_dockerfile_best_practices()
            results["framework_health"] = check_framework_health()
            results["tool_versions"] = check_tool_versions()

    report_path = generate_report(results)
    print(f"\n=== Report: {report_path} ===")

    total = sum(len(r.get("findings", [])) for r in results.values() if isinstance(r, dict))
    if total > 0:
        print(f"\n⚠ {total} finding(s) detected. Review report for details.")
        return 1
    else:
        print(f"\nAll clear — no findings detected.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
