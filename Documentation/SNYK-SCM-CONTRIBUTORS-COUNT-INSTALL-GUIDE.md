# Snyk SCM Contributors Count – Installation & Usage Guide

**Purpose:** Install and run [snyk-scm-contributors-count](https://github.com/snyk-tech-services/snyk-scm-contributors-count) to estimate how many developers (contributors) might need Snyk, for licensing/sizing.
**Date:** January 2026.
**Snyk docs:** [snyk-scm-contributors-count](https://docs.snyk.io/developer-tools/snyk-cli/scan-and-maintain-projects-using-the-cli/cli-tools/snyk-scm-contributors-count) | [Obtain Snyk API token](https://docs.snyk.io/discover-snyk/getting-started#obtain-and-use-your-snyk-api-token).

---

## 1. What the tool does

- Counts **distinct contributors** with **commits in the last 90 days** in your SCM (GitHub, GitHub Enterprise, GitLab, Bitbucket Cloud/Server, Azure DevOps).
- Modes:
  - All repos in org(s) → total contributor count (good for **sizing before Snyk rollout**).
  - Only repos **already monitored by Snyk** → contributor count for current Snyk usage (requires `SNYK_TOKEN`).
- Output: contributor count (and optionally JSON). Use the count as an estimate of “developers who might need Snyk.”

---

## 2. Prerequisites

| Requirement | Notes |
|-------------|--------|
| **Node.js** | Tool `package.json` requires **Node >= 22**. If install fails, use Node 22+ (e.g. [nvm](https://github.com/nvm-sh/nvm): `nvm install 22 && nvm use 22`). |
| **SCM token (GitHub, etc.)** | For GitHub: Personal Access Token or fine-grained token with `repo` (and `read:org` if counting by org). Snyk recommends Code/Read (full access). **Required** for all modes. |
| **Snyk API token** | Listed as a prerequisite in [Snyk docs](https://docs.snyk.io/developer-tools/snyk-cli/scan-and-maintain-projects-using-the-cli/cli-tools/snyk-scm-contributors-count). **Required** for “Snyk License Consumption” (Bitbucket/Azure). **Optional** for “Scoping prior to onboarding” (GitHub/GitLab) — tool fetches from SCM only in that mode. See §2.1. |
| **Org/repo list** | Decide which GitHub org(s)—or single org+repo—to count. |

### 2.1 Snyk API token – when required (per Snyk documentation)

[Snyk’s prerequisites](https://docs.snyk.io/developer-tools/snyk-cli/scan-and-maintain-projects-using-the-cli/cli-tools/snyk-scm-contributors-count) state:

1. **Export the [Snyk API token](https://docs.snyk.io/discover-snyk/getting-started#obtain-and-use-your-snyk-api-token).** You can find the token in the Snyk Web UI under the account **Settings**.
2. **Ensure the SCM Personal Access Token (PAT)** has Code/Read permissions.

The tool runs in **two modes**:

| Mode | Snyk API token | SCM token | SCMs |
|------|----------------|-----------|------|
| **Scoping usage prior to onboarding** | **Not required** — tool fetches all info directly from the SCM using the credentials you provide. | **Required** (GitHub PAT, etc.). | GitHub, GitHub Enterprise, GitLab, Bitbucket, Azure DevOps. |
| **Snyk License Consumption** | **Required** — tool fetches SCM-related projects **monitored by Snyk** and matches them to repos. | **Required**. | **Bitbucket and Azure only** (not GitHub/GitLab in this mode). |

So:

- **GitHub / GitHub Enterprise / GitLab (scoping before Snyk):** SCM token only; Snyk API token is **optional** per mode behavior (Snyk still lists it as a general prerequisite).
- **Bitbucket or Azure (License Consumption):** Snyk API token **required**.

**Obtaining the Snyk API token ([Snyk docs](https://docs.snyk.io/discover-snyk/getting-started#obtain-and-use-your-snyk-api-token)):**

1. Log in to [Snyk](https://snyk.io/) and open your **personal account settings**.
2. Under **General** → **API Token**, select **click to show**.
3. Copy the API key. To rotate: **Revoke & Regenerate** (invalidates the previous token).

**Where to store (JARVIS):** In `jarvis-credentials/credentials.env` set `SNYK_TOKEN=...` or `SNYK_API_TOKEN=...` (do not commit). The JARVIS wrapper scripts currently use **only the SCM (GitHub) token** and do not pass or export the Snyk API token. If you need License Consumption (Bitbucket/Azure) or the tool enforces the Snyk token, add `SNYK_TOKEN` to `credentials.env` and ensure it is exported before running the tool (e.g. `export SNYK_TOKEN` when sourcing credentials).

---

## 3. Installation

### Option A: Global install (recommended if you have Node 22)

```bash
# Ensure Node 22+ (check: node --version)
npm i -g snyk-scm-contributors-count
```

If you get **EACCES**, either:

- Use **sudo** (not ideal): `sudo npm i -g snyk-scm-contributors-count`, or
- Install to a **user prefix** (no sudo):

  ```bash
  mkdir -p ~/.npm-global
  npm config set prefix ~/.npm-global
  echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.bashrc
  source ~/.bashrc
  npm i -g snyk-scm-contributors-count
  ```

### Option B: Local install + npx (no global install, good for one-off or CI)

```bash
cd /path/to/your/workdir
npm init -y
npm install snyk-scm-contributors-count
# Run with npx (see usage below)
npx snyk-scm-contributors-count github --token YOUR_GITHUB_TOKEN --orgs YOUR_ORG --json
```

### Option C: Standalone binary (no Node required)

- Download the right binary from the [Releases](https://github.com/snyk-tech-services/snyk-scm-contributors-count/releases) page (e.g. `snyk-scm-contributors-count-linux-x64`).
- `chmod +x snyk-scm-contributors-count-*` and put it on your `PATH`, or run with `./snyk-scm-contributors-count-*`.

---

## 4. Get a GitHub token

- **Create:** [GitHub → Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens).
- **Scopes:** For org/repo listing and commit history: **repo** (and **read:org** if counting by org).
- **Where to store:**
  - **Option 1 (recommended):** In `jarvis-credentials/credentials.env` set `GITHUB_TOKEN=ghp_...` or `GITHUB_WORK_TOKEN=ghp_...`. The wrapper script loads this file automatically; no export needed.
  - **Option 2:** `export GITHUB_TOKEN=ghp_...` in your shell.

Do **not** commit the token; do **not** paste it into this doc.

### Token variables used by JARVIS scripts (no values logged)

| Script | Mode | Token variable(s) | Order of precedence |
|--------|------|-------------------|----------------------|
| **snyk-contributors-count-candescent.sh** | github.com | `GITHUB_WORK_TOKEN`, then `GITHUB_ENTERPRISE_ADMIN_TOKEN`, then `GITHUB_TOKEN` | First set in credentials.env wins |
| **snyk-contributors-count-candescent.sh** | GitHub Enterprise Server | `GITHUB_ENTERPRISE_ADMIN_TOKEN` only | N/A |
| **snyk-contributors-count.sh** | github.com | `GITHUB_TOKEN`, or `GITHUB_WORK_TOKEN` (exported as GITHUB_TOKEN) | Script uses GITHUB_TOKEN for CLI |

All scripts load from **`jarvis-credentials/credentials.env`** when present. Tests documented in `test-reports/snyk-contributors-count-README.md` used credentials from that file only; no token values are logged or displayed.

---

## 5. Run the count (GitHub)

### 5.0 `--skipSnykMonitoredRepos` and debug mode (Snyk guidance)

**Snyk guidance:** You can run **without a Snyk token** by passing **`--skipSnykMonitoredRepos`**. The tool then defaults to looking at **any repos in the SCM** (not only Snyk-monitored ones). This may also fix cases where the tool returns 0 results when a Snyk token is not used.

- **JARVIS scripts:** Both `snyk-contributors-count-candescent.sh` and `snyk-contributors-count.sh` now pass **`--skipSnykMonitoredRepos`** by default.
- **Debug mode:** For extra logging, run with **`DEBUG=snyk*`** before the command, e.g.
  `DEBUG=snyk* ./Automation/snyk-contributors-count-candescent.sh --json`

**Example DEBUG output:** When run against **api.github.com** with the 26 audit orgs, the tool correctly queries the SCM; each org returns **404 Not Found** from `https://api.github.com/orgs/<org>/repos` because those orgs exist on **GitHub Enterprise**, not on the public GitHub.com. To get contributor counts for this audit org list, set **`GITHUB_API_URL`** to your GitHub Enterprise base URL and run from a host that can reach it (the script will use the `github-enterprise` target).

### 5.1 Count contributors for one or more orgs (sizing before Snyk)

No Snyk token needed when using `--skipSnykMonitoredRepos` (now default in JARVIS scripts). Replace `YOUR_GITHUB_TOKEN` and org names.

**All repos in one org:**

```bash
export GITHUB_TOKEN="YOUR_GITHUB_TOKEN"
snyk-scm-contributors-count github --token "$GITHUB_TOKEN" --orgs YOUR_ORG_NAME
```

**Multiple orgs (comma-separated, no spaces):**

```bash
snyk-scm-contributors-count github --token "$GITHUB_TOKEN" --orgs ORG1,ORG2,ORG3
```

**JSON output (for reporting or piping):**

```bash
snyk-scm-contributors-count github --token "$GITHUB_TOKEN" --orgs ORG1,ORG2 --json
```

### 5.2 Single repo only

```bash
snyk-scm-contributors-count github --token "$GITHUB_TOKEN" --orgs YOUR_ORG --repo REPO_NAME
```

### 5.3 Exclude bots / specific emails

Create a text file (e.g. `snyk.exclude`) with one email per line to exclude from the count:

```
bot@noreply.github.com
snyk-bot@snyk.io
```

Then:

```bash
snyk-scm-contributors-count github --token "$GITHUB_TOKEN" --orgs YOUR_ORG --exclusionFilePath ./snyk.exclude --json
```

### 5.4 Using JARVIS credentials (Option 1)

Put `GITHUB_TOKEN=ghp_...` or `GITHUB_WORK_TOKEN=ghp_...` in `jarvis-credentials/credentials.env`, then run the wrapper script (section 6). No sourcing or export needed.

---

## 6. Using the JARVIS wrapper script

### Option 1: Use credentials.env (recommended)

1. Ensure `jarvis-credentials/credentials.env` exists and contains either:
   - `GITHUB_TOKEN=ghp_...` or
   - `GITHUB_WORK_TOKEN=ghp_...`
2. Optional: in the same file you can set:
   - `SNYK_CONTRIBUTORS_ORGS=org1,org2` (comma-separated, no spaces)
   - `SNYK_EXCLUSION_FILE=/path/to/exclude.txt` (one email per line to exclude)
3. From the JARVIS repo root, run:

```bash
./Automation/snyk-contributors-count.sh
```

With JSON output:

```bash
./Automation/snyk-contributors-count.sh --json
```

No `export` is needed; the script loads `jarvis-credentials/credentials.env` automatically.

### Option 2: Export token in shell

```bash
export GITHUB_TOKEN="ghp_..."
export SNYK_CONTRIBUTORS_ORGS=org1,org2   # optional
./Automation/snyk-contributors-count.sh
```

The script is at `Automation/snyk-contributors-count.sh`. See script header for full usage.

---

## 7. Interpreting the result

- The tool outputs the **number of distinct contributors** with at least one commit in the **last 90 days** in the selected repos/orgs.
- Use this number as an **estimate of developers who might need Snyk** (seats/licensing). It is not exact (e.g. one person with two emails counts twice; some contributors may be bots unless excluded).
- For a cleaner estimate:
  - Use `--exclusionFilePath` to exclude known bots.
  - Run per org and combine, or run per repo if you only care about specific repos.

---

## 8. GitHub.com vs GitHub Enterprise Server

**Domain:** For **GitHub.com** (the SaaS at https://github.com, API https://api.github.com), the domain is **github.com**. Do **not** set `GITHUB_API_URL` — the script uses the `github` target and api.github.com.

For **GitHub Enterprise Server** (self-hosted, custom hostname), set `GITHUB_API_URL` to that server’s base URL; the script then uses the `github-enterprise` target.

### Candescent script (org list from GitHub Repo Audit)

**Framework-first:** Org names come from `data/github_audit_evidence.json` (`organization_list`). Single credential source: **`jarvis-credentials/credentials.env`** (per JARVIS rules).

**Correct token for GitHub Enterprise audit (26 orgs on GHE):**

- **`GITHUB_ENTERPRISE_ADMIN_TOKEN`** — JARVIS Framework token for enterprise/admin (read-only access to all repos). Used for GitHub Enterprise audits, repo discovery, and cross-org access. See `jarvis-credentials/README.md`, `Integrations/mcp-harness/SECRET-INJECTION-GUIDE.md`, `Integrations/mcp-harness/GITHUB-ENTERPRISE-ADMIN-SETUP.md`.
- When **`GITHUB_API_URL`** is set, the script uses **only** `GITHUB_ENTERPRISE_ADMIN_TOKEN` (github-enterprise target). Do **not** use `GITHUB_WORK_TOKEN` or `GITHUB_TOKEN` for the GHE audit — the framework designates the enterprise admin token for this.

**Setup:**

- **GitHub Enterprise (audit orgs on GHE):** In `credentials.env` set **`GITHUB_API_URL`** (e.g. `https://ghe.yourcompany.com/`) and **`GITHUB_ENTERPRISE_ADMIN_TOKEN`**. Script uses `github-enterprise` and this token only.
- **GitHub.com (domain github.com):** In `credentials.env` set **`GITHUB_WORK_TOKEN`** or **`GITHUB_ENTERPRISE_ADMIN_TOKEN`**; do **not** set `GITHUB_API_URL`. Script uses `github` → api.github.com.

**To run against GitHub Enterprise (get contributor numbers):**

1. Edit **`jarvis-credentials/credentials.env`** and add (use your actual GHE base URL; no `/api/v3`):
   ```bash
   GITHUB_API_URL=https://YOUR-GHE-HOST/
   ```
   Ensure **`GITHUB_ENTERPRISE_ADMIN_TOKEN`** is also set in the same file.
2. Run from a host that can reach that GHE URL (e.g. on VPN or internal network):
   ```bash
   source ~/.nvm/nvm.sh && nvm use 22
   cd /path/to/JARVIS
   ./Automation/snyk-contributors-count-candescent.sh --json
   ```
   Or with all orgs the token can access: `./Automation/snyk-contributors-count-candescent.sh --fetch-all-orgs --json`

Run:

```bash
./Automation/snyk-contributors-count-candescent.sh --json
```

### Snyk GitHub Enterprise options (official example)

Per [Snyk’s github-enterprise-example.md](https://github.com/snyk-tech-services/snyk-scm-contributors-count/blob/main/docs/github-enterprise-example.md):

| Option | Required | Description |
|--------|----------|-------------|
| **--token** | Yes | GitHub Enterprise token (JARVIS: `GITHUB_ENTERPRISE_ADMIN_TOKEN`) |
| **--url** | Yes | GHE host URL, e.g. `https://ghe.prod.company.org/` (trailing slash ok) |
| **--orgs** | No | Comma-separated org list (JARVIS: from `data/github_audit_evidence.json`) |
| **--repo** | No | Single repo (use with one org in `--orgs`) |
| **--fetchAllOrgs** | No | Fetch all orgs the token has access to (omit `--orgs` to use this) |
| **--exclusionFilePath** | No | Path to file with emails to exclude (one per line) |
| **--json** | No | JSON output |

**Before running:** Ensure the token has access to the repos you want to count ([GitHub PAT guide](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)). **Debug:** `DEBUG=snyk*` before the command for verbose output.

Or run the CLI directly:

- **GitHub.com:** `snyk-scm-contributors-count github --token "$GITHUB_TOKEN" --orgs ORG1,ORG2 --json`
- **GitHub Enterprise (some orgs):** `snyk-scm-contributors-count github-enterprise --token TOKEN --url HOST_URL --orgs ORG_ONE,ORG_TWO --json` (e.g. `HOST_URL=https://ghe.prod.company.org/`)
- **GitHub Enterprise (all orgs token can access):** add `--fetchAllOrgs` (no `--orgs` needed). JARVIS: `./Automation/snyk-contributors-count-candescent.sh --fetch-all-orgs --json` (when GITHUB_API_URL is set).
- **GitHub Enterprise (one repo):** `--token TOKEN --url HOST_URL --orgs ORG --repo REPO`
- **Debug:** `DEBUG=snyk* snyk-scm-contributors-count github-enterprise --token TOKEN --url HOST_URL --orgs ORG --json`

---

## 9. Other SCMs (Bitbucket, GitLab, Azure DevOps)

- **Bitbucket Server:** `snyk-scm-contributors-count bitbucket-server --token TOKEN --url https://bitbucket.company.com --projectKeys KEY1,KEY2`
- **Bitbucket Cloud:** `snyk-scm-contributors-count bitbucket-cloud --user USER --password APITOKEN --workspaces WS1,WS2`
- **GitLab:** `snyk-scm-contributors-count gitlab --token TOKEN --url https://gitlab.com`
- **Azure DevOps:** `snyk-scm-contributors-count azure-devops --token TOKEN --org YOUR_ORG --projectKeys PROJECT`

For **sizing before Snyk**, Bitbucket Server/Cloud and Azure DevOps support `--skipSnykMonitoredRepos` so you don’t need a Snyk token. GitHub/GitHub Enterprise count all repos by default when you don’t pass Snyk-related options.

---

## 10. Troubleshooting

| Issue | What to do |
|-------|------------|
| **Unsupported engine (Node &lt; 22)** | Install Node 22+ (e.g. `nvm install 22 && nvm use 22`) or use the standalone binary. |
| **EACCES on global install** | Use user prefix (Option A) or local install + npx (Option B). |
| **Permission denied / 404** | Token may lack `repo` or `read:org`; or user has no access to the org/repos. |
| **Rate limit** | Tool throttles; if you hit API limits, wait and retry or run per org in sequence. |
| **Command not found** | Ensure `~/.npm-global/bin` (or your npm prefix) is in `PATH`, or use `npx snyk-scm-contributors-count ...`. |

---

## 11. References

- Repo: [snyk-tech-services/snyk-scm-contributors-count](https://github.com/snyk-tech-services/snyk-scm-contributors-count)
- **Snyk GitHub Enterprise example (official):** [github-enterprise-example.md](https://github.com/snyk-tech-services/snyk-scm-contributors-count/blob/main/docs/github-enterprise-example.md) — required: `--token`, `--url` (e.g. `https://ghe.prod.company.org/`); optional: `--orgs`, `--repo`, `--fetchAllOrgs`, `--exclusionFilePath`, `--json`; debug: `DEBUG=snyk*`.
- Snyk docs: [snyk-scm-contributors-count CLI tool](https://docs.snyk.io/developer-tools/snyk-cli/scan-and-maintain-projects-using-the-cli/cli-tools/snyk-scm-contributors-count)
- JARVIS GitHub tokens: `jarvis-credentials/credentials.env` (e.g. `GITHUB_ENTERPRISE_ADMIN_TOKEN` for GHE); use `Automation/load-credentials.sh` to source.

---

**Maintained by:** JARVIS
**Last updated:** January 2026
