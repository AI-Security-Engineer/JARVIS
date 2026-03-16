# GitHub Audit Report Contract

## Purpose
Define a standard output contract for GitHub repository audit capabilities so generated artifacts are consistent, traceable, and operationally consumable.

## Scope
- `Automation/run-security-scan-pipeline.py`
- `Automation/security-scan-unified-workflow.py`
- `Automation/register_github_audit_evidence.py`
- `Automation/sync_github_audit_to_confluence.py`
- `Automation/generate_security_assessment_deliverables.py`

## Artifact Naming Convention
- Per-repo artifacts:
  - `semgrep.json`
  - `trivy.json`
  - `osv-scanner.json`
  - `sbom.syft.cyclonedx.json` or `sbom.cyclonedx.json`
  - `scan-manifest.json`
- Unified artifacts:
  - `unified-report.json`
  - `unified-report.md`
- Governance artifacts:
  - `data/github_audit_evidence.json`
  - `data/github_audit_sync_log.json`

## Required Metadata Fields
All top-level machine-readable reports must include:
- `run_id`
- `generated_at`
- `pipeline_version`
- `source_script`

Where applicable, include:
- `repo_owner`
- `repo_name`
- `artifacts_dir`
- `tools_ran`

## Evidence Trace Contract
Machine-readable outputs should include:
- `evidence_trace.ecr_evidence_id` (nullable until registered)
- `evidence_trace.related_control_ids` (list)
- `evidence_trace.audit_domain` (e.g. `github_repo_audit`)

## Finding Contract
For any finding emitted by the pipeline or registered as audit evidence:
- **remediation** (required): non-empty string (fix guidance, upgrade path, or advisory link). Per JARVIS Rule 14.
- **remediation_source** (optional): `tool` or `ai` when applicable (Rule 15). Enables traceability for AI-generated remediation.

Remediation must be present for Critical and High findings (Rule 14 enforcement).

## Severity Contract
Use normalized levels in deliverables and summaries:
- `CRITICAL`
- `HIGH`
- `MEDIUM`
- `LOW`

Raw tool labels must not be published directly in deliverables. Remediation must be present for Critical and High findings (align with Rule 14).

## Schema Validation Contract
- GitHub audit evidence payload must validate against:
  - `schemas/github_audit_evidence.schema.json`
- Runtime validation should occur:
  1. Before ECR registration
  2. Before sync/publication steps consuming evidence metadata

## Operational Logging Contract
- Record run status in machine-readable logs with:
  - timestamp
  - run_id (when available)
  - status
  - component
  - message
  - error details (if any)

## Versioning
- Contract version: `1.0.0`
- Backward incompatible changes must increment major version.
