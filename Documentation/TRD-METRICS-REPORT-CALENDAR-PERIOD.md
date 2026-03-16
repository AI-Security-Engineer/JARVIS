# TRD: Metrics Report for Calendar Period

**Technical Requirements Document**
**JARVIS Framework – Metrics Report**
**Companion to:** PRD-METRICS-REPORT-CALENDAR-PERIOD.md

---

## 1. Entry Points

| Entry Point | Purpose |
|-------------|---------|
| `Automation/generate_metrics_report.py` | User-facing script; delegates to aggregate_org_metrics. |
| `Automation/aggregate_org_metrics.py` | Core logic: discovery, period loaders, aggregation, CLI. |

---

## 2. CLI Arguments (aggregate_org_metrics / generate_metrics_report)

| Argument | Required | Description |
|----------|----------|-------------|
| `--org-name` | No (default DFH) | Organization name. |
| `--output` | No | Output JSON path. |
| `--format` | No (default json) | `json` or `summary`. |
| `--month` | No | Calendar month YYYY-MM (e.g. 2026-01). No repo required. |
| `--start` | No* | Start date YYYY-MM-DD (*required if --end used). |
| `--end` | No* | End date YYYY-MM-DD (*required if --start used). |

No `--repo` argument: report is organization-wide; period selects which time-series data to aggregate.

---

## 3. Validation (Before Claim)

- **Month:** `validate_month(year_month)` – regex `^\d{4}-\d{2}$`, month 01–12.
- **Date:** `validate_date(date_str)` – regex `^\d{4}-\d{2}-\d{2}$`, valid calendar date.
- **Range:** If `--start` or `--end` provided, both required; `start <= end`.

Invalid input → exit code 1, error message to stderr.

---

## 4. Data Flow

1. Discover projects: `discover_assessment_projects()` → all `*Security-Assessment*` dirs under PROJECTS_DIR with a `metrics/` directory.
2. Load metrics per project:
   - If `--month`: `load_metrics_for_month(project_dir, year_month)` → read `metrics/time-series/YYYY-MM.json`, use latest data point in month.
   - If `--start`/`--end`: `load_metrics_for_date_range(project_dir, start_date, end_date)` → `TimeSeriesStorage.get_date_range()`, use latest point in range.
   - Else: `load_latest_metrics(project_dir)` → latest month, latest point.
3. Aggregate: `aggregate_dora_metrics()`, `aggregate_security_posture()`, `identify_high_risk_repos()`, etc.
4. Output: `OrganizationMetrics` → JSON or summary text.

---

## 5. Logging

- **Module:** `Automation/logging_utility.JarvisLogger` (context `aggregate_org_metrics`).
- **Locations:** `Shared-Outputs/logs/operations`, `Shared-Outputs/logs/errors`.
- **Usage:** INFO for discovery/aggregation steps; ERROR/CRITICAL for validation and runtime failures (also to stderr).

---

## 6. Enforcement Tests

- **Suite:** `tests/test_metrics_report_calendar_period.py` (unittest).
- **Runner:** `python3 Automation/test-metrics-report-calendar-period.py` or `python3 -m pytest tests/test_metrics_report_calendar_period.py -v`.
- **Enforcement:** Validation rules (validate_month, validate_date), CLI exit codes, and output contract are enforced by assertions. Removing or weakening validation causes test failures. No requirement is stated without a failing test when violated.
- **Classes:** TestValidateMonthEnforcement, TestValidateDateEnforcement, TestCLIValidationEnforcement, TestCLISuccessEnforcement, TestCalculateOrgMetricsEnforcement, TestNoRepoRequiredEnforcement.
