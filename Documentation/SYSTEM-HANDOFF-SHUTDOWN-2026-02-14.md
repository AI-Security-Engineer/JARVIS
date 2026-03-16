# JARVIS System Handoff — Shutdown

**Date:** 2026-02-14
**Purpose:** Handoff document for shutting down this system; use this to resume or hand off to another operator.

---

## 1. Workspace & Paths

| Item | Path |
|------|------|
| **JARVIS workspace** | `/home/jarvis/Cursor_Projects/JARVIS` |
| **Assessment projects** | `/home/jarvis/Cursor_Projects/Projects/` |
| **Credentials (env)** | `jarvis-credentials/credentials.env` |
| **Load credentials** | `source Automation/load-credentials.sh` |

Assessments follow **ONE REPO = ONE FOLDER**: each repo (and optional branch) has a single folder under `~/Cursor_Projects/Projects/*-Security-Assessment/`.

---

## 2. Session Summary (This Run)

Scans and reports were run for these repos (all under **dfh-digital-insight** unless noted):

- **accounts** @ commit `4e87e1fb` → `DFH-accounts-4e87e1fb-Security-Assessment`
- **dbk-psa-application-loanapplication** → `DFH-dbk-psa-application-loanapplication-Security-Assessment`
- **dbk-niis-c-fiserv-premier-communicator-open** → `DFH-dbk-niis-c-fiserv-premier-communicator-open-Security-Assessment`
- **dbk-niis-c-csi-nupoint-bridge** → `DFH-dbk-niis-c-csi-nupoint-bridge-Security-Assessment`
- **dbk-niis-c-fiserv-dna-coreapi** → `DFH-dbk-niis-c-fiserv-dna-coreapi-Security-Assessment`
- **dbk-psa-service-spectrum** (default branch; branch `gke-release/main` not found) → `DFH-dbk-psa-service-spectrum-Security-Assessment`
- **dbk-niis-c-diis** → `DFH-dbk-niis-c-diis-Security-Assessment`

**Pipeline change:** OSV-Scanner invocation fixed to `scan --format json .` (options before path) so JSON output parses correctly.

---

## 3. How to Run an Assessment (After Boot)

```bash
cd /home/jarvis/Cursor_Projects/JARVIS
source Automation/load-credentials.sh
python3 Automation/run-security-scan-pipeline.py --repo dfh-digital-insight/<repo-name> --project-folder --extended
```

For a **specific branch:** add `--branch "branch/name"`.
For a **specific commit:** add `--commit <full-sha>`.

Then generate threat models and sync reports:

```bash
python3 Automation/generate_iriusrisk_threat_models.py
python3 Automation/generate_threat_model_mermaid.py
python3 Automation/ensure_assessment_documentation.py --project-dir /home/jarvis/Cursor_Projects/Projects/<Assessment-Folder-Name>
```

---

## 4. Pre-Chat Protocol (When Starting a New Session)

1. **Tool bootstrap:** `python3 Automation/jarvis-tool-bootstrap.py --regen --quiet`
2. **Capability discovery:** `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
3. Review `.cursor/capability-report.json` and state discovery results before doing new work.

---

## 5. Known Limitations

- **ncr-digital-banking:** Current credentials do **not** have access. Repos under this org return "Repository not found" on clone.
- **Branch gke-release/main:** Not present in **dfh-digital-insight/dbk-psa-service-spectrum**; scan was run on default branch only.
- **OSV-Scanner:** For Java/Maven (e.g. pom.xml) repos, OSV often reports 0 packages; Trivy/Grype are the main SCA tools for those.

---

## 6. Safe Shutdown

- No special teardown is required. Commit and push any changes if desired; backups (if used) are under `Shared-Outputs/backups/` per JARVIS backup-first workflow.
- Assessment artifacts and reports live under `~/Cursor_Projects/Projects/`; they persist across shutdowns.

---

*End of handoff document.*
