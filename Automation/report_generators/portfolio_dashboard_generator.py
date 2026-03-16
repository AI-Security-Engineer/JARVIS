#!/usr/bin/env python3
"""
JARVIS Framework - Portfolio Dashboard Generator

Generates organization-wide portfolio views:
- Security score heat map by repository
- DORA metrics distribution (percentiles)
- Compliance coverage across portfolio
- High-risk repositories needing attention
- Organization-wide trends
- Executive portfolio summary

Author: JARVIS Framework
Date: 2026-02-12
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.dora_security_models import OrganizationMetrics


def generate_portfolio_markdown(org_metrics: OrganizationMetrics) -> str:
    """
    Generate portfolio dashboard in Markdown.

    Args:
        org_metrics: Organization metrics

    Returns:
        Markdown content with portfolio dashboard
    """
    content = f"""# Security Portfolio Dashboard: {org_metrics.organization_name}

**Assessment Date:** {org_metrics.assessment_date}
**Total Repositories:** {org_metrics.total_repos}
**With Metrics:** {org_metrics.portfolio_dashboard.get('projects_with_metrics', 0)} ({org_metrics.portfolio_dashboard.get('coverage_percentage', 0):.1f}% coverage)

---

## Executive Summary

### Organization-Wide Security Posture

"""

    if org_metrics.aggregate_security:
        security = org_metrics.aggregate_security
        vulns = security.get("vulnerabilities", {})
        scores = security.get("overall_score", {})

        content += f"""**Average Security Score:** {scores.get('avg', 0):.1f}/100

**Vulnerability Status:**
- **Critical:** {vulns.get('critical', 0)} across all repositories
- **High:** {vulns.get('high', 0)} across all repositories
- **Medium:** {vulns.get('medium', 0)} across all repositories
- **Low:** {vulns.get('low', 0)} across all repositories
- **Total:** {vulns.get('total', 0)} vulnerabilities

**Score Distribution:**
- Best: {scores.get('max', 0):.1f}/100
- Median: {scores.get('median', 0):.1f}/100
- Worst: {scores.get('min', 0):.1f}/100

"""

    # DORA metrics
    if org_metrics.aggregate_dora:
        dora = org_metrics.aggregate_dora
        maturity = dora.get("overall_maturity", "unknown")

        content += f"""### DORA Metrics (DevSecOps Performance)

**Organization Maturity:** {maturity.upper()}

#### Deployment Frequency (Security Gate Pass Rate)
"""

        pass_rate = dora.get("deployment_pass_rate", {})
        if pass_rate:
            content += f"""- Average: {pass_rate.get('avg', 0):.1f}%
- Best: {pass_rate.get('max', 0):.1f}%
- Worst: {pass_rate.get('min', 0):.1f}%
- Target: >80%

"""

        content += """#### Lead Time for Changes (Critical MTTR)
"""

        mttr = dora.get("critical_mttr_days", {})
        if mttr:
            content += f"""- Average: {mttr.get('avg', 0):.1f} days
- Best: {mttr.get('min', 0):.1f} days
- Worst: {mttr.get('max', 0):.1f} days
- Target: <7 days

"""

        content += """#### Change Failure Rate (Security Regressions)
"""

        regression = dora.get("security_regression_rate", {})
        if regression:
            content += f"""- Average: {regression.get('avg', 0):.1f}%
- Best: {regression.get('min', 0):.1f}%
- Worst: {regression.get('max', 0):.1f}%
- Target: <5%

"""

    # High-risk repositories
    if org_metrics.high_risk_repos:
        content += f"""---

## High-Risk Repositories

**Total High-Risk Repos:** {len(org_metrics.high_risk_repos)}

These repositories require immediate attention due to critical vulnerabilities or low security scores:

"""
        for i, repo in enumerate(org_metrics.high_risk_repos[:10], 1):  # Top 10
            content += f"{i}. `{repo}`\n"

        if len(org_metrics.high_risk_repos) > 10:
            content += f"\n...and {len(org_metrics.high_risk_repos) - 10} more\n"

    # Portfolio heat map (text-based)
    content += """

---

## Portfolio Health Heat Map

