# JARVIS Framework — High-Level Overview for Snyk MCP Team

**Audience:** Snyk MCP integration / engineering
**Purpose:** How JARVIS works so Snyk MCP can integrate cleanly
**Date:** 2026-01-27
**Status:** Living doc — align integrations to this model

---

## 1. What JARVIS Is

- **Type:** AI MCP harness inside **Cursor IDE** — orchestration + tooling + rules, not a single app.
- **Workspace:** `/home/augustine/Cursor_Projects/JARVIS` (framework repo).
  **Projects:** Live under `~/Cursor_Projects/Projects/{Project-Name}/` — **outside** the JARVIS repo.
- **Mission:** AppSec Intelligence Orchestration (ownership, risk, legacy replacement, prioritized plans).
  Frameworks: **NIST CSF 2.0**, **FFIEC**, **GRCM**.

**Principles that affect integrations:**

- **Framework-first:** Prefer existing JARVIS tools and scripts over new code or new MCPs.
- **Stateless:** Continuity via JSON/handoffs, not in-memory state.
- **Evidence-first:** Treat heuristics as weak until corroborated; no guessing when signal is low.
- **Tool budget:** Cursor has an ~80-tool limit; we use **profiles** to load only what’s needed.

---

## 2. Rules That Affect MCP Integrations

### 2.1 Mandatory pre-session protocol (every chat)

