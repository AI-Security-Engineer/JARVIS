# Candescent Work Repos — Personal Content Audit

**Purpose:** Keep SIGIL workflows and personal projects (SAGE, COMPASS, integrations) in **AI-Business-Consulting** repos only. Candescent work GitHub repos must **not** contain credentials, personal IPs, Compass, Scholarship work, SAGE, or other personal project references.

- **AI-Business-Consulting:** Comprehensive sync — personal projects (SAGE, COMPASS, SIGIL, integrations) live here.
- **Candescent work (IT-Infrastructure-and-InfoSec, dfh-digital-insight, dfh-*):** Work-only content; no personal content.

---

## JARVIS versions and sync (full vs minimized)

| Version | Remote | Content |
|--------|--------|---------|
| **Full** | AI-Business-Consulting (origin) | COMPASS, SIGIL, SAGE, personal projects, hardware/system/software config, integrations. Single source of truth. |
| **Minimized** | Candescent (work) | Framework only: no personal projects, no credentials, no personal IPs. Visible to Candescent org without Enterprise Admin. |

**Sync to Candescent (export-based):**

1. Push full JARVIS to AI-Business-Consulting as usual.
2. When you want to update the Candescent org repo:
   - Run `python3 Automation/export_jarvis_for_github.py` (output is a clean tree with no credentials or personal paths).
   - Clone the Candescent JARVIS repo (e.g. IT-Infrastructure-and-InfoSec/JARVIS) or use an existing clone.
   - Overwrite the clone with the export output (e.g. rsync or copy, then commit).
   - Push to the `work` remote using your work account (`GITHUB_WORK_TOKEN`). No Enterprise Admin required; the repo is visible to the Candescent org.

Do not push the full local tree directly to `work` — the pre-push audit will block it if personal content is present. Use the export path so Candescent only ever receives the minimized version.

---

## Scope

**Candescent work orgs (option b):**

- `IT-Infrastructure-and-InfoSec`
- `dfh-digital-insight` (and other dfh-* you push to)

**What must not be in work repos:**

| Category | Examples |
|----------|----------|
| Credentials / secrets | `credentials.env`, `jarvis-credentials/`, token names or literals, `proton.me` |
| Personal IPs / lab | `192.168.1.x`, `10.20.30.x`, CommandCenter, RoguePurple, Mo-o, Envy |
| Personal projects | Compass, SAGE, Scholarship-Aid, Scholarship-AI-Agent, SIGIL, MarineScienceGrants, LodoSoftware |
| Personal identity | Personal email, `augustine`, AI-Business-Consulting (except in instructional “personal vs work” docs) |

Pattern definitions and allowlist: **`config/candescent-audit-patterns.yaml`** and **`Documentation/CANDESCENT-AUDIT-PATTERNS.md`**.

---

## Workflow: Direct push + pre-push audit (Option B)

1. **Push to personal (`origin`):** No audit block. Push as usual.
2. **Push to work (`work`):** Pre-push hook runs the personal-content audit on the repo. If any finding exists, the push is **blocked** and the report is written to `Shared-Outputs/audits/`. Remove or redact the reported content, then push again.

**Pre-push hook:** `audit-before-push-work.py` (invoked by pre-commit when `PRE_COMMIT_REMOTE_NAME=work`). It runs `audit_candescent_repos_for_personal_content.py` on the repo; non-zero exit blocks the push.

---

## How to run the audit

**Single repo (e.g. current JARVIS or a clone of work JARVIS):**

```bash
python3 Automation/audit_candescent_repos_for_personal_content.py /path/to/repo
# Or from repo root:
python3 Automation/audit_candescent_repos_for_personal_content.py . --repo-name IT-Infrastructure-and-InfoSec/JARVIS
```

Reports: `Shared-Outputs/audits/candescent-<repo-name>-audit-YYYYMMDD.json` and `.md`.

**List Candescent work repos (create manifest):**

Requires **GITHUB_WORK_TOKEN** (or GITHUB_ENTERPRISE_ADMIN_TOKEN) in `jarvis-credentials/credentials.env` with access to the orgs. For GitHub Enterprise set **GITHUB_API_URL** in credentials.env.

