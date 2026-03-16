# Subagent: Last 10 Repos — One Per Folder (Per-Repo, Per-Team)

**Purpose:** Ensure the last 10 assessment repos are scanned with ONE REPO = ONE FOLDER and that each folder has deliverables and reports so each team can review only their code. Run scans in parallel for speed. The subagent spawns the concurrent scans by invoking the single batch script below.

**Policy:** Each repo (and each branch/sub-branch) has its own folder. Report and documentation generation is per repo, per team. DORA reporting aggregates later; deliverables are always per repo folder.

**Folder naming (branch-aware):** When a branch is specified, the assessment folder name includes a sanitized branch suffix (e.g. `DFH-digital-banking-epoxy-master-merge-6.7.1-Security-Assessment`). Slashes in branch names become underscores (e.g. `release/1.1.11.1` → `release_1.1.11.1`). See `Automation/assessment_folder_registry.py` and `.cursorrules` (ONE REPO = ONE FOLDER).

---

## 1. Pre-requisites

- **Credentials:** `source jarvis-credentials/credentials.env` or `Automation/load-credentials.sh` (GitHub token for clone).
- **PATH:** Ensure `$HOME/.local/bin` and `$HOME/bin` are on PATH (Semgrep, Trivy, etc.).

---

## 2. Verify current state (optional)

Check that the last 10 assessment folders each contain exactly one repo:

```bash
cd /path/to/JARVIS
python3 -c "
from pathlib import Path
from Automation.ensure_assessment_documentation import last_n_assessment_folders
PROJECTS = Path.home() / 'Cursor_Projects' / 'Projects'
for d in last_n_assessment_folders(10):
    base = d / 'security-scan-repos'
    if not base.is_dir():
        print(d.name, ': 0 repos')
        continue
    n = sum(1 for c in base.iterdir() if c.is_dir() and (c / 'artifacts').is_dir())
    print(d.name, ':', n, 'repo(s)')
"
```

If any folder shows more than 1 repo, that folder violates ONE REPO = ONE FOLDER; see Documentation/ONE-REPO-ONE-FOLDER-WHY-MULTIPLE-REPOS-APPEAR.md and split or re-run so each repo has its own folder.

---

## 3. Run scans (one repo per folder, in parallel)

Use the script that runs each of the last 10 repos with `--project-folder` (so each gets its own folder) and runs up to 4 scans in parallel:

```bash
cd /path/to/JARVIS
source jarvis-credentials/credentials.env   # or load-credentials.sh
python3 Automation/run_last_10_repos_one_per_folder.py --parallel 4
```

- **Dry-run first (optional):** `python3 Automation/run_last_10_repos_one_per_folder.py --dry-run`
- **Skip doc generation after:** `--skip-docs` (if you only want to run scans).

**Repos and branches (DEFAULT_REPOS in script):**

| Repo | Branch |
|------|--------|
| dfh-digital-insight/digital-banking | epoxy-master-merge-6.7.1 |
| dfh-digital-insight/dbk-niis-c-jha-symitar-symxchange | default |
| dfh-digital-insight/dbk-ts-pipeline-batch-importer | release/1.1.11.1 |
| dfh-digital-insight/dbk-account-preferences-deploy-resources-nonprod | default |
| dfh-digital-insight/dbk-cbs2 | default |
| dfh-digital-insight/dbk-mm-instant-payments | default |
| dfh-digital-insight/dbk-psa-application-automatedsavings | default |
| dfh-digital-insight/dbk-sie-authentications | default |
| dfh-digital-insight/dbk-mnv-dataproc-channel-intelligence | default |
| dfh-digital-insight/dbk-niis-c-corelation-keystone-keybridge | default |

Edit `Automation/run_last_10_repos_one_per_folder.py` (DEFAULT_REPOS) to change list or branches.

---

## 4. After scans: documentation

The script runs `ensure_assessment_documentation.py --last-10-repos` automatically unless `--skip-docs` was used. That refreshes deliverables and reports for the same 10 folders (by name). If you ran with `--skip-docs`, run manually:

```bash
python3 Automation/ensure_assessment_documentation.py --last-10-repos
```

Alternatively, `--last 10` processes the 10 most recently modified assessment folders (by mtime).

---

## 5. Success criteria

- Each of the last 10 assessment folders has exactly one repo under `security-scan-repos/`.
- Each folder has `deliverables/Security-Assessment-Deliverables-*.xlsx` and a comprehensive report.
- No folder contains multiple repos (deliverables generator would error without `--allow-multi-repo`).

---

## 6. If a repo fails (clone or scan)

- **Clone failed (e.g. repo not found):** Fix org/repo name or access; re-run that repo with `run-security-scan-pipeline.py --repo owner/repo --project-folder`.
- **Scan timeout:** Increase timeout in the script or run that repo separately with a longer timeout.

---

## 7. References

- ONE REPO = ONE FOLDER: `.cursorrules`, Documentation/ONE-REPO-ONE-FOLDER-WHY-MULTIPLE-REPOS-APPEAR.md
- Pipeline: `Automation/run-security-scan-pipeline.py --repo owner/repo --project-folder [--branch BR]`
- Doc refresh: `Automation/ensure_assessment_documentation.py --last 10`
