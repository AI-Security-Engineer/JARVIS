# Rule 14: All Findings Must Have Evidence and Remediation

## Requirement

Every security finding produced by the JARVIS pipeline **must** have:

1. **Evidence** — Traceable proof (e.g. file:line for SAST; VulnID, URL, or package@version for SCA).
2. **Remediation** — Non-empty fix guidance (upgrade path, rule guidance, or advisory link).

## Enforcement

- **generate_security_assessment_deliverables.py** runs validation before writing. If any finding lacks evidence or remediation, the script **exits 1** (unless `--no-enforce-evidence-remediation` is set).
- **validate_findings_evidence_remediation.py** can be run standalone (CI or after a scan) and exits 1 if there are violations.
- **run-security-scan-pipeline.py** with `--project-folder` runs the deliverables generator after the scan; if validation fails, the pipeline **exits 1**.

## Evidence by tool

| Tool         | Evidence (required)                          |
|-------------|----------------------------------------------|
| Semgrep     | `path:line` (from `path` and `start.line`)   |
| Trivy       | `PrimaryURL` or `VulnID \| pkg@version`      |
| OSV-Scanner | `id \| package@version`                       |
| Grype       | `id \| package@version`                       |

## Remediation sources

- **Tier 1 (preferred):** From tool output or upstream API — Trivy FixedVersion/PrimaryURL; OSV fixed-in from API or full scanner JSON; Grype fix/URL from match payload. No AI.
- **Tier 2 (gaps only):** For Critical/High findings that still have only generic remediation (e.g. Semgrep no `extra.fix`, or SCA with no fix version), a thinking model may be invoked to produce 2–4 concrete remediation steps. Must be traceable (e.g. "AI-generated" flag or column). See Rule 15.

## Remediation by tool

| Tool         | Remediation (never empty)                                                                 |
|-------------|--------------------------------------------------------------------------------------------|
| Semgrep     | Rule fix when present; else AI-generated steps for Critical/High (optional, Rule 15); else "Review rule; apply fix per Semgrep rule guidance (check_id: …)". |
| Trivy       | "Upgrade … to &lt;FixedVersion&gt;. See: &lt;PrimaryURL&gt;" or "Check advisory for fix." (PrimaryURL appended when present.) |
| OSV-Scanner | Fixed version from OSV API or scanner JSON when available; else "Check OSV database for fix; upgrade package if available." |
| Grype       | Fix or advisory URL from Grype JSON when available; else "Check advisory for fix; upgrade package if available." |

## When AI is allowed

Only for **remediation text** when the tool/API did not provide concrete steps and the finding severity is **Critical or High**. Input = finding context (tool, id, severity, message, path, line, code snippet, rule URL). Output = remediation string stored in Remediation column; optionally mark source as `ai` (e.g. Remediation source column). Evidence, severity, correlation, and pass/fail decisions must not use AI.

## Deliverables

- The **Remediations** sheet in the deliverables Excel includes columns: **Tool**, **Finding ID**, **Repo**, **Severity**, **Evidence**, **Remediation**, and optionally **Remediation source** (tool | ai).
- The comprehensive report includes a **Remediations** section with the same information.

## Usage

```bash
# Validate only (CI / after scan)
python3 Automation/validate_findings_evidence_remediation.py --project-dir ~/Cursor_Projects/Projects/My-Assessment

# Generate deliverables (enforces by default; exits 1 on violation)
python3 Automation/generate_security_assessment_deliverables.py --project-dir ~/Cursor_Projects/Projects/My-Assessment

# Skip enforcement (not recommended)
python3 Automation/generate_security_assessment_deliverables.py --project-dir ... --no-enforce-evidence-remediation
```
