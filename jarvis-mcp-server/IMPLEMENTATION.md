# JARVIS MCP Server Implementation Guide

**Date:** 2025-12-01
**Version:** 1.0.0
**Status:** Implementation Complete

---

## Overview

This document describes the implementation of the JARVIS MCP Server, which transforms JARVIS into an intelligent MCP server capable of:

1. **Web Search** - Search the web for information
2. **Documentation Writing** - Create and update documentation
3. **File Operations** - Read, write, and modify files
4. **Cursor MCP Integration** - Access Cursor's MCP servers
5. **JARVIS-Specific Tools** - Project management, risk register, time awareness

## Architecture Decisions

### 1. Web Search Implementation

**Challenge:** MCP servers run as separate processes and cannot directly call other tools in the Cursor environment.

**Solution:**
- The `jarvis_web_search` tool provides a structured interface
- In practice, the MCP client (Cursor) should handle web search using the `web_search` tool directly
- The JARVIS MCP server returns a message indicating web search was requested
- For production use, integrate with a web search API (e.g., Google Custom Search, Bing API, or DuckDuckGo)

**Future Enhancement:** Add direct web search API integration using axios or similar library.

### 2. Cursor MCP Server Access

**Challenge:** MCP servers cannot directly call other MCP servers.

**Solution:**
- The `jarvis_search_cursor_docs` and `jarvis_get_cursor_settings` tools provide a unified interface
- The MCP client should route these requests to Cursor's MCP servers
- Alternatively, use Cursor's built-in tools directly (cursor_docs_search, cursor_settings_analyze)
- The JARVIS MCP server returns guidance on how to access these capabilities

**Best Practice:** Configure both `jarvis` and `cursor-docs` MCP servers in `~/.cursor/mcp.json` and let the client route requests appropriately.

### 3. Protected Files

**Implementation:**
- `isProtectedFile()` function checks file paths against protected patterns
- Protected files throw errors with guidance on approval workflow
- Follows JARVIS `.cursorrules` protected file definitions

**Patterns Protected:**
- `.cursorrules` files
- `project-config.yaml` files
- `synchronizations/*.yaml` files
- `Integrations/synchronization-engine/*` files
- `Automation/*.py` files
- Protected documentation files
- `RiskRegister/risk-register.md`

### 4. Time Awareness

**Implementation:**
- Uses JARVIS `Automation/get_current_time.py` script
- Falls back to system time if script unavailable
- Automatically adds dates to documentation files
- Used in risk register updates

### 5. Project Creation

**Implementation:**
- Reads `Integrations/project-template.yaml` as template
- Creates project directory structure
- Generates `project-config.yaml` with provided information
- Creates standard directories (agents/, deliverables/, workspace/)

## Tool Categories

### File Operations
- `jarvis_read_file` - Read any file
- `jarvis_write_file` - Write any file (with protection checks)
- `jarvis_write_documentation` - Write markdown with auto-dating

### Project Management
- `jarvis_create_project` - Create new JARVIS project
- `jarvis_list_directory` - Explore workspace structure

### Risk Management
- `jarvis_update_risk_register` - Add risks to register

### Information
- `jarvis_get_current_time` - Get current date/time
- `jarvis_web_search` - Search the web
- `jarvis_search_cursor_docs` - Search Cursor docs
- `jarvis_get_cursor_settings` - Get Cursor settings

## Error Handling

All tools use try-catch blocks and return structured error responses:

```json
{
  "error": "Error message",
  "tool": "tool_name"
}
```

Protected file errors include guidance:
```
File {path} is protected. Changes require approval workflow.
See JARVIS .cursorrules for details.
```

## Resources

The server exposes two resources:

1. **jarvis://risk-register** - Current risk register content
2. **jarvis://time** - Current time information

## Configuration

### Environment Variables

- `JARVIS_ROOT`: Root directory of JARVIS workspace
  - Default: Parent directory of jarvis-mcp-server
  - Can be set in MCP config `env` section

### MCP Configuration

Example `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "jarvis": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/jarvis-mcp-server/index.ts"
      ],
      "env": {
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS"
      }
    }
  }
}
```

## Testing

### Manual Testing

1. **Start MCP Inspector:**
```bash
npx @modelcontextprotocol/inspector tsx index.ts
```

2. **Test Tools:**
   - Call `jarvis_get_current_time` - Should return time info
   - Call `jarvis_list_directory` - Should list JARVIS root
   - Call `jarvis_read_file` with valid path - Should return content
   - Call `jarvis_write_file` with protected path - Should return error

3. **Test Resources:**
   - Read `jarvis://risk-register` - Should return risk register
   - Read `jarvis://time` - Should return time info

### Integration Testing

1. Configure in Cursor `~/.cursor/mcp.json`
2. Restart Cursor
3. Verify server appears in Settings > Tools & MCP
4. Test tools from Cursor chat

## Future Enhancements

1. **Direct Web Search API Integration**
   - Add axios dependency
   - Integrate Google Custom Search API or similar
   - Return actual search results

2. **Direct Cursor MCP Server Communication**
   - If MCP protocol supports server-to-server communication
   - Proxy requests to cursor-docs-mcp-server
   - Return actual documentation results

3. **Additional JARVIS Tools**
   - `jarvis_create_agent` - Create new agent workspace
   - `jarvis_generate_report` - Generate executive reports
   - `jarvis_validate_qa` - Run QA validation
   - `jarvis_sync_project` - Trigger synchronization engine

4. **Enhanced Error Messages**
   - More specific error codes
   - Suggested fixes
   - Links to documentation

5. **Batch Operations**
   - `jarvis_write_multiple_files` - Write multiple files atomically
   - `jarvis_create_project_structure` - Create full project with agents

## Security Considerations

1. **File Path Validation**
   - Prevents directory traversal attacks
   - Validates paths are within JARVIS_ROOT
   - Checks for protected files

2. **Input Validation**
   - All inputs validated using TypeScript types
   - Required fields checked
   - Enum values validated

3. **Error Information**
   - Errors don't expose sensitive file system information
   - Protected file errors don't reveal protection patterns

## Compliance

- Follows JARVIS `.cursorrules` guidelines
- Respects protected file workflows
- Maintains audit trails through risk register
- Time-aware operations for compliance documentation

---

**Prepared By:** JARVIS (J.A.R.V.I.S.)
**For:** Augustine Jolliffe, AI Security Engineer
**Organization:** Candescent Financial Services
