# Snyk MCP Server: Envisioned Use and Integration with SCMs, CI/CD, and JARVIS

**Created:** 2026-01-27
**Framework:** JARVIS
**Purpose:** Explain how we envision using the Snyk MCP server and integrating it with SCMs, CI/CD pipelines, and the rest of the framework.
**Related:** [Snyk Security Standardization Plan](./Snyk-Security-Standardization-Plan.md), [JARVIS Framework High-Level for Snyk MCP Team](./JARVIS-FRAMEWORK-HIGH-LEVEL-FOR-SNYK-MCP-TEAM.md)

---

## 1. How We Envision Using the Snyk MCP Server

### 1.1 Role of Snyk MCP in JARVIS

The **Snyk MCP server** is the programmatic interface between JARVIS agents and Snyk. We use it as a **security data source**, not as a replacement for JARVIS doc/risk/compliance tools.

- **Snyk MCP provides:** Projects, issues (vulnerabilities, licenses), scan results, SBOMs, container/IAST/SAST/DAST/SCA data, and—where the API supports it—pipeline/CI status. Agents call Snyk MCP when the task is “get Snyk data” (e.g., “list issues for project X,” “get SBOM for repo Y,” “what’s the status of the last scan?”).
- **JARVIS provides:** Compliance documentation (`jarvis_create_compliant_documentation`), risk register updates (`jarvis_update_risk_register`), Confluence/Jira updates (via Atlassian MCP), and automation scripts. Agents use JARVIS tools to turn Snyk data into GRC artifacts, ECR evidence, and Confluence/Snyk PoV content.
- **Flow:** **Snyk (API/MCP)** → **JARVIS** (format, map to controls, register evidence) → **Atlassian** (Jira issues, Confluence pages). Snyk MCP sits at the “data” end of that pipeline.

### 1.2 Load Model: Profiles and Tool Budget

We load MCP servers by **profile** to stay under Cursor’s ~80-tool limit. Today the **security** profile loads Contrast + JARVIS (risk, compliant docs). We envision:

- **Snyk MCP** as a new server in `mcp-master.json`.
- **Security-related profiles** (e.g. `security`, `security_github`, or a dedicated `snyk` / `appsec` profile) including Snyk MCP when the task is Snyk/AppSec. Contrast stays for RASP; Snyk covers SAST/DAST/IAST/SCA/Container/SBOM.
- **Tool count:** Snyk MCP’s tools are counted in the profile. We aim to keep each profile ≤75 tools so the combined set stays under the limit. Profiles would be documented in `tool-profiles.yaml` (e.g. “security + Snyk” or “appsec: Snyk + Contrast + JARVIS + optional GitHub”).

Agents run **capability discovery** first; the capability report should list Snyk tools when the Snyk server is in the active profile so agents “see” Snyk before calling it.

### 1.3 Framework-First and Wrappers

- **When to call Snyk MCP:** When the user or task needs **Snyk-native data** (projects, issues, scans, SBOM, severity, etc.). No JARVIS wrapper is required for that.
- **When to use JARVIS tools:** When the outcome is **documentation, risk, or compliance** (e.g. “create compliance report from Snyk findings,” “update risk register from critical Snyk issues,” “push Snyk PoV to Confluence”). We prefer `jarvis_create_compliant_documentation`, `jarvis_update_risk_register`, and Atlassian MCP over reimplementing that in Snyk MCP.
- **Optional JARVIS wrappers:** If we add tools like `jarvis_snyk_report_to_ecr` or `jarvis_snyk_findings_to_confluence`, they would orchestrate “Snyk MCP → JARVIS/Atlassian” in one call. Those wrappers would live in the JARVIS server and call Snyk MCP (or Snyk API) under the hood. The rule stays: use the wrapper when it exists; use Snyk MCP directly when the task is “get/use Snyk data.”

---

## 2. SCM Integration (Source Code Management)

### 2.1 Primary SCM: GitHub

We treat **GitHub** as the primary SCM. JARVIS already uses it in two ways:

- **GitHub MCP server:** Repo discovery, issues, PRs, security advisories, Dependabot, code search. Profiles like `github_work`, `github_personal`, and `github_enterprise_admin` load these tools.
- **AppSec Intelligence agents:** “Agent B: GitHub Correlation” uses the **GitHub repo inventory** (read-only) to map repos to applications and teams. That mapping is evidence for ownership and risk.

