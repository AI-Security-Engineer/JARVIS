# MCP Server Configuration Fix Report

**Date:** 2025-11-22
**Issue:** MCP server not appearing in Cursor settings
**Root Cause:** Configuration file in wrong location
**Status:** ✅ **FIXED**

## Problem Identified

The MCP server configuration was placed in the **wrong location**:
- ❌ **Wrong:** `~/.config/Cursor/User/mcp.json`
- ✅ **Correct:** `~/.cursor/mcp.json`

Cursor looks for MCP server configuration in `~/.cursor/mcp.json`, not in the VS Code-style settings directory.

## Solution Applied

1. **Moved configuration to correct location:**
   - Updated `~/.cursor/mcp.json` with the server configuration
   - Removed incorrect configuration from `~/.config/Cursor/User/mcp.json`

2. **Verified configuration:**
   - ✅ Valid JSON format
   - ✅ Server file path is correct
   - ✅ Command and args are properly formatted

## Current Configuration

**File:** `~/.cursor/mcp.json`
```json
{
  "mcpServers": {
    "cursor-docs": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/tgg/Cursor_Projects/JARVIS/cursor-docs-mcp-server/index.ts"
      ],
      "description": "MCP server for accessing Cursor documentation from cursor.com/docs"
    }
  }
}
```

## Next Steps

1. **Restart Cursor** - Required for the configuration change to take effect
2. **Verify in Settings** - Go to Settings > Tools & MCP and check "Installed MCP Servers"
3. **Test the Server** - Try using the tools in Cursor chat

## Testing

After restarting Cursor, the server should:
- Appear in the "Installed MCP Servers" section
- Show available tools (fetch_docs, search_docs, get_doc_sections, clear_cache)
- Be usable from Cursor chat

## Notes

- The old configuration file at `~/.config/Cursor/User/mcp.json` can be removed (it's not used by Cursor for MCP)
- Cursor uses `~/.cursor/` as its configuration directory, not `~/.config/Cursor/User/`
