# Snyk Contributors Count – Run Result

**Generated:** 2026-01-29

## Tokens tested (variable names only; no values logged)

All runs used credentials loaded from **`jarvis-credentials/credentials.env`** (script sources this file). No token values were displayed or logged; only which variables the script checks is documented below.

### Candescent script (`Automation/snyk-contributors-count-candescent.sh`)

| Mode | Token variable(s) used | Order of precedence |
|------|------------------------|----------------------|
| **github.com** (GITHUB_API_URL unset) | `GITHUB_WORK_TOKEN`, then `GITHUB_ENTERPRISE_ADMIN_TOKEN`, then `GITHUB_TOKEN` | First set wins |
| **GitHub Enterprise Server** (GITHUB_API_URL set) | **`GITHUB_ENTERPRISE_ADMIN_TOKEN`** only (JARVIS token for enterprise audit / read-only all repos) | N/A |

**What was tested:** Runs were executed with credentials loaded from `jarvis-credentials/credentials.env` only (no `export GITHUB_TOKEN=...` in the shell). The script therefore used whichever of the three variables above was set in that file. We did not inspect the file to see which variable was populated; the script ran successfully (token was present) for github.com and for the GHE attempt (GHE failed on network, not auth).

### Generic script (`Automation/snyk-contributors-count.sh`)

| Token variable(s) | Order |
|-------------------|--------|
| `GITHUB_TOKEN`, or if unset then `GITHUB_WORK_TOKEN` (exported as GITHUB_TOKEN) | Script uses GITHUB_TOKEN for the Snyk CLI |

**What was tested:** Earlier runs used `GITHUB_TOKEN` or `GITHUB_WORK_TOKEN` from credentials.env (Option 1). No explicit export of token in shell was used for the Candescent script tests.

### Snyk API token (per Snyk documentation)

[Snyk’s prerequisites](https://docs.snyk.io/developer-tools/snyk-cli/scan-and-maintain-projects-using-the-cli/cli-tools/snyk-scm-contributors-count) list **both**:

1. **Export the Snyk API token** (from Snyk Web UI → Account Settings → General → API Token).
2. **SCM PAT** (e.g. GitHub token) with Code/Read.

The tool has **two modes**:

- **Scoping usage prior to onboarding** (estimate developer count before Snyk): fetches from SCM only using the SCM token — **Snyk API token not required** for GitHub/GitLab in this mode.
- **Snyk License Consumption** (Bitbucket and Azure only): fetches projects monitored by Snyk — **Snyk API token required**.

**Our tests:** We used **only the SCM (GitHub) token**; we did **not** set or export a Snyk API token. For License Consumption (Bitbucket/Azure) or if the tool requires it, set `SNYK_TOKEN` or `SNYK_API_TOKEN` in `jarvis-credentials/credentials.env` and export it before running. See `Documentation/SNYK-SCM-CONTRIBUTORS-COUNT-INSTALL-GUIDE.md` §2.1.

---

## Framework-first: What we use

- **Org list:** From **GitHub Repo Audit** — `data/github_audit_evidence.json` → `organization_list` (26 orgs). Script reads via `jq`; fallback to built-in list.
- **Credentials:** `jarvis-credentials/credentials.env`: `GITHUB_ENTERPRISE_ADMIN_TOKEN` or `GITHUB_WORK_TOKEN`.
- **Domain:** **github.com** (api.github.com). Do **not** set `GITHUB_API_URL` — script uses `github` target.
- **Runner:** `./Automation/snyk-contributors-count-candescent.sh --json`

## Flag: `--fetch-all-orgs` (Snyk `--fetchAllOrgs`)

We **did** try **`--fetchAllOrgs`**. Run: `./Automation/snyk-contributors-count-candescent.sh --fetch-all-orgs --json`. On **github.com** (GITHUB_API_URL unset) the tool reported "Did not find any Orgs related to the user" — still 0. So on github.com the token doesn’t see any orgs for this user. On **GitHub Enterprise** (GITHUB_API_URL set), `--fetch-all-orgs` may return all orgs the enterprise token can access; use when you don’t want to pass an explicit org list.

## Flag: `--skipSnykMonitoredRepos` (Snyk guidance)

Snyk advised: run **without a Snyk token** and pass **`--skipSnykMonitoredRepos`** so the tool defaults to **any repos in the SCM** (can fix 0 results). Both JARVIS scripts now add this flag by default. For extra logging: **`DEBUG=snyk* ./Automation/snyk-contributors-count-candescent.sh --json`**.

## Latest run

- **Target:** github.com (no GHE URL), with **`--skipSnykMonitoredRepos`**.
- **Output:** `test-reports/snyk-contributors-YYYY-MM-DD.json` (e.g. `snyk-contributors-2026-01-29.json`).
- **Result:** 0 contributors while **`GITHUB_API_URL`** is unset — the 26 audit orgs are on **GitHub Enterprise**, not GitHub.com (404 on api.github.com). **To get numbers:** set **`GITHUB_API_URL`** and **`GITHUB_ENTERPRISE_ADMIN_TOKEN`** in `jarvis-credentials/credentials.env` and run from a host that can reach your GHE; then re-run the script.

## How to run and save output

```bash
source ~/.nvm/nvm.sh && nvm use 22
cd /home/augustine/Cursor_Projects/JARVIS
unset GITHUB_API_URL SNYK_GHE_URL   # use github.com
./Automation/snyk-contributors-count-candescent.sh --json
```

Save to file:

```bash
./Automation/snyk-contributors-count-candescent.sh --json > test-reports/snyk-contributors-github-com-$(date +%Y-%m-%d).json
```

JSON includes `contributorsCount`, `contributorsDetails`, `publicRepoList`, `privateRepoList` for all orgs from the audit. For **GitHub Enterprise Server** (self-hosted), set `GITHUB_API_URL` in `credentials.env` and run without unsetting it.
