#!/usr/bin/env python3
"""
JARVIS Framework - CIO Portfolio Operations Report

Produces a one-pager for CIO: total repos, repos with metrics (%), compliance evidence,
audit-ready count, tool inventory summary. Reuses aggregate_org_metrics discovery and
optional org metrics JSON; optionally reads compliance_metrics.json and capability-report.

Output: Shared-Outputs/cio-portfolio-ops.md (or --output)

Usage:
  python3 Automation/cio_portfolio_ops_report.py
  python3 Automation/cio_portfolio_ops_report.py --org-metrics Shared-Outputs/org-metrics-2026-03.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

PROJECTS_DIR = Path(os.environ.get("JARVIS_PROJECTS_DIR", Path.home() / "Cursor_Projects" / "Projects"))
DEFAULT_OUTPUT = JARVIS_ROOT / "Shared-Outputs" / "cio-portfolio-ops.md"
COMPLIANCE_METRICS_PATH = JARVIS_ROOT / "data" / "compliance_metrics.json"
CAPABILITY_REPORT_PATH = JARVIS_ROOT / ".cursor" / "capability-report.json"
TOOL_INVENTORY_PATH = JARVIS_ROOT / ".cursor" / "tool-inventory-local.json"


def discover_assessment_projects() -> list[Path]:
    """Discover assessment projects with metrics (same logic as aggregate_org_metrics)."""
    if not PROJECTS_DIR.exists():
        return []
    assessment_projects = []
    seen = set()
    for root in [PROJECTS_DIR, PROJECTS_DIR / "protect" / "repo-audit"]:
        if not root.exists():
            continue
        for project_dir in root.iterdir():
            if not project_dir.is_dir():
                continue
            if project_dir.resolve() in seen:
                continue
            if "Security-Assessment" in project_dir.name or "Security-Review" in project_dir.name:
                if (project_dir / "metrics").exists():
                    assessment_projects.append(project_dir)
                    seen.add(project_dir.resolve())
    return sorted(assessment_projects)


def load_org_metrics(path: Path) -> Optional[Dict[str, Any]]:
    """Load org metrics JSON."""
    if not path.is_file():
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def load_compliance_metrics_snapshot(path: Path) -> Optional[Dict[str, Any]]:
    """Load latest compliance metrics record (file may be array or single object)."""
    if not path.is_file():
        return None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list) and data:
            return data[-1]
        if isinstance(data, dict):
            return data
        return None
    except Exception:
        return None


def load_capability_or_tool_inventory(
    capability_path: Path, tool_inventory_path: Path
) -> Dict[str, Any]:
    """Get tool/server counts from capability-report or tool-inventory."""
    out = {"tools_count": 0, "servers_count": 0, "source": "none"}
    for p, key_tools, key_servers in [
        (capability_path, "tools_count", "servers_count"),
        (tool_inventory_path, "tools", "servers"),
    ]:
        if not p.is_file():
            continue
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                if key_tools in data:
                    out["tools_count"] = len(data[key_tools]) if isinstance(data[key_tools], list) else data[key_tools]
                if key_servers in data:
                    out["servers_count"] = len(data[key_servers]) if isinstance(data[key_servers], list) else data[key_servers]
                out["source"] = p.name
                break
        except Exception:
            continue
    return out


def build_cio_report(
    org_metrics: Optional[Dict[str, Any]],
    compliance_snapshot: Optional[Dict[str, Any]],
    tool_summary: Dict[str, Any],
    org_name: str,
) -> str:
    """Build CIO portfolio-ops one-pager Markdown."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    total_repos = 0
    projects_with_metrics = 0
    coverage_pct = 0.0
    high_risk_count = 0
    dora_maturity = "unknown"

    if org_metrics:
        total_repos = org_metrics.get("total_repos", 0)
        pd = org_metrics.get("portfolio_dashboard") or {}
        projects_with_metrics = pd.get("projects_with_metrics", 0)
        coverage_pct = pd.get("coverage_percentage", 0)
        high_risk_count = pd.get("high_risk_count", 0)
        dora_maturity = (org_metrics.get("aggregate_dora") or {}).get("overall_maturity", "unknown")
    else:
        projects = discover_assessment_projects()
        total_repos = len(projects)
        projects_with_metrics = len(projects)
        coverage_pct = 100.0 if total_repos else 0
        high_risk_count = len(org_metrics.get("high_risk_repos", [])) if org_metrics else 0

    total_evidence = 0
    examiner_ready = 0
    control_coverage_pct = 0.0
    if compliance_snapshot:
        total_evidence = compliance_snapshot.get("total_evidence", 0)
        examiner_ready = compliance_snapshot.get("examiner_ready_evidence", 0)
        control_coverage_pct = compliance_snapshot.get("control_coverage", 0.0)

    tools_count = tool_summary.get("tools_count", 0)
    servers_count = tool_summary.get("servers_count", 0)
    source_note = f" (from {tool_summary.get('source', 'none')})" if tool_summary.get("source") != "none" else ""

    lines = [
        "# CIO Portfolio Operations Summary",
        "",
        f"**Organization:** {org_name}",
        f"**Report generated:** {now}",
        "",
        "**Framework alignment:** NIST CSF 2.0, NIST AI RMF, SOC 2, PCI DSS, OWASP Top 10, ASVS, MASVS. See `Documentation/EXECUTIVE-METRICS-CATALOG.md` and `data/executive_metrics_framework_mapping.yaml`.",
        "",
        "## Portfolio at a glance",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Total assessment projects (with metrics) | {total_repos} |",
        f"| Projects with metrics | {projects_with_metrics} |",
        f"| Coverage (of discovered projects) | {coverage_pct:.1f}% |",
        f"| High-risk repos | {high_risk_count} |",
        f"| DORA maturity (org) | {dora_maturity.upper()} |",
        "",
        "## Compliance & audit readiness",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Total evidence (ECR) | {total_evidence} |",
        f"| Examiner-ready evidence | {examiner_ready} |",
        f"| Control coverage | {control_coverage_pct:.1f}% |",
        "",
        "## Tool & capability inventory",
        "",
        f"| Metric | Value |",
        "|--------|-------|",
        f"| Security / MCP tools available | {tools_count}{source_note} |",
        f"| MCP servers | {servers_count} |",
        "",
        "---",
        "*Source: JARVIS cio_portfolio_ops_report.py; run with --org-metrics for full org aggregation.*",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate CIO portfolio operations one-pager.")
    parser.add_argument("--org-metrics", type=Path, default=None, help="Path to org metrics JSON")
    parser.add_argument("--org-name", default="DFH", help="Organization name")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output Markdown path")
    args = parser.parse_args()

    org_metrics = load_org_metrics(args.org_metrics) if args.org_metrics else None
    if not org_metrics and not args.org_metrics:
        projects = discover_assessment_projects()
        org_metrics = {
            "total_repos": len(projects),
            "portfolio_dashboard": {
                "projects_with_metrics": len(projects),
                "coverage_percentage": 100.0 if projects else 0,
                "high_risk_count": 0,
            },
            "aggregate_dora": {"overall_maturity": "unknown"},
        }

    compliance_snapshot = load_compliance_metrics_snapshot(COMPLIANCE_METRICS_PATH)
    tool_summary = load_capability_or_tool_inventory(CAPABILITY_REPORT_PATH, TOOL_INVENTORY_PATH)

    content = build_cio_report(
        org_metrics, compliance_snapshot, tool_summary, args.org_name
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    print(f"CIO portfolio-ops report written to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
