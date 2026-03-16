#!/bin/bash
# Collect metrics for all recently scanned repos

set -e

JARVIS_ROOT=~/Cursor_Projects/JARVIS
PROJECTS_ROOT=~/Cursor_Projects/Projects

# Array of project names
projects=(
    "DFH-dbk-ts-pipeline-batch-importer-Security-Assessment"
    "DFH-dbk-account-preferences-deploy-resources-nonprod-Security-Assessment"
    "DFH-dbk-cbs2-Security-Assessment"
    "DFH-Instant-Payments-Security-Assessment"
    "DFH-dbk-niis-c-jha-symitar-symxchange-Security-Assessment"
    "DFH-dbk-psa-application-automatedsavings-Security-Assessment"
)

# Repo names for time-series
repos=(
    "dfh-digital-insight/dbk-ts-pipeline-batch-importer"
    "dfh-digital-insight/dbk-account-preferences-deploy-resources-nonprod"
    "dfh-digital-insight/dbk-cbs2"
    "dfh-digital-insight/dbk-mm-instant-payments"
    "dfh-digital-insight/dbk-niis-c-jha-symitar-symxchange"
    "dfh-digital-insight/dbk-psa-application-automatedsavings"
)

cd "$JARVIS_ROOT"

for i in "${!projects[@]}"; do
    project="${projects[$i]}"
    repo="${repos[$i]}"

    # Convert repo name for artifacts path
    artifacts_repo=$(echo "$repo" | sed 's/\//-/g')

    project_dir="$PROJECTS_ROOT/$project"
    artifacts_dir="$project_dir/security-scan-repos/$artifacts_repo/artifacts"
    repo_dir="$project_dir/security-scan-repos/$artifacts_repo/repo"
    metrics_dir="$project_dir/metrics"

    echo "=== Processing $project ==="

    if [ ! -d "$artifacts_dir" ]; then
        echo "  ❌ Artifacts not found: $artifacts_dir"
        continue
    fi

    # Calculate DORA metrics
    echo "  📊 Calculating DORA metrics..."
    python3 Automation/calculate_dora_metrics.py \
        --artifacts-dir "$artifacts_dir" \
        --repo-path "$repo_dir" \
        --output "$metrics_dir/dora-metrics.json" 2>&1 | grep -v "DeprecationWarning" || true

    # Extract security metrics
    echo "  🔒 Extracting security metrics..."
    python3 Automation/extract_security_metrics.py \
        --artifacts-dir "$artifacts_dir" \
        --repo-path "$repo_dir" \
        --output "$metrics_dir/security-posture.json" 2>&1 | grep -v "DeprecationWarning" || true

    # Create time-series entry
    echo "  📈 Creating time-series entry..."
    python3 -c "
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, '$JARVIS_ROOT')
from Automation.metrics_time_series import TimeSeriesStorage
from Automation.dora_security_models import TimeSeriesDataPoint

# Load metrics
with open('$metrics_dir/dora-metrics.json') as f:
    dora_data = json.load(f)

with open('$metrics_dir/security-posture.json') as f:
    security_data = json.load(f)

# Create data point
data_point = TimeSeriesDataPoint(
    timestamp=datetime.now().isoformat() + 'Z',
    dora={
        'deployment_frequency': {'rate': dora_data.get('deployment_frequency', {}).get('pass_rate', 0)},
        'lead_time': {'critical': dora_data.get('lead_time_for_changes', {}).get('critical', {}).get('mean_days', 0)},
        'change_failure_rate': {'rate': dora_data.get('change_failure_rate', {}).get('regression_rate_pct', 0)},
        'mttr': {'critical': dora_data.get('mean_time_to_restore', {}).get('critical_exploits', {}).get('mean_hours', 0)}
    },
    security={
        'critical': security_data.get('vulnerabilities', {}).get('critical', 0),
        'high': security_data.get('vulnerabilities', {}).get('high', 0),
        'medium': security_data.get('vulnerabilities', {}).get('medium', 0),
        'low': security_data.get('vulnerabilities', {}).get('low', 0),
        'total': security_data.get('vulnerabilities', {}).get('total', 0),
        'overall_score': security_data.get('overall_score', 0)
    },
    metadata={
        'scan_coverage': security_data.get('scan_coverage', {}).get('coverage_score', 0),
        'control_coverage': security_data.get('security_controls', {}).get('coverage_pct', 0)
    }
)

# Store in time series
storage = TimeSeriesStorage(Path('$metrics_dir'))
storage.add_data_point(data_point, '$repo')
print('  ✅ Time-series entry created')
" 2>&1 | grep -v "DeprecationWarning" || true

    echo "  ✅ Complete!"
    echo
done

echo "🎉 All metrics collected!"
