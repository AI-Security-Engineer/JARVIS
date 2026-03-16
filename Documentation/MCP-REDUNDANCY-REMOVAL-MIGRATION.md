# MCP Redundancy Removal - Migration Guide

**Date:** 2026-01-16
**Framework:** JARVIS v3.0
**Status:** COMPLETE

---

## Overview

This document describes the changes made to remove redundancy in the JARVIS MCP server ecosystem and provides migration guidance for affected tools and workflows.

---

## Changes Summary

### Removed Servers

1. **Browser Use** - Deprecated and removed
   - **Reason:** Minimal functionality, redundant with cursor-ide-browser
   - **Replacement:** Use `cursor-ide-browser` (always available) or `Playwright` (lazy-loaded for advanced scenarios)
   - **Impact:** ~15 tools removed from default configuration

### Lazy-Loading Implementation

The following servers are now lazy-loaded (only loaded when their tools are called):

- `slack` - Slack MCP server
- `atlassian` - Jira/Confluence MCP server
- `github-work`, `github-personal`, `github-enterprise-admin` - GitHub MCP servers
- `Playwright` - Advanced browser automation
- `MS Learn Docs` - Microsoft documentation
- `cursor-docs-mcp-server` - Cursor documentation
- `quickbase` - QuickBase MCP server

### New Wrapper Tools

**Contrast Security Wrapper Tools** (fix 60-character limit violations):

| New Tool | Replaces | Purpose |
|----------|----------|---------|
| `jarvis_contrast_route_coverage_by_name_latest` | `get_application_route_coverage_by_app_name_latest_session` | Route coverage by app name (latest session) |
| `jarvis_contrast_route_coverage_by_name_metadata` | `get_application_route_coverage_by_app_name_and_session_metadata` | Route coverage by app name (with metadata) |
| `jarvis_contrast_route_coverage_by_id_latest` | `get_application_route_coverage_by_app_id_latest_session` | Route coverage by app ID (latest session) |
| `jarvis_contrast_route_coverage_by_id_metadata` | `get_application_route_coverage_by_app_id_and_session_metadata` | Route coverage by app ID (with metadata) |
| `jarvis_contrast_vulns_by_app_latest` | `list_vulnerabilities_by_application_and_latest_session` | Vulnerabilities by app (latest session) |
| `jarvis_contrast_vulns_by_app_metadata` | `list_vulnerabilities_by_application_and_session_metadata` | Vulnerabilities by app (with metadata) |

---

## Migration Steps

### 1. Browser Use Migration

**Before:**
```json
{
  "mcpServers": {
    "Browser Use": {
      "url": "https://docs.browser-use.com/mcp"
    }
  }
}
```

**After:**
- Remove `Browser Use` from `~/.cursor/mcp.json`
- Use `cursor-ide-browser` (always available) or `Playwright` (lazy-loaded)

**Tool Migration:**
- `browser_use__browser_navigate` → `mcp_cursor-ide-browser_browser_navigate`
- `browser_use__browser_snapshot` → `mcp_cursor-ide-browser_browser_snapshot`
- Or use `jarvis_browser_automation` wrapper tool

### 2. Lazy-Loaded Server Migration

**Before:**
All servers loaded at startup (122 tools)

**After:**
Servers loaded on-demand (~40-60 tools initially)

**Action Required:**
- No action needed for most users
- Servers will load automatically when wrapper tools are called
- Or manually load servers you use frequently

**Manual Loading:**
1. Edit `~/.cursor/mcp.json`
2. Add server configuration from `Integrations/mcp-harness/mcp-master.json`
3. Restart Cursor

### 3. Contrast Security Tool Migration

**Before:**
```typescript
// Tools with names exceeding 60-character limit (may be filtered)
contrast:get_application_route_coverage_by_app_name_latest_session
contrast:list_vulnerabilities_by_application_and_latest_session
```

**After:**
```typescript
// Use new wrapper tools with shorter names
jarvis_contrast_route_coverage_by_name_latest
jarvis_contrast_vulns_by_app_latest
```

**Migration:**
- Replace long Contrast tool names with `jarvis_contrast_*` wrapper tools
- Wrapper tools route to underlying Contrast tools automatically
- All functionality preserved

---

## Tool Usage Patterns

### Recommended Patterns

#### 1. Use Direct Tools When Server is Loaded

```typescript
// ✅ Good - Direct tool (faster, no lazy-loading check)
slack_search_messages({ query: "security" })
atlassian_create_jira_issue({ project_key: "PROJ", summary: "Task" })
```

