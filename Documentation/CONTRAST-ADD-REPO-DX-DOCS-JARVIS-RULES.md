# Adding dx-docs to Contrast — JARVIS Framework Rules & Contrast MCP

**Date:** 2026-01-28
**Repo:** dfh-digital-insight/dx-docs
**Purpose:** Answer whether we can add this repo to Contrast using JARVIS Framework rules and the (updated) Contrast MCP capability.

---

## Short answer

| Method | Can we add dx-docs to Contrast? |
|--------|---------------------------------|
| **Contrast MCP server** | **No.** The Contrast MCP is documented and used as **view-only** (list applications, vulnerabilities, route coverage). It does **not** expose a tool to create applications or add Scan projects. |
| **Contrast Scan API + JARVIS Automation** | **Yes.** We can add the repo as a **Contrast Scan (SAST) project** using the Contrast Scan API and JARVIS credentials, via an Automation script (framework-first, single source of credentials). |

---

## 1. JARVIS Framework rules (relevant)

- **Framework-first:** Use existing JARVIS tools and Automation scripts; check capability report before creating new code.
- **Credentials:** Single source in `jarvis-credentials/credentials.env`; Contrast uses `Automation/contrast_credentials.py`.
- **Compliance:** NIST CSF 2.0, SecDevOps (e.g. security scanning); adding a repo to Contrast Scan supports DETECT.

---

## 2. Contrast MCP capability (current)

- **Source:** `contrast-mcp-server/mcp-contrast.jar` (28 tools in security profile).
- **Documented behavior:** View-only — lists applications, vulnerabilities, route coverage; **does not** create applications or add repos (see `Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md`).
- **Tool registry / capability report:** No Contrast tool named “create_application” or “add_scan_project” is listed; Contrast tools in JARVIS are wrappers for route coverage and vulnerability listing.
- **Conclusion:** With the **current** Contrast MCP capability as documented and used in JARVIS, we **cannot** add dx-docs (or any repo) to Contrast via the MCP server. Adding must be done via **Contrast UI** or via **Contrast API** (e.g. Scan API) from an Automation script.

If Contrast has released an **updated** MCP that adds “create project” or “add repo,” that would need to be confirmed (e.g. new JAR, release notes, or tool list) and then wired into the harness; until then, the above stands.

---

## 3. Adding dx-docs via Contrast Scan API (JARVIS-aligned)

The **Contrast Scan API** (SAST) supports **Create Project** (name, language, archived). dx-docs is a Docusaurus site (TypeScript/JavaScript/CSS), so language can be `JAVASCRIPT` (or `UNKNOWN`).

**Option A — Manual (Contrast UI)**
Follow `Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md`: Contrast → Scan → Create Scan project → connect GitHub repo (dfh-digital-insight/dx-docs).

**Option B — Automation script (JARVIS credentials)**
Use a script that calls the Contrast Scan API to create a Scan project, using `get_contrast_credentials()` (same source as other Contrast scripts). The script can create a project named e.g. `dx-docs` or `dfh-digital-insight/dx-docs` with language `JAVASCRIPT`. After the project exists, connecting the GitHub repo (or uploading artifacts) may still require Contrast UI or additional API steps depending on your Contrast setup.

See **`Automation/contrast_scan_create_project.py`** for a framework-first script that creates a Contrast Scan project using JARVIS credentials. Usage: `python3 Automation/contrast_scan_create_project.py --name dx-docs [--language JAVASCRIPT]` (optional: `--dry-run`). If the Scan API path differs for your Contrast version, set `CONTRAST_SCAN_API_URL` in `jarvis-credentials/credentials.env`.

---

## 4. Summary

- **Using (current) Contrast MCP:** We **cannot** add this repo to Contrast; the MCP is view-only.
- **Using JARVIS rules + Contrast Scan API:** We **can** add the repo by creating a Contrast Scan project via Automation and JARVIS credentials; the script is the framework-compliant way to “add this repo to Contrast” from JARVIS.

---

**References**

- `Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md` — why MCP can’t add repos; how to add via UI.
- `Automation/contrast_credentials.py` — JARVIS Contrast credential resolution.
- **Official Contrast docs:** View your API keys: https://docs.contrastsecurity.com/en/personal-keys-287425.html | API: https://api.contrastsecurity.com/ | Scan API: https://api.contrastsecurity.com/scan/v1 | MCP server: https://docs.contrastsecurity.com/en/contrast-mcp-server.html | JARVIS: `Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md`
