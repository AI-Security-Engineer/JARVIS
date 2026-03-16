# Confluence Update Plan: Snyk 86% + Contrast & JFrog 14%

**Created:** 2026-01-27
**Framework:** JARVIS
**Purpose:** Plan for updating Confluence AppSec pages to reflect finalized tooling: Snyk ~86% primary, Contrast (RASP) + JFrog (Artifactory) for remaining ~14%.

---

## 1. Capability Discovery & Prior Investigations (JARVIS Rules)

### 1.1 Capability Discovery (Completed)

Per JARVIS pre-chat protocol, capability discovery was run. Relevant findings:

- **JARVIS MCP tools:** 80 tools across 7 servers
- **Atlassian MCP:** `atlassian_search_confluence`, `atlassian_get_confluence_page`, `atlassian_update_confluence_page`, `atlassian_create_confluence_page`
- **Framework location:** `.cursor/capability-report.json`

### 1.2 Prior Investigations Pulled

| Artifact | Location | Purpose |
|----------|----------|---------|
| **Confluence Security Tools content (wiki source)** | `Documentation/Confluence-Security-Tools-Standardization-Update.md` | Canonical Confluence wiki markup for Standardization Analysis page |
| **Confluence update instructions** | `Documentation/CONFLUENCE-UPDATE-INSTRUCTIONS.md` | Page IDs, update methods (MCP, Python, manual) |
| **Confluence update final status** | `Documentation/CONFLUENCE-UPDATE-FINAL-STATUS.md` | Completed page updates, image upload status |
| **Security standardization summary** | `Documentation/Security-Standardization-Plans-Summary.md` | Snyk 86% / Contrast RASP 14% decision rationale |
| **Security tools standardization recommendation** | `Documentation/Security-Tools-Standardization-Recommendation.md` | JFrog retained for artifact repository; Contrast + Snyk coverage |
| **AppSec Confluence update script** | `Automation/update_appsec_pages_snyk_contrast.py` | Updates Security Tools & Integration + SDLC via REST API |
| **Security Tools & Integration updated content** | `data/confluence_pages/child_page_4_security_tools_and_integration_updated.json` | JSON body for page 546341005 |
| **SDLC updated content** | `data/confluence_pages/child_page_2_secure_development_lifecycle_(sdlc)_updated.json` | JSON body for page 546340986 |
| **Standardization Analysis content** | `data/confluence_pages/security_tools_standardization_analysis.json` | JSON for page 578258793 |

### 1.3 Confluence Page IDs (from Prior Investigations)

| Page | Page ID | Space | URL pattern |
|------|---------|-------|--------------|
| Security Tools Standardization Analysis | **578258793** | APPSEC | `.../wiki/spaces/APPSEC/pages/578258793/...` |
| Security Tools & Integration | **546341005** | APPSEC | `.../wiki/spaces/APPSEC/pages/546341005/...` |
| Secure Development Lifecycle (SDLC) | **546340986** | APPSEC | `.../wiki/spaces/APPSEC/pages/546340986/...` |

---

## 2. Finalized Tooling Model (Decision to Reflect)

**Snyk ≈ 86% coverage (primary)**
- SAST, DAST, IAST, SCA, Container, SBOM
- Primary platform for development and testing workflows

**Contrast + JFrog ≈ 14% (remaining)**
- **Contrast:** RASP only (runtime application self-protection; production protection)
- **JFrog:** Artifactory coverage (artifact repository; core infrastructure)

So the “14%” is explicitly **Contrast (RASP) + JFrog (Artifactory)**, not Contrast alone. Confluence wording should state that Snyk is primary at ~86%, and that Contrast and JFrog together cover the remaining ~14% for RASP and Artifactory.

---

## 3. Scope of Confluence Updates

### 3.1 Pages to Update

1. **Security Tools Standardization Analysis** (578258793)
   - **Objective:** State final decision: Snyk 86% primary; Contrast (RASP) + JFrog (Artifactory) = 14%.
   - **Actions:**
     - Executive summary: “Finalized: Snyk primary (~86%); Contrast (RASP) + JFrog (Artifactory) for remaining ~14%.”
     - Option 1 / “Recommended” section: Snyk Primary (86%) + **Contrast (RASP) + JFrog (Artifactory)** for 14%.
     - Coverage tables/matrices: Add JFrog row/column where “Artifactory / artifact repository” is discussed; keep Contrast limited to RASP in those tables.
     - “Implementation” / “Distribution” bullets: Call out JFrog for Artifactory, Contrast for RASP.
     - Remove or soften “two options / decision pending” where the decision is now made.
   - **Content source:**
     - Update `Documentation/Confluence-Security-Tools-Standardization-Update.md` first (add JFrog, clarify 14% = Contrast + JFrog), then use that as the source for Confluence wiki content.

