# Repository Assessment: dfh-digital-insight/dx-docs

**Assessed:** 2026-01-29T04:01:50.165902Z
**URL:** https://github.com/dfh-digital-insight/dx-docs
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
| Name | dx-docs |
| Description | Documentation repository for docs.candescent.com |
| Private | True |
| Archived | False |
| Default branch | main |
| Primary language | CSS |
| Topics | — |
| Created | 2025-10-28T06:57:05Z |
| Updated | 2026-01-28T13:40:53Z |
| Pushed | 2026-01-28T21:32:50Z |
| Stars / Forks / Open issues | 1 / 0 / 8 |

## Root contents

- **.env.example** (file)
- **.github** (dir)
- **.gitignore** (file)
- **.lighthouserc.json** (file)
- **CODEOWNERS** (file)
- **IMPLEMENTATION-GUIDE.md** (file)
- **LLMS_TXT_IMPLEMENTATION.md** (file)
- **README.md** (file)
- **README_AI_SEARCH.md** (file)
- **SETUP-SUMMARY.md** (file)
- **TEXT_STYLES_GUIDE.md** (file)
- **changelog** (dir)
- **docs** (dir)
- **docusaurus.config.ts** (file)
- **openapi** (dir)
- **package-lock.json** (file)
- **package.json** (file)
- **scripts** (dir)
- **sidebars.ts** (file)
- **sonar-project.properties** (file)
- **src** (dir)
- **static** (dir)
- **tsconfig.json** (file)
- **wss-unified-agent.config** (file)

## Languages

- CSS: 55.2%
- TypeScript: 38.3%
- JavaScript: 6.4%

## README

- Path: README.md

### Preview

