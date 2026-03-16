# GitHub Audit Parallel Agent Coordination

**Date:** 2026-02-11
**Status:** ACTIVE
**Purpose:** Correlate concurrent agent workstreams and prevent merge/interface breakage.

## Scope
This coordination file governs concurrent edits for:
- `Automation/capability-discovery.py`
- `Automation/register_github_audit_evidence.py`
- `Automation/sync_github_audit_to_confluence.py`
- `Automation/run-security-scan-pipeline.py`
- `Automation/security-scan-unified-workflow.py`
- `Automation/generate_security_assessment_deliverables.py`
- `Automation/generate_iriusrisk_threat_models.py`
- `Automation/schedule_github_audit_sync.sh`
- `Automation/severity_mapping.py`

## File Ownership Matrix
- **framework-automation**: `Automation/capability-discovery.py`
- **grc-automation**: `Automation/register_github_audit_evidence.py`, `Automation/sync_github_audit_to_confluence.py`, `Automation/schedule_github_audit_sync.sh`
- **appsec-automation**: `Automation/run-security-scan-pipeline.py`, `Automation/security-scan-unified-workflow.py`, `Automation/generate_security_assessment_deliverables.py`
- **threat-modeling-automation**: `Automation/generate_iriusrisk_threat_models.py`
- **shared-libraries**: `Automation/severity_mapping.py` (all consumers must preserve function signatures)

## Merge Hotspots (Do Not Change Without Coordination)
1. **ECR evidence id contract** (`35111d5e-4d81-49f7-9d85-277cf003679e`)
   Affects sync, tests, and confluence generation workflows.
2. **Schema contract**: `schemas/github_audit_evidence.schema.json`
   Any field rename/removal requires synchronized updates in register + sync + validators.
3. **Artifact layout contract**: `<base>/<owner>-<repo>/artifacts/scan-manifest.json`
   Required by unified workflow, deliverables, threat model generation.
4. **Shared severity mapping API**:
   - `normalize_semgrep(raw, rule_hint)`
   - `normalize_hadolint(raw)`
   - `normalize_sca(raw)`
   - `max_severity(*values)`

## Non-Negotiable Interface Contracts
- **Manifest must include**: `run_id`, `pipeline_version`, `source_script`, `generated_at`, `findings`, `evidence_trace`.
- **Unified report must include**: `run_id`, `pipeline_version`, `source_script`, `generated_at`, `totals`.
- **Evidence payload validation** must pass `github_audit_evidence.schema.json` before ECR registration and before sync consumes metadata.
- **Deliverable severities** must be normalized to `CRITICAL|HIGH|MEDIUM|LOW`.

## Merge Order
1. Shared producers: `run-security-scan-pipeline.py`, schema constraints
2. Governance producers: `register_github_audit_evidence.py`
3. Consumers: `sync_github_audit_to_confluence.py`, `security-scan-unified-workflow.py`
4. Discovery/scheduling: `capability-discovery.py`, `schedule_github_audit_sync.sh`

## Current Agent Changes (This Workstream)
- Added `github_audit_pipeline` contract discovery in `Automation/capability-discovery.py`
- Added report metadata contract fields in scan manifest + unified report
- Added report contract doc: `Documentation/GITHUB-AUDIT-REPORT-CONTRACT.md`
- Added shared severity module: `Automation/severity_mapping.py`
- Wired schema validation gate into:
  - `Automation/register_github_audit_evidence.py`
  - `Automation/sync_github_audit_to_confluence.py`
- Updated `Automation/schema_validator.py` default schema directory behavior

## Coordination Protocol
- Before editing a hotspot file, append intended change in your handoff doc and reference this file.
- Keep interface changes additive where possible.
- If changing contract fields, include migration notes and update all direct consumers in the same change set.
- Run quick smoke checks after merges:
  - `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
  - `python3 Automation/register_github_audit_evidence.py`
  - `python3 Automation/sync_github_audit_to_confluence.py --validate`
