# Assessment Time-Stamping and Historical Trending

**JARVIS Framework - ONE REPO = ONE FOLDER Implementation**

## Overview

When an existing repo folder exists, JARVIS automatically:
- ✅ Updates findings with new time-stamped reports
- ✅ Preserves all historical data
- ✅ Enables trend analysis over time
- ✅ Tracks progress and improvements

**Key Principle**: Each repository has ONE folder, but UNLIMITED time-stamped assessments within that folder.

## How It Works

### 1. Time-Stamped File Naming

All assessment outputs use standardized time-stamped filenames:

```
Format: {base-name}-{YYYYMMDD-HHMMSS}.{extension}

Examples:
  initial-assessment-20260212-120000.md
  security-scan-20260212-153045.json
  findings-report-20260212-220000.md
  dora-metrics-20260212-223000.json
```

### 2. Assessment History Tracking

Every assessment automatically creates an entry in `assessment-history.json`:

```json
{
  "project": "DBK-cbs2-Security-Assessment",
  "created": "2026-02-12T08:30:00Z",
  "last_updated": "2026-02-12T22:30:00Z",
  "total_assessments": 3,
  "assessments": [
    {
      "timestamp": "2026-02-12T08:30:00Z",
      "readable_time": "2026-02-12 08:30:00 UTC",
      "type": "initial_assessment",
      "findings": {
        "has_security_policy": 1,
        "has_codeowners": 1,
        "has_dependabot": 0,
        "branch_protection": 1
      },
      "metadata": {
        "accessible": true,
        "has_readme": true
      }
    },
    {
      "timestamp": "2026-02-12T21:45:00Z",
      "readable_time": "2026-02-12 21:45:00 UTC",
      "type": "security_scan",
      "findings": {
        "critical": 12,
        "high": 45,
        "medium": 89,
        "low": 156,
        "total": 302
      },
      "metadata": {
        "dora_score": 65.3,
        "security_score": 42.5,
        "maturity_level": "Medium"
      }
    },
    {
      "timestamp": "2026-02-12T22:30:00Z",
      "readable_time": "2026-02-12 22:30:00 UTC",
      "type": "security_scan",
      "findings": {
        "critical": 8,
        "high": 42,
        "medium": 87,
        "low": 155,
        "total": 292
      },
      "metadata": {
        "dora_score": 68.7,
        "security_score": 47.2,
        "maturity_level": "Medium"
      }
    }
  ]
}
```

### 3. Folder Structure Over Time

```
~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment/
├── assessment-history.json                    # ← Tracks ALL assessments
├── README.md
├── reports/
│   ├── initial-assessment-20260212-083000.md  # ← Time-stamped
│   ├── initial-assessment-20260212-083000.json
│   ├── findings-report-20260212-214500.md     # ← First scan
│   ├── findings-report-20260212-223000.md     # ← Second scan (45 min later)
│   └── trend-analysis-20260212-223000.md      # ← Shows improvement!
├── security-scan-repos/
│   └── dfh-digital-insight-dbk-cbs2/
│       └── artifacts/
│           ├── semgrep.json                   # ← Latest scan results
│           ├── trivy.json
│           └── scan-manifest.json
├── metrics/
│   ├── time-series/
│   │   └── 2026-02.json                       # ← Monthly aggregation
│   ├── dashboards/
│   │   ├── executive-summary-20260212-214500.md
│   │   └── executive-summary-20260212-223000.md
│   └── trends/
│       └── vulnerability-trends-2026-02.json
└── deliverables/
    ├── security-assessment-20260212.docx      # ← Final deliverable
    └── executive-summary-20260212.pdf
```

## Trending and Historical Analysis

### Automatic Trend Generation

The `assessment_timestamping.py` module provides automatic trend analysis:

```bash
# Generate trend report for a project
python3 Automation/assessment_timestamping.py \
  ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment
```

**Output Example**:
```markdown
# Assessment Trend Report: DBK-cbs2-Security-Assessment

**Total Assessments:** 3
**First Assessment:** 2026-02-12T08:30:00Z
**Last Updated:** 2026-02-12T22:30:00Z

## Assessment History

| Date | Type | Critical | High | Medium | Low |
|------|------|----------|------|--------|-----|
| 2026-02-12 08:30:00 UTC | initial_assessment | 0 | 0 | 0 | 0 |
| 2026-02-12 21:45:00 UTC | security_scan | 12 | 45 | 89 | 156 |
| 2026-02-12 22:30:00 UTC | security_scan | 8 | 42 | 87 | 155 |

## Trend Analysis

- **Critical**: 📉 decreased (12 → 8, change: -4)
- **High**: 📉 decreased (45 → 42, change: -3)
- **Medium**: 📉 decreased (89 → 87, change: -2)
- **Low**: 📉 decreased (156 → 155, change: -1)
```

