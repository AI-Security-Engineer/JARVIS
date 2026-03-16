#!/usr/bin/env python3
"""Generate dashboard from saved metrics files."""
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Automation.report_generators.executive_dashboard_generator import generate_executive_summary_markdown
from Automation.dora_security_models import RepositoryMetrics

def load_and_generate(metrics_dir: Path, repo_name: str):
    """Load metrics and generate dashboard."""

    # Load DORA metrics
    with open(metrics_dir / "dora-metrics.json") as f:
        dora_data = json.load(f)

    # Load security posture
    with open(metrics_dir / "security-posture.json") as f:
        security_data = json.load(f)

    # Create RepositoryMetrics
    repo_metrics = RepositoryMetrics(
        repo_full_name=repo_name,
        repo_url=f"https://github.com/{repo_name}",
        assessment_date=datetime.now().isoformat() + "Z"
    )

    # Populate DORA metrics (simplified from nested dicts)
    repo_metrics.dora_metrics.overall_score = dora_data.get("overall_score", 0)
    repo_metrics.dora_metrics.maturity_level = dora_data.get("maturity_level", "unknown")

    # Populate deployment frequency
    df = dora_data.get("deployment_frequency", {})
    if isinstance(df, dict):
        repo_metrics.dora_metrics.deployment_frequency.pass_rate = df.get("pass_rate", 0)
        repo_metrics.dora_metrics.deployment_frequency.total_deployments = df.get("total_deployments", 0)
        repo_metrics.dora_metrics.deployment_frequency.passed_clean = df.get("passed_clean", 0)

    # Populate security posture
    repo_metrics.security_posture.vulnerabilities.critical = security_data.get("vulnerabilities", {}).get("critical", 0)
    repo_metrics.security_posture.vulnerabilities.high = security_data.get("vulnerabilities", {}).get("high", 0)
    repo_metrics.security_posture.vulnerabilities.medium = security_data.get("vulnerabilities", {}).get("medium", 0)
    repo_metrics.security_posture.vulnerabilities.low = security_data.get("vulnerabilities", {}).get("low", 0)
    repo_metrics.security_posture.vulnerabilities.total = security_data.get("vulnerabilities", {}).get("total", 0)
    repo_metrics.security_posture.overall_score = security_data.get("overall_score", 0)
    repo_metrics.security_posture.risk_level = type('obj', (object,), {'value': security_data.get("risk_level", "unknown")})()

    # Security controls
    repo_metrics.security_posture.security_controls.coverage_pct = security_data.get("security_controls", {}).get("coverage_pct", 0)
    repo_metrics.security_posture.security_controls.implemented = security_data.get("security_controls", {}).get("implemented", 0)

    # Generate dashboard
    content = generate_executive_summary_markdown(repo_metrics, metrics_dir)

    # Save dashboard
    dashboard_file = metrics_dir / "dashboards" / "executive-summary.md"
    dashboard_file.parent.mkdir(parents=True, exist_ok=True)
    with open(dashboard_file, "w") as f:
        f.write(content)

    print(f"✅ Executive dashboard generated: {dashboard_file}")
    return dashboard_file

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 generate_dashboard_from_metrics.py <metrics_dir> <repo_name>")
        sys.exit(1)

    metrics_dir = Path(sys.argv[1])
    repo_name = sys.argv[2]

    load_and_generate(metrics_dir, repo_name)
