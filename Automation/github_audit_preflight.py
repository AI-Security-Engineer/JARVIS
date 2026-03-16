#!/usr/bin/env python3
"""
GitHub Audit Preflight Checks

Validates prerequisites before automated GitHub audits run.
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime, UTC
from pathlib import Path
from typing import Dict, Any, List


JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

REQUIRED_TOOLS = ["semgrep", "trivy", "osv-scanner", "syft"]
RECOMMENDED_TOOLS = ["grype", "gitleaks", "checkov", "hadolint"]
LOG_DIRS = [
    JARVIS_ROOT / "Shared-Outputs" / "logs" / "operations",
    JARVIS_ROOT / "Shared-Outputs" / "logs" / "errors",
    JARVIS_ROOT / "Shared-Outputs" / "logs" / "audit",
]


def _check_env() -> Dict[str, Any]:
    token = (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )
    atlassian_ready = all(
        os.environ.get(k) for k in ("ATLASSIAN_API_TOKEN", "ATLASSIAN_EMAIL", "ATLASSIAN_BASE_URL")
    )
    return {
        "name": "credentials",
        "required": True,
        "passed": bool(token),
        "details": {
            "github_token_present": bool(token),
            "atlassian_publish_ready": atlassian_ready,
        },
    }


def _check_dependencies() -> Dict[str, Any]:
    # Use sudo-aware detection if tool_runner is available
    try:
        from Automation.tool_runner import find_tool

        missing = [t for t in REQUIRED_TOOLS if not find_tool(t)["installed"]]
    except ImportError:
        missing = [tool for tool in REQUIRED_TOOLS if not shutil.which(tool)]
    return {
        "name": "tool_dependencies",
        "required": True,
        "passed": len(missing) == 0,
        "details": {"required_tools": REQUIRED_TOOLS, "missing": missing},
    }


def _check_recommended_tools() -> Dict[str, Any]:
    """Check recommended (non-blocking) tools for extended coverage."""
    try:
        from Automation.tool_runner import find_tool

        results = {t: find_tool(t) for t in RECOMMENDED_TOOLS}
        missing = [t for t, info in results.items() if not info["installed"]]
        sudo_needed = [t for t, info in results.items() if info.get("needs_sudo")]
    except ImportError:
        missing = [t for t in RECOMMENDED_TOOLS if not shutil.which(t)]
        sudo_needed = []
    return {
        "name": "recommended_tools",
        "required": False,
        "passed": len(missing) == 0,
        "details": {
            "recommended_tools": RECOMMENDED_TOOLS,
            "missing": missing,
            "needs_sudo": sudo_needed,
            "note": "Not required but enables extended scanning and correlation",
        },
    }


def _check_sudo() -> Dict[str, Any]:
    """Check sudo availability for tools that need elevated privileges."""
    try:
        from Automation.tool_runner import check_sudo_available

        info = check_sudo_available()
        return {
            "name": "sudo_environment",
            "required": False,
            "passed": info.get("sudo_available", False),
            "details": info,
        }
    except ImportError:
        has_sudo = shutil.which("sudo") is not None
        return {
            "name": "sudo_environment",
            "required": False,
            "passed": has_sudo,
            "details": {
                "sudo_available": has_sudo,
                "sudo_mode": os.environ.get("JARVIS_SUDO_MODE", "auto"),
                "note": "tool_runner not available for detailed sudo check",
            },
        }


def _check_ecr_db() -> Dict[str, Any]:
    ecr_path = JARVIS_ROOT / "data" / "ecr.db"
    ecr_path.parent.mkdir(parents=True, exist_ok=True)
    writable = os.access(str(ecr_path.parent), os.W_OK)
    return {
        "name": "ecr_database",
        "required": True,
        "passed": ecr_path.exists() and writable,
        "details": {
            "path": str(ecr_path),
            "exists": ecr_path.exists(),
            "parent_writable": writable,
        },
    }


def _check_schema() -> Dict[str, Any]:
    schema = JARVIS_ROOT / "schemas" / "github_audit_evidence.schema.json"
    return {
        "name": "schema_file",
        "required": True,
        "passed": schema.exists(),
        "details": {"path": str(schema), "exists": schema.exists()},
    }


def _check_logs() -> Dict[str, Any]:
    created: List[str] = []
    writable = True
    for d in LOG_DIRS:
        d.mkdir(parents=True, exist_ok=True)
        created.append(str(d))
        probe = d / ".preflight_write_test"
        try:
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
        except Exception:
            writable = False
    return {
        "name": "log_directories",
        "required": True,
        "passed": writable,
        "details": {"dirs": created, "writable": writable},
    }


def run_preflight() -> Dict[str, Any]:
    checks = [
        _check_env(),
        _check_dependencies(),
        _check_recommended_tools(),
        _check_sudo(),
        _check_ecr_db(),
        _check_schema(),
        _check_logs(),
    ]
    required_failed = [c["name"] for c in checks if c.get("required") and not c.get("passed")]
    recommended_missing = [
        c["name"] for c in checks if not c.get("required") and not c.get("passed")
    ]
    return {
        "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "component": "github_audit_preflight",
        "status": "pass" if not required_failed else "fail",
        "required_failed": required_failed,
        "recommended_gaps": recommended_missing,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run GitHub audit preflight checks.")
    parser.add_argument("--output", help="Optional JSON output path")
    args = parser.parse_args()

    report = run_preflight()
    output = json.dumps(report, indent=2)
    print(output)

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(output, encoding="utf-8")

    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
