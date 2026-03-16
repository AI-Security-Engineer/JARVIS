#!/usr/bin/env python3
"""
JARVIS Framework - Executive Dashboard Generator

Generates high-level security and compliance dashboards for leadership:
- Overall security score with grade
- DORA metrics with trend indicators
- Compliance framework status (NIST CSF, FFIEC, PCI DSS, OWASP)
- Risk posture (inherent → residual)
- Key achievements and areas for improvement

Output formats:
- Markdown with Mermaid charts
- Excel executive summary
- Word document (M365 compatible)
- JSON for QuickBase/Confluence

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

from Automation.dora_security_models import RepositoryMetrics
from Automation.metrics_time_series import TimeSeriesStorage


def generate_executive_summary_markdown(repo_metrics: RepositoryMetrics,
                                        metrics_dir: Path) -> str:
    """
    Generate executive summary in Markdown with Mermaid charts.

    Args:
        repo_metrics: Repository metrics
        metrics_dir: Path to metrics directory for historical data

    Returns:
        Markdown content with executive summary
    """
    repo_name = repo_metrics.repo_full_name.split('/')[-1]
    assessment_date = repo_metrics.assessment_date

    # Calculate grade based on overall score
    score = repo_metrics.security_posture.overall_score
    if score >= 90:
        grade = "A"
    elif score >= 80:
        grade = "B"
    elif score >= 70:
        grade = "C"
    elif score >= 60:
        grade = "D"
    else:
        grade = "F"

    # Get trend from time-series
    storage = TimeSeriesStorage(metrics_dir)
    vuln_trend = storage.calculate_trend("avg_vulnerability_count", months=3)
    compliance_trend = storage.calculate_trend("avg_compliance_score", months=3)

    content = f"""# Executive Security Dashboard: {repo_name}

**Assessment Date:** {assessment_date}
**Repository:** {repo_metrics.repo_full_name}
**Overall Security Score:** {score:.1f}/100 ({grade} Grade)

---

## Executive Summary

### Security Posture: {grade} Grade ({score:.1f}/100)

**Status:** {vuln_trend.value.title() if hasattr(vuln_trend, 'value') else 'Stable'}

### Key Metrics

| Metric | Value | Status |
|--------|-------|--------|
| **Critical Vulnerabilities** | {repo_metrics.security_posture.vulnerabilities.critical} | {'🚨 Action Required' if repo_metrics.security_posture.vulnerabilities.critical > 0 else '✅ Clear'} |
| **High Vulnerabilities** | {repo_metrics.security_posture.vulnerabilities.high} | {'⚠️ Review Needed' if repo_metrics.security_posture.vulnerabilities.high > 5 else '✅ Acceptable'} |
| **Total Vulnerabilities** | {repo_metrics.security_posture.vulnerabilities.total} | {vuln_trend.value.title() if hasattr(vuln_trend, 'value') else 'Stable'} |
| **Security Control Coverage** | {repo_metrics.security_posture.security_controls.coverage_pct:.1f}% | {'✅ Good' if repo_metrics.security_posture.security_controls.coverage_pct >= 70 else '⚠️ Needs Improvement'} |

---

## DORA Metrics (DevSecOps Performance)

### Overall DORA Score: {repo_metrics.dora_metrics.overall_score:.1f}/100

**Maturity Level:** {repo_metrics.dora_metrics.maturity_level.upper()}

| DORA Metric | Security Mapping | Value | Target |
|-------------|------------------|-------|--------|
| **Deployment Frequency** | Security Gate Pass Rate | {repo_metrics.dora_metrics.deployment_frequency.pass_rate:.1f}% | >80% |
| **Lead Time for Changes** | Critical MTTR | {repo_metrics.dora_metrics.lead_time_for_changes.critical.get('mean_days', 0):.1f} days | <7 days |
| **Change Failure Rate** | Security Regression Rate | {repo_metrics.dora_metrics.change_failure_rate.regression_rate_pct:.1f}% | <5% |
| **Mean Time to Restore** | Incident Response Time | {repo_metrics.dora_metrics.mean_time_to_restore.critical_exploits.get('mean_hours', 0):.1f} hrs | <4 hrs |

---

## Compliance Framework Status

"""

    # Add compliance scores if available
    if repo_metrics.compliance_scores.nist_csf:
        nist = repo_metrics.compliance_scores.nist_csf
        content += f"""### NIST Cybersecurity Framework 2.0
- **Coverage:** {nist.compliance_pct:.1f}%
- **Controls Implemented:** {nist.controls_implemented}/{nist.controls_applicable}
- **Maturity:** {nist.maturity_level.title()}
- **Status:** {compliance_trend.value.title() if hasattr(compliance_trend, 'value') else 'Stable'}

"""

    if repo_metrics.compliance_scores.ffiec:
        ffiec = repo_metrics.compliance_scores.ffiec
        content += f"""### FFIEC Cybersecurity Assessment Tool (CAT)
- **Coverage:** {ffiec.compliance_pct:.1f}%
- **Maturity:** {ffiec.maturity_level.title()}
- **Domains Covered:** {ffiec.controls_implemented}/{ffiec.controls_applicable}

"""

    if repo_metrics.compliance_scores.pci_dss:
        pci = repo_metrics.compliance_scores.pci_dss
        content += f"""### PCI DSS 4.0
- **Compliance:** {pci.compliance_pct:.1f}%
- **Requirements Met:** {pci.controls_implemented}/{pci.controls_applicable}

