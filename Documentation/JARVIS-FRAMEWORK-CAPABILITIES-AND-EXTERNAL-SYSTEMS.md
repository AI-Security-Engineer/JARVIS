# JARVIS Framework: Capabilities and How You Use External Tools, Systems, and Programs

**Purpose:** Explain what the JARVIS Framework can do and how it connects to external tools, systems, and programs.
**Audience:** Users, auditors, and implementers.
**Source:** Capability discovery (`.cursor/capability-report.json`), `.cursorrules`, and framework docs.

---

## 1. What the JARVIS Framework Is

JARVIS is a **framework** that runs inside **Cursor IDE** and coordinates:

- **Rules and protocol** — Mandatory capability discovery, framework-first use of existing tools, project file paths, backup-first workflow.
- **A single credential store** — `jarvis-credentials/credentials.env` (loaded via `Automation/load-credentials.sh`).
- **Unified tooling** — The **JARVIS MCP Server** exposes 80+ tools (many are wrappers around other MCP servers and external APIs).
- **Automation scripts** — Python/shell in `Automation/` that call external APIs (GitHub, Atlassian, QuickBase, Contrast, Kali) using the same credentials.
- **Patterns and context** — Fabric patterns (233+), PAI agents/contexts, and Cursor skills/subagents for consistent workflows.

You interact with JARVIS through **Cursor** (Chat, Composer, Agent). The AI uses JARVIS rules, runs capability discovery, and then uses JARVIS tools and Automation scripts that, in turn, talk to external systems.

---

## 2. JARVIS Framework Capabilities (Summary)

| Layer | What it does |
|-------|----------------|
| **Discovery** | `Automation/capability-discovery.py` lists MCP tools, Fabric patterns, PAI agents/contexts, workflows, JARVIS-Kali tools, and automation (e.g. Contrast). |
| **Rules** | `.cursorrules` and `.cursor/rules/` enforce: run discovery first, use jarvis_* before direct MCP, use credentials.env, put project files under `~/Cursor_Projects/Projects/`. |
| **JARVIS MCP Server** | 21 core tools (file, docs, project, risk register, Cursor settings, compliant docs, Mermaid, Word conversion, agent creation, model list, MCP packaging, etc.). |
| **Other MCP servers** | Slack, MS Learn, Browser, Cursor MCP, Atlassian, PAI — total **80 tools** across 7 servers; JARVIS wrappers prefer jarvis_* where they exist. |
| **Fabric** | **233 patterns** (summarize, threat model, PRD, report finding, Mermaid, Semgrep/nuclei rules, compliance, code review, etc.). |
| **PAI** | **4 agents**, **5 templates**, **26 work contexts** (knowledge, infrastructure, tools). |
| **Automation** | Scripts in `Automation/`: GitHub (assess, clone, scan), Atlassian/Confluence (fetch, update), QuickBase (get/update record), Contrast (credentials, Scan create-project), Kali (DAST via SSH). |
| **Security scanning** | **CommandCenter:** Semgrep (SAST), Trivy (SCA, SBOM, misconfig). **JARVIS-Kali:** DAST (ZAP, nuclei, nikto, etc.) via `run-dast-via-kali.py`. |
| **Hooks** | 5 Cursor hooks (compliance, audit, project organization, framework enforcement, secret redaction). |
| **Cursor 2.4** | Skills, subagents, rules, CLI modes (Agent, Ask, Plan, Manual, Max), MCP integration. |

---

## 3. How You Use External Tools, Systems, and Programs

External systems are used in two main ways: **(1) via MCP servers** (exposed as tools inside Cursor) and **(2) via Automation scripts** (run on the host or over SSH) that use **credentials.env** as the single source of secrets.

### 3.1 Single source of credentials

- **File:** `jarvis-credentials/credentials.env`
- **Load:** `source Automation/load-credentials.sh` (or equivalent so env vars are set).
- **Used by:** Automation scripts and (when synced) MCP server configs (e.g. `Automation/update-mcp-with-credentials.sh`).

No secrets live in code; tokens and keys come from this file (or from env after loading it).

### 3.2 External systems and how JARVIS uses them

