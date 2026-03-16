# MCP Lazy-Loading Architecture

**Date:** 2026-01-16
**Framework:** JARVIS v3.0
**Status:** ACTIVE

---

## Overview

JARVIS implements lazy-loading for MCP servers to optimize token and context usage. MCP servers are only loaded when their tools are actually called, reducing initial context from 122 tools to ~40-60 tools in the default configuration.

---

## How Lazy-Loading Works

### Architecture

```
User Query
    ↓
JARVIS Wrapper Tool (jarvis_*)
    ↓
Check if underlying MCP server is loaded
    ↓
┌─────────────────┬─────────────────┐
│ Server Loaded   │ Server Not Loaded│
│                 │                 │
│ Route to        │ Return          │
│ underlying tool │ orchestration   │
│                 │ plan            │
└─────────────────┴─────────────────┘
```

### Lazy-Loading Flow

1. **User calls wrapper tool** (e.g., `jarvis_slack_search_messages`)
2. **JARVIS checks server status** using `lazy-mcp-loader.ts`
3. **If server is loaded:**
   - Tool routes to underlying MCP tool
   - Operation proceeds normally
4. **If server is not loaded:**
   - Returns orchestration plan
   - User follows plan to load server
   - User retries the tool

---

## Lazy-Loaded Servers

The following MCP servers are configured for lazy-loading:

| Server | When Loaded | Default Status |
|--------|-------------|----------------|
| `slack` | When `jarvis_slack_*` tools are called | Not loaded |
| `atlassian` | When `jarvis_jira_*` or `jarvis_confluence_*` tools are called | Not loaded |
| `github-work` | When `jarvis_github_*` tools use work account | Not loaded |
| `github-personal` | When `jarvis_github_*` tools use personal account | Not loaded |
| `github-enterprise-admin` | When `jarvis_github_*` tools use enterprise-admin account | Not loaded |
| `Playwright` | When `jarvis_browser_automation` needs advanced features | Not loaded |
| `MS Learn Docs` | When documentation search is needed | Not loaded |
| `cursor-docs-mcp-server` | When Cursor docs search is needed | Not loaded |
| `quickbase` | When `jarvis_quickbase_*` tools are called | Not loaded |

### Always Available Servers

These servers are always loaded (not lazy-loaded):

- `Jarvis_MCP` - Core JARVIS tools (always available)
- `cursor-ide-browser` - Built-in browser automation (always available)
- `contrast` - Security scanning (if configured)
- `atlassian` - Jira/Confluence (if actively used)

---

## Using Lazy-Loading

### Automatic Detection

When you call a JARVIS wrapper tool, it automatically checks if the underlying server is loaded:

```typescript
// Example: Calling jarvis_slack_search_messages
const result = await jarvis_slack_search_messages({
  query: "security",
  limit: 20
});

// If slack server is not loaded, returns:
{
  requires_server_load: true,
  server_name: "slack",
  orchestration_plan: [
    { step: 1, action: "Add slack MCP server to ~/.cursor/mcp.json" },
    { step: 2, action: "Restart Cursor" },
    { step: 3, action: "Retry this tool" }
  ],
  alternative: "Use direct slack_search_messages tool if slack-mcp-server is already loaded"
}
```

### Manual Server Loading

To manually load a server:

1. **Edit `~/.cursor/mcp.json`**
2. **Add server configuration** from `Integrations/mcp-harness/mcp-master.json`
3. **Restart Cursor**
4. **Server is now available**

### Using Direct Tools

For better performance, use direct MCP tools when servers are already loaded:

- ✅ `slack_search_messages` (direct) - Faster
- ⚠️ `jarvis_slack_search_messages` (wrapper) - Includes lazy-loading check

---

## Performance Implications

### Token/Context Savings

| Configuration | Tool Count | Context Usage |
|---------------|------------|---------------|
| **Before (All Servers)** | 122 tools | ~100% context |
| **After (Lazy-Loading)** | ~40-60 tools | ~40-50% context |
| **Savings** | 62 tools | ~50-60% reduction |

### Benefits

1. **Faster Response Times** - Less context to process
2. **Lower Token Usage** - Only load what's needed
3. **Better Performance** - Stays under Cursor's 80-tool limit
4. **Selective Loading** - Load servers only when needed

---

## Best Practices

### 1. Use Direct Tools When Possible

If you know a server is loaded, use direct tools:

```typescript
// ✅ Good - Direct tool (faster)
slack_search_messages({ query: "security" })

// ⚠️ Acceptable - Wrapper tool (includes lazy-loading check)
jarvis_slack_search_messages({ query: "security" })
```

### 2. Load Servers Proactively

If you'll use a server frequently, load it in your default configuration:

```json
{
  "mcpServers": {
    "slack": { ... },
    "atlassian": { ... }
  }
}
```

### 3. Use Tool Profiles

Use MCP harness tool profiles to load only needed servers:

```bash
# Load communication profile (Slack tools)
python3 Integrations/mcp-harness/generate-mcp-config.py communication --apply
```

---

## Troubleshooting

### Server Not Loading

**Problem:** Orchestration plan returned but server still not available

**Solutions:**
1. Verify server configuration in `~/.cursor/mcp.json`
2. Check server path and command are correct
3. Restart Cursor completely
4. Check server logs for errors

### Tools Not Found

**Problem:** Direct tool not available even though server is loaded

**Solutions:**
1. Verify server is in `~/.cursor/mcp.json`
2. Check server name matches tool prefix (e.g., `slack` → `mcp_slack_*`)
3. Restart Cursor to reload MCP servers

### Performance Issues

**Problem:** Slow response times even with lazy-loading

**Solutions:**
1. Check current tool count (should be < 80)
2. Disable unused servers
3. Use tool profiles to load only needed servers
4. Use direct tools instead of wrappers when possible

---

## Implementation Details

### Lazy-Loader Utility

**File:** `jarvis-mcp-server/utils/lazy-mcp-loader.ts`

**Key Functions:**
- `isServerLoaded(serverName)` - Check if server is in MCP config
- `checkServerLoadStatus(serverName, jarvisRoot)` - Get load status or orchestration plan
- `generateServerLoadPlan(serverName, jarvisRoot)` - Generate loading instructions

### Wrapper Tool Pattern

All wrapper tools follow this pattern:

```typescript
export async function handleJarvisTool(args: any, jarvisRoot: string) {
  // Check if server is loaded
  const serverStatus = await lazyLoader.checkServerLoadStatus("server-name", jarvisRoot);

  if ("requires_server_load" in serverStatus && serverStatus.requires_server_load) {
    return {
      ...serverStatus,
      note: "Server must be loaded before using this tool."
    };
  }

  // Server is loaded, proceed with operation
  // ... tool logic ...
}
```

---

## Related Documentation

- [MCP Redundancy Removal Migration Guide](MCP-REDUNDANCY-REMOVAL-MIGRATION.md)
- [Browser Automation Best Practices](BROWSER-AUTOMATION-BEST-PRACTICES.md)
- [MCP Tool Harness README](../Integrations/mcp-harness/README.md)

---

_Last Updated: 2026-01-16_
_System of Record: JARVIS_