### Programmatic Trend Access

```python
from assessment_timestamping import get_assessment_history, get_trend_summary

# Get full history
history = get_assessment_history(project_path)
print(f"Total assessments: {history['total_assessments']}")

# Get trend for specific severity
critical_trend = get_trend_summary(project_path, "critical")
for point in critical_trend:
    print(f"{point['readable_time']}: {point['count']} critical issues")
```

## Usage Workflows

### Workflow 1: Initial Assessment + First Scan

```bash
# Step 1: Initial assessment (creates project folder)
python3 Automation/assess-github-repo.py \
  dfh-digital-insight/dbk-cbs2 \
  --project-folder

# ✓ Creates: initial-assessment-20260212-120000.md
# ✓ Creates: assessment-history.json (entry #1)

# Step 2: Security scan (uses same folder)
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate

# ✓ Creates: security-scan-20260212-123000.json
# ✓ Updates: assessment-history.json (entry #2)
# ✓ Creates: metrics/time-series/2026-02.json
```

### Workflow 2: Reassessment (3 Months Later)

```bash
# Developer reports: "We fixed the critical issues!"

# Run another scan (uses SAME folder)
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate

# ✓ Creates: security-scan-20260512-140000.json
# ✓ Updates: assessment-history.json (entry #3)
# ✓ Updates: metrics/time-series/2026-05.json (new month!)

# Generate trend report
python3 Automation/assessment_timestamping.py \
  ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment

# ✓ Shows improvement: Critical 12 → 8 → 2 🎉
```

### Workflow 3: Continuous Monitoring

```bash
# Schedule weekly scans (cron or systemd timer)
0 2 * * 1 python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate

# Each scan:
# - Creates new time-stamped reports
# - Updates assessment history
# - Adds to metrics time-series
# - Enables week-over-week trend analysis
```

## Benefits

### 1. Progress Tracking

**Before** (Manual Tracking):
```
Projects/
├── dbk-cbs2-initial/
├── dbk-cbs2-feb/
├── dbk-cbs2-mar/
└── dbk-cbs2-apr/
```
❌ Hard to compare
❌ No automatic trends
❌ Manual consolidation needed

**After** (ONE REPO = ONE FOLDER):
```
Projects/DBK-cbs2-Security-Assessment/
├── assessment-history.json  ← Automatic tracking
├── reports/
│   ├── findings-2026-02-12.md
│   ├── findings-2026-03-15.md
│   └── findings-2026-04-10.md
└── metrics/time-series/
    ├── 2026-02.json
    ├── 2026-03.json
    └── 2026-04.json
```
✅ Easy comparison
✅ Automatic trends
✅ Built-in historical analysis

### 2. Compliance Evidence

**NIST CSF 2.0 / FFIEC Requirements**:
- ✅ Track security posture over time
- ✅ Document remediation efforts
- ✅ Demonstrate continuous improvement
- ✅ Provide audit trail

**Example Audit Evidence**:
```
Q: "How has your security posture improved?"
A: *Shows assessment-history.json*
   - Critical vulnerabilities: 45 → 8 (82% reduction)
   - Time to remediate: Improved from 45 days to 12 days
   - DORA score: 42.5 → 68.7 (62% improvement)
```

### 3. Executive Reporting

**Time-Stamped Deliverables**:
```
deliverables/
├── executive-summary-2026-02-12.pdf  ← Q1 report
├── executive-summary-2026-05-15.pdf  ← Q2 report
└── executive-summary-2026-08-10.pdf  ← Q3 report
```

**Trend Dashboards**:
- Quarter-over-quarter improvement
- Security investment ROI
- Risk reduction metrics
- DORA maturity progression

### 4. Developer Feedback Loop

Developers can see their impact:

```bash
# After fixing issues, run scan
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate

# Output shows comparison to previous scan:
#   Critical: 12 → 8 (-4) 📉
#   High: 45 → 42 (-3) 📉
#   Security Score: 42.5 → 47.2 (+4.7) 📈
```

## Standard Naming Conventions

### Report Types

| Type | Filename Pattern | Example |
|------|-----------------|---------|
| Initial Assessment | `initial-assessment-{timestamp}` | `initial-assessment-20260212-120000.md` |
| Reassessment | `reassessment-{timestamp}` | `reassessment-20260512-140000.md` |
| Security Scan | `security-scan-{timestamp}` | `security-scan-20260212-153000.json` |
| Findings Report | `findings-report-{timestamp}` | `findings-report-20260212-220000.md` |
| Executive Summary | `executive-summary-{timestamp}` | `executive-summary-20260212-223000.md` |
| Compliance Report | `compliance-report-{timestamp}` | `compliance-report-20260212-225000.pdf` |
| DORA Metrics | `dora-metrics-{timestamp}` | `dora-metrics-20260212-230000.json` |

