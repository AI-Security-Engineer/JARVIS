#!/usr/bin/env python3
"""
JARVIS Framework - CFO Metrics Aggregator

Produces cost, budget, and ROI metrics for CFO reporting by combining:
- Optional config (data/cfo_metrics_config.yaml): tooling cost, incident cost estimates,
  audit cost, budget target vs actual.
- Optional org metrics JSON (from aggregate_org_metrics): vulnerability counts used
  to estimate cost avoidance (e.g. criticals fixed * cost per critical).

Outputs:
- JSON: Shared-Outputs/cfo-metrics.json (or --output)
- Optional one-page Markdown: Shared-Outputs/cfo-summary.md (--summary)

Usage:
  python3 Automation/aggregate_cfo_metrics.py
  python3 Automation/aggregate_cfo_metrics.py --config data/cfo_metrics_config.yaml --summary
  python3 Automation/aggregate_cfo_metrics.py --org-metrics Shared-Outputs/org-metrics-2026-03.json --summary
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

DEFAULT_CONFIG = JARVIS_ROOT / "data" / "cfo_metrics_config.yaml"
DEFAULT_OUTPUT = JARVIS_ROOT / "Shared-Outputs" / "cfo-metrics.json"
DEFAULT_SUMMARY_PATH = JARVIS_ROOT / "Shared-Outputs" / "cfo-summary.md"


def load_config(config_path: Path) -> Dict[str, Any]:
    """Load CFO config YAML; return empty dict if missing or invalid."""
    if not config_path.is_file():
        return {}
    try:
        import yaml
        with open(config_path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def load_org_metrics(org_metrics_path: Path) -> Dict[str, Any]:
    """Load org metrics JSON (from aggregate_org_metrics / generate_metrics_report)."""
    if not org_metrics_path.is_file():
        return {}
    try:
        with open(org_metrics_path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def aggregate_cfo(config: Dict[str, Any], org_metrics: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build CFO metrics blob from config and optional org metrics.
    """
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    # Tooling cost
    tooling = config.get("tooling_cost") or {}
    total_annual = tooling.get("total_annual", 0)
    total_monthly = tooling.get("total_monthly", 0)
    if total_annual and not total_monthly:
        total_monthly = total_annual / 12
    elif total_monthly and not total_annual:
        total_annual = total_monthly * 12

    # Incident cost estimates (from config)
    incident_cfg = config.get("incident_cost_estimates") or {}
    per_critical_fixed = incident_cfg.get("per_critical_fixed", 0)
    per_high_fixed = incident_cfg.get("per_high_fixed", 0)
    per_incident = incident_cfg.get("per_incident", 0)

    # Audit cost
    audit_cfg = config.get("audit_cost") or {}
    external_audit_annual = audit_cfg.get("external_audit_annual", 0)
    internal_compliance_annual = audit_cfg.get("internal_compliance_effort_annual", 0)

    # Budget vs actual
    budget_cfg = config.get("budget") or {}
    period = budget_cfg.get("period", "")
    security_target = budget_cfg.get("security_target", 0)
    security_actual = budget_cfg.get("security_actual", 0)
    compliance_target = budget_cfg.get("compliance_target", 0)
    compliance_actual = budget_cfg.get("compliance_actual", 0)

    # Cost avoidance: from org_metrics security aggregates if available
    cost_avoidance_estimate = 0
    vuln_summary = {}
    agg_security = (org_metrics.get("aggregate_security") or {}).get("vulnerabilities") or {}
    if agg_security:
        critical = agg_security.get("critical", 0)
        high = agg_security.get("high", 0)
        vuln_summary = {"critical": critical, "high": high}
        cost_avoidance_estimate = (critical * per_critical_fixed) + (high * per_high_fixed)

    currency = config.get("currency", "USD")

    return {
        "generated_at": now,
        "currency": currency,
        "tooling_cost": {
            "total_annual": total_annual,
            "total_monthly": total_monthly,
        },
        "incident_cost_estimates": {
            "per_critical_fixed": per_critical_fixed,
            "per_high_fixed": per_high_fixed,
            "per_incident": per_incident,
        },
        "audit_cost": {
            "external_audit_annual": external_audit_annual,
            "internal_compliance_effort_annual": internal_compliance_annual,
        },
        "budget": {
            "period": period,
            "security_target": security_target,
            "security_actual": security_actual,
            "compliance_target": compliance_target,
            "compliance_actual": compliance_actual,
            "security_variance": security_actual - security_target if security_target else 0,
            "compliance_variance": compliance_actual - compliance_target if compliance_target else 0,
        },
        "cost_avoidance_estimate": cost_avoidance_estimate,
        "vulnerability_counts_used": vuln_summary,
    }


