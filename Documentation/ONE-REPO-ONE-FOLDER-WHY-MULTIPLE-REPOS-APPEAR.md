# Why Multiple Repos Can Appear in the Same Folder

**JARVIS rule:** Every repo (and each sub-repo) has its own folder. No exception. Teams must be able to open one folder and see only that repo’s findings.

**Per-repo, per-team:** Each folder is for that particular branch or sub-branch; one team reviews their own code in their folder. Report and documentation generation is per repo, per team. DORA reporting may aggregate across repos later; deliverables (Excel, comprehensive report, threat models) are always generated per repo folder so each team has only their findings.

This doc explains why multiple repos sometimes end up in one assessment folder and how the framework conflicts with that.

---

## 1. Where the rule is stated

- **.cursorrules:** "ONE REPO = ONE FOLDER … Each GitHub repository SHALL have exactly ONE security assessment folder."
- **Rule 08:** "ONE REPO = ONE FOLDER and deliverables run after the scan."
- **assessment_folder_registry.py:** One folder per (owner, repo) when using `--project-folder`.

So the intended model is: **one assessment folder ↔ one repo** (and one folder per sub-repo when that concept is used).

### Assessment folder naming

Folder names must represent the repo (and, when specified, the branch) we were asked to scan. **No branch / default:** `DFH-{repo}-Security-Assessment`. **With branch:** `DFH-{repo}-{sanitized_branch}-Security-Assessment`. Branch sanitization: replace `/` with `_` (e.g. `release/1.1.11.1` → `release_1.1.11.1`). The same repo at different branches gets different folders when a branch is specified; the registry enforces this via `generate_assessment_folder_name(owner, repo, branch=None)` in `Automation/assessment_folder_registry.py`.

---

## 2. Why multiple repos appear in one folder

### 2.1 Unified workflow is multi-repo by design

**Script:** `Automation/security-scan-unified-workflow.py`

**Behavior:** It takes a single `--project-name` and **multiple** `--repo` (or `--repos-file`). Every repo is scanned and written under that one project:

- `~/Cursor_Projects/Projects/<project-name>/security-scan-repos/owner-repoA/`
- `~/Cursor_Projects/Projects/<project-name>/security-scan-repos/owner-repoB/`
- …

So **one project folder** intentionally holds **multiple repos**. That directly contradicts “every repo has its own folder; no exception.”

**Example from docstring:**
```bash
python3 Automation/security-scan-unified-workflow.py \
  --project-name DFH-Payment-Repos-Security-Assessment \
  --repo dfh-digital-insight/dbk-mm-payment-processor \
  --repo dfh-digital-insight/dbk-mm-instant-payments
```

Result: two repos live under `DFH-Payment-Repos-Security-Assessment`. A team opening that folder for “dbk-mm-instant-payments” would also see the other repo’s findings.

---

### 2.2 Deliverables generator aggregates every repo it finds

**Script:** `Automation/generate_security_assessment_deliverables.py`

**Behavior:** `discover_artifact_dirs(project_dir)` returns **every** `security-scan-repos/<name>/artifacts` under the project dir. There is no check that the folder has “exactly one repo.”

So:

- If a folder was ever populated by the unified workflow (or by multiple single-repo runs pointed at the same folder), there will be multiple artifact dirs.
- The generator loads **all** of them and produces **one** Excel and **one** report that mix all repos (with a “Repo” column). So multiple repos are not only in the same folder; they are in the same deliverables.

That’s why a team can open one folder and see findings for several repos: the folder was used as a multi-repo project and the generator is designed to aggregate whatever it finds.

---

### 2.3 Single-repo pipeline is correct; usage can still be wrong

**Script:** `run-security-scan-pipeline.py --repo owner/repo --project-folder`

**Behavior:** Uses `assessment_folder_registry.get_or_create_assessment_folder(owner, repo)` so that **one** folder is used for that **one** repo. So this path respects “one repo = one folder” when used as intended.

Multiple repos still end up in one folder if:

- The **unified** workflow was used with that project name and multiple repos, or
- Someone pointed multiple `--repo` runs at the same folder via `--output-base`, or
- `ensure_assessment_documentation.py --last N` runs deliverables on a folder that already contained multiple repos from a past unified run.

So the single-repo pipeline doesn’t *create* multi-repo folders, but it doesn’t *prevent* them either, and the deliverables generator doesn’t enforce “at most one repo.”

---

## 3. Summary: root cause

| Cause | What happens |
|-------|----------------|
| **Unified workflow** | One `--project-name` + multiple `--repo` → one folder, many repos. Designed that way. |
| **Deliverables generator** | Finds all `security-scan-repos/*/artifacts` in the folder and merges them. No “one repo only” check. |
| **Rule vs. code** | Rule: “Every repo (and each sub-repo) has its own folder. No exception.” Code: unified workflow and deliverables both allow and support multiple repos in one folder. |

So multiple repos appear in the same folder because (1) the unified workflow is built to put multiple repos in one project folder, and (2) the deliverables generator accepts and aggregates every repo it finds under that folder. The strict “one repo = one folder” rule is not enforced in those code paths.

---

## 4. What “one folder per repo” would require

To align with “every repo, inclusive of each sub-repo, has their own folder; no exception”:

1. **Rule clarity**
   - State explicitly: one assessment folder must contain **at most one** repo (and, when applicable, one sub-repo). No multi-repo project folders for team-facing assessments.

2. **Unified workflow**
   - Either:
     - **Deprecate** using `--project-name` with multiple repos for anything that goes under `~/Cursor_Projects/Projects/`, and document that multi-repo aggregation is legacy / not for team folders; or
     - **Change** it so that when writing under `Projects/`, it creates **one folder per repo** (e.g. `Projects/DFH-repoA-Security-Assessment/`, `Projects/DFH-repoB-Security-Assessment/`) and runs the pipeline once per repo into its own folder, instead of one shared project folder.

3. **Deliverables generator**
   - When run with `--project-dir` (assessment folder under Projects):
     - **Enforce** that there is at most one artifact dir (one repo) under `project_dir/security-scan-repos/`.
     - If more than one is found: **fail or warn** and refuse to write combined deliverables, with a message that “ONE REPO = ONE FOLDER: this folder must contain exactly one repo; found N.”

4. **Sub-repos**
   - If “sub-repo” means discrete services/components (e.g. in a monorepo), define how they map to folders (e.g. one folder per sub-repo) and apply the same “one folder = one (sub)repo” rule.

---

## 5. References

- `.cursorrules` — ONE REPO = ONE FOLDER
- `Documentation/ONE-REPO-ONE-FOLDER-IMPLEMENTATION-COMPLETE.md`
- `Documentation/ONE-REPO-ONE-FOLDER-ENFORCEMENT.md`
- `Automation/assessment_folder_registry.py`
- `Automation/security-scan-unified-workflow.py` (multi-repo under one project)
- `Automation/generate_security_assessment_deliverables.py` — `discover_artifact_dirs()`