| External system | How JARVIS uses it | Credentials / access |
|-----------------|--------------------|------------------------|
| **GitHub** | MCP (list repos, issues, etc.); Automation: clone, assess repo, run security scan pipeline. | `GITHUB_ENTERPRISE_ADMIN_TOKEN`, `GITHUB_WORK_TOKEN`, `GITHUB_TOKEN` in credentials.env. |
| **Atlassian (Jira / Confluence)** | MCP: search/get/create Jira issues, Confluence pages. Automation: fetch Confluence page, update page, add comment (using `atlassian_credentials.py` → credentials.env). | `ATLASSIAN_HOST`, `ATLASSIAN_EMAIL`, `ATLASSIAN_API_TOKEN` in credentials.env (or MCP env). |
| **QuickBase** | JARVIS MCP tools: parse URL, query records, get/create/update record, get table schema. Automation: `get_quickbase_record.py`, `update_project_7510_quickbase.py`. | `QUICKBASE_REALM`, `QUICKBASE_USER_TOKEN`, `QUICKBASE_APP_TOKEN` in credentials.env. |
| **Contrast Security** | Contrast MCP (view-only). Automation: `contrast_credentials.py`, `contrast_scan_create_project.py`, `contrast_probe_api.py` for API auth and adding Scan (SAST) projects. | Contrast block in credentials.env (e.g. `CONTRAST_API_KEY`, `CONTRAST_AUTHORIZATION_HEADER`, `CONTRAST_SERVICE_KEY`, etc.). |
| **JARVIS-Kali (Kali Linux VM)** | Not MCP. Automation: `run-dast-via-kali.py` SSHs to Kali and runs ZAP or nuclei; `assess-jarvis-vm-tooling.py` checks installed tools; `capture-dast-evidence-via-kali.py` for screenshots. | `KALI_SSH_HOST`, `KALI_SSH_USER`, `KALI_SSH_KEY_PATH` in credentials.env. |
| **Slack** | MCP: search messages/files/users/channels, send message, read channel/thread, canvas. | Slack MCP env (often injected from credentials or MCP config). |
| **MS Learn** | MCP: search docs, code samples, fetch docs. | MCP server config. |
| **Browser** | MCP: navigate, snapshot, click, type, etc. (e.g. for Confluence extraction or UI flows). | None (local browser). |
| **Cursor** | Cursor MCP: docs, settings analyze/recommend/apply, backups, execute command, read/write file, list directory, models. | Cursor IDE / MCP. |
| **PAI (local AI)** | PAI MCP: manage context, agent router, run skill, query local AI. | PAI server config. |
| **Fabric** | Fabric MCP: 233 patterns (prompts/workflows). | Fabric server config. |
| **Semgrep / Trivy** | Not MCP. Automation: `run-security-scan-pipeline.py` and `security-scan-unified-workflow.py` call Semgrep and Trivy **on CommandCenter** (installed via pipx and install script; PATH set in script). | None (local binaries). |

### 3.3 Flow in practice

1. **You** ask Cursor (with JARVIS rules active) to do something (e.g. “assess repo X”, “fetch Confluence page Y”, “run DAST on Z”).
2. **Cursor/AI** runs capability discovery, then chooses:
   - **JARVIS MCP tools** (e.g. `jarvis_convert_to_word`, Confluence/QuickBase wrappers), or
   - **Automation scripts** (e.g. `assess-github-repo.py`, `fetch_confluence_page.py`, `run-dast-via-kali.py`, `security-scan-unified-workflow.py`).
3. Scripts (and, when configured, MCP) **load credentials from credentials.env** (or env already set from it).
4. Scripts call **external APIs** (GitHub, Atlassian, QuickBase, Contrast) or **SSH to JARVIS-Kali** to run DAST; on CommandCenter they run **Semgrep/Trivy** for SAST/SCA/SBOM.
5. Results are written under the JARVIS workspace or under `~/Cursor_Projects/Projects/{Project-Name}/` (evidence, reports, deliverables).

So: **external tools and systems** = GitHub, Atlassian, QuickBase, Contrast, Kali VM, Slack, MS Learn, Browser, PAI, Fabric, plus local binaries (Semgrep, Trivy). **You** use them **through** JARVIS (rules + MCP + Automation + credentials.env), not by configuring each system separately in code.