def write_summary(cfo_blob: Dict[str, Any], summary_path: Path) -> None:
    """Write one-page CFO summary in Markdown."""
    currency = cfo_blob.get("currency", "USD")
    tooling = cfo_blob.get("tooling_cost", {})
    budget = cfo_blob.get("budget", {})
    audit = cfo_blob.get("audit_cost", {})

    lines = [
        "# CFO Security & Compliance Metrics Summary",
        "",
        f"**Generated:** {cfo_blob.get('generated_at', '')}",
        "",
        "**Framework alignment:** NIST CSF 2.0, NIST AI RMF, SOC 2, PCI DSS (see `Documentation/EXECUTIVE-METRICS-CATALOG.md` and `data/executive_metrics_framework_mapping.yaml`).",
        "",
        "## Security & Compliance Spend",
        "",
        f"| Category | Annual ({currency}) | Monthly ({currency}) |",
        "|----------|---------------------|----------------------|",
        f"| Tooling  | {tooling.get('total_annual', 0):,.0f} | {tooling.get('total_monthly', 0):,.0f} |",
        f"| External audit | {audit.get('external_audit_annual', 0):,.0f} | — |",
        f"| Internal compliance effort | {audit.get('internal_compliance_effort_annual', 0):,.0f} | — |",
        "",
        "## Budget vs Actual",
        "",
        f"**Period:** {budget.get('period', 'N/A')}",
        "",
        f"| Line | Target ({currency}) | Actual ({currency}) | Variance |",
        "|------|---------------------|----------------------|----------|",
        f"| Security | {budget.get('security_target', 0):,.0f} | {budget.get('security_actual', 0):,.0f} | {budget.get('security_variance', 0):,.0f} |",
        f"| Compliance | {budget.get('compliance_target', 0):,.0f} | {budget.get('compliance_actual', 0):,.0f} | {budget.get('compliance_variance', 0):,.0f} |",
        "",
    ]

    if cfo_blob.get("cost_avoidance_estimate"):
        lines.extend([
            "## Cost Avoidance (Estimated)",
            "",
            f"Estimated value of remediated critical/high vulnerabilities (config-driven): **{currency} {cfo_blob['cost_avoidance_estimate']:,.0f}**",
            "",
            f"*(Based on vulnerability counts: {cfo_blob.get('vulnerability_counts_used', {})})*",
            "",
        ])

    lines.append("---")
    lines.append("*Source: JARVIS aggregate_cfo_metrics.py; configure data/cfo_metrics_config.yaml and/or pass --org-metrics.*")

    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate CFO metrics (cost, budget, ROI) from config and optional org metrics."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help="Path to cfo_metrics_config.yaml",
    )
    parser.add_argument(
        "--org-metrics",
        type=Path,
        default=None,
        help="Path to org metrics JSON (from aggregate_org_metrics / generate_metrics_report)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output JSON path",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Write one-page CFO summary Markdown",
    )
    parser.add_argument(
        "--summary-path",
        type=Path,
        default=DEFAULT_SUMMARY_PATH,
        help="Path for CFO summary Markdown (default Shared-Outputs/cfo-summary.md)",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    org_metrics = load_org_metrics(args.org_metrics) if args.org_metrics else {}

    cfo_blob = aggregate_cfo(config, org_metrics)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(cfo_blob, f, indent=2)

    print(f"CFO metrics written to {args.output}")

    if args.summary:
        write_summary(cfo_blob, args.summary_path)
        print(f"CFO summary written to {args.summary_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
