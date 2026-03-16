# PRD: Metrics Report for Calendar Period (No Repo Required)

**Product Requirements Document**
**JARVIS Framework – Metrics Report**
**Version:** 1.0
**Status:** Implemented

---

## 1. Purpose

Enable organization-wide metrics reporting for a **calendar period** (e.g. January, February) **without requiring a repo flag**. Users can request metrics for a specific month or date range; the system discovers all assessment projects and aggregates time-series metrics for that period.

---

## 2. Requirements

### 2.1 Functional

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1 | The metrics report SHALL run without `--repo`. | Must |
| FR-2 | The metrics report SHALL support a calendar month via `--month YYYY-MM` (e.g. 2026-01, 2026-02). | Must |
| FR-3 | The metrics report SHALL support a date range via `--start YYYY-MM-DD` and `--end YYYY-MM-DD`. | Must |
| FR-4 | When a period is specified, aggregation SHALL use time-series data from each project’s `metrics/time-series/YYYY-MM.json` for that period. | Must |
| FR-5 | When no period is specified, behavior SHALL remain “latest metrics” across all projects (current behavior). | Must |
| FR-6 | Output SHALL be JSON (with optional `--output`) or summary text (`--format summary`). | Must |

### 2.2 Non-Functional (JARVIS SDLC)

| ID | Requirement | Priority |
|----|-------------|----------|
| NFR-1 | Script SHALL use structured logging (e.g. `Automation/logging_utility.py` JarvisLogger) to `Shared-Outputs/logs/`. | Must |
| NFR-2 | Script SHALL validate inputs (e.g. YYYY-MM, YYYY-MM-DD) before use (validation-before-claim). | Must |
| NFR-3 | Script SHALL use clear error messages and exit codes (0 success, 1 validation/run error). | Must |
| NFR-4 | Success criteria and validation SHALL be documented and checked by a test/validation script. | Must |

---

## 3. Success Criteria

1. **Run without repo:** `python3 Automation/generate_metrics_report.py --month 2026-01` completes without requiring `--repo` and produces org-wide metrics for January 2026.
2. **Run for February:** `python3 Automation/generate_metrics_report.py --month 2026-02 --format summary` prints a summary for February 2026.
3. **Run for date range:** `python3 Automation/generate_metrics_report.py --start 2026-01-01 --end 2026-01-31 --output out.json` writes JSON to `out.json` with metrics for that range.
4. **Validation:** Invalid `--month` or `--start`/`--end` (e.g. bad format, start > end) returns exit code 1 and a clear error message.
5. **Logging:** Key steps (discovery, aggregation, errors) are written to the framework log (operations/errors as appropriate).
6. **Enforcement:** Requirements are enforced by unit/integration tests in `tests/test_metrics_report_calendar_period.py`. Run: `python3 -m pytest tests/test_metrics_report_calendar_period.py -v` or `python3 Automation/test-metrics-report-calendar-period.py`. A failed assertion fails the run (exit 1). No rule or requirement is stated without enforcement.

---

## 4. Technical Approach

- **Entry point:** `Automation/generate_metrics_report.py` (delegates to `aggregate_org_metrics.py`).
- **Core logic:** `Automation/aggregate_org_metrics.py`:
  - `load_metrics_for_month(project_dir, year_month)` – load a single month from each project’s time-series.
  - `load_metrics_for_date_range(project_dir, start_date, end_date)` – load data points in range.
  - `calculate_org_metrics(..., year_month=, start_date=, end_date=)` – when period is set, use period loaders; else use latest.
- **Validation:** `validate_month()`, `validate_date()`; both `--start` and `--end` required when either is used.
- **Logging:** `JarvisLogger` (context `aggregate_org_metrics`); INFO for steps, ERROR for validation/runtime failures.

---

## 5. References

- JARVIS Rule 06: Validation before claim (`.cursor/rules/06-validation-before-claim.md`).
- JARVIS Script SDLC: `.cursorrules` Step 3.1 (logging, error handling, validation, PRD, success criteria, testing).
- Time-series storage: `Automation/metrics_time_series.py` (YYYY-MM.json).
- Org metrics: `Automation/aggregate_org_metrics.py`.