```bash
source Automation/load-credentials.sh
python3 Automation/list_candescent_github_repos.py
# Optional: --orgs "IT-Infrastructure-and-InfoSec,dfh-digital-insight" --output path
```

If you see `404` for an org, the token lacks access to that org or the org name/API URL is wrong. Manifest is written to `Shared-Outputs/audits/candescent-repos-manifest.json` (may have 0 repos until token and org are correct).

**Full org audit (all repos in manifest):**

```bash
python3 Automation/list_candescent_github_repos.py   # if manifest missing
python3 Automation/run_candescent_full_audit.py
# With existing clones: --clone-dir /path/to/clones --skip-clone
```

Aggregated report: `Shared-Outputs/audits/candescent-full-audit-YYYYMMDD.json` and `.md`.

---

## Remediation

- **Remove file:** If a file should never be on work (e.g. `.cursor/plans/` with SAGE/Compass paths), delete it from the work repo and push.
- **Redact:** Replace personal IPs with placeholders, or remove paragraphs that mention personal project paths.
- **Prevent re-introduction:** Rely on the pre-push audit so any push to `work` is blocked until the repo is clean.

---

## Prevention

- **Pre-push hook:** When pushing to remote `work`, the audit runs automatically; push is blocked if there are findings. Implemented in `.pre-commit-config.yaml` (`audit-candescent-push-work`).
- **Optional CI on work repo:** Add a workflow on `IT-Infrastructure-and-InfoSec/JARVIS` that runs `audit_candescent_repos_for_personal_content.py` on every push and fails the check if there are findings.

---

## Scripts and config

| Item | Purpose |
|------|---------|
| `config/candescent-audit-patterns.yaml` | Pattern definitions and allowlist |
| `Automation/list_candescent_github_repos.py` | List work org repos → manifest JSON |
| `Automation/audit_candescent_repos_for_personal_content.py` | Scan one repo for personal content |
| `Automation/audit-before-push-work.py` | Pre-push gate for remote `work` |
| `Automation/run_candescent_full_audit.py` | Audit all repos from manifest |
| `Documentation/CANDESCENT-AUDIT-PATTERNS.md` | Pattern categories and allowlist |

Reports live in **`Shared-Outputs/audits/`**.

---

## Next steps: when ready to sync to Candescent

1. **Populate manifest (work token required):**  
   `source Automation/load-credentials.sh` then run  
   `python3 Automation/list_candescent_github_repos.py`  
   with a token that can list repos in `IT-Infrastructure-and-InfoSec` and `dfh-digital-insight`. If the manifest is empty (e.g. 404), check `GITHUB_WORK_TOKEN` or org names.

2. **Full org audit (optional):**  
   `python3 Automation/run_candescent_full_audit.py`  
   Run after the manifest has repos. Fix or redact reported content in work clones before pushing.

3. **Sync to work (export-based):**  
   - Push full JARVIS to **AI-Business-Consulting** as usual (no audit block).  
   - To update Candescent: run `python3 Automation/export_jarvis_for_github.py`, then apply the export output to the work repo (e.g. rsync into a clone of IT-Infrastructure-and-InfoSec/JARVIS), commit, and push to the `work` remote.  
   - Do **not** push the full local tree to `work` — the pre-push hook will block it if personal content is present.

4. **Single-repo audit:**  
   Auditing the **full** local JARVIS tree (e.g. `python3 Automation/audit_candescent_repos_for_personal_content.py .`) will report many findings (personal IPs, SIGIL, credentials references, etc.). That is expected; the full tree is the AI-Business-Consulting version. Run the audit on the **export output** or on the **work clone** to verify it is clean before pushing to `work`.

5. **Sync script (export → work clone):**  
   `./Automation/sync_jarvis_to_candescent.sh` exports JARVIS to a staging dir (no credentials/personal). Set **WORK_CLONE_DIR** to the path of your clone of IT-Infrastructure-and-InfoSec/JARVIS to rsync the export in and commit; then push manually or with `PUSH=1`. See runbook: Documentation/Candescent-JARVIS-GoodAI-Mac-Runbook.md (Before deploying to GoodAI).
