# Repository Assessment: dfh-digital-insight/dbk-nxg-ibe-admin-bff

**Assessed:** 2026-01-29T13:44:02.053265Z
**URL:** https://github.com/dfh-digital-insight/dbk-nxg-ibe-admin-bff
**Methodology:** This assessment evaluates the repository against **JARVIS Framework rules** (`.cursorrules`), not only generic repo health. Criteria are taken from Framework Philosophy, File Organization, Default Compliance Frameworks, Mandatory Workflow (Testing, Script Development, Compliance), and Report Generation Standards.

---

## Summary

| Attribute | Value |
|-----------|-------|
| **Accessible** | Yes |
| **Error** | — |

## Metadata

| Field | Value |
|-------|-------|
| Name | dbk-nxg-ibe-admin-bff |
| Description | Nxg ibeAdmin Project |
| Private | True |
| Archived | False |
| Default branch | development |
| Primary language | Java |
| Topics | — |
| Created | 2025-10-25T09:17:28Z |
| Updated | 2026-01-20T06:52:33Z |
| Pushed | 2026-01-20T07:17:24Z |
| Stars / Forks / Open issues | 0 / 0 / 11 |

## Root contents

- **.github** (dir)
- **.gitignore** (file)
- **.gradle** (dir)
- **.maven** (dir)
- **.mvn** (dir)
- **Dockerfile** (file)
- **README.md** (file)
- **mvnw** (file)
- **mvnw.cmd** (file)
- **pom.xml** (file)
- **src** (dir)
- **wss-unified-agent.config** (file)

## Languages

- Java: 99.3%
- Dockerfile: 0.7%

## README

- Path: README.md

### Preview

```
To run in local, replace ${PROFILES_ACTIVE} with deploy,local

```

## Security & compliance

| Check | Result |
|-------|--------|
| Security policy (SECURITY.md) | No |
| CODEOWNERS | No |
| Dependabot config | No |
| Branch protection (default) | No |

---

## JARVIS Framework Alignment

The following evaluates **dfh-digital-insight/dbk-nxg-ibe-admin-bff** against JARVIS Framework rules (`.cursorrules`). **Pass** = criterion met or clearly satisfied; **Fail** = criterion not met; **N/A** = not applicable to this repo; **Cannot assess** = would require clone/file inspection.

### 1. Default Compliance Frameworks (.cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **NIST CSF 2.0** | Cannot assess | No visible NIST/CSF docs in root; would need to check `src/` and config for PROTECT/DETECT/RESPOND/RECOVER alignment. |
| **FFIEC** | Cannot assess | No visible FFIEC references in root; BFF may handle regulated flows—needs doc/config review. |
| **OWASP ASVS/MASVS** | Cannot assess | No visible OWASP references in root; API security would require code/config review. |
| **Documentation follows compliance frameworks** | Fail | README is minimal (single line); no compliance or security documentation in root. |

**Recommendation:** If this BFF serves regulated or high-assurance flows, document alignment with NIST CSF 2.0, FFIEC, or OWASP where applicable and add SECURITY.md.

---

### 2. Compliance (Step 4 – NIST CSF 2.0 & SecDevOps)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **PROTECT** (secure config, access controls) | Fail | No CODEOWNERS ❌; no SECURITY.md ❌; branch protection not enabled ❌. |
| **DETECT** (monitoring, testing, validation) | Partial | `.github/` exists (CI possible); `wss-unified-agent.config` suggests Whitesource/Mend SCA ✅; Dependabot not present ❌. |
| **RESPOND** (error handling, incident response) | Cannot assess | Would require review of Java app and Docker/run scripts. |
| **RECOVER** (backup, restoration) | Cannot assess | No visible backup/restore docs in root. |
| **Security testing in CI/CD** | Cannot assess | `.github/` present; would need to inspect workflows for security scanning. |
| **Dependency scanning** | Fail | No `.github/dependabot.yml` (or equivalent) in root contents. |
| **Secret management** | Cannot assess | No `.env.example` in root; need to confirm no secrets in repo, redaction in logs. |
| **Audit logging** | Cannot assess | Would require review of app and tooling. |

---

### 3. File Organization (Project-Based – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Project-like structure** | Partial | Standard Maven layout (`pom.xml`, `src/`, `mvnw`); no explicit `handoffs/`, `reports/`, `deliverables/` as in JARVIS project template. |
| **Documentation in dedicated area** | Fail | README is minimal; no `docs/` or dedicated doc area in root. |
| **Clear separation of content vs code** | Pass | `src/`, `pom.xml`, `Dockerfile` suggest clear build/runtime separation. |

