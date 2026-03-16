# Repository Assessment: dfh-digital-insight/dbk-mm-payment-processor

**Assessed:** 2026-02-06T05:23:00Z
**URL:** https://github.com/dfh-digital-insight/dbk-mm-payment-processor
**Methodology:** This assessment evaluates the repository against **JARVIS Framework rules** (`.cursorrules`) and aligns findings to **FFIEC, NIST CSF 2.0, OWASP ASVS/MASVS, OWASP Top 10, PCI DSS, and GRC SDLC/SecDevOps** best practices. Criteria are taken from Framework Philosophy, Default Compliance Frameworks, Mandatory Workflow (Testing, Script Development, Compliance), and Report Generation Standards.

---

## Summary

| Attribute | Value |
|-----------|-------|
| **Accessible** | Yes |
| **Error** | — |
| **Repository type** | Digital Banking Money Movement Payment Common Processor (Java/Maven) |

## Metadata

| Field | Value |
|-------|-------|
| Name | dbk-mm-payment-processor |
| Description | Digital Banking Money Movement Payment Common Processor |
| Private | True |
| Archived | False |
| Default branch | main |
| Primary language | Java |
| Topics | — |
| Created | 2025-11-02T19:24:48Z |
| Updated | 2026-02-05T18:11:12Z |
| Pushed | 2026-02-05T20:03:20Z |
| Stars / Forks / Open issues | 1 / 0 / 1 |

## Root contents

- **.github** (dir)
- **.gitignore** (file)
- **.mvn** (dir)
- **.vscode** (dir)
- **Dockerfile** (file)
- **README.md** (file)
- **configuration** (dir)
- **lombok.config** (file)
- **mock-downstream-service** (dir)
- **mvnw** (file)
- **mvnw.cmd** (file)
- **pom.xml** (file)
- **settings.xml** (file)
- **src** (dir)
- **startup.sh** (file)

## Languages

- Java: 99.6%
- Dockerfile: 0.2%
- Shell: 0.1%

## README

- Path: README.md

### Preview

```
# dbk-mm-payment-processor
Digital Banking Money Movement Payment Common Processor
```

## Security & compliance (API-visible checks)

| Check | Result |
|-------|--------|
| Security policy (SECURITY.md) | No |
| CODEOWNERS | No |
| Dependabot config | No |
| Branch protection (default) | No |

---

## Compliance Framework Mapping

This section maps repository assessment findings to **FFIEC, NIST CSF 2.0, OWASP ASVS/MASVS, OWASP Top 10, PCI DSS, and GRC SDLC/SecDevOps**. **Payment processor** context implies elevated expectations for PCI DSS (payment/cardholder data flows), FFIEC (banking), and application security (ASVS/OWASP).

### FFIEC (Information Security Booklet / CAT → NIST CSF 2.0)

| FFIEC area | Finding | Evidence | Recommendation |
|------------|---------|----------|----------------|
| **Risk management** | Cannot assess from API | No visible risk/compliance docs in root | Document risk ownership and controls; align to NIST CSF 2.0 for FFIEC CAT transition. |
| **Secure SDLC** | Partial | Maven/pom.xml, Dockerfile; no visible SECURITY.md or security requirements in root | Add SECURITY.md; document secure development and deployment expectations. |
| **Access control / change management** | Fail | No CODEOWNERS; no branch protection | Implement CODEOWNERS and branch protection to support access and change control. |
| **Third-party / dependency management** | Fail | No Dependabot (or equivalent) in root | Add dependency scanning and update process (Dependabot or Mend/Whitesource config). |

### NIST CSF 2.0

| Function | Subcategory (representative) | Finding | Evidence | Recommendation |
|----------|------------------------------|--------|----------|----------------|
| **GOVERN (GV)** | GV.PO Policy | Partial | No SECURITY.md; no visible security policy in repo | Add SECURITY.md and reference org security policy. |
| **GOVERN (GV)** | GV.SC Supply chain | Fail | No Dependabot; no visible SBOM/SCA in root | Add Dependabot and/or SCA (e.g., Mend) and document SBOM. |
| **IDENTIFY (ID)** | ID.AM Asset management | Partial | Repo is identifiable; no explicit inventory doc in root | Document component inventory and data flows for payment processing. |
| **PROTECT (PR)** | PR.AC Access control | Fail | No CODEOWNERS; no branch protection | Add CODEOWNERS and enable branch protection (PR reviews, status checks). |
| **PROTECT (PR)** | PR.IP Configuration management | Partial | pom.xml, configuration/, Dockerfile present | Ensure config is versioned and change-controlled; no secrets in repo. |
| **DETECT (DE)** | DE.CM / DE.AE | Cannot assess | .github exists; workflows not inspected | Ensure CI includes security scanning (SAST/SCA) and security-relevant logging. |
| **RESPOND (RS)** | Incident response | Cannot assess | No visible runbooks in root | Document incident/outage response for payment processor. |
| **RECOVER (RC)** | Recovery plans | Cannot assess | No visible recovery docs in root | Document recovery/restoration for critical payment flows. |

