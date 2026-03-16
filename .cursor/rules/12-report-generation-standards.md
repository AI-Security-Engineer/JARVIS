# Security Assessment Report Generation Standards

**Priority**: HIGH
**Execution**: MANDATORY for all security assessments
**Compliance**: NIST CSF 2.0, PCI DSS 4.0, OWASP Top 10, OWASP ASVS 4.0, MITRE ATT&CK
**Last Updated**: 2026-02-12
**JARVIS Framework Version**: 2.1

---

## Purpose

Establishes the complete deliverable standard for JARVIS security assessment reports. Every assessed repository MUST produce the full deliverable set defined here. No assessment is considered complete until all artifacts pass the verification checklist.

---

## Rule 1: Project Folder Structure (Mandatory)

Every assessed repository MUST have its own project folder at `~/Cursor_Projects/Projects/{Repo-Name}-Security-Assessment/` with this structure:

```
{Repo-Name}-Security-Assessment/
├── README.md
├── reports/
│   ├── COMPREHENSIVE-SECURITY-ASSESSMENT-{repo}.md
│   └── COMPREHENSIVE-SECURITY-ASSESSMENT-{repo}.docx
├── threat-models/    (6 files: OTM, XML, YAML, threats JSON, Mermaid MD, Mermaid DOCX)
├── scan-results/     (semgrep, trivy, grype, osv, sbom, gitleaks, checkov, hadolint, correlation, risk-score, manifest, pom-analysis, dependency-validation)
├── deliverables/     ({repo}-Security-Assessment.xlsx with 10 sheets)
├── documentation/
├── assets/mermaid_images/
└── security-scan-repos/
```

**VIOLATION**: Any missing folder or file = assessment incomplete.

---

## Rule 2: Comprehensive Report — Minimum Sections and Diagrams

The Markdown report MUST contain ALL of these sections:

| # | Section | Mermaid Diagram Required |
|---|---------|--------------------------|
| 1 | Executive Summary (risk rating, severity table) | -- |
| 2 | Repository Overview (language, framework, CI/CD) | -- |
| 3 | Architecture Diagram (trust zones, components) | flowchart LR |
| 4 | Data Flow Diagram (ingress, processing, egress, risk annotations) | flowchart TD |
| 5 | Secret Scanning Findings | -- |
| 6 | SAST Findings (Semgrep, by severity, CWE) | -- |
| 7 | SCA Findings (Trivy + Grype + OSV cross-validation) | -- |
| 8 | Container / IaC Findings (Checkov + Hadolint) | -- |
| 9 | SBOM Summary | -- |
| 10 | Threat Map / Attack Surface | flowchart TD |
| 11 | Severity Distribution | pie chart |
| 12 | POM / Dependency Analysis (Java repos: dep inventory, dep graph) | flowchart TD |
| 13 | Compliance Framework Mapping (ALL 5 frameworks + visualization) | flowchart LR |
| 14 | Dependency Validation (false positive analysis) | -- |
| 15 | Correlation Analysis | -- |
| 16 | Recommendations (P0/P1/P2) | -- |
| 17 | Scan Tool Summary | -- |
| 18 | Appendix | -- |

**Minimum Mermaid diagrams: 5** (Architecture, Data Flow, Threat Map, Severity Pie, Compliance).
Java repos: **6** (add Dependency Graph).

---

## Rule 3: Compliance Framework Mapping (Mandatory)

Every assessment MUST map findings to ALL of the following frameworks using `Automation/compliance_framework_mapper.py`:

| Framework | Mapping Source | Required Columns |
|-----------|---------------|------------------|
| **OWASP Top 10 (2021)** | CWE → A01..A10 | Category, Findings, Max Severity, Status |
| **PCI DSS 4.0** | OWASP → PCI Reqs | Requirement, Description, Findings, Severity |
| **NIST CSF 2.0** | OWASP → NIST Controls | Control ID, Description, Findings, Severity |
| **OWASP ASVS 4.0** | OWASP → ASVS Controls | Control ID, Description, Findings, Severity |
| **MITRE ATT&CK** | OWASP → ATT&CK Techniques | Technique ID, Name, Findings, Severity |

