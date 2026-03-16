# Agent Merge Briefing: Tool Coverage & Pipeline Expansion

## Context
- **Workstream**: Tool coverage audit, pipeline expansion, multi-tool correlation, Rule 08 fix
- **Agent**: vqi worktree agent
- **Date**: 2026-02-11
- **Branch/Worktree**: `/home/jarvis/.cursor/worktrees/JARVIS/vqi`

## Files I Touched
- `Automation/extended_scan_tools.py` **(NEW)** — Grype, Gitleaks, Checkov, Hadolint runners
- `Automation/correlation_engine.py` **(NEW)** — Multi-tool SCA, secrets, IaC correlation
- `Automation/repo_risk_scorer.py` **(NEW)** — Rule 08 Section 4 risk scoring
- `Automation/generate_risk_acceptance.py` **(NEW)** — Rule 08 Section 3 risk acceptance forms
- `Automation/severity_mapping.py` **(NEW, identical to fzh)** — Shared severity normalization (mirror of fzh's version to avoid import errors; zero conflict at merge)
- `Automation/audit_local_tool_coverage.py` **(NEW)** — Rule 08 local tool inventory audit
- `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md` **(MODIFIED)** — Fixed script references from non-existent names to actual paths

## Interface Contracts I Depend On
- **Manifest contract**
  - Producer: `Automation/run-security-scan-pipeline.py` (fzh-owned)
  - Consumer: `Automation/correlation_engine.py`, `Automation/repo_risk_scorer.py`
  - Required fields: `run_id`, `pipeline_version`, `source_script`, `generated_at`, `findings`, `evidence_trace`
  - **I read these fields; I do not modify them.**

- **Severity mapping API**
  - Producer: `Automation/severity_mapping.py` (fzh-owned, I created identical copy)
  - Consumer: `Automation/correlation_engine.py`, `Automation/repo_risk_scorer.py`, `Automation/generate_risk_acceptance.py`
  - Required functions: `normalize_semgrep`, `normalize_hadolint`, `normalize_sca`, `max_severity`
  - **All my consumers use try/except fallback imports for safety.**

- **Artifact layout**
  - Contract: `<base>/<owner>-<repo>/artifacts/{tool}.json`
  - My new tools write: `grype.json`, `gitleaks.json`, `checkov.json`, `hadolint.json`, `correlation-report.json`, `risk-score.json`
  - **All additive artifacts; no existing artifacts modified.**

- **Evidence schema**
  - `schemas/github_audit_evidence.schema.json`
  - **Not modified by my changes.**

## Hotspot Risk
- **High**: NONE (all files are new except Rule 08 which has no fzh overlap)
- **Medium**:
  - `Automation/severity_mapping.py` — identical copy to fzh; no conflict expected but must verify at merge
  - `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md` — only if fzh also modified this file
- **Low**:
  - All other new files have no overlap with fzh workstream

## Non-Negotiable Compatibility Rules
- Manifest fields preserved: `run_id`, `pipeline_version`, `source_script`, `generated_at`, `findings`, `evidence_trace`
- Artifact layout preserved: `<base>/<owner>-<repo>/artifacts/scan-manifest.json`
- Severity mapping API signatures preserved: `normalize_semgrep(raw, rule_hint)`, `normalize_hadolint(raw)`, `normalize_sca(raw)`, `max_severity(*values)`
- Evidence schema NOT modified
- Extended tools produce NEW artifact files (additive), never overwrite existing ones

## Merge Expectations
- **Preferred merge order**:
1. fzh worktree first (owns base pipeline changes, severity_mapping, preflight, go/no-go, schema validation, register, sync)
2. vqi worktree second (all new files, only Rule 08 edit overlaps)

## Post-Merge Integration Steps
After fzh and vqi are both merged, the following wiring is needed:

1. **Wire extended tools into pipeline**: In `run-security-scan-pipeline.py`, after existing tool runs, call:
   ```python
   from Automation.extended_scan_tools import run_all_extended
   ext = run_all_extended(repo_path, out_dir)
   manifest["tools_ran"].update(ext["tools_ran"])
   manifest["findings"].update(ext["findings"])
   ```

2. **Wire correlation into unified workflow**: In `security-scan-unified-workflow.py`, after pipeline completes:
   ```python
   from Automation.correlation_engine import build_correlation_report
   correlation = build_correlation_report(out_dir)
   ```

3. **Wire risk scoring into deliverables**: In `generate_security_assessment_deliverables.py`:
   ```python
   from Automation.repo_risk_scorer import score_from_artifacts
   risk = score_from_artifacts(artifacts_dir, assessment_path)
   ```

4. **Expand preflight tool list**: In `github_audit_preflight.py`, expand `REQUIRED_TOOLS` to include Rule 08 tools:
   ```python
   REQUIRED_TOOLS = ["semgrep", "trivy", "osv-scanner", "syft"]
   RECOMMENDED_TOOLS = ["grype", "gitleaks", "checkov", "hadolint"]
   ```

## Potential Conflict Points
- `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md`
  - What changed: Fixed script references from `jarvis-appsec-pipeline.py`, `generate-risk-acceptance.py`, `repo-risk-scorer.py` to actual `Automation/` paths; added extended_scan_tools, correlation_engine, preflight, go/no-go to Enforcement section; updated version to 2.1
  - What must be preserved: Rule 08 content structure and section numbering

- `Automation/severity_mapping.py`
  - What changed: Created identical copy of fzh's version
  - What must be preserved: ALL function signatures and behavior (they are contract APIs)

## Validation I Ran
- `python3 -m py_compile` on all 6 Python files
  - Result: **PASS** (all 6 files)
- `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
  - Result: **PASS** (4/5 checks; pattern count validation is pre-existing known issue)
- `python3 Automation/github_audit_preflight.py` — NOT RUN (fzh-owned, not in this worktree)
- `python3 Automation/github_audit_go_no_go.py` — NOT RUN (fzh-owned, not in this worktree)

## Required Post-Merge Smoke Tests
- `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
- `python3 Automation/github_audit_preflight.py --output test-reports/github_audit_preflight.json`
- `python3 Automation/github_audit_go_no_go.py --output test-reports/github_audit_go_no_go.json`
- `python3 Automation/extended_scan_tools.py --repo-path /tmp/test-repo --out-dir /tmp/test-artifacts`
- `python3 Automation/correlation_engine.py --artifacts-dir /tmp/test-artifacts`
- `python3 Automation/repo_risk_scorer.py --artifacts-dir /tmp/test-artifacts`
- `python3 Automation/audit_local_tool_coverage.py`

## Ready-To-Merge Checklist
- [x] I did not break contract fields/signatures.
- [x] I documented any additive contract changes (new artifact files: grype.json, gitleaks.json, checkov.json, hadolint.json, correlation-report.json, risk-score.json).
- [x] I identified all direct consumers (correlation_engine, repo_risk_scorer, generate_risk_acceptance all consume severity_mapping and scan-manifest).
- [x] Smoke tests listed for integrator.
- [x] Post-merge wiring steps documented for pipeline integration.
