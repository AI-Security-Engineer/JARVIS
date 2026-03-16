# JARVIS Setup and Troubleshooting (GoodAI / macOS)

This document covers common setup issues when running JARVIS on a new machine (e.g. GoodAI, macOS) and how to fix the "enhancer/converter" and "list index out of range" errors.

---

## 1. Use the project virtual environment (required)

JARVIS automation expects a **virtual environment** in the repo (`.venv`). System Python is often **externally-managed** (PEP 668), so `pip install` will fail with:

```text
error: externally-managed-environment
```

**Do this:**

- **Create/use the venv:** From the JARVIS repo root (e.g. `JARVIS-v2`):
  ```bash
  cd /Users/GoodAI/Cursor_Projects/JARVIS-v2
  python3 -m venv .venv
  # or, if you use uv:
  uv venv && uv sync
  ```
- **Install dependencies** into the venv (not system):
  ```bash
  .venv/bin/pip install python-docx openpyxl matplotlib
  # or with uv:
  uv sync
  ```
- **Run all automation scripts with the venv Python:**
  ```bash
  .venv/bin/python3 Automation/enhance_assessment_reports.py --project-dir /path/to/Project
  .venv/bin/python3 Automation/convert_all_md_to_word_with_mermaid.py --path /path/to/Project/reports
  ```

Using `python3` from the system or from a different env can lead to "matplotlib missing", "openpyxl missing", or "docx not found".

---

## 2. Why "CISO charts skipped / Excel skipped" in the enhancer

If you see:

```text
Enhance completed (CISO charts skipped — matplotlib missing; Excel skipped — openpyxl missing).
```

the **enhancer was run with a Python that doesn’t have those packages** (usually system `python3`).

**Fix:** Run the enhancer with the repo venv and ensure packages are installed there:

```bash
.venv/bin/pip install openpyxl matplotlib
.venv/bin/python3 Automation/enhance_assessment_reports.py --project-dir /Users/GoodAI/Cursor_Projects/Projects/protect/repo-audit/DFH-digital-banking-Security-Assessment
```

---

## 3. Why the Word converter ran on `HOW-TO-CONVERT-MD-TO-WORD.md` and crashed

The converter scans for **all** `.md` files under the directory you pass with `--path`. If `--path` is **missing or wrong**, the script defaults to the **JARVIS repo root**. It then finds every `.md` in the repo, including `Automation/HOW-TO-CONVERT-MD-TO-WORD.md`. That file isn’t an assessment report; parsing it can trigger a "list index out of range" error.

**Typical cause:** The command is split across lines so the path is not passed correctly, e.g.:

```bash
# BAD — path may be lost (newline / script invocation)
python3 Automation/convert_all_md_to_word_with_mermaid.py --path
  /Users/GoodAI/Cursor_Projects/Projects/protect/repo-audit/DFH-digital-banking-Security-Assessment/reports
```

**Fix:** Pass `--path` and the directory **on one line**, and use the venv:

```bash
.venv/bin/python3 Automation/convert_all_md_to_word_with_mermaid.py --path "/Users/GoodAI/Cursor_Projects/Projects/protect/repo-audit/DFH-digital-banking-Security-Assessment/reports"
```

No space or newline between `--path` and the path; quoting the path avoids issues with spaces.

---

## 4. "list index out of range" in the Word converter

This can happen when:

1. The **wrong directory** is scanned (e.g. JARVIS root instead of the project reports folder), so the converter processes non-report files like `Automation/HOW-TO-CONVERT-MD-TO-WORD.md` (see §3).
2. A **malformed table** or **unexpected structure** in an MD file causes an index error during table or caption handling.

**Fixes:**

- Always pass **explicit** `--path` to the **project’s reports folder** (one line, same as above).
- Ensure the script version includes the small hardening that:
  - Skips scanning `Automation/` when the effective root is the JARVIS repo (so mistaken default path doesn’t pick up HOW-TO docs), and/or
  - Handles empty tables / empty caption runs so they don’t cause index errors.

After updating the script, re-run only on the project reports path:

```bash
.venv/bin/python3 Automation/convert_all_md_to_word_with_mermaid.py --path "/Users/GoodAI/Cursor_Projects/Projects/protect/repo-audit/DFH-digital-banking-Security-Assessment/reports"
```

---

## 5. Checklist for GoodAI (and any new machine)

- [ ] From JARVIS repo root: `.venv` exists (`python3 -m venv .venv` or `uv venv`).
- [ ] Dependencies in venv: `.venv/bin/pip install python-docx openpyxl matplotlib` (or `uv sync` if deps are in pyproject.toml).
- [ ] All automation is run with **`.venv/bin/python3`** (e.g. enhancer, converter, threat model scripts).
- [ ] Converter is called with **`--path`** set to the **project reports directory**, on a **single line**, e.g.  
  `--path "/Users/GoodAI/Cursor_Projects/Projects/protect/repo-audit/DFH-digital-banking-Security-Assessment/reports"`.
- [ ] No newline or space between `--path` and the path in the command.

---

## 6. One-shot workflow for a single assessment (GoodAI)

Replace the project path with your actual assessment folder:

```bash
export JARVIS=/Users/GoodAI/Cursor_Projects/JARVIS-v2
export PROJECT="/Users/GoodAI/Cursor_Projects/Projects/protect/repo-audit/DFH-digital-banking-Security-Assessment"

cd "$JARVIS"
$JARVIS/.venv/bin/python3 Automation/enhance_assessment_reports.py --project-dir "$PROJECT"
$JARVIS/.venv/bin/python3 Automation/convert_all_md_to_word_with_mermaid.py --path "$PROJECT/reports"
$JARVIS/.venv/bin/python3 Automation/generate_iriusrisk_threat_models.py --project-dir "$PROJECT"
$JARVIS/.venv/bin/python3 Automation/generate_threat_model_mermaid.py --project-dir "$PROJECT"
$JARVIS/.venv/bin/python3 Automation/convert_all_md_to_word_with_mermaid.py --path "$PROJECT/threat-models"
```

This uses the venv for every step and passes the project path correctly so the converter only runs on that project’s reports and threat-models.
