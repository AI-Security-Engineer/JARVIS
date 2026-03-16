# Contrast Security — Official Documentation References (JARVIS Framework)

**Purpose:** Single source of official Contrast documentation URLs for JARVIS tools, MCP servers, and rules. All Contrast-related code and docs should cite these where applicable.

**Validation:** Assumptions and credential/API behavior are validated against the official Contrast documentation sites below.

---

## Official documentation sites

| Topic | URL | Use in JARVIS |
|-------|-----|----------------|
| **View your API keys** (Organization ID, API key, Service key, Authorization header) | https://docs.contrastsecurity.com/en/personal-keys-287425.html | Credential resolution, credentials.env, Contrast MCP and script auth |
| **Contrast API Documentation** (index: Assess, Protect, Core, Scan, Serverless, etc.) | https://api.contrastsecurity.com/ | REST API usage, auth, endpoints |
| **Contrast REST API for SAST (Scan)** (Create Project, Create Scan, Get scans, etc.) | https://api.contrastsecurity.com/scan/v1 | contrast_scan_create_project.py, adding repos as Scan projects |
| **Contrast MCP server** (install, use, data provided, sample prompts) | https://docs.contrastsecurity.com/en/contrast-mcp-server.html | Contrast MCP server (mcp-contrast.jar), JARVIS Contrast integration rule |
| **Contrast MCP server (GitHub)** | https://github.com/Contrast-Security-OSS/mcp-contrast | Installation and configuration of Contrast MCP JAR |
| **Contrast Security OSS (GitHub org)** | https://github.com/Contrast-Security-OSS | OSS repos: contrast-local-scan-action, contrast-ai-smartfix-action, contrast-documentation-rss, agent-operator, mcp-contrast, etc. |

---

## What you can do with your tokens (probe-validated)

After running `python3 Automation/contrast_probe_api.py` and `python3 Automation/test_all_contrast_credentials.py`:

- **Main API (NG) — list applications:** `GET {api_url}/api/ng/{org_id}/applications/` — typically returns 200 with your personal API keys. Use for: listing apps, feeding MCP, or scripts like `scripts/list_low_score_contrast_apps.py`.
- **Main API — current user profile:** `GET {api_url}/api/ng/profile` — returns 200 with current user info.
- **Main API — applications/summary:** May return 403 depending on role; use full applications list if needed.
- **Scan API (SAST):** `GET/POST .../api/scan/v1/projects` often returns 401 with the same keys (Scan may require separate product entitlement or role). Add repos via Contrast UI or GitHub App when Scan API is not authorized.

Use the credential block that passes Main API (applications) as the last block in `credentials.env` so `get_contrast_credentials()` uses it. Run `test_all_contrast_credentials.py --reorder` to reorder.

---

## Key points from official docs (validated)

- **API keys (personal-keys-287425):** Under User preferences > Profile > Your keys: Organization ID, API key, Service key, Authorization header. Organization ID and API key are shared across users; Service key is unique per user. Use “Generate sample API request” for request format.
- **Scan API (scan/v1):** Create Project uses `Contrast-API-Key` and `Authorization`; body: `name` (3–255 chars), `language` (JAVA | JAVASCRIPT | DOTNET | UNKNOWN), `archived`. Path includes `organizationId`, `projectId` where required.
- **MCP server (contrast-mcp-server.html):** Bridge between Contrast IAST data and IDE-based AI agents; view-only access to vulnerability data, applications, route coverage. Install from GitHub (Contrast-Security-OSS/mcp-contrast). Configuration uses Contrast API credentials (host, API key, service key, username, org ID).

---

## Testing and validation (JARVIS SDLC/SecDevOps)

- **Unit/integration tests:** `tests/test_contrast_integration.py` — credentials resolution, Scan script (get_headers, scan_base_url, dry-run), official docs references. Run: `python3 tests/test_contrast_integration.py`; report: `test-reports/contrast-integration-test-report.json`.
- **Validation script:** `Automation/validate_contrast_integration.py` — resolves credentials, runs Scan create dry-run, optionally GET applications. Run: `python3 Automation/validate_contrast_integration.py` (exit 0 = pass).
- **Credential block testing (test everything, use the best):** `Automation/test_all_contrast_credentials.py` — tests every Contrast block in `jarvis-credentials/credentials.env` against main API and Scan API; writes `test-reports/contrast-credentials-test-report.json`; prints best block. Run: `python3 Automation/test_all_contrast_credentials.py`. Use `--reorder` to move the best block to the end of `credentials.env` so `get_contrast_credentials()` uses it by default.
- **API probe (what works with your tokens):** `Automation/contrast_probe_api.py` — tries Main API (applications, profile) and Scan API (GET/POST projects) with current credentials; prints status per endpoint. Run: `python3 Automation/contrast_probe_api.py`. Use this to see which endpoints accept your tokens (e.g. Main API applications + profile often work; Scan API may require a different product/role).

---

## JARVIS files that reference Contrast (should cite this doc or the URLs above)

- `.cursor/rules/05-contrast-security-integration.md` — Contrast integration rule
- `Automation/contrast_credentials.py` — Credential resolution
- `Automation/contrast_scan_create_project.py` — Scan project creation
- `Automation/contrast_probe_api.py` — Probe which endpoints work with current tokens
- `Documentation/CONTRAST-ADD-REPO-DX-DOCS-JARVIS-RULES.md` — Adding repos (MCP vs API)
- `Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md` — UI and API options
- `Integrations/mcp-harness/profiles/mcp-security.json` — Contrast MCP server profile
- `Knowledge-Base/Contrast-Security-API-Documentation.md` — MCP and API overview
- `jarvis-credentials/credentials.env` — Contrast env vars (see personal-keys doc for key meanings)

---

**Last updated:** 2026-01-29
**JARVIS Framework:** All Contrast tools and MCP servers must reference official documentation; validate assumptions from the links above.