Snyk ties into this by **project/repo linkage**:

- **Snyk projects** are associated with repos (e.g. GitHub repo URL or org/repo). Snyk MCP exposes project and scan data. JARVIS agents use that to:
  - Correlate “Snyk project X” ↔ “GitHub repo Y” ↔ “Application Z” (using existing Agent B–style logic or equivalent automation).
  - Drive evidence and reports per app/repo (e.g. “evidence for repo R” = Snyk issues + SBOM for the Snyk project linked to R).

We do **not** expect Snyk MCP to replace GitHub MCP. We expect:

- **GitHub MCP:** Repo list, metadata, issues, PRs, security advisories, Dependabot.
- **Snyk MCP:** Snyk projects, issues, scans, SBOMs—often keyed by repo or by Snyk org/project. Agents combine both when doing “security posture of repo X” or “evidence for app Y.”

If other SCMs (e.g. GitLab, Azure Repos) are used in the future, the same idea holds: Snyk MCP provides Snyk’s view of projects/scans; JARVIS/agents map that to SCM entities (repos, branches) using whatever SCM tools we have.

### 2.2 Repo → App → Evidence Chain

Target flow:

1. **GitHub (SCM):** Repo inventory and app/repo mapping (today: Agent B + GitHub MCP; later: automation that writes to a small “repo ↔ app” store or Confluence/ECR).
2. **Snyk:** Projects linked to those repos; scans run in CI/CD (see below).
3. **Snyk MCP:** Agents pull projects, issues, SBOMs by project/repo.
4. **JARVIS:** Maps findings to NIST/FFIEC/PCI/OWASP controls, updates risk register, creates compliant docs, registers evidence in ECR.
5. **Atlassian:** Jira issues for remediation (e.g. “Snyk alerts → JIRA issues → ECR” per the Snyk Security Standardization Plan), Confluence for Security Tools / Snyk PoV / compliance views.

So “SCM integration” in our vision means: **repos (GitHub) are the spine; Snyk projects and scans attach to those repos; Snyk MCP exposes Snyk data; JARVIS + Atlassian consume it for GRC and ticketing.**

---

## 3. CI/CD Pipeline Integration

### 3.1 How We Want Snyk to Plug Into Pipelines

The [Snyk Security Standardization Plan](./Snyk-Security-Standardization-Plan.md) defines pipeline integration as a success criterion. We envision:

- **Snyk in the pipeline:** Snyk CLI or native Snyk integration runs in CI (e.g. GitHub Actions, Azure DevOps, Jenkins, etc.) on every build or on main-branch builds. Scans include SAST, SCA, container, and—where applicable—IAST/DAST.
- **Gates:** Security gates block or warn on critical/high findings according to policy (e.g. block release on critical, allow with review on high). Target: “Pipelines with Snyk gates / Total pipelines” ≥ 90% (per plan).
- **Performance:** Build time impact kept small (e.g. &lt;10% DOD, &lt;20% DOA). Scans run in parallel where possible so CI/CD integration doesn’t become a bottleneck.
- **Configuration as code:** Pipeline configs (e.g. `.github/workflows/*.yml`, Azure Pipelines YAML) are the source of truth for “which repos get Snyk, when, and with which gates.” JARVIS does not configure pipelines directly; we document and audit that Snyk is present and gated in the right pipelines.

### 3.2 How Snyk MCP Relates to CI/CD

Snyk MCP does **not** drive or configure CI/CD. It **consumes** the outcomes:

- **After** a run, Snyk has new scan results, issues, and possibly SBOMs. That state is what Snyk MCP exposes (projects, issues, scan metadata).
- Agents use Snyk MCP to:
  - Answer “what did the last scan find for repo X?” or “list open critical/high issues for project Y.”
  - Feed that into JARVIS (ECR, risk register, compliance docs) and into Jira (tickets from Snyk alerts).
- We may add automation (e.g. webhooks or cron) that “on new Snyk results” → call JARVIS automation or MCP-triggered flows to update ECR and Jira. Those flows would **use** Snyk MCP (or Snyk API) to read the new results, then call JARVIS/Atlassian.

