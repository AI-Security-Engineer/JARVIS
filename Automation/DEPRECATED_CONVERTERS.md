# Deprecated Document Converter Scripts

**Date:** 2026-01-05
**Status:** These scripts are deprecated in favor of the JARVIS MCP tool

---

## Deprecated Scripts

### ❌ `convert_single_md_to_word.py`
**Status:** DEPRECATED
**Replaced by:** `jarvis_convert_to_word` MCP tool
**Migration:**
```typescript
// Use MCP tool instead
jarvis_convert_to_word({
  markdown_file: "document.md",
  output_file: "document.docx"
})
```

### ❌ `convert_all_md_to_word_with_mermaid.py`
**Status:** DEPRECATED
**Replaced by:** `jarvis_convert_to_word` MCP tool (with batch support)
**Note:** Batch functionality will be added to MCP tool

### ❌ `convert_md_to_word_with_images.py`
**Status:** DEPRECATED
**Replaced by:** `jarvis_convert_to_word` MCP tool (with image support)
**Note:** Image embedding will be added to MCP tool

---

## Why Deprecated?

1. **Token Efficiency:** One MCP tool handles all cases instead of 3 separate scripts
2. **Consistency:** All conversions go through same code path
3. **Maintainability:** Single codebase to maintain
4. **Integration:** Better integration with JARVIS MCP framework

---

## Migration Path

**Current (deprecated):**
```bash
python3 Automation/convert_single_md_to_word.py input.md output.docx
```

**New (recommended):**
```typescript
jarvis_convert_to_word({
  markdown_file: "input.md",
  output_file: "output.docx"
})
```

---

**Note:** Scripts are kept for backward compatibility but should not be used for new work.