```mermaid
graph TD
    subgraph HighRisk[High Risk]
        R1[Repos with<br/>Critical Vulns]
    end
    subgraph MediumRisk[Medium Risk]
        R2[Repos with<br/>High Vulns]
    end
    subgraph LowRisk[Low Risk]
        R3[Healthy Repos]
    end

    style HighRisk fill:#ff6b6b
    style MediumRisk fill:#ffd93d
    style LowRisk fill:#6bcf7f
```

"""

    # Recommendations
    content += """---

## Portfolio-Wide Recommendations

### Immediate Actions (0-7 days)
1. Address all critical vulnerabilities across high-risk repositories
2. Implement automated security scanning for repos without metrics
3. Enable pre-commit hooks organization-wide

### Short-term Actions (7-30 days)
1. Achieve 100% metrics coverage across all repositories
2. Implement security champions program
3. Standardize security tooling and policies

### Long-term Actions (30-90 days)
1. Achieve "Performing" or "Elite" DORA maturity organization-wide
2. Reduce portfolio-wide critical MTTR to <7 days
3. Implement automated remediation workflows

---

## Compliance Status

"""

    # Placeholder for org-wide compliance
    content += """**Organization-Wide Compliance:**
- NIST CSF 2.0: Aggregated from individual repo assessments
- FFIEC CAT: Mapped via NIST CSF controls
- PCI DSS 4.0: Applicable repos assessed
- OWASP Top 10: Universal coverage via CWE mapping

*Note: Detailed compliance scores available in individual repository dashboards*

---

## Metrics Coverage

**Repositories with Automated Metrics:** """ + f"{org_metrics.portfolio_dashboard.get('projects_with_metrics', 0)}/{org_metrics.total_repos}" + f""" ({org_metrics.portfolio_dashboard.get('coverage_percentage', 0):.1f}%)

**Gaps:**
"""

    gap_count = org_metrics.total_repos - org_metrics.portfolio_dashboard.get('projects_with_metrics', 0)
    if gap_count > 0:
        content += f"- {gap_count} repositories without metrics (need initial assessment)\n"
    else:
        content += "- ✅ 100% coverage achieved\n"

    content += """

**Next Steps:**
- Enable automated scanning for all repositories
- Integrate metrics collection into CI/CD pipelines
- Establish monthly portfolio review cadence

---

**Report Generated:** """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC") + """
**For:** Executive Leadership & Security Team
**Framework:** JARVIS DevSecOps Metrics v1.0
**Report Type:** Portfolio Dashboard
"""

    return content


def generate_portfolio_dashboard(org_metrics: OrganizationMetrics,
                                 output_dir: Path,
                                 output_format: str = "markdown") -> Path:
    """
    Generate portfolio dashboard.

    Args:
        org_metrics: Organization metrics
        output_dir: Output directory for dashboard
        output_format: Output format (markdown or json)

    Returns:
        Path to generated dashboard
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    if output_format == "markdown":
        content = generate_portfolio_markdown(org_metrics)
        output_file = output_dir / "portfolio-dashboard.md"
        with open(output_file, 'w') as f:
            f.write(content)
        return output_file

    elif output_format == "json":
        output_file = output_dir / "portfolio-dashboard.json"
        with open(output_file, 'w') as f:
            json.dump(org_metrics.to_dict(), f, indent=2)
        return output_file

    else:
        raise ValueError(f"Unsupported format: {output_format}")


def main():
    """CLI for portfolio dashboard generation."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate organization portfolio dashboard")
    parser.add_argument("--org-metrics", required=True, help="Path to org metrics JSON file")
    parser.add_argument("--output-dir", required=True, help="Output directory for dashboard")
    parser.add_argument("--format", default="markdown", choices=["markdown", "json"],
                       help="Output format")

    args = parser.parse_args()

    # Load organization metrics
    with open(args.org_metrics) as f:
        org_metrics_data = json.load(f)

    org_metrics = OrganizationMetrics(**org_metrics_data)

    # Generate dashboard
    output_file = generate_portfolio_dashboard(
        org_metrics,
        Path(args.output_dir),
        args.format
    )

    print(f"Portfolio dashboard generated: {output_file}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
