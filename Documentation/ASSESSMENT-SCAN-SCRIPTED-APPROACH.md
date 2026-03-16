# Assessment Scan: What Worked vs What Failed, and the Scripted Approach

**Purpose:** Minimize variance and ensure the JARVIS Framework relies on known-working scripts and tools, not on ad-hoc AI model behavior or short timeouts.

---

## 1. What Worked for the Six Repositories

| Factor | What happened |
|--------|----------------|
| **Entry point** | Pipeline was run with `--repo owner/repo --project-folder --skip-clone` (repos already cloned in a prior run). |
| **Layout** | Repo content lived at `{project}/security-scan-repos/{owner}-{repo}/repo/` — the pipeline expects a **`repo`** subfolder. |
| **Clone** | Either the pipeline had cloned earlier (default branch) or clone was skipped and path already correct. |
| **Timeout** | No short external timeout was applied; the pipeline ran to completion (Semgrep ~2–10 min, Trivy up to 11 min, etc.). |
| **Result** | All tools ran, artifacts and assessment history were written, ONE REPO = ONE FOLDER was respected. |

**Takeaway:** Same code path every time: `--repo` + `--project-folder` (+ `--skip-clone` when repo already present), with pipeline’s own internal timeouts (e.g. Trivy 660s), and no 5‑minute kill from the caller.

---

## 2. What Went Wrong with digital-banking

| Factor | What happened |
|--------|----------------|
| **Branch** | User requested branch `epoxy-master-merge-6.7.1a` (actual branch: `epoxy-master-merge-6.7.1`). Pipeline had **no `--branch`** support, so default branch would have been cloned. |
| **Manual clone** | To get the right branch, the repo was cloned manually to `security-scan-repos/dfh-digital-insight-digital-banking/` with **no `repo` subfolder**. |
| **Wrong path** | Pipeline with `--repo --project-folder --skip-clone` sets `repo_path = .../dfh-digital-insight-digital-banking/repo`. That path did **not** exist → “Repo path missing after clone.” |
| **Alternative path** | Run was switched to `--path <clone-dir> --output-base <base>`. That path is valid but **different** from the standard `--repo` flow. |
| **External timeout** | The **invoker** (e.g. Cursor/agent `run_terminal_cmd`) used a **300000 ms (5 min) timeout**. The pipeline’s own timeouts are longer (e.g. Trivy 660s). After 5 minutes the **entire process** was killed, so Trivy and later steps never finished. |
| **Repo size** | digital-banking is large; Trivy can take 10+ minutes. So even with correct layout, a 5‑minute cap would have stopped the run early. |

**Root causes:**

1. **Layout variance:** Manual clone did not match the pipeline’s required layout (`.../repo/` subfolder).
2. **No branch support:** Pipeline could not clone a specific branch, forcing a different workflow.
3. **Caller timeout:** A 5‑minute timeout was applied to the whole command, overriding the pipeline’s internal timeouts and stopping the run mid-way.

So the failure was **not** the pipeline’s own timeouts (those are 10–11 minutes for the long steps). It was **wrong layout + no branch + short external timeout**.

---

## 3. Reducing Variance: Scripted Approach

### 3.1 Single entry point: `run-assessment-scan.sh`

**Use this for all repository assessments.** Do not run `run-security-scan-pipeline.py` directly with short timeouts or ad-hoc `--path`/manual clones.

```bash
# From JARVIS root, with credentials loaded
source Automation/load-credentials.sh

# Default branch
./Automation/run-assessment-scan.sh dfh-digital-insight/dbk-cbs2

# Specific branch (e.g. digital-banking)
./Automation/run-assessment-scan.sh dfh-digital-insight/digital-banking epoxy-master-merge-6.7.1
```

**What the script does:**

- Validates `owner/repo` and optional `branch`.
- Ensures credentials are loaded (exits with clear error if not).
- Calls **only** `run-security-scan-pipeline.py` with:
  - `--repo owner/repo`
  - `--project-folder`
  - `--branch BRANCH` when provided.
- Does **not** set a short timeout; the process runs to completion (pipeline’s own timeouts apply).
- Logs to `Shared-Outputs/logs/run-assessment-scan_*.log`.

**What this removes:**

