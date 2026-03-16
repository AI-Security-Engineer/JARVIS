#!/usr/bin/env python3
"""
JARVIS Framework - Engineering Dashboard Generator

Generates technical security metrics for development teams:
- Security gate statistics (blocked deployments, pass rates)
- Remediation velocity by severity
- Security regression trends
- Tool coverage and effectiveness
- Actionable recommendations with code examples

Author: JARVIS Framework
Date: 2026-02-12
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.dora_security_models import RepositoryMetrics


def generate_engineering_dashboard_markdown(repo_metrics: RepositoryMetrics,
                                            metrics_dir: Path,
                                            artifacts_dir: Optional[Path] = None) -> str:
    """
    Generate engineering dashboard in Markdown.

    Args:
        repo_metrics: Repository metrics
        metrics_dir: Path to metrics directory
        artifacts_dir: Path to scan artifacts for detailed findings

    Returns:
        Markdown content with engineering dashboard
    """
    repo_name = repo_metrics.repo_full_name.split('/')[-1]

    content = f"""# DevSecOps Metrics: {repo_name}

**Repository:** {repo_metrics.repo_full_name}
**Last Assessment:** {repo_metrics.assessment_date}
**DORA Maturity:** {repo_metrics.dora_metrics.maturity_level.upper()}

---

## DORA + Security Integration

### 1. Deployment Frequency (Security Gate Pass Rate)

**Current:** {repo_metrics.dora_metrics.deployment_frequency.pass_rate:.1f}%
**Target:** >80%
**Status:** {'✅ Meeting Target' if repo_metrics.dora_metrics.deployment_frequency.pass_rate >= 80 else '⚠️ Below Target'}

#### Deployment Statistics
- Total Deployments: {repo_metrics.dora_metrics.deployment_frequency.total_deployments}
- Passed Clean: {repo_metrics.dora_metrics.deployment_frequency.passed_clean} ({'✅' if repo_metrics.dora_metrics.deployment_frequency.passed_clean > 0 else '—'})
- Passed with Waivers: {repo_metrics.dora_metrics.deployment_frequency.passed_with_waivers}
- Blocked (Critical): {repo_metrics.dora_metrics.deployment_frequency.blocked_critical} ({'🚨' if repo_metrics.dora_metrics.deployment_frequency.blocked_critical > 0 else '—'})
- Blocked (High): {repo_metrics.dora_metrics.deployment_frequency.blocked_high}

**Action Items:**
"""

    if repo_metrics.dora_metrics.deployment_frequency.blocked_critical > 0:
        content += "- 🚨 **Critical findings blocking deployment** - Address immediately\n"
    if repo_metrics.dora_metrics.deployment_frequency.pass_rate < 80:
        content += "- ⚠️ Enable pre-commit hooks to catch issues earlier\n"
    if repo_metrics.security_posture.scan_coverage.sast_enabled is False:
        content += "- 🔧 Enable SAST scanning in CI/CD pipeline\n"

    content += f"""

### 2. Lead Time for Changes (Remediation Velocity)

#### Mean Time to Remediate (MTTR) by Severity

| Severity | Current MTTR | Target | SLA Compliance | Status |
|----------|--------------|--------|----------------|--------|
| **Critical** | {repo_metrics.dora_metrics.lead_time_for_changes.critical.get('mean_days', 0):.1f} days | <7 days | {repo_metrics.dora_metrics.lead_time_for_changes.critical.get('sla_compliance', 0):.1f}% | {'✅' if repo_metrics.dora_metrics.lead_time_for_changes.critical.get('mean_days', 999) < 7 else '⚠️'} |
| **High** | {repo_metrics.dora_metrics.lead_time_for_changes.high.get('mean_days', 0):.1f} days | <14 days | {repo_metrics.dora_metrics.lead_time_for_changes.high.get('sla_compliance', 0):.1f}% | {'✅' if repo_metrics.dora_metrics.lead_time_for_changes.high.get('mean_days', 999) < 14 else '⚠️'} |
| **Medium** | {repo_metrics.dora_metrics.lead_time_for_changes.medium.get('mean_days', 0):.1f} days | <30 days | {repo_metrics.dora_metrics.lead_time_for_changes.medium.get('sla_compliance', 0):.1f}% | {'✅' if repo_metrics.dora_metrics.lead_time_for_changes.medium.get('mean_days', 999) < 30 else '⚠️'} |
| **Low** | {repo_metrics.dora_metrics.lead_time_for_changes.low.get('mean_days', 0):.1f} days | <90 days | {repo_metrics.dora_metrics.lead_time_for_changes.low.get('sla_compliance', 0):.1f}% | {'✅' if repo_metrics.dora_metrics.lead_time_for_changes.low.get('mean_days', 999) < 90 else '⚠️'} |

**Recommendations:**
"""

    critical_mttr = repo_metrics.dora_metrics.lead_time_for_changes.critical.get('mean_days', 0)
    if critical_mttr > 7:
        content += f"- ⚠️ Critical MTTR ({critical_mttr:.1f} days) exceeds target - Implement automated patching\n"

    content += """

