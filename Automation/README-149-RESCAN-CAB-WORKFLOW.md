# 149 Repos Rescan + CAB Report Workflow

Per plan: **149 Repos Rescan + Criticals Contact List + CAB Report**.

## Scripts (in order)

1. **Phase 1 — Build rescan manifest**
   `python3 Automation/build_rescan_manifest_from_folders.py`
   Writes `Shared-Outputs/rescan-149-manifest-YYYYMMDD.json` (or `--output <path>`).

2. **Phase 2 — Batch rescan**
   Load credentials, then run:
   ```bash
   source Automation/load-credentials.sh
   python3 Automation/batch_assess_from_manifest.py \
     --manifest Shared-Outputs/rescan-149-manifest-YYYYMMDD.json \
     --max-parallel 4 \
     --pipeline-args "--correlate --category protect/repo-audit"
   ```
   Each repo gets updated `scan-manifest.json` and `deliverables/critical-findings-contacts.md` + `.csv`.

3. **Phase 3 — Aggregate repos with criticals**
   After Phase 2 completes:
   `python3 Automation/aggregate_repos_with_criticals.py`
   Writes `Shared-Outputs/cab-critical-repos-YYYYMMDD.json`.

4. **Phase 4 — CAB report**
   `python3 Automation/generate_cab_critical_findings_report.py`
   Reads the aggregate JSON, writes Markdown + Word to `~/Cursor_Projects/Projects/protect/repo-audit/DFH-CAB-Critical-Findings-Report-2026-03-09.md` (and `.docx`).

## After batch rescan completes

Run Phase 3 and 4 to refresh the CAB report with current critical counts and contacts:

```bash
python3 Automation/aggregate_repos_with_criticals.py
python3 Automation/generate_cab_critical_findings_report.py
```

## Batch log

If the batch was started in the background, check:
`Shared-Outputs/logs/batch-rescan-149-*.log`
Final batch manifest: `Shared-Outputs/batch-run-YYYYMMDD-HHMM-manifest.json`.
