# Security Scan Automation — JARVIS Framework Alignment

**Created:** 2026-01-29
**Automation:** `Automation/run-security-scan-pipeline.py`, `Automation/security-scan-unified-workflow.py`
**Purpose:** Confirm the new security scan automation is aligned with JARVIS Framework rules.

---

## Capability Discovery

- **Run:** `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
- **Result:** No existing "security scan pipeline" or "unified OSS tool workflow" in capability report or Automation/. The automation is **net new** and does not duplicate existing functionality.

---

## Alignment Checklist

| Rule / Principle | Status | Notes |
|------------------|--------|--------|
| **Framework-first** | ✅ | Uses existing `load-credentials.sh`, single credential source (`jarvis-credentials/credentials.env`), existing `trivy.yaml`, and same token pattern as `assess-github-repo.py` (GITHUB_ENTERPRISE_ADMIN_TOKEN / GITHUB_WORK_TOKEN). Does not recreate any existing pipeline. |
| **Credentials — single source** | ✅ | Token from environment only; caller must `source Automation/load-credentials.sh` (which sources `jarvis-credentials/credentials.env`). No tokens in code or config. |
| **File organization** | ✅ | **Assessments as Projects:** Use `--project-name` so outputs go to **`~/Cursor_Projects/Projects/<ProjectName>/`** (README.md, unified-report.json, unified-report.md, security-scan-repos/). Without `--project-name`, outputs go to Shared-Outputs/ (legacy). Scripts live in **Automation/**. |
| **Critical path** | ✅ | With `--project-name`, deliverables go to `~/Cursor_Projects/Projects/` (outside JARVIS workspace). No project files under `JARVIS/Projects/`. |
| **Step 3.1 Script development** | ✅ (N/A) | Applies to **shell scripts** ("All shell scripts MUST follow…", "based on `Automation/script-template.sh`"). This automation is **Python** (`.py`). Python scripts are not required to use the bash template. Error handling (exit codes, stderr), input validation (repo format, token presence), and clear error messages are in place. |
| **Step 3 Testing** | ✅ | Tests in `tests/test_security_scan_pipeline.py`: `build_manifest` structure and finding counts, `get_github_token` env resolution. Run: `python3 -m pytest tests/test_security_scan_pipeline.py -v`. Results can be saved to `test-reports/` with `--junitxml=test-reports/security-scan-pipeline.xml`. |
| **Step 2 Backup-first** | ✅ | New files only (no modification of existing core files). Backup required only before changing existing Automation/core files. |
| **Compliance / SecDevOps** | ✅ | Security scanning supports NIST CSF 2.0 DETECT; automation is consistent with SecDevOps (SAST, SCA, SBOM). |
| **Don’t recreate** | ✅ | Verified via capability discovery; no overlapping security-scan-unified workflow in JARVIS. |

---

## Optional Improvements (Non-blocking)

- **Logging:** Optionally integrate `jarvis_common.logging.JarvisLogger` or `Automation/logging_utility.py` for audit logs under `Shared-Outputs/logs/` (other Automation Python scripts use JarvisLogger where needed).
- **Test coverage:** Expand tests for edge cases (missing token, invalid repo, Trivy/Semgrep not installed) and document in `test-reports/` when run.

---

## Summary

The security scan automation is **aligned** with JARVIS Framework rules: single credential source, framework-first use of existing patterns, correct file organization (Shared-Outputs, Automation/), and no duplication of existing capabilities. Step 3.1 applies to shell scripts; this automation is Python. Testing requirement is addressed with the added test module.
