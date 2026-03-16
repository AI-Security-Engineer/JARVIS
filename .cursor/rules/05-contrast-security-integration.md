# Contrast Security Integration (JARVIS Framework)

**Priority**: HIGH
**Principle**: Use JARVIS Contrast credentials and Automation scripts for Contrast API and Scan; Contrast MCP is view-only.

## Rule

When working with Contrast Security (applications, vulnerabilities, Scan projects):

1. **Contrast API auth** (Framework-first)
   - Credentials: `jarvis-credentials/credentials.env` or MCP contrast env.
   - Use `Automation/contrast_credentials.py` → `get_contrast_credentials()` for all Contrast API calls. Do not hardcode credentials.
   - When `CONTRAST_AUTHORIZATION_HEADER` is set in credentials.env, scripts use it as the raw `Authorization` header value (no "Basic " prefix). API-Key header is always sent with `CONTRAST_API_KEY`.
   - Sample API request format: `Authorization: <raw base64>`, `API-Key: <api_key>`, `Accept: application/json`.

2. **Adding repos to Contrast Scan (SAST)**
   - Contrast MCP server is **view-only** (list applications, vulnerabilities, route coverage). It does **not** create applications or add Scan projects.
   - To add a repo as a Contrast Scan project: use **`Automation/contrast_scan_create_project.py`** with JARVIS credentials.
   - Example: `python3 Automation/contrast_scan_create_project.py --name owner/repo --language JAVASCRIPT` (use `--dry-run` to see request first).
   - Credentials: same source as above; script uses `CONTRAST_AUTHORIZATION_HEADER` when present, else builds Basic from username:service_key.

3. **Check capability report**
   - Before creating new Contrast API scripts, check `.cursor/capability-report.json` → `automation_capabilities.contrast` for existing scripts and auth behavior.
   - Use existing `contrast_scan_create_project.py` and `contrast_credentials.py` instead of reimplementing.

## References

**Official Contrast documentation (validate assumptions from these):**
- **View your API keys:** https://docs.contrastsecurity.com/en/personal-keys-287425.html
- **Contrast API Documentation:** https://api.contrastsecurity.com/
- **Contrast REST API for SAST (Scan):** https://api.contrastsecurity.com/scan/v1
- **Contrast MCP server:** https://docs.contrastsecurity.com/en/contrast-mcp-server.html
- **JARVIS reference:** `Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md`

**JARVIS Framework:**
- `Automation/contrast_credentials.py` — credential resolution (CONTRAST_* env, CONTRAST_AUTHORIZATION_HEADER).
- `Automation/contrast_scan_create_project.py` — create Contrast Scan (SAST) project.
- `Documentation/CONTRAST-ADD-REPO-DX-DOCS-JARVIS-RULES.md` — MCP vs API, adding repos.
- `Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md` — UI and API options.

## Visibility

When using Contrast capabilities, show:
```
✓ Using JARVIS Contrast credentials (contrast_credentials.py)
✓ Adding repo to Contrast Scan via Automation/contrast_scan_create_project.py
```
