# Adding DFH Payment Repositories to Contrast — Instructions & Confirmation URL

**Created:** 2026-01-28
**Framework:** JARVIS
**Purpose:** Add two dfh-digital-insight GitHub repos to Contrast and confirm success

**Official Contrast documentation:** View your API keys: https://docs.contrastsecurity.com/en/personal-keys-287425.html | Contrast API: https://api.contrastsecurity.com/ | Scan API: https://api.contrastsecurity.com/scan/v1 | MCP server: https://docs.contrastsecurity.com/en/contrast-mcp-server.html | JARVIS reference: `Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md`

**Local OpenAPI spec (Scan v1):** `Automation/scan-v1.yaml` — matches [Contrast Scan API](https://api.contrastsecurity.com/scan/v1). Defines Create Project (POST projects), Upload code artifact, Create scan, Get/update project metadata/language/tags, and results endpoints. **No endpoint for "connect GitHub repo"**; repo connection is via Contrast UI or GitHub App.

---

## Repositories to Add

| Repo | URL |
|------|-----|
| dbk-mm-payment-processor (Payment-processor) | https://github.com/dfh-digital-insight/dbk-mm-payment-processor |
| dbk-mm-instant-payments | https://github.com/dfh-digital-insight/dbk-mm-instant-payments |

**Add repo via GitHub App (when token can list org app installations):**
```bash
# Same env as assessment: cd to JARVIS, source load-credentials.sh, then:
python3 Automation/contrast_add_repo_via_github_app.py --repo dfh-digital-insight/dbk-mm-payment-processor
```
**Validated:** Assessment for this repo uses **https://api.github.com** (GITHUB_API_URL not set). Same token can read the repo (GET /repos → 200) but GET /orgs/.../installations returns 404 — usually means the token cannot list app installations for the org (needs org admin or admin:read). If the script fails with that 404, add the repo **via GitHub UI**: org **Settings → Applications → Integrations → Contrast Security → Repository access** → select the repos → Save ([Contrast docs](https://docs.contrastsecurity.com/en/repository-connections.html)).

**Create Scan project only (no GitHub link):** To create an empty Scan project via API (then connect repo in UI):
```bash
python3 Automation/contrast_scan_create_project.py --name dfh-digital-insight/dbk-mm-payment-processor --language JAVASCRIPT
```

---

## How JARVIS Can Add Repos

- **Contrast Scan API** ([scan/v1](https://api.contrastsecurity.com/scan/v1), `Automation/scan-v1.yaml`): Create Project exists; there is **no** “connect GitHub repo” endpoint. Repo connection is via UI or GitHub App only.
- **GitHub API (add repo to app installation):** JARVIS script **`Automation/contrast_add_repo_via_github_app.py`** adds a repo to the Contrast Security GitHub App installation using [GitHub’s REST API](https://docs.github.com/en/rest/apps/installations#add-a-repository-to-an-app-installation). This matches Contrast’s [“Through GitHub”](https://docs.contrastsecurity.com/en/repository-connections.html) method. **Requires:** classic PAT with `repo` scope in `GITHUB_ENTERPRISE_ADMIN_TOKEN`; authenticated user must have **admin** access to the repository. For **GitHub Enterprise**, set `GITHUB_API_URL` in `credentials.env` to your GHE base URL.
- **Contrast MCP server:** View-only (list apps, vulns, coverage); no create/add.

### MCP vs API summary

- **Contrast MCP server:** View-only (list apps, vulns, coverage). No tool to create applications or add Scan projects.
- **Contrast Scan API:** JARVIS has **`Automation/contrast_scan_create_project.py`**, which creates a Scan (SAST) project via `POST .../Contrast/api/scan/v1/organizations/{org_id}/projects` using credentials from `jarvis-credentials/credentials.env`. The script was updated (2026-02) to include `organizationId` in the path per Contrast API spec. Creating the *project* via API is supported; linking the project to a GitHub repo may still require the Contrast UI or GitHub App. **Credential order:** `get_contrast_credentials()` reads the entire `credentials.env` and uses the **last occurrence** of each `CONTRAST_*` variable. So if both "Your API Keys" and Agent key blocks exist, whichever block appears **last** in the file is what scripts use. To have scripts use Your API Keys, ensure that block (with `CONTRAST_HOST_NAME`, `CONTRAST_API_URL`, `CONTRAST_USERNAME`, `CONTRAST_ORG_ID`, `CONTRAST_API_KEY`, `CONTRAST_SERVICE_KEY`, and optionally `CONTRAST_AUTHORIZATION_HEADER`) is the last Contrast block in the file.

**If you get 401 Unauthorized:** Use **user-level** keys from **User menu → Profile → Your keys** (not Organization Settings → Agent keys; Agent keys cannot be used for UI/API per Contrast docs). Ensure the Your API Keys block is **last** in `credentials.env` (see above). Run `bash Automation/update-mcp-with-credentials.sh`, then re-run the script. If Main API works (e.g. applications list returns 200) but Scan API still returns 401, your user may lack Scan product access or "Create project" role—add repos via Contrast UI or GitHub App (see below).

---

## How to Add the Repos in Contrast

### Option A: Contrast Scan (SAST) — add as Scan projects

1. Log in to Contrast: **https://cs001.contrastsecurity.com/**
2. Go to **Scan** (or **Contrast Scan** / **SAST** in the product menu).
3. Create a new **Scan project** (or “Add project” / “Connect repository”).
4. Choose **GitHub** as the source and connect:
   - **https://github.com/dfh-digital-insight/dbk-mm-payment-processor**
   - **https://github.com/dfh-digital-insight/dbk-mm-instant-payments**
5. Complete any required auth (GitHub OAuth or token) and save.

### Option B: IAST (Assess) — add as applications

If these are **running applications** you want to monitor with Contrast Assess:

1. Log in to Contrast: **https://cs001.contrastsecurity.com/**
2. Go to **Applications** (or **Assess**).
3. Add a new application (or use “Add application”) and name it, e.g.:
   - `dbk-mm-payment-processor`
   - `dbk-mm-instant-payments`
4. Deploy the Contrast agent into each app’s runtime and (re)start the app so it registers in Contrast.

Use **Option A** for “add this GitHub repo for scanning”; use **Option B** for “add this deployed app for IAST.”

### Option C: Via GitHub (Contrast GitHub App)

If your org uses the Contrast Security GitHub App:

1. In **GitHub**: go to the **dfh-digital-insight** organization (or repo owner account).
2. **Settings → Applications → Integrations** (or **Installed GitHub Apps**).
3. Open **Contrast Security**.
4. Under **Repository access**, choose “Only select repositories” and add:
   - **dbk-mm-payment-processor**
   - **dbk-mm-instant-payments**
5. Save. Contrast will then be able to scan those repos; they may appear under Contrast **Projects** after the next scan.

---

## Confirmation URL (verify upload success)

After adding the repos (as Scan projects or as applications), confirm they appear here:

**Applications (IAST/Assess):**

- **URL:**
  **https://cs001.contrastsecurity.com/static/ng/index.html#/3066e389-1fdb-4019-b436-e782842f6b05/applications**

**Or start from the dashboard (current session):**

- **URL:**
  **https://cs001.contrastsecurity.com/Contrast/static/ng/index.html#/3066e389-1fdb-4019-b436-e782842f6b05/dashboard**

- **Short dashboard:**
  **https://cs001.contrastsecurity.com/**

Then open **Applications** (or **Scan > Projects** if you added them as Scan projects) and look for:

- `dbk-mm-payment-processor` (or the name you gave)
- `dbk-mm-instant-payments` (or the name you gave)

---

## Summary

| Item | Value |
|------|--------|
| Repo 1 | https://github.com/dfh-digital-insight/dbk-mm-payment-processor |
| Repo 2 | https://github.com/dfh-digital-insight/dbk-mm-instant-payments |
| Contrast host | cs001.contrastsecurity.com |
| Org ID | 3066e389-1fdb-4019-b436-e782842f6b05 |
| **Confirmation URL (Applications)** | **https://cs001.contrastsecurity.com/static/ng/index.html#/3066e389-1fdb-4019-b436-e782842f6b05/applications** |
| **Confirmation URL (Dashboard)** | **https://cs001.contrastsecurity.com/** |

Use the Applications (or Scan) page to confirm both repos/apps were added successfully.
