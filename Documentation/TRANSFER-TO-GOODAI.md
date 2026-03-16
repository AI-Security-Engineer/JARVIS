# Transfer to GoodAI — JARVIS setup and converter fixes

**Purpose:** This file and the referenced docs/fixes are for the GoodAI machine (macOS) so it can run JARVIS assessments without "matplotlib/openpyxl missing", "list index out of range", or the Word converter processing the wrong files.

**Source:** Produced on the JARVIS.bak-20260315 workspace (Linux) for transfer to GoodAI (JARVIS-v2, macOS).

---

## What to copy to GoodAI

1. **This file** — `Documentation/TRANSFER-TO-GOODAI.md` (you are here).
2. **Setup guide** — `Documentation/GOODAI-SETUP-AND-TROUBLESHOOTING.md` (full troubleshooting and checklist).
3. **Updated converter** — `Automation/convert_all_md_to_word_with_mermaid.py` with the hardening below (or copy the file from the repo that has the fixes).

**Transfer method:** Sync the repo (git pull on GoodAI if both use the same remote), or copy the `Documentation/` folder and the updated `Automation/convert_all_md_to_word_with_mermaid.py` to GoodAI's JARVIS-v2 tree.

---

## Quick rules for GoodAI

- **Always use the venv:**  
  `.venv/bin/python3 Automation/<script>.py ...`  
  Never rely on system `python3` for JARVIS (externally-managed-environment).
- **Converter `--path` on one line:**  
  `.venv/bin/python3 Automation/convert_all_md_to_word_with_mermaid.py --path "/full/path/to/Project/reports"`  
  No newline between `--path` and the path.
- **Install deps in venv:**  
  `.venv/bin/pip install python-docx openpyxl matplotlib`

---

## Converter changes to apply (if the script wasn’t replaced)

If you didn’t copy the updated `convert_all_md_to_word_with_mermaid.py`, apply these edits on GoodAI.

### 1. Skip `Automation/` when scanning from JARVIS root

In `find_markdown_files`, after `md_files = []` add the skip logic and the Automation check inside the loop:

```python
def find_markdown_files(root_dir: Path) -> List[Path]:
    """Find all Markdown files in the repository."""
    md_files = []
    # When scanning from JARVIS root, skip Automation/ so we don't convert HOW-TO/docs by mistake
    skip_automation = (root_dir.resolve() == ROOT_DIR.resolve())
    for path in root_dir.rglob('*.md'):
        # ... existing exclude logic ...
        if should_exclude:
            continue
        if skip_automation and 'Automation' in path.parts:
            continue
        md_files.append(path)
    return sorted(md_files)
```

### 2. Guard against empty table header

In `add_table_to_doc`, after the existing `if not rows or len(rows) < 2: return` add:

```python
    if not rows[0]:
        return  # avoid list index out of range on malformed tables
```

### 3. Guard caption.runs before using runs[0]

Where the converter sets caption font (e.g. for Mermaid diagram captions and for markdown images `![alt](path)`), wrap with:

```python
if caption.runs:
    caption.runs[0].font.italic = True
    caption.runs[0].font.size = Pt(10)
```

---

## Full setup and troubleshooting

See **`Documentation/GOODAI-SETUP-AND-TROUBLESHOOTING.md`** for:

- Why "CISO charts skipped" and "Excel skipped" appear and how to fix them
- Why the Word converter ran on `HOW-TO-CONVERT-MD-TO-WORD.md` and how to avoid it
- Why "list index out of range" happens and how to prevent it
- Checklist for GoodAI and one-shot workflow commands

---

*End of transfer document. Copy this file and the setup guide (and updated converter if possible) to GoodAI’s JARVIS-v2 repo so GoodAI has the full context.*