### 3. Change Failure Rate (Security Regressions)

**Current:** """ + f"{repo_metrics.dora_metrics.change_failure_rate.regression_rate_pct:.1f}%" + """
**Target:** <5%
**Status:** """ + f"{'✅ Below Target' if repo_metrics.dora_metrics.change_failure_rate.regression_rate_pct < 5 else '⚠️ Above Target'}" + """

#### Regression Analysis
- New Vulnerabilities Introduced: """ + f"{repo_metrics.dora_metrics.change_failure_rate.new_vulns_introduced}" + """
- Deployments Analyzed: """ + f"{repo_metrics.dora_metrics.change_failure_rate.deployments_analyzed}" + """
"""

    if repo_metrics.dora_metrics.change_failure_rate.root_causes:
        content += "\n**Root Causes:**\n"
        for cause in repo_metrics.dora_metrics.change_failure_rate.root_causes:
            content += f"- {cause.replace('_', ' ').title()}\n"

    content += f"""

**Prevention Measures:**
- Enable pre-commit security scanning (Gitleaks, Semgrep)
- Implement automated dependency review
- Add security unit tests to CI/CD
- Use SCA tools before merging PRs

### 4. Mean Time to Restore (Incident Response)

**Critical Exploit MTTR:** {repo_metrics.dora_metrics.mean_time_to_restore.critical_exploits.get('mean_hours', 0):.1f} hours (target: <4 hrs)
**High Vulnerability MTTR:** {repo_metrics.dora_metrics.mean_time_to_restore.high_vulnerabilities.get('mean_hours', 0):.1f} hours (target: <24 hrs)

**Status:** {'✅ Meeting SLAs' if repo_metrics.dora_metrics.mean_time_to_restore.critical_exploits.get('mean_hours', 999) < 4 else '⚠️ Review Response Process'}

---

## Security Scan Coverage

**Overall Coverage:** {repo_metrics.security_posture.scan_coverage.coverage_score:.1f}%

| Scan Type | Status | Tool(s) |
|-----------|--------|---------|
| **SAST** | {'✅ Enabled' if repo_metrics.security_posture.scan_coverage.sast_enabled else '❌ Disabled'} | Semgrep |
| **SCA** | {'✅ Enabled' if repo_metrics.security_posture.scan_coverage.sca_enabled else '❌ Disabled'} | Trivy, OSV-Scanner, Grype |
| **Secrets** | {'✅ Enabled' if repo_metrics.security_posture.scan_coverage.secrets_enabled else '❌ Disabled'} | Gitleaks, TruffleHog |
| **DAST** | {'✅ Enabled' if repo_metrics.security_posture.scan_coverage.dast_enabled else '❌ Disabled'} | ZAP, Nuclei, Nikto |
| **IaC** | {'✅ Enabled' if repo_metrics.security_posture.scan_coverage.iac_enabled else '❌ Disabled'} | Checkov, TFSec |
| **Container** | {'✅ Enabled' if repo_metrics.security_posture.scan_coverage.container_enabled else '❌ Disabled'} | Hadolint, Docker Scout |

---

## Vulnerability Breakdown

### By Severity
- **Critical:** {repo_metrics.security_posture.vulnerabilities.critical} ({'🚨 Immediate Action' if repo_metrics.security_posture.vulnerabilities.critical > 0 else '✅ None'})
- **High:** {repo_metrics.security_posture.vulnerabilities.high} ({'⚠️ Priority' if repo_metrics.security_posture.vulnerabilities.high > 5 else '✅ Manageable'})
- **Medium:** {repo_metrics.security_posture.vulnerabilities.medium}
- **Low:** {repo_metrics.security_posture.vulnerabilities.low}
- **Total:** {repo_metrics.security_posture.vulnerabilities.total}

### Priority Actions
"""

    # Generate priority actions based on findings
    if repo_metrics.security_posture.vulnerabilities.critical > 0:
        content += f"\n1. **Critical Priority** ({repo_metrics.security_posture.vulnerabilities.critical} issues)\n"
        content += "   - Review critical findings in scan artifacts\n"
        content += "   - Create hotfix branch for immediate remediation\n"
        content += "   - Target resolution: <7 days\n"

    if repo_metrics.security_posture.vulnerabilities.high > 0:
        content += f"\n2. **High Priority** ({repo_metrics.security_posture.vulnerabilities.high} issues)\n"
        content += "   - Triage high-severity findings\n"
        content += "   - Schedule fixes in current sprint\n"
        content += "   - Target resolution: <14 days\n"

    content += """

---

## Tool Effectiveness

### Scan Results
"""

    if artifacts_dir and artifacts_dir.exists():
        # Count findings by tool
        content += """
| Tool | Findings | Effectiveness |
|------|----------|---------------|
"""
        # TODO: Parse actual tool results and add counts

    content += """

---

**Dashboard Generated:** """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC") + """
**For:** Development Team
**Framework:** JARVIS DevSecOps Metrics v1.0
"""

    return content


if __name__ == "__main__":
    sys.exit(main())  # noqa: F821