### Timestamp Format

- **File Naming**: `YYYYMMDD-HHMMSS` (e.g., `20260212-223045`)
- **ISO 8601**: `YYYY-MM-DDTHH:MM:SSZ` (e.g., `2026-02-12T22:30:45Z`)
- **Readable**: `YYYY-MM-DD HH:MM:SS UTC` (e.g., `2026-02-12 22:30:45 UTC`)

## API Reference

### `assessment_timestamping.py`

```python
from assessment_timestamping import (
    get_timestamp,
    get_timestamped_filename,
    get_standard_filename,
    create_assessment_history_entry,
    get_assessment_history,
    get_trend_summary,
    generate_trend_report
)

# Get current timestamp
timestamp = get_timestamp("file")  # "20260212-223045"
timestamp = get_timestamp("iso")   # "2026-02-12T22:30:45Z"

# Generate time-stamped filename
filename = get_timestamped_filename("report", "md")
# Returns: "report-20260212-223045.md"

# Get standardized filename
filename = get_standard_filename("security_scan", "json")
# Returns: "security-scan-20260212-223045.json"

# Create assessment history entry
history_file = create_assessment_history_entry(
    project_path,
    "security_scan",
    {"critical": 8, "high": 42, "medium": 87, "low": 155},
    {"dora_score": 68.7, "security_score": 47.2}
)

# Get assessment history
history = get_assessment_history(project_path)

# Get trend for specific severity
trend = get_trend_summary(project_path, "critical")

# Generate markdown trend report
report = generate_trend_report(project_path)
```

## Integration with DevSecOps Metrics

Time-stamping integrates seamlessly with the DevSecOps Metrics System:

1. **Assessment History** (`assessment-history.json`):
   - High-level tracking of all assessments
   - Quick trend summary
   - Cross-assessment comparison

2. **Metrics Time-Series** (`metrics/time-series/YYYY-MM.json`):
   - Detailed monthly metrics
   - DORA metrics tracking
   - Security posture progression

3. **Dashboards** (`metrics/dashboards/`):
   - Time-stamped dashboard snapshots
   - Executive summaries
   - Audit evidence reports

## Best Practices

### 1. Always Use `--project-folder` Flag

```bash
# ✅ Good - Automatic time-stamping and history tracking
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 --project-folder

# ❌ Bad - No time-stamping, no history tracking
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2
```

### 2. Regular Assessments

- **Weekly**: Continuous integration scans
- **Monthly**: Comprehensive security assessments
- **Quarterly**: Executive reports and trend analysis

### 3. Preserve All Historical Data

- ✅ Keep all time-stamped reports
- ✅ Never delete `assessment-history.json`
- ✅ Archive old reports to `Archive/` if needed, but keep history file

### 4. Generate Trend Reports

```bash
# Before quarterly review, generate trend report
python3 Automation/assessment_timestamping.py \
  ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment \
  > quarterly-trend-report.md
```

## Troubleshooting

### Issue: Missing History File

**Problem**: `assessment-history.json` not found

**Solution**: History is created automatically on first assessment with `--project-folder` flag. Run:
```bash
python3 Automation/assess-github-repo.py dfh-digital-insight/dbk-cbs2 --project-folder
```

### Issue: Trend Not Showing Improvement

**Problem**: Multiple scans but trend shows no change

**Solution**: Check if scans are using same project folder:
```bash
python3 Automation/assessment_folder_registry.py --validate
```

### Issue: Time-Stamped Files Accumulating

**Problem**: Too many time-stamped files in `reports/`

**Solution**: This is expected! Archive old reports:
```bash
mkdir -p ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment/Archive/2026-Q1
mv ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment/reports/*-2026-01-*.* Archive/2026-Q1/
mv ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment/reports/*-2026-02-*.* Archive/2026-Q1/
mv ~/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment/reports/*-2026-03-*.* Archive/2026-Q1/
```

## Summary

✅ **Time-Stamped Reports**: All outputs use standardized time-stamps
✅ **Assessment History**: Automatic tracking in `assessment-history.json`
✅ **Trend Analysis**: Built-in trend reports and analysis tools
✅ **ONE REPO = ONE FOLDER**: Each repo has one folder, unlimited assessments
✅ **Historical Data**: All data preserved for compliance and trending
✅ **Developer Feedback**: Clear visibility into remediation impact

**Result**: Comprehensive historical tracking and trending analysis that demonstrates continuous security improvement over time.

---

**See Also**:
- `Documentation/ONE-REPO-ONE-FOLDER-ENFORCEMENT.md`
- `Documentation/DEVSECOPS-METRICS-IMPLEMENTATION-COMPLETE.md`
- `Automation/assessment_timestamping.py`