2. **Security Tools & Integration** (546341005)
   - **Objective:** Reflect Snyk as primary; Contrast for RASP; JFrog for Artifactory.
   - **Actions:**
     - Tool/platform table: Snyk “Primary (~86%)”; Contrast “RASP (part of 14%)”; JFrog “Artifactory / artifact repository (part of 14%).”
     - Any “standardization status” or “recommendation” blurb: align with finalized 86/14 split and JFrog.
     - Ensure links to Security Tools Standardization Analysis (578258793) remain.
   - **Content source:**
     - `data/confluence_pages/child_page_4_security_tools_and_integration_updated.json` (or a new “_v2” / “_snyk_86_jfrog_14” variant produced by the plan scripts).

3. **Secure Development Lifecycle (SDLC)** (546340986)
   - **Objective:** Security testing and tool sections consistent with finalized stack.
   - **Actions:**
     - In “Security Testing” / tooling sections: Snyk primary; Contrast for RASP; JFrog for Artifactory.
     - Replace “evaluation in progress” / “decision pending” with “Finalized: Snyk 86%, Contrast + JFrog 14%” and link to 578258793.
   - **Content source:**
     - `data/confluence_pages/child_page_2_secure_development_lifecycle_(sdlc)_updated.json` (or an updated variant).

### 3.2 Content Edits to Implement (Summary)

- **Everywhere:**
  - “14%” = **Contrast (RASP) + JFrog (Artifactory)**.
  - “Finalized” or “Standardized” (not “recommended option” or “pending decision”) for this model.
- **Standardization Analysis (578258793):**
  - Add JFrog/Artifactory to coverage section and implementation/distribution.
  - Harden “Option 1” (or equivalent) as the **chosen** model: Snyk 86%, Contrast + JFrog 14%.
- **Security Tools & Integration (546341005):**
  - Table: Snyk primary, Contrast RASP, JFrog Artifactory; retain links to 578258793.
- **SDLC (546340986):**
  - Short standardized-stack statement + link to 578258793.

---

## 4. JARVIS Framework Rules Applied

### 4.1 Backup-First (Step 2 of Mandatory Workflow)

Before changing any Confluence content or Automation/config that drives it:

- Run:
  `python3 Automation/jarvis-backup-manager.py --backup-personal`
- Ensure backup includes (or is scoped per project policy):
  - `Documentation/Confluence-Security-Tools-Standardization-Update.md`
  - `data/confluence_pages/*.json`
  - `Automation/update_appsec_pages_snyk_contrast.py`
  - Any new/edited scripts or config introduced for this update.

### 4.2 Use Existing Capabilities First

- **Atlassian MCP:** Prefer `atlassian_get_confluence_page` + `atlassian_update_confluence_page` for applying finalized content.
- **Automation:** Use `Automation/update_appsec_pages_snyk_contrast.py` pattern (REST + credentials from `~/.cursor/mcp.json`) for bulk/page updates if MCP is not used.
- **Content preparation:** Keep `Documentation/Confluence-Security-Tools-Standardization-Update.md` as the single source of wiki markup for the Standardization Analysis page, then propagate to `data/confluence_pages` or direct Confluence payloads.
- **JARVIS tools:** If available, use `jarvis_confluence_update_page` / equivalent wrapper instead of ad‑hoc scripts.

### 4.3 Evidence & Compliance

- Updates align with NIST CSF 2.0 (e.g. GOVERN/IDENTIFY/PROTECT/DETECT/RESPOND/RECOVER) and existing Security Standardization Plans.
- No new evidence schema is required; Confluence remains the “visualization layer,” JARVIS/ECR the system of record.
- If your process requires it, log “Confluence pages updated to reflect Snyk 86% + Contrast & JFrog 14%” in ECR or change log.

---

## 5. Step-by-Step Execution Plan

### Phase 1: Prepare Content (in Repo)

| Step | Action | Owner |
|-----|--------|--------|
| 1.1 | Update `Documentation/Confluence-Security-Tools-Standardization-Update.md`: add JFrog/Artifactory to 14%, set “Finalized: Snyk 86% + Contrast & JFrog 14%,” adjust tables and implementation bullets | Author |
| 1.2 | If needed, add a short “Three-tool model” subsection: Snyk (86%), Contrast (RASP), JFrog (Artifactory) | Author |
| 1.3 | Export or copy revised wiki markup into `data/confluence_pages/security_tools_standardization_analysis.json` (or a dedicated “_snyk_86_jfrog_14” file) for page 578258793 | Script/Author |
| 1.4 | Update `data/confluence_pages/child_page_4_security_tools_and_integration_updated.json` with Snyk primary, Contrast RASP, JFrog Artifactory, and link to 578258793 | Author/Script |
| 1.5 | Update `data/confluence_pages/child_page_2_secure_development_lifecycle_(sdlc)_updated.json` with finalized stack and link to 578258793 | Author/Script |

### Phase 2: Backup & Safety

| Step | Action | Owner |
|-----|--------|--------|
| 2.1 | Run `python3 Automation/jarvis-backup-manager.py --backup-personal` | Automation |
| 2.2 | Confirm backup completed and includes Confluence-related paths above | Reviewer |

### Phase 3: Publish to Confluence