### OWASP ASVS (Application Security Verification Standard)

| ASVS area | Finding | Evidence | Recommendation |
|-----------|--------|----------|----------------|
| **V1 Architecture, design, threat modeling** | Cannot assess | No architecture or threat-model docs in root | Add security architecture and threat model; payment processor should target ASVS L2/L3. |
| **V1.6 Third-party components** | Fail | No Dependabot; no visible inventory/update process in root | Implement dependency inventory and regular security updates (Dependabot + SCA). |
| **V1.7 Secrets management** | Cannot assess | settings.xml present; no .env.example in root list | Verify secrets not in repo; use vault or env; document in SECURITY.md. |
| **V2 Authentication / V3 Session** | Cannot assess | Requires code/config review | Align with ASVS auth and session requirements for payment flows. |
| **V4 Access control** | Partial | No CODEOWNERS (ownership); code-level access control requires review | Define CODEOWNERS; enforce least privilege in app and repo. |
| **V14 API / V5 Validation** | Cannot assess | Java service; requires code review | Validate input/output and API security per ASVS for payment APIs. |

### OWASP Top 10 (2021/2025)

| OWASP Top 10 | Repo-level finding | Recommendation |
|--------------|--------------------|-----------------|
| A01 Broken Access Control | No branch protection; no CODEOWNERS | Branch protection, CODEOWNERS; code review for access control. |
| A02 Cryptographic Failures | Cannot assess | Ensure TLS and strong crypto for payment data in transit/rest. |
| A03 Injection | Cannot assess | Secure coding and input validation; SAST in CI. |
| A06 Vulnerable Components | No Dependabot/SCA in root | Add Dependabot and dependency scanning. |
| A07 Auth Failures | Cannot assess | MFA, secure session handling; align with ASVS auth. |
| A08 Software/Data Integrity | No visible SBOM/checks in root | SBOM, signed builds, dependency verification. |

### PCI DSS (payment processor relevance)

| PCI DSS theme | Finding | Evidence | Recommendation |
|---------------|---------|----------|----------------|
| **Req 6** (Secure development) | Partial | Maven/Java; no visible secure SDLC doc in root | Document secure SDLC; implement SAST/SCA in CI. |
| **Req 8** (Identify and authenticate) | Cannot assess | Repo access vs. app auth | Enforce strong auth and MFA for repo and production access. |
| **Req 12** (Security policy) | Fail | No SECURITY.md; no visible security policy in repo | Add SECURITY.md; reference org policy and incident reporting. |
| **Supply chain / third-party** | Fail | No Dependabot; no visible SBOM | Dependency scanning, SBOM, and vendor/component risk management. |

### GRC SDLC / SecDevOps

| Practice | Finding | Evidence | Recommendation |
|----------|---------|----------|----------------|
| **Security in pipeline** | Cannot assess | .github present | Add SAST, SCA, and optionally DAST/container scan in CI. |
| **Dependency scanning** | Fail | No Dependabot (or equivalent) | Enable Dependabot and/or Mend/Whitesource. |
| **Branch protection** | Fail | Not enabled on default branch | Require PR reviews and status checks before merge. |
| **Ownership and accountability** | Fail | No CODEOWNERS | Add .github/CODEOWNERS. |
| **Security policy and disclosure** | Fail | No SECURITY.md | Add SECURITY.md (reporting, expectations). |
| **Audit and change control** | Partial | Git history; no enforced reviews | Branch protection + required reviews for audit trail. |

---

## JARVIS Framework Alignment

The following evaluates **dfh-digital-insight/dbk-mm-payment-processor** against JARVIS Framework rules (`.cursorrules`). **Pass** = criterion met; **Fail** = not met; **N/A** = not applicable; **Cannot assess** = would require clone/file inspection.

### 1. Default Compliance Frameworks (.cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **NIST CSF 2.0** | Cannot assess | No visible NIST/CSF docs in root; would need config and code review for PROTECT/DETECT/RESPOND/RECOVER. |
| **FFIEC** | Cannot assess | No visible FFIEC references in root; payment processor likely in scope—needs documentation. |
| **OWASP ASVS/MASVS** | Cannot assess | No visible OWASP references in root; payment APIs require code/config review. |
| **Documentation follows compliance frameworks** | Fail | README is minimal; no compliance or security documentation in root. |

**Recommendation:** Document alignment with NIST CSF 2.0, FFIEC, and OWASP (and PCI DSS if applicable) in README or dedicated docs; add SECURITY.md.

