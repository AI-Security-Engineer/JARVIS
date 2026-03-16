#!/usr/bin/env python3
"""
JARVIS Framework - Metrics Report (Calendar Period or Latest)

Generates organization-wide metrics report. No --repo required.
Use --month or --start/--end for a calendar period (e.g. January, February).

Examples:
  # Metrics for January 2026 (no repo)
  python3 Automation/generate_metrics_report.py --month 2026-01 --output Shared-Outputs/org-metrics-2026-01.json

  # Metrics for February 2026
  python3 Automation/generate_metrics_report.py --month 2026-02 --format summary

  # Metrics for a date range
  python3 Automation/generate_metrics_report.py --start 2026-01-01 --end 2026-01-31 --output report.json

  # Latest metrics across all projects (no period)
  python3 Automation/generate_metrics_report.py --org-name DFH --format summary

Delegates to aggregate_org_metrics.py. See Documentation/PRD-METRICS-REPORT-CALENDAR-PERIOD.md.
"""

import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))


def main() -> int:
    # Delegate to aggregate_org_metrics (same CLI for calendar period and latest)
    from Automation.aggregate_org_metrics import main as aggregate_main
    return aggregate_main()


if __name__ == "__main__":
    sys.exit(main())