So: **CI/CD runs Snyk; Snyk MCP and JARVIS consume Snyk’s data.** Integration metrics we care about:

- **CI/CD Integration Rate:** Pipelines with Snyk gates / Total pipelines (target ≥ 90%).
- **Findings reach JARVIS:** “Findings reported to JARVIS framework” and “Evidence registered in ECR” (target &lt;5 min trace time per FFIEC).
- **Snyk → Jira:** “Snyk alerts → JIRA issues → ECR” as in the standardization plan.

### 3.3 Evidence and Compliance Automation

The plan requires:

- **Snyk API / Snyk MCP** → **JARVIS ECR** for evidence (e.g. “vulnerability scan performed,” “SBOM for app X”).
- **Snyk alerts** → **Jira issues** → **ECR** for remediation tracking.
- **NIST CSF 2.0, PCI DSS 4.0, OWASP, FFIEC:** Control-level evidence populated from Snyk scan results and SBOMs.

We envision:

- **Snyk MCP** used by agents (or by JARVIS automation scripts) to pull projects, issues, and SBOMs.
- **JARVIS tools and Automation** doing the “write to ECR,” “create Jira issue,” “map to control” steps. Those can be wrappers that call Snyk MCP + Atlassian MCP + ECR/backend, or existing Automation scripts (e.g. `update_appsec_pages_snyk_contrast.py`, `upload_snyk_pov_to_confluence.py`) extended to take Snyk MCP output as input.

---

## 4. End-to-End Picture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ SCM (GitHub)                                                                 │
│ - Repo inventory, app ↔ repo mapping                                        │
│ - GitHub MCP: repos, issues, PRs, Dependabot, security advisories           │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ CI/CD Pipelines                                                              │
│ - Snyk CLI / Snyk integration in Azure DevOps, GitHub Actions, Jenkins, etc.│
│ - SAST, SCA, container (and IAST/DAST where applicable)                      │
│ - Security gates (block/warn on critical/high)                              │
│ - Scans trigger on every build or main-branch                                │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ Snyk (SaaS)                                                                  │
│ - Projects linked to repos                                                  │
│ - Issues, scans, SBOMs, container/IAST data                                │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ Snyk MCP Server (in JARVIS security/appsec profile)                          │
│ - List projects, issues, scans; get SBOM; filter by severity/repo          │
│ - Used by agents and Automation when the task is “use Snyk data”            │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    ▼              ▼              ▼
┌───────────────────────┐ ┌───────────────┐ ┌─────────────────────────────────┐
│ JARVIS                 │ │ Atlassian MCP │ │ Automation                       │
│ - jarvis_update_       │ │ - Jira issues │ │ - ECR evidence registration       │
│   risk_register        │ │   from Snyk   │ │ - Confluence/Snyk PoV updates     │
│ - jarvis_create_       │ │   alerts      │ │ - update_appsec_pages_snyk_        │
│   compliant_           │ │ - Confluence  │ │   contrast.py, etc.               │
│   documentation        │ │   Security     │ │ - Snyk → control mapping          │
│ - ECR evidence         │ │   Tools pages  │ │                                   │
└───────────────────────┘ └───────────────┘ └─────────────────────────────────┘
```

---

## 5. Summary

- **Snyk MCP:** Security **data** source. Loaded in security/appsec profiles; used when agents need Snyk projects, issues, scans, SBOMs. Not used to replace JARVIS doc/risk/compliance tools.
- **SCM (GitHub):** Primary SCM. GitHub MCP for repo/app mapping and security advisories. Snyk projects are linked to repos; Snyk MCP + JARVIS correlate Snyk data with repos/apps for evidence and reporting.
- **CI/CD:** Pipelines run Snyk (gates, scans on build/main). Snyk MCP and JARVIS **consume** Snyk results for ECR, Jira, Confluence, and compliance—they don’t configure pipelines.
- **Evidence/GRC:** Snyk → JARVIS (ECR, risk register, compliant docs) and Snyk → Jira → ECR. Implemented via agents using Snyk MCP + JARVIS + Atlassian, and/or JARVIS wrappers and Automation scripts that call Snyk MCP.

This is the working vision we use when designing or onboarding the Snyk MCP server and when extending SCM/CI/CD integration.
