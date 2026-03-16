# Rule 30 — FFIEC Scan Run Retention and Attestation

## Requirement

- **Timestamped run directories:** Scan runs MUST be stored in timestamped run directories: `security-scan-repos/<owner>-<repo>/scan-runs/<run_id>/`, with run_id format `%Y%m%dT%H%M%SZ` (UTC).
- **Retention:** Artifacts, logs, and (where applicable) diagrams for a run MUST be retained under that run directory. No overwriting of raw evidence for FFIEC audit and attestation.
- **Traceability:** Reports and deliverables MUST reference the run_id (e.g. "Scan run: 20260313T064619Z") so that evidence is traceable to the retained artifact set.

## Implementation

- Pipeline: `Automation/run-security-scan-pipeline.py` writes to `scan-runs/<run_id>/artifacts/`, creates a "latest" symlink at `artifacts`, and records run_id in assessment history and manifest.
- Log capture: `Automation/run-assessment-scan.sh` copies the session log into the run directory as `scan.log`.
- Deliverables: `Automation/generate_security_assessment_deliverables.py` supports `--run-id <id|latest>` and includes run_id in the report and evidence README.
- Attestation: `Documentation/FFIEC-SCAN-RUN-ATTESTATION.md` and `Documentation/FFIEC-SCAN-RUN-MAPPING.md` describe the mapping for examiners.

## Platform Notes

The `artifacts →` symlink (pointing to the latest run's artifacts) is a **best-effort** convenience feature:
- **Linux / macOS:** Symlink is created automatically; works without any special configuration.
- **Windows (without Developer Mode):** Symlink creation raises `OSError errno 1314`. JARVIS catches
  this gracefully and prints a warning. FFIEC artifacts remain fully intact in
  `scan-runs/<run_id>/artifacts/` — no audit impact.
- **Windows (with Developer Mode or WSL2):** Symlink is created normally.

Auditors must reference the explicit run path (`scan-runs/<run_id>/`) for attestation;
reliance on the `artifacts →` symlink is optional.

See `Documentation/CROSS-PLATFORM-SETUP.md` and `Documentation/WINDOWS-WSL-SETUP.md`.

## References

- `Documentation/SCAN-RUN-SCHEMA.md` — Run directory schema and contract.
- `Documentation/CROSS-PLATFORM-SETUP.md` — Platform support matrix.
- `Documentation/WINDOWS-WSL-SETUP.md` — Windows WSL2 setup guide.
- `Automation/assessment_timestamping.py` — `get_run_path(project_path, run_id)` for attestation.