1. **Capability discovery (required first)**
   - Run: `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
   - Agents must report: “Capability discovery complete. Found X tools, Y patterns…”
   - Use `.cursor/capability-report.json` to see what already exists before adding or calling tools.

2. **Framework-first usage**
   - Prefer **JARVIS-wrapped tools** (`jarvis_*`) over raw MCP tools when both exist.
   - Use **MCP Harness profiles** (e.g. “security”, “documentation”) instead of ad‑hoc server config.
   - Reuse `Automation/` scripts and patterns before writing new automation.

3. **Project path rule (critical)**
   - **Correct:** `~/Cursor_Projects/Projects/{Project-Name}/`
   - **Wrong:** Anything under `JARVIS/Projects/` or workspace-relative `Projects/`
   - All project deliverables, reports, and handoffs go under the **Projects** tree, not inside JARVIS.

4. **Backup-before-edit**
   - Before changing JARVIS core files, run:
     `python3 Automation/jarvis-backup-manager.py --backup-personal`
   - Pre-commit checks for a recent backup.

**Why this matters for Snyk MCP:**
Any Snyk-related workflows (e.g. “run Snyk”, “push to Confluence”) will be executed by agents that **must** run capability discovery first and prefer JARVIS tools and profiles. Design the Snyk integration so it can be: (a) loaded via a profile, and (b) invoked through JARVIS wrappers or clear “when to use Snyk vs JARVIS” guidance.

---

## 3. Tools and Servers (High-Level)

- **~80 tools total** (across 7 servers in the current registry).
- **Tool budget:** Cursor’s limit is ~80; we stay under it by loading only the **active profile** (see Section 5).

| Server     | Role / theme              | Example tools / note |
|-----------|----------------------------|-----------------------|
| **jarvis** | Core framework & docs     | `jarvis_create_compliant_documentation`, `jarvis_generate_mermaid_diagram`, `jarvis_convert_to_word`, `jarvis_analyze_documentation`, `jarvis_create_project`, `jarvis_update_risk_register`, `jarvis_web_search`, file/time, Cursor docs/settings |
| **cursor_mcp** | Cursor IDE & docs   | `cursor_docs_search`, `cursor_docs_fetch`, settings analyze/recommend/apply, file/dir ops, `cursor_models_list` |
| **atlassian** | Jira & Confluence      | Jira CRUD, Confluence search/get/create — used for Security Tools / Snyk PoV pages |
| **slack**  | Collaboration            | Search/send/read channels and threads, canvas, user profile |
| **ms_learn_docs** | MS learning content | `microsoft_docs_search`, `microsoft_code_sample_search`, `microsoft_docs_fetch` |
| **browser_use** | Browser automation   | Navigate, snapshot, click, type, screenshot, console/network |
| **pai**    | Local AI / agents        | `pai_manage_context`, `pai_agent_router`, `pai_run_skill`, `pai_query_local_ai` |

**Tool categories (from capability report):**
Documentation (15), Automation (15), Communication (10), Configuration (10), File (8), Project-management (7), Utilities (5), plus risk, agent/context, and AI-query.

**Implication for Snyk:**
A “Snyk MCP” would be an additional server. To avoid blowing the tool budget, it should be:

- Wired into the **MCP Harness** and only loaded in profiles that need security/AppSec (e.g. “security” or “compliance”).
- Documented in tool-profiles and, if we add JARVIS wrappers, in the same “framework-first” order (use `jarvis_*` when a wrapper exists; use Snyk MCP when the task is Snyk-specific).

---

## 4. JARVIS MCP Tool Priority (Relevant to Snyk Workflows)

When agents do **documentation, reports, or compliance** (e.g. Snyk PoV, security standards pages), they are instructed to use, in order:

1. **Documents:** `jarvis_convert_to_word`, `jarvis_create_compliant_documentation`, `jarvis_generate_mermaid_diagram`
2. **Analysis:** `jarvis_analyze_documentation`
3. **Projects/risk:** `jarvis_create_project`, `jarvis_update_risk_register`
4. **Publishing:** Atlassian (Confluence) for Security Tools / Snyk content — we already have Automation scripts that target Confluence (e.g. `update_snyk_pov_confluence_body.py`, `upload_snyk_pov_to_confluence.py`).

So a “Snyk flow” often looks like: **Snyk data/APIs** → **JARVIS tools** (format, compliance, docs) → **Atlassian** (Confluence). Design Snyk MCP to slot into that pipeline (data/provider) rather than replacing JARVIS doc/risk/project tools.

---

## 5. MCP Harness — How Servers Get Loaded

We don’t load every MCP server at once.

- **Master config:** `Integrations/mcp-harness/mcp-master.json` — all servers.
- **Profiles:** `Integrations/mcp-harness/tool-profiles.yaml` — task-based subsets (e.g. “documentation”, “security”, “communication”).
- **Active config:** `~/.cursor/mcp.json` — **generated** from a chosen profile; only those servers (and their tools) are loaded.

So:

- **Snyk MCP** should be:
  - Defined in `mcp-master.json`, and
  - Listed in the right **profile(s)** (e.g. security, compliance, AppSec).
- Tool count per profile is tracked; adding Snyk tools will consume budget in those profiles.

Best practice: document Snyk’s tool count and which profiles it belongs to in the harness (or in a short “Snyk MCP” section in this doc / in `tool-profiles.yaml`).

---

## 6. Fabric and PAI (Patterns and Agents)

- **Fabric:** 233+ **patterns** (prompts/workflows) under `Integrations/fabric-mcp-server/patterns` — e.g. threat modeling, summaries, reports, security writeups. Security-related ones (e.g. `create_stride_threat_model`, `ask_secure_by_design_questions`, `write_semgrep_rule`) can be composed with Snyk outputs.
- **PAI:** “Personal AI Infrastructure” — agents, contexts, and skills. Used for structured tasks (e.g. `pai_agent_router`, `pai_run_skill`). A “security” or “AppSec” skill could call Snyk MCP when appropriate.

Snyk MCP doesn’t need to know Fabric/PAI internals; it just needs to produce outputs that JARVIS agents can feed into those patterns and skills.

---

## 7. Automation and Where Snyk Fits

- **Automation home:** `Automation/` — 60+ scripts (reports, Confluence, backups, discovery, etc.).
- **Snyk-related today:**
  - `update_snyk_pov_confluence_body.py`
  - `upload_snyk_pov_to_confluence.py`
  - `update_appsec_pages_snyk_contrast.py`
  and Confluence/security docs in `Documentation/` (e.g. `Snyk-PoV-Requirements.md`, `Snyk-Security-Standardization-Plan.md`, `CONFLUENCE-UPDATE-PLAN-SNYK-86-CONTRAST-JFROG-14.md`).

A Snyk MCP can:

- Provide **live Snyk data** (e.g. issues, projects) to those scripts or to JARVIS tools.
- Stay consistent with **backup-first** and **project-path** rules when writing any new automation (e.g. new scripts under `Automation/`, project outputs under `~/Cursor_Projects/Projects/`).

---

## 8. Compliance and Output Standards

- **Frameworks:** NIST CSF 2.0, FFIEC, GRCM.
- **Outputs:** M365-compatible (Word, Excel, etc.); professional formatting.
- **Confidence:** Agents use explicit confidence (0–100); heuristic-only findings capped (e.g. ≤40) unless corroborated.

For Snyk: if JARVIS agents turn Snyk data into **reports or Confluence content**, those outputs will follow these standards. Snyk MCP’s job is to expose data and (if desired) minimal “Snyk-native” views; JARVIS handles compliance formatting and placement.

---

## 9. Quick Checklist for Snyk MCP Integration

- [ ] **Harness:** Add Snyk server to `mcp-master.json`; add to appropriate profile(s) in `tool-profiles.yaml`; ensure profile tool count stays ≤80.
- [ ] **Framework-first:** If we add JARVIS wrappers for Snyk (e.g. `jarvis_snyk_*`), document when to use wrapper vs direct Snyk MCP.
- [ ] **Discovery:** Ensure `capability-discovery.py` (or equivalent) can reflect Snyk tools in `.cursor/capability-report.json` so agents “see” Snyk before using it.
- [ ] **Paths:** Any Snyk-related project artifacts (reports, handoffs) go under `~/Cursor_Projects/Projects/`, not under `JARVIS/Projects/`.
- [ ] **Existing automation:** Reuse or extend existing Snyk–Confluence scripts; don’t duplicate their behavior inside Snyk MCP unless we explicitly decide to.
- [ ] **Docs:** Point Snyk MCP docs to this file and to `Documentation/MCP-HARNESS-EXPLANATION.md` for harness details.

---

## 10. References Inside JARVIS

| Topic            | Location |
|------------------|----------|
| Full framework   | `Documentation/JARVIS-FRAMEWORK-COMPREHENSIVE-REPORT.md` |
| MCP Harness      | `Documentation/MCP-HARNESS-EXPLANATION.md` |
| Tool profiles    | `Integrations/mcp-harness/tool-profiles.yaml` |
| Master MCP config| `Integrations/mcp-harness/mcp-master.json` |
| Capability report| `.cursor/capability-report.json` (after discovery) |
| Project rules    | `.cursorrules` (root) |
| Snyk / Confluence| `Documentation/Snyk-Security-Standardization-Plan.md`, `Documentation/CONFLUENCE-UPDATE-PLAN-SNYK-86-CONTRAST-JFROG-14.md` |

---

**Summary for Snyk MCP:**
JARVIS is a rules-driven, profile-based MCP harness in Cursor. Use capability discovery first, JARVIS tools for docs/compliance/risk, and the harness to load Snyk only when needed. Projects and deliverables live under `~/Cursor_Projects/Projects/`. Fit Snyk in as a **profile-based security data source** and align with existing Confluence/Snyk automation so the framework-first and tool-budget rules are satisfied.
