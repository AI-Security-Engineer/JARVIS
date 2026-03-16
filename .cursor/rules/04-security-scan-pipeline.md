# Rule 04 — Security Scan Pipeline

**Platform entry points:**

| Platform | Entry point |
|----------|-------------|
| Linux / macOS | `source Automation/load-credentials.sh && ./Automation/run-assessment-scan.sh owner/repo [branch]` |
| Windows (native Python) | `python Automation/run-assessment-scan.py owner/repo [--branch BRANCH]` |
| Windows (WSL2) | `source Automation/load-credentials.sh && ./Automation/run-assessment-scan.sh owner/repo [branch]` |

**Preferred entry point (Linux/macOS):**
```bash
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo [branch]
```

**Preferred entry point (Windows native):**
```powershell
python Automation/run-assessment-scan.py owner/repo --branch main
```

**Manual pipeline (use `--project-folder` always):**
```bash
# Step 1: Scan
python3 Automation/run-security-scan-pipeline.py \
  --repo owner/repo \
  --project-folder --extended --correlate --age-tracker

# Step 2: COMPREHENSIVE stub
python3 Automation/generate_comprehensive_stub_from_scan.py \
  --project-dir ~/Cursor_Projects/Projects/{Project-Name}

# Step 3: Enhance (injects diagrams, compliance, CISO dashboard)
python3 Automation/enhance_assessment_reports.py \
  --project-dir ~/Cursor_Projects/Projects/{Project-Name}

# Step 4: Word conversion
python3 Automation/convert_all_md_to_word_with_mermaid.py \
  --path ~/Cursor_Projects/Projects/{Project-Name}/reports
```

**Parallel scan tools:** Semgrep, Trivy, OSV-Scanner, Syft run in parallel.
Manifest, correlation, metrics, and assessment history run after all scan tools complete.

**Output layout (FFIEC-auditable):** Each run is stored under `security-scan-repos/<owner>-<repo>/scan-runs/<run_id>/` with `artifacts/`, `scan.log`, and `run_id.txt`. A symlink `artifacts` points at the latest run's artifacts. See `Documentation/SCAN-RUN-SCHEMA.md` and Rule 30.

**Verification:** Final report MUST start with `<!-- JARVIS-ENHANCED: ... -->`.