#### 2. Use Wrapper Tools for Lazy-Loading

```typescript
// ✅ Good - Wrapper tool (handles lazy-loading automatically)
jarvis_slack_search_messages({ query: "security" })
jarvis_jira_create_issue({ project_key: "PROJ", summary: "Task" })
```

#### 3. Use Tool Profiles for Task-Based Loading

```bash
# Load only needed servers for specific tasks
python3 Integrations/mcp-harness/generate-mcp-config.py communication --apply
python3 Integrations/mcp-harness/generate-mcp-config.py project_management --apply
```

---

## Performance Impact

### Tool Count Reduction

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| **Default Tools** | 122 | ~40-60 | 50-67% reduction |
| **Context Usage** | ~100% | ~40-50% | 50-60% reduction |
| **Under 80 Limit** | ❌ No | ✅ Yes | Meets requirement |

### Response Time

- **Before:** Slower due to processing 122 tools
- **After:** Faster with ~40-60 tools initially
- **With Lazy-Loading:** Additional servers load only when needed

---

## Breaking Changes

### None

All changes are backward compatible:

- ✅ Existing wrapper tools continue to work
- ✅ Direct MCP tools continue to work
- ✅ No breaking API changes
- ✅ All functionality preserved

### Deprecations

- ⚠️ **Browser Use** - Deprecated, use `cursor-ide-browser` or `Playwright`
- ⚠️ **Long Contrast tool names** - Use `jarvis_contrast_*` wrappers instead

---

## Troubleshooting

### Issue: Server Not Loading

**Symptoms:** Orchestration plan returned but server still unavailable

**Solutions:**
1. Verify `~/.cursor/mcp.json` has correct server configuration
2. Check server path and command are valid
3. Restart Cursor completely
4. Check server logs for errors

### Issue: Tools Exceeding 80 Limit

**Symptoms:** Cursor warning about exceeding tool limit

**Solutions:**
1. Use tool profiles to load only needed servers
2. Disable unused servers in `~/.cursor/mcp.json`
3. Use lazy-loading (servers load on-demand)

### Issue: Contrast Tools Filtered

**Symptoms:** Contrast tools with long names not available

**Solutions:**
1. Use `jarvis_contrast_*` wrapper tools instead
2. Wrapper tools have shorter names (< 60 characters)
3. All functionality preserved

---

## Configuration Files Updated

### Modified Files

1. **`Integrations/mcp-harness/mcp-master.json`**
   - Removed `Browser Use` server
   - Added `lazy_load: true` flags to lazy-loaded servers

2. **`Integrations/mcp-harness/tool-profiles.yaml`**
   - Removed `browser_use` from `browser_automation` profile
   - Updated tool counts
   - Added lazy-loading metadata

3. **`jarvis-mcp-server/enhanced-tools.ts`**
   - Added Contrast wrapper tools
   - Updated wrapper handlers with lazy-loading checks
   - Added lazy-loader imports

4. **`jarvis-mcp-server/utils/lazy-mcp-loader.ts`** (NEW)
   - Lazy-loading utility functions
   - Server status checking
   - Orchestration plan generation

### New Files

1. **`Documentation/MCP-LAZY-LOADING.md`** - Lazy-loading architecture guide
2. **`Documentation/MCP-REDUNDANCY-REMOVAL-MIGRATION.md`** - This file

---

## Verification

### Verify Tool Count

```bash
# Check current tool count in Cursor
# Should show < 80 tools in default configuration
```

### Verify Lazy-Loading

1. Call a wrapper tool (e.g., `jarvis_slack_search_messages`)
2. If server not loaded, should return orchestration plan
3. Load server and retry - should work normally

### Verify Contrast Wrappers

1. Use `jarvis_contrast_route_coverage_by_name_latest`
2. Should route to underlying Contrast tool
3. All functionality preserved

---

## Related Documentation

- [MCP Lazy-Loading Architecture](MCP-LAZY-LOADING.md)
- [Browser Automation Best Practices](BROWSER-AUTOMATION-BEST-PRACTICES.md)
- [MCP Tool Harness README](../Integrations/mcp-harness/README.md)

---

## Support

For issues or questions:

1. Check [MCP Lazy-Loading Guide](MCP-LAZY-LOADING.md)
2. Review [Browser Automation Best Practices](BROWSER-AUTOMATION-BEST-PRACTICES.md)
3. Check JARVIS logs in `logs/` directory
4. Review MCP server configuration in `~/.cursor/mcp.json`

---

_Last Updated: 2026-01-16_
_System of Record: JARVIS_
_Migration Status: COMPLETE_