**OWASP MASVS 2.0**: Required additionally for mobile (Android/iOS) repos.

**Mapping chain**: `Finding → CWE → OWASP Top 10 → [PCI DSS, NIST, ASVS, MITRE ATT&CK]`

When CWE unavailable, use tool/category inference:
- SCA → A06, Secrets → A07, IaC → A05, SAST injection → A03, SAST auth → A07

**Must include** a Mermaid diagram showing mapping flow with per-framework finding counts.

---

## Rule 4: POM Dependency Validation (Java Repos — CRITICAL)

### Problem

SCA tools flag ALL dependencies in `pom.xml` regardless of Maven scope. Many flagged CVEs are **false positives** because the vulnerable dependency is never loaded at runtime.

### Validation Matrix

| Maven Scope | Runtime Impact | CVE Classification | Action |
|-------------|---------------|-------------------|--------|
| `compile` | Deployed to production | **CONFIRMED** | Remediate per SLA |
| `runtime` | Loaded at runtime | **CONFIRMED** | Remediate per SLA |
| `provided` | Container/server provides | **CONTEXTUAL** | Verify with ops |
| `test` | Test execution only | **FALSE POSITIVE** (production) | Deprioritize |
| `plugin` | Build-time only | **FALSE POSITIVE** (production) | Deprioritize |
| `system` | Local system path | **CONTEXTUAL** | Verify deployment |
| `import` | BOM/dep management | **NOT DIRECTLY VULNERABLE** | Check managed deps |

### Submodule Context

| Pattern | Purpose | CVE Relevance |
|---------|---------|---------------|
| `*-test*`, `*-tests*`, `*-functional-test*` | Test code | Lower priority |
| `*-example*`, `*-sample*` | Docs/examples | Lower priority |
| `*-deploy*`, `*-api*`, `*-service*`, `*-core*` | Production | **REAL** |

### Transitive Dependency Checks

1. **Import check**: Search source code for `import` statements of vulnerable package
2. **SBOM cross-reference**: If vulnerable artifact appears in CycloneDX SBOM → it IS shipped
3. **Class loading check**: For Log4j-type vulns, verify the VULNERABLE module (not just API) is present
4. **Parent BOM resolution**: `import`-scope BOMs set versions but don't introduce direct vulnerability

**Example — Log4j (CVE-2021-44228)**:
- `log4j-core` in SBOM → **CONFIRMED** (remediate immediately)
- Only `log4j-api` in SBOM, no `log4j-core` → **FALSE POSITIVE** (API module not vulnerable)
- `log4j` in `test` scope only → **FALSE POSITIVE** for production risk

### Validation Output

Run: `python3 Automation/validate_pom_findings.py --project-dir <project>`

Produces `scan-results/dependency-validation.json` with per-finding classification:
- **CONFIRMED**: Vulnerable dep is compile/runtime scope AND found in SBOM
- **CONTEXTUAL**: Provided/system scope — needs ops verification
- **FALSE_POSITIVE**: Test/plugin scope OR vulnerable module absent from SBOM
- **NEEDS_REVIEW**: Could not determine automatically

### Report Section

Add after SCA Findings:

```markdown
## Dependency Validation

| CVE | Package | Scope | In SBOM | Imported | Classification |
|-----|---------|-------|---------|----------|---------------|
| CVE-2021-44228 | log4j-core@2.14.1 | compile | Yes | Yes | CONFIRMED |
| GHSA-269g-pwp5-87pp | junit@4.12 | test | No | Test only | FALSE_POSITIVE |
```

---

## Rule 5: Excel Deliverable — Required Sheets

