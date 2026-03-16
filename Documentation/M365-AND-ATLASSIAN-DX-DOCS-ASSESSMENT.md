# M365 and Atlassian – dx-docs Assessment (JARVIS)

**Date:** 2026-01-28
**Purpose:** Per JARVIS Framework, M365-compatible documentation was created for the dfh-digital-insight/dx-docs assessment, and a Confluence comment draft plus script are provided for Atlassian.

---

## 1. M365 documentation

| Artifact | Location | Format |
|----------|----------|--------|
| **Assessment (Word)** | `Documentation/ASSESSMENT-dfh-digital-insight-dx-docs.docx` | M365 Word (.docx) |
| **Assessment (Markdown)** | `Documentation/ASSESSMENT-dfh-digital-insight-dx-docs.md` | Markdown (source) |
| **Assessment (JSON)** | `Shared-Outputs/assessments/dfh-digital-insight-dx-docs-assessment.json` | JSON |

The Word document was generated with `Automation/convert_single_md_to_word.py` (JARVIS pattern; Candescent branding). It is suitable for Microsoft 365 (Word, Teams, SharePoint).

**Regenerate Word from Markdown:**
```bash
cd /home/augustine/Cursor_Projects/JARVIS
. .venv-m365/bin/activate   # or venv with python-docx
python3 Automation/convert_single_md_to_word.py Documentation/ASSESSMENT-dfh-digital-insight-dx-docs.md Documentation/ASSESSMENT-dfh-digital-insight-dx-docs.docx
```

---

## 2. Atlassian (Confluence) – comment from you

A **draft comment** summarizing the assessment is in:

- **`Documentation/ATLASSIAN-COMMENT-dx-docs-assessment.txt`**

**Ways to use it:**

1. **Paste in Confluence**
   Open the Confluence page where you want the update, add a comment, and paste the contents of `ATLASSIAN-COMMENT-dx-docs-assessment.txt`.

2. **Post via script (JARVIS credentials)**
   From JARVIS root, with Atlassian credentials in `jarvis-credentials/credentials.env` (or MCP env):

   ```bash
   # Replace <PAGE_ID> with your Confluence page ID (e.g. 546341005)
   python3 Automation/add_confluence_comment.py <PAGE_ID> --comment "$(cat Documentation/ATLASSIAN-COMMENT-dx-docs-assessment.txt)"
   ```

   Or with comment from stdin:

   ```bash
   cat Documentation/ATLASSIAN-COMMENT-dx-docs-assessment.txt | python3 Automation/add_confluence_comment.py <PAGE_ID> --stdin
   ```

**Script:** `Automation/add_confluence_comment.py` – uses `atlassian_credentials.py` (JARVIS single source). No page ID is assumed; you must supply the Confluence page ID (or use `--page-title` and `--space-key` to resolve it).

---

## 3. References

- JARVIS report generation: M365-compatible outputs; use `jarvis_convert_to_word` or `Automation/convert_single_md_to_word.py`.
- Atlassian: credentials via `jarvis-credentials/credentials.env` and `Automation/atlassian_credentials.py`; MCP tools: `atlassian_get_confluence_page`, `atlassian_update_confluence_page`, `atlassian_create_confluence_page` (no built-in “add comment”; use `add_confluence_comment.py` for comments).