### 2. Compliance (Step 4 – NIST CSF 2.0 & SecDevOps)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **PROTECT** (secure config, access controls) | Fail | No CODEOWNERS ❌; no SECURITY.md ❌; branch protection not enabled ❌. |
| **DETECT** (monitoring, testing, validation) | Partial | `.github/` exists (CI possible); no Dependabot or visible SCA config in root ❌. |
| **RESPOND** (error handling, incident response) | Cannot assess | Would require review of Java app and startup/run scripts. |
| **RECOVER** (backup, restoration) | Cannot assess | No visible backup/restore docs in root. |
| **Security testing in CI/CD** | Cannot assess | `.github/` present; would need to inspect workflows for SAST/SCA. |
| **Dependency scanning** | Fail | No `.github/dependabot.yml` (or equivalent) in root. |
| **Secret management** | Cannot assess | settings.xml present; need to confirm no secrets in repo and secure handling. |
| **Audit logging** | Cannot assess | Would require review of application and pipeline logging. |

### 3. File Organization (Project-Based – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Project-like structure** | Partial | Has `src/`, `configuration/`, `mock-downstream-service/`; no explicit `handoffs/`, `reports/`, `deliverables/` (JARVIS project template). |
| **Documentation in dedicated area** | Fail | README minimal; no `docs/` or compliance/security docs in root. |
| **Clear separation of content vs code** | Partial | `src/`, `configuration/`, Dockerfile; structure is reasonable for a service. |

### 4. Report Generation & M365 (.cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **M365-compatible outputs** | N/A | Repo is a Java payment service; reporting applies if this repo produces deliverables via JARVIS. |
| **Professional formatting** | N/A | N/A for repo structure. |
| **Use existing JARVIS/report patterns** | N/A | If evidence or reports are generated from this repo, use JARVIS tools and Automation/report_generators/. |

### 5. Script Development (Step 3.1 – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Scripts based on JARVIS script template** | Cannot assess | `startup.sh` present; would need to inspect for `set -euo pipefail`, trap handlers, logging. |
| **Structured logging, error handling, validation** | Cannot assess | Requires clone and review of startup.sh and any other scripts. |
| **Secrets redacted in logs; audit logging** | Cannot assess | Requires review of scripts and application. |

**Recommendation:** If shell or automation scripts are used, align with JARVIS Script Development requirements (Automation/script-template.sh, logging, NIST/FFIEC considerations).

### 6. Testing (Step 3 – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **tests/ directory** | Cannot assess | Root contents do not show `tests/`; may exist under `src/` (would need clone). |
| **TestFramework or equivalent** | Cannot assess | Would require inspection of pom.xml and test setup. |
| **Test results to test-reports/** | Cannot assess | Would require CI/config review. |

**Note:** For a payment processor, unit and integration tests (including security-relevant tests) and CI execution are critical for compliance.

### 7. Security & Compliance (Summary vs JARVIS Baseline)

| Check | Result | JARVIS-aligned expectation |
|-------|--------|----------------------------|
| SECURITY.md | No | Required for vulnerability reporting and compliance evidence. |
| CODEOWNERS | No | Recommended for ownership and change accountability. |
| Dependabot (or equivalent) | No | Recommended for dependency scanning (SecDevOps). |
| Branch protection | No | Recommended for PROTECT and change control. |
| Secrets / config | Cannot assess | Ensure no secrets in repo; use vault/env; redact in logs. |

---

## Gaps and Recommendations (Prioritized)

### Critical (payment processor and compliance)

1. **SECURITY.md** – Add SECURITY.md with vulnerability reporting and security expectations (FFIEC, PCI DSS Req 12, NIST GV.PO).
2. **Branch protection** – Enable on `main` with required PR reviews and status checks (PROTECT, PCI DSS change control, SecDevOps).
3. **CODEOWNERS** – Add `.github/CODEOWNERS` for ownership and accountability (FFIEC, NIST GV.RR).
4. **Dependency scanning** – Add Dependabot and/or SCA (e.g., Mend) and document SBOM (NIST GV.SC, PCI DSS, OWASP A06, ASVS 1.6).

### High (documentation and SDLC)

5. **Compliance and architecture documentation** – Document how this service aligns with NIST CSF 2.0, FFIEC, OWASP ASVS (L2/L3 for payment), and PCI DSS where applicable; add security architecture and threat model.
6. **README** – Expand README with purpose, design, deployment, and references to security/compliance docs.
7. **CI security** – Ensure `.github/` workflows include SAST, SCA, and optionally container/image scanning.

### Medium (operational and JARVIS alignment)

8. **Scripts** – If `startup.sh` or other scripts are used, align with JARVIS Script Development (template, logging, error handling, no secrets in logs).
9. **Tests** – Confirm test coverage and CI execution; document test strategy for payment flows and security-relevant scenarios.
10. **Secrets and config** – Verify settings.xml and configuration do not contain secrets; document use of vault/env and logging safeguards.

---

*Assessment by JARVIS using GitHub Enterprise Admin token from jarvis-credentials/credentials.env. Compliance mapping aligns to FFIEC, NIST CSF 2.0, OWASP ASVS/MASVS, OWASP Top 10, PCI DSS, and GRC SDLC/SecDevOps. JARVIS Framework alignment criteria from .cursorrules.*