| # | Sheet Name | Content |
|---|-----------|---------|
| 1 | Executive Summary | Risk score, rating, date, severity breakdown, tool coverage |
| 2 | All Findings | Every finding: Severity, Tool, ID, File, Line, Description (color-coded) |
| 3 | SCA Vulnerabilities | CVE, Package, Installed Version, Fixed Version, Severity, Tool |
| 4 | SAST Findings | Check ID, File, Line, Severity, Message, CWE |
| 5 | Secrets | Rule ID, File, Line, Description, Entropy, Commit, Author |
| 6 | POM Dependencies | Group ID, Artifact ID, Version, Scope, POM File (Java) |
| 7 | SBOM Components | Name, Version, Type, PURL, Licenses |
| 8 | Compliance Mapping | Framework, Control ID, Control Name, Findings Count, Max Severity |
| 9 | Dependency Validation | CVE, Package, Scope, In SBOM, Imported, Classification (Java) |
| 10 | Remediation Tracking | Priority, Finding ID, Severity, Tool, Description, Action, Status, Owner, Due Date |

### Formatting: Headers navy (#1a237e) with white text. Severity cells color-coded (Critical=red, High=orange, Medium=yellow, Low=green).

---

## Rule 6: README Requirements

| Section | Required Content |
|---------|-----------------|
| Title | `{Repo-Name} Security Assessment` |
| Metadata | Repo URL, date, risk rating, framework version |
| Summary table | Total findings, Critical/High/Medium/Low, threat count |
| Key risks | Top 3-5 with descriptions |
| Folder structure | Directory explanation |
| Tools used | List with versions |
| Compliance | Frameworks assessed |
| Regeneration | Commands to regenerate |

---

## Rule 7: Report Generation Pipeline

```bash
# 1. Scan
python3 Automation/security-scan-unified-workflow.py --repo org/repo --project-name "Name"

# 2. Threat models (6 formats)
python3 Automation/generate_iriusrisk_threat_models.py
python3 Automation/generate_threat_model_mermaid.py

# 3. Threat model DOCX
python3 Automation/convert_all_md_to_word_with_mermaid.py --path <project>/threat-models

# 4. POM validation (Java)
python3 Automation/validate_pom_findings.py --project-dir <project>

# 5. Enhance (diagrams, POM, compliance, Excel)
python3 Automation/enhance_assessment_reports.py --project-dir <project>

# 6. Report DOCX (high-res Mermaid embedding — Rule 07)
python3 Automation/convert_all_md_to_word_with_mermaid.py --path <project>/reports
```

**CRITICAL**: All M365 DOCX produced from Markdown that may contain Mermaid MUST use `convert_all_md_to_word_with_mermaid.py` (renders diagrams at 1920x1080 and embeds PNGs). Do NOT use `convert_single_md_to_word.py` for report or deliverable DOCX — it does not render Mermaid and leaves raw diagram text in the document.

### Verification Checklist (10 items)

| # | Check | Required |
|---|-------|----------|
| 1 | 7 folders exist | YES |
| 2 | README.md with risk rating | YES |
| 3 | Report MD with >= 5 Mermaid diagrams | YES |
| 4 | Report DOCX | YES |
| 5 | 6 threat model files | YES |
| 6 | >= 10 scan result files | YES |
| 7 | Excel with >= 8 sheets | YES |
| 8 | Compliance mapping (5 frameworks) | YES |
| 9 | POM + dependency validation | Java only |
| 10 | No raw labels (ERROR/WARNING/INFO) | YES |

---

## Enforcement

- Pre-delivery: `python3 Automation/verify_assessment_completeness.py --project-dir <project>`
- Quality gate: Min 5 diagrams, all 5 frameworks, no raw labels
- POM gate: Java repos MUST have `dependency-validation.json`
- Scripts: `enhance_assessment_reports.py`, `compliance_framework_mapper.py`, `validate_pom_findings.py`

_JARVIS Framework Version: 2.1_