---

## 4. Diagram: How It Works (Mermaid)

Below is a Mermaid diagram of the main components and data flow. You can render it in any Mermaid-compatible viewer (e.g. Cursor, VS Code, GitHub, or [Mermaid Live](https://mermaid.live)).

```mermaid
flowchart TB
    subgraph User["You (User)"]
        Cursor["Cursor IDE\n(Chat / Composer / Agent)"]
    end

    subgraph JARVIS["JARVIS Framework"]
        Rules[".cursorrules &\n.cursor/rules/"]
        Discovery["capability-discovery.py\n(.cursor/capability-report.json)"]
        Creds["jarvis-credentials/\ncredentials.env"]
        Hooks["Cursor Hooks\n(compliance, audit, etc.)"]
        Automation["Automation/\n(Python & shell scripts)"]
        JarvisMCP["JARVIS MCP Server\n(jarvis_* tools)"]
    end

    subgraph MCP["Other MCP Servers (80 tools total)"]
        Slack["Slack"]
        MSLearn["MS Learn"]
        Browser["Browser"]
        CursorMCP["Cursor MCP"]
        Atlassian["Atlassian\n(Jira, Confluence)"]
        PAI["PAI\n(context, local AI)"]
        Fabric["Fabric\n(233 patterns)"]
    end

    subgraph External["External Systems & Programs"]
        GitHub["GitHub\n(API, clone)"]
        AtlassianAPI["Atlassian API\n(Jira, Confluence)"]
        QuickBase["QuickBase API"]
        Contrast["Contrast Security API"]
        Kali["JARVIS-Kali VM\n(SSH, DAST)"]
        Semgrep["Semgrep\n(CommandCenter)"]
        Trivy["Trivy\n(CommandCenter)"]
    end

    Cursor --> Rules
    Cursor --> Discovery
    Cursor --> JarvisMCP
    Cursor --> MCP
    Rules --> Discovery
    JarvisMCP --> Creds
    Automation --> Creds
    Automation --> GitHub
    Automation --> AtlassianAPI
    Automation --> QuickBase
    Automation --> Contrast
    Automation --> Kali
    Automation --> Semgrep
    Automation --> Trivy
    Atlassian --> AtlassianAPI
    JarvisMCP --> MCP
    Discovery -.-> JarvisMCP
    Discovery -.-> MCP
    Discovery -.-> Automation
```

**Simplified “how you use external tools” flow:**

```mermaid
sequenceDiagram
    participant You
    participant Cursor
    participant JARVIS
    participant Creds
    participant External

    You->>Cursor: Request (e.g. assess repo, fetch Confluence)
    Cursor->>JARVIS: Run discovery, then jarvis_* or Automation
    JARVIS->>Creds: Load credentials.env
    Creds-->>JARVIS: Tokens / keys
    JARVIS->>External: API calls or SSH (GitHub, Atlassian, QB, Contrast, Kali)
    External-->>JARVIS: Data / scan results
    JARVIS-->>Cursor: Results
    Cursor-->>You: Response + files (evidence, reports)
```

---

## 5. Where to Find More

- **Capability report:** `.cursor/capability-report.json` (run `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`).
- **Rules:** `.cursorrules`, `.cursor/rules/`.
- **Credentials:** `jarvis-credentials/credentials.env`; load with `source Automation/load-credentials.sh`.
- **MCP Harness:** `Documentation/MCP-HARNESS-EXPLANATION.md`, `Integrations/mcp-harness/`.
- **JARVIS-Kali:** `Documentation/KALI-VM-DAST-INTEGRATION.md`, `Automation/run-dast-via-kali.py`.
- **Security scanning:** `Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md`, `Automation/run-security-scan-pipeline.py`, `Automation/security-scan-unified-workflow.py`.
- **Cursor 2.4:** `Documentation/CURSOR-2.4-FEATURES.md`, `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md`.

---

*Generated from JARVIS capability discovery and framework docs. For the latest tool and pattern counts, run capability discovery and open `.cursor/capability-report.json`.*