- No manual clone → no layout mistakes.
- No `--path` + `--output-base` for the normal case → one code path.
- No 5‑minute (or other short) kill from the caller → large repos can finish (e.g. 15–30+ min if needed).

### 3.2 Pipeline changes to support the script

- **`--branch BRANCH`**
  Clone uses `git clone --depth 1 --branch BRANCH ...` when `--branch` is set. Default branch is used when omitted.

- **Clone timeout**
  Clone timeout increased from 300s to 600s so large repos have time to clone.

- **Layout**
  Clone target is unchanged: `{project}/security-scan-repos/{owner}-{repo}/repo/`. The script never writes repo content elsewhere; it always uses `--repo` (+ optional `--branch`), so layout stays consistent.

- **Parallel execution (JARVIS rule)**
  Semgrep, Trivy, OSV-Scanner, and SBOM run in parallel (they read the repo and write to separate artifacts). Manifest, correlation, metrics, and assessment history run after all scan tools complete. This reduces wall-clock scan time.

### 3.3 How to run so timeouts are not an issue

- **Interactive / one-off:** Run the script in a terminal and leave it running (no short timeout).
- **Background:**
  `nohup ./Automation/run-assessment-scan.sh owner/repo branch > scan.log 2>&1 &`
- **Automation / CI:** Run the script as the only step that runs the pipeline; do not wrap it in a 5‑minute (or other short) timeout. Use at least 30–60 minutes for large repos if you must set a timeout.

The pipeline’s **internal** timeouts (e.g. Semgrep 600s, Trivy 660s) are the ones that matter; the script does not override them.

---

## 4. Comparison Summary

| Aspect | Six repos (worked) | digital-banking (failed) | Scripted approach |
|--------|--------------------|---------------------------|-------------------|
| How run was invoked | `--repo` + `--project-folder` (+ `--skip-clone`) | Manual clone then `--path` + `--output-base` | Always `run-assessment-scan.sh` → `--repo` + `--project-folder` [+ `--branch`] |
| Repo layout | `.../security-scan-repos/{owner}-{repo}/repo/` | `.../security-scan-repos/.../` (no `repo` subfolder) | Script uses pipeline clone → layout always correct |
| Branch | Default only | Wanted specific branch | `--branch` supported; no manual clone |
| Caller timeout | None / long | 5 min → process killed | No short timeout in script; run to completion |
| Reliance on “AI” | Same command each time | Different workflow, manual steps, timeout choice | Single script; behavior independent of who invokes it |

---

## 5. JARVIS Principle: Scripts and Tools, Not Model Variance

- **Known-working path:** One script (`run-assessment-scan.sh`) and one pipeline (`run-security-scan-pipeline.py`) with fixed arguments and no short caller timeout.
- **No ad-hoc choices:** No manual clone, no one-off `--path`/`--output-base` for the standard case, no 5‑minute cap “to be safe.”
- **Documented behavior:** This file and the script’s usage message describe how to run assessments and why.
- **Operational rule:** For repository security assessments, **always use `run-assessment-scan.sh`**; do not rely on the AI model to remember layout, branch, or timeout. The script is the source of truth.

---

## 6. Quick Reference

```bash
# Load credentials once per shell
source Automation/load-credentials.sh

# Scan default branch
./Automation/run-assessment-scan.sh dfh-digital-insight/dbk-cbs2

# Scan specific branch (e.g. digital-banking)
./Automation/run-assessment-scan.sh dfh-digital-insight/digital-banking epoxy-master-merge-6.7.1

# Large repo: run in background or in a terminal and leave running
nohup ./Automation/run-assessment-scan.sh dfh-digital-insight/digital-banking epoxy-master-merge-6.7.1 > scan.log 2>&1 &
```

**Do not:** Run `run-security-scan-pipeline.py` directly with a 5‑minute (or other short) timeout, or clone the repo manually and then use `--path` unless you have a documented exception (e.g. non-GitHub or special layout).

---

## 7. Files Touched

| File | Change |
|------|--------|
| `Automation/run-security-scan-pipeline.py` | Added `--branch`; `clone_repo()` accepts branch; clone timeout 300→600s. |
| `Automation/run-assessment-scan.sh` | **New** single entry-point script. |
| `Documentation/ASSESSMENT-SCAN-SCRIPTED-APPROACH.md` | **New** (this document). |