| Step | Action | Tool/Script |
|-----|--------|-------------|
| 3.1 | Update **Security Tools Standardization Analysis** (578258793) with finalized wiki content (including JFrog/Artifactory in 14%) | `atlassian_update_confluence_page` or `Automation/update_confluence_page_direct.py` / equivalent |
| 3.2 | Update **Security Tools & Integration** (546341005) with revised tool table and standardization blurb | `atlassian_update_confluence_page` or `Automation/update_appsec_pages_snyk_contrast.py` (or script that uses child_page_4 content) |
| 3.3 | Update **Secure Development Lifecycle** (546340986) with finalized stack and link | Same as 3.2 if script updates both; else separate `atlassian_update_confluence_page` call |

### Phase 4: Validate & Record

| Step | Action | Owner |
|-----|--------|--------|
| 4.1 | Open each page in browser: 578258793, 546341005, 546340986; confirm “Snyk 86%,” “Contrast (RASP),” “JFrog (Artifactory),” and “Finalized”/“Standardized” wording | Reviewer |
| 4.2 | Check cross-links (e.g. Security Tools & Integration → Standardization Analysis) | Reviewer |
| 4.3 | Append to this document or to `Documentation/CONFLUENCE-UPDATE-FINAL-STATUS.md`: date, page IDs, one-line summary “Updated to Snyk 86% + Contrast & JFrog 14%” | Author |

---

## 6. Automation & Scripts

### 6.1 Existing Scripts to Reuse or Extend

- **`Automation/update_appsec_pages_snyk_contrast.py`**
  - Uses `PAGE_IDS["security_tools"]` (546341005) and `PAGE_IDS["sdlc"]` (546340986).
  - Can be run after `child_page_4_*` and `child_page_2_*` JSON files are updated with JFrog/Artifactory and finalized wording.
  - Ensure script reads from the correct updated JSON paths.

- **`Automation/update_confluence_page_direct.py`** / **`Automation/update_confluence_page_mcp.py`**
  - Use for one-off updates (e.g. Standardization Analysis 578258793) if they accept page_id + content file.

- **`Automation/fetch_confluence_page.py`**
  - Use to pull current body before edits, if you need to merge or compare.

### 6.2 MCP Tools (Preferred Where Available)

- **Read:** `atlassian_get_confluence_page` with `page_id` and desired `export_format` (e.g. `storage` or `wiki`).
- **Write:** `atlassian_update_confluence_page` with `page_id`, `content`, and `content_format: "wiki"` (or `storage` if content is in storage format).
- **Credentials:** From `~/.cursor/mcp.json` (Atlassian env) or equivalent; same as used by `update_appsec_pages_snyk_contrast.py`.

### 6.3 Optional New Script

If you want a single entry point for this plan:

- **`Automation/update_confluence_snyk_86_contrast_jfrog_14.py`**
  - Inputs: paths to the three content files (Standardization Analysis, Security Tools, SDLC).
  - Logic: load content → optional wiki/storage conversion → call Confluence REST (or drive MCP) for 578258793, 546341005, 546340986.
  - Must run only after backup and after content files are updated per Phase 1.

---

## 7. JFrog / Artifactory Wording (14%)

Use consistent phrasing on Confluence:

- **Short:** “Contrast (RASP) and JFrog (Artifactory) cover the remaining ~14%.”
- **Explicit:** “Snyk is primary at ~86%. The remaining ~14% is provided by Contrast for runtime application self-protection (RASP) and JFrog for artifact repository (Artifactory) coverage and core infrastructure.”
- **Table row/column:** e.g.
  - **Contrast:** RASP only (part of 14%).
  - **JFrog:** Artifactory / artifact repository; core infrastructure (part of 14%).

Align with existing JARVIS docs (e.g. “JFrog: Retained (artifact repository - infrastructure)” in `Security-Tools-Standardization-Recommendation.md`).

---

## 8. Summary Checklist

- [ ] Capability discovery run; prior investigations and page IDs recorded in this plan.
- [ ] Finalized model documented: Snyk ~86%, Contrast (RASP) + JFrog (Artifactory) ~14%.
- [ ] `Confluence-Security-Tools-Standardization-Update.md` updated with JFrog and “Finalized” wording.
- [ ] `data/confluence_pages` JSON files updated for 578258793, 546341005, 546340986.
- [ ] Backup created per JARVIS backup-first workflow.
- [ ] Confluence pages 578258793, 546341005, 546340986 updated via MCP or Automation scripts.
- [ ] Validation done (browser + links); status recorded in CONFLUENCE-UPDATE-FINAL-STATUS or this doc.

---

**Related docs**

- [Confluence Security Tools Standardization Update (content source)](./Confluence-Security-Tools-Standardization-Update.md)
- [CONFLUENCE-UPDATE-INSTRUCTIONS](./CONFLUENCE-UPDATE-INSTRUCTIONS.md)
- [CONFLUENCE-UPDATE-FINAL-STATUS](./CONFLUENCE-UPDATE-FINAL-STATUS.md)
- [Security Standardization Plans Summary](./Security-Standardization-Plans-Summary.md)
- [Security Tools Standardization Recommendation](./Security-Tools-Standardization-Recommendation.md)

---

_Last Updated: 2026-01-27_
_Framework: JARVIS_
_Status: Plan ready for execution_