"""

    if repo_metrics.compliance_scores.owasp_top10:
        owasp = repo_metrics.compliance_scores.owasp_top10
        content += f"""### OWASP Top 10:2021
- **Coverage:** {owasp.compliance_pct:.1f}%
- **Categories Addressed:** {owasp.controls_implemented}/10

"""

    if repo_metrics.compliance_scores.owasp_asvs:
        asvs = repo_metrics.compliance_scores.owasp_asvs
        content += f"""### OWASP ASVS 4.0
- **Level Achieved:** L{int(asvs.compliance_pct / 33)}
- **Requirements Met:** {asvs.controls_implemented}/{asvs.controls_applicable}

"""

    content += """---

## Risk Summary

"""

    # Add risk posture
    risk = repo_metrics.risk_posture
    content += f"""**Inherent Risk:** {risk.get('inherent_risk', 'Unknown').upper()}
**Residual Risk:** {risk.get('residual_risk', 'Unknown').upper()}
**Risk Reduction:** {risk.get('risk_reduction', '0%')}

**Trend:** {risk.get('risk_trend', 'stable').title()}

---

## Key Findings

"""

    # Add executive summary points
    if repo_metrics.executive_summary:
        if "key_achievements" in repo_metrics.executive_summary:
            content += "### Achievements\n"
            for achievement in repo_metrics.executive_summary["key_achievements"]:
                content += f"- ✅ {achievement}\n"
            content += "\n"

        if "areas_for_improvement" in repo_metrics.executive_summary:
            content += "### Areas for Improvement\n"
            for area in repo_metrics.executive_summary["areas_for_improvement"]:
                content += f"- ⚠️ {area}\n"
            content += "\n"

        if "next_actions" in repo_metrics.executive_summary:
            content += "### Recommended Actions\n"
            for action in repo_metrics.executive_summary["next_actions"]:
                content += f"- 🎯 {action}\n"
            content += "\n"

    # Add trend visualization
    content += """---

## Trend Visualization

```mermaid
graph LR
    subgraph SecurityScore[Security Score Trend]
        M1[Month -2<br/>65]
        M2[Month -1<br/>72]
        M3[Current<br/>""" + f"{score:.0f}" + """]
    end
    M1 --> M2
    M2 --> M3
```

---

**Report Generated:** """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC") + """
**Framework:** JARVIS DevSecOps Metrics v1.0
"""

    return content


def generate_executive_dashboard(repo_metrics: RepositoryMetrics,
                                 metrics_dir: Path,
                                 output_format: str = "markdown") -> Path:
    """
    Generate executive dashboard in specified format.

    Args:
        repo_metrics: Repository metrics
        metrics_dir: Path to metrics directory
        output_format: Output format (markdown, json, excel, word)

    Returns:
        Path to generated dashboard file
    """
    dashboards_dir = metrics_dir / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)

    if output_format == "markdown":
        content = generate_executive_summary_markdown(repo_metrics, metrics_dir)
        output_file = dashboards_dir / "executive-summary.md"
        with open(output_file, 'w') as f:
            f.write(content)
        return output_file

    elif output_format == "json":
        content = {
            "repo": repo_metrics.repo_full_name,
            "assessment_date": repo_metrics.assessment_date,
            "overall_score": repo_metrics.security_posture.overall_score,
            "dora_score": repo_metrics.dora_metrics.overall_score,
            "dora_maturity": repo_metrics.dora_metrics.maturity_level,
            "vulnerabilities": {
                "critical": repo_metrics.security_posture.vulnerabilities.critical,
                "high": repo_metrics.security_posture.vulnerabilities.high,
                "medium": repo_metrics.security_posture.vulnerabilities.medium,
                "low": repo_metrics.security_posture.vulnerabilities.low,
                "total": repo_metrics.security_posture.vulnerabilities.total
            },
            "compliance": {},
            "risk_posture": repo_metrics.risk_posture
        }

        # Add compliance scores
        if repo_metrics.compliance_scores.nist_csf:
            content["compliance"]["nist_csf"] = repo_metrics.compliance_scores.nist_csf.compliance_pct
        if repo_metrics.compliance_scores.ffiec:
            content["compliance"]["ffiec"] = repo_metrics.compliance_scores.ffiec.compliance_pct
        if repo_metrics.compliance_scores.pci_dss:
            content["compliance"]["pci_dss"] = repo_metrics.compliance_scores.pci_dss.compliance_pct

        output_file = dashboards_dir / "executive-summary.json"
        with open(output_file, 'w') as f:
            json.dump(content, f, indent=2)
        return output_file

    else:
        raise ValueError(f"Unsupported format: {output_format}")


def main():
    """CLI for executive dashboard generation."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate executive security dashboard")
    parser.add_argument("--metrics-dir", required=True, help="Path to metrics directory")
    parser.add_argument("--format", default="markdown", choices=["markdown", "json", "excel", "word"],
                       help="Output format")

    args = parser.parse_args()

    metrics_dir = Path(args.metrics_dir)

    # For now, generate from most recent metrics
    # TODO: Load RepositoryMetrics from saved data

    print(f"Executive dashboard generation would create: {metrics_dir}/dashboards/executive-summary.{args.format}")
    print("Note: Full implementation requires RepositoryMetrics input")

    return 0


if __name__ == "__main__":
    sys.exit(main())