```
# Candescent Developer Documentation

This documentation site is built using [Docusaurus](https://docusaurus.io/), a modern static website generator, and features comprehensive guides, API reference documentation, and a changelog.

## Features

- **Guides Section**: Getting started guides and integration documentation
- **API Reference**: Complete endpoint documentation with request/response examples
- **OpenAPI Integration**: Auto-generate API docs from OpenAPI/Swagger specifications
- **Interactive API Playground**: Test API calls directly from the documentation
- **Changelog**: Track updates and changes to the API
- **Authentication Integration**: Built-in API key management for testing
- **Dark Mode Support**: Automatic theme switching based on user preference

## Project Structure

```
docs-site/
├── openapi/                       # OpenAPI specifications
│   └── candescent-api.yaml       # API definition file
├── docs/                          # Documentation content
│   ├── guides/                    # User guides
│   │   └── getting-started/
│   └── api/                       # API reference documentation
│       ├── generated/            # Auto-generated from OpenAPI (DO NOT EDIT)
│       ├── overview/             # Manual API overview docs
│       └── endpoints/            # Custom endpoint docs
├── changelog/                     # Changelog posts (blog format)
├── src/
│   ├── components/               # React components
│   │   ├── ApiPlayground/       # Interacti
```

## Security & compliance

| Check | Result |
|-------|--------|
| Security policy (SECURITY.md) | No |
| CODEOWNERS | Yes (at repo root; script checks `.github/CODEOWNERS`) |
| Dependabot config | No |
| Branch protection (default) | No |

---

## JARVIS Framework Alignment

The following evaluates **dfh-digital-insight/dx-docs** against JARVIS Framework rules (`.cursorrules`). **Pass** = criterion met or clearly satisfied; **Fail** = criterion not met; **N/A** = not applicable to this repo; **Cannot assess** = would require clone/file inspection.

### 1. Default Compliance Frameworks (.cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **NIST CSF 2.0** | Cannot assess | No visible NIST/CSF docs in root; would need to check `docs/` and content for PROTECT/DETECT/RESPOND/RECOVER alignment. |
| **FFIEC** | Cannot assess | No visible FFIEC references in root; docs site may contain compliance content. |
| **OWASP ASVS/MASVS** | Cannot assess | No visible OWASP references in root; API/docs content may reference security standards. |
| **Documentation follows compliance frameworks** | Cannot assess | Requires inspection of `docs/` and generated site content. |

**Recommendation:** If dx-docs is used for compliance or security documentation, explicitly align content with NIST CSF 2.0, FFIEC, or OWASP where applicable and document that in README or a compliance section.

---

### 2. Compliance (Step 4 – NIST CSF 2.0 & SecDevOps)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **PROTECT** (secure config, access controls) | Partial | CODEOWNERS at repo root ✅; branch protection not enabled ❌; no SECURITY.md ❌. |
| **DETECT** (monitoring, testing, validation) | Partial | Sonar/Lighthouse config present (`.lighthouserc.json`, `sonar-project.properties`) ✅; Dependabot not present ❌. |
| **RESPOND** (error handling, incident response) | Cannot assess | Would require review of scripts and app error handling. |
| **RECOVER** (backup, restoration) | Cannot assess | No visible backup/restore docs in root. |
| **Security testing in CI/CD** | Cannot assess | `.github/` exists; would need to inspect workflows for security scanning. |
| **Dependency scanning** | Fail | No `.github/dependabot.yml` (or equivalent) in root contents. |
| **Secret management** | Partial | `.env.example` present ✅; need to confirm no secrets in repo, redaction in logs. |
| **Audit logging** | Cannot assess | Would require review of scripts and tooling. |

---

### 3. File Organization (Project-Based – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Project-like structure** | Partial | Has `docs/`, `changelog/`, `src/`, `static/`; no explicit `handoffs/`, `reports/`, `deliverables/` as in JARVIS project template. |
| **Documentation in dedicated area** | Pass | `docs/` and multiple `*GUIDE*.md`, `README*.md` present. |
| **Clear separation of content vs code** | Pass | `docs/`, `openapi/`, `src/`, `scripts/` suggest clear separation. |

**Note:** JARVIS rule is that *project* files live under `~/Cursor_Projects/Projects/{Project-Name}/`. dx-docs is a repo unto itself; the question is whether its *outputs* or related deliverables (if any) are stored in a project folder per JARVIS when produced from this repo.

---

### 4. Report Generation & M365 (.cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **M365-compatible outputs** | Cannot assess | Docusaurus typically outputs static HTML; if Word/Excel/PPT are generated elsewhere, need to confirm they are M365-compatible. |
| **Professional formatting** | Cannot assess | Depends on Docusaurus theme and content; would need site review. |
| **Use existing JARVIS/report patterns** | N/A | This repo is a docs site; if it ever feeds into JARVIS report pipelines, it should use `jarvis_convert_to_word`, `Automation/report_generators/`, etc. |

---

### 5. Script Development (Step 3.1 – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Scripts based on JARVIS script template** | Cannot assess | Repo has `scripts/`; would need to inspect for `set -euo pipefail`, trap handlers, logging to `Shared-Outputs/logs/`, etc. |
| **Structured logging (Shared-Outputs/logs, levels)** | Cannot assess | Requires clone and review of scripts. |
| **Error handling (cleanup, trap, exit codes)** | Cannot assess | Requires clone and review of scripts. |
| **Input validation, change tracking, tests** | Cannot assess | Requires clone and review of scripts. |
| **Secrets redacted in logs; audit logging** | Cannot assess | Requires clone and review of scripts. |

**Recommendation:** If dx-docs contains shell or automation scripts, align them with JARVIS Script Development requirements (Automation/script-template.sh, logging_utility.py or JarvisLogger, NIST CSF 2.0 / FFIEC considerations).

---

### 6. Testing (Step 3 – .cursorrules)

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **tests/ directory** | Cannot assess | Root contents do not show `tests/`; may exist under `src/` or elsewhere (would need clone). |
| **TestFramework (jarvis_common) or equivalent** | Cannot assess | Would require inspection of test setup and package.json / config. |
| **Test results to test-reports/** | Cannot assess | Would require CI/config review. |

**Note:** JARVIS rule: all new code must have tests; tests use `jarvis_common.testing.TestFramework`; results in `test-reports/`. For a Docusaurus site, unit/integration tests for components and build are the relevant scope.

---

### 7. Framework-First & Capability Discovery

| Criterion | Result | Evidence / Note |
|-----------|--------|------------------|
| **Use JARVIS tools before creating new** | N/A | Applies when *developing within JARVIS*; dx-docs is a separate repo. |
| **Use existing Automation/ scripts before new code** | N/A | If dx-docs is ever extended from JARVIS workspace, check `.cursor/capability-report.json` and Automation/ first. |
| **Avoid duplicating existing functionality** | Cannot assess | Would require knowing if any dx-docs scripts or docs duplicate JARVIS capabilities (e.g. conversion, reporting). |

---

### 8. Security & Compliance (Summary vs JARVIS Baseline)

| Check | Result | JARVIS-aligned expectation |
|-------|--------|----------------------------|
| SECURITY.md | No | Recommended for vulnerability reporting and compliance evidence. |
| CODEOWNERS | Yes (root) | Pass; ownership is defined. |
| Dependabot (or equivalent) | No | Recommended for dependency scanning (SecDevOps). |
| Branch protection | No | Recommended for PROTECT and change control. |
| .env.example, no secrets in repo | Partial | .env.example ✅; secrets in logs/repo need verification. |

---

### 9. Gaps and Recommendations (JARVIS Perspective)

1. **Compliance visibility:** Document in README or `docs/` how (if at all) dx-docs aligns with NIST CSF 2.0, FFIEC, or OWASP; add SECURITY.md.
2. **Dependency and branch protection:** Add Dependabot (or equivalent) and enable branch protection on default branch to align with SecDevOps and PROTECT.
3. **Scripts (if any):** If `scripts/` contains shell or automation, review against JARVIS Script Development checklist (template, logging, error handling, validation, no secrets in logs).
4. **Tests:** Confirm presence of tests (e.g. under `src/` or CI); if none, add tests and output to a `test-reports/`-like artifact where applicable.
5. **Backup-first:** If maintainers use JARVIS for edits, ensure backup before changing core files (jarvis-backup-manager or equivalent).

---

*Assessment by JARVIS using GitHub Admin token from jarvis-credentials/credentials.env. JARVIS Framework alignment criteria from .cursorrules (Default Compliance Frameworks, File Organization, Mandatory Workflow Steps 3–4, Report Generation Standards, Script Development, Testing).*

**Reassessment (2026-01-28):** A capability-based reassessment using JARVIS workflows, hooks, skills, Fabric patterns, and JARVIS/Atlassian tools is in `~/Cursor_Projects/Projects/Candescent-DX-Docs-Site/REASSESSMENT-dx-docs-using-JARVIS-capabilities-2026-01-28.md`.