**Note:** JARVIS rule is that *project* files (e.g. assessments, handoffs) live under `~/Cursor_Projects/Projects/{Project-Name}/`. This repo is the application; any *outputs* or deliverables produced from JARVIS for this repo should go to a project folder per JARVIS.

---

### 4. Report Generation & M365 (.cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **M365-compatible outputs** | N/A | BFF is a service; if it ever produces reports, they should be M365-compatible. |
| **Professional formatting** | N/A | Applies to report/deliverable generation, not this codebase. |
| **Use existing JARVIS/report patterns** | N/A | If BFF work is documented or reported from JARVIS, use `jarvis_convert_to_word`, `Automation/report_generators/`, etc. |

---

### 5. Script Development (Step 3.1 – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Scripts based on JARVIS script template** | Cannot assess | No `scripts/` in root; Maven wrapper (`mvnw`) and Dockerfile present—would need to inspect for `set -euo pipefail`, trap handlers, logging, etc. if any shell scripts exist under `.github/` or elsewhere. |
| **Structured logging (Shared-Outputs/logs, levels)** | Cannot assess | Requires clone and review of app logging. |
| **Error handling (cleanup, trap, exit codes)** | Cannot assess | Requires review of entrypoints and CI. |
| **Input validation, change tracking, tests** | Cannot assess | Requires review of tests and CI. |
| **Secrets redacted in logs; audit logging** | Cannot assess | Requires clone and review. |

**Recommendation:** If CI or ops add shell scripts, align them with JARVIS Script Development requirements (Automation/script-template.sh, logging, NIST CSF 2.0 / FFIEC).

---

### 6. Testing (Step 3 – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **tests/ directory** | Cannot assess | Root contents do not show top-level `tests/`; Maven projects often use `src/test/`—would need clone to confirm. |
| **TestFramework (jarvis_common) or equivalent** | Cannot assess | Would require inspection of `pom.xml` and test setup. |
| **Test results to test-reports/** | Cannot assess | Would require CI/config review. |

**Note:** JARVIS rule: all new code must have tests; tests use `jarvis_common.testing.TestFramework` where in JARVIS; results in `test-reports/`. For this Java BFF, unit/integration tests (e.g. JUnit) and CI test reporting are the relevant scope.

---

### 7. Framework-First & Capability Discovery

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Use JARVIS tools before creating new** | N/A | Applies when *developing within JARVIS*; this repo is a separate service. |
| **Use existing Automation/ scripts before new code** | N/A | If this repo is ever extended or assessed from JARVIS workspace, check `.cursor/capability-report.json` and Automation/ first. |
| **Avoid duplicating existing functionality** | Cannot assess | Would require knowing if any BFF or shared libs duplicate JARVIS or org capabilities. |

---

### 8. Security & Compliance (Summary vs JARVIS Baseline)

| Check | Result | JARVIS-aligned expectation |
|-------|--------|----------------------------|
| SECURITY.md | No | Recommended for vulnerability reporting and compliance evidence. |
| CODEOWNERS | No | Recommended; ownership should be defined (repo or `.github/CODEOWNERS`). |
| Dependabot (or equivalent) | No | Recommended for dependency scanning (SecDevOps). |
| Branch protection (default) | No | Recommended for PROTECT and change control (default branch is `development`). |
| .env.example / no secrets in repo | Cannot assess | No .env.example in root; verify no secrets in repo or logs. |

---

### 9. Gaps and Recommendations (JARVIS Perspective)

1. **Security and compliance visibility:** Add SECURITY.md; document in README or `docs/` how (if at all) the BFF aligns with NIST CSF 2.0, FFIEC, or OWASP.
2. **Ownership and change control:** Add CODEOWNERS (repo root or `.github/CODEOWNERS`); enable branch protection on `development` to align with SecDevOps and PROTECT.
3. **Dependency and automation:** Add Dependabot (or equivalent) for dependency scanning; confirm `wss-unified-agent.config` is used in CI.
4. **Documentation:** Expand README (local run, profiles, env, compliance/security context); consider a `docs/` area for API or operational docs.
5. **Tests and CI:** Confirm presence of tests (e.g. `src/test/`) and that CI runs them and publishes results; align with JARVIS testing expectations where deliverables are produced from JARVIS.
6. **Backup-first:** If maintainers use JARVIS for edits to this repo, ensure backup before changing core files (jarvis-backup-manager or equivalent).

---

*Assessment by JARVIS using GitHub Admin token from jarvis-credentials/credentials.env. JARVIS Framework alignment criteria from .cursorrules (Default Compliance Frameworks, File Organization, Mandatory Workflow Steps 3–4, Report Generation Standards, Script Development, Testing).*
