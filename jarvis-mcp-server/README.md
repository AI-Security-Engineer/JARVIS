# Jarvis_MCP Server

**J.A.R.V.I.S. (Jolliffe's Autonomous Resource for Vigilant Information Security)**
**Version:** 1.1.0
**Status:** Production Ready

---

## Overview

The Jarvis_MCP Server exposes JARVIS capabilities as Model Context Protocol (MCP) tools, enabling intelligent project management, documentation, file operations, web search, and Cursor integration through a standardized MCP interface.

## Features

### Core Capabilities

1. **Web Search** - Search the web for information and research
2. **Documentation Writing** - Create and update markdown documentation with automatic date insertion
3. **File Operations** - Read, write, and modify files in the JARVIS workspace
4. **Time Awareness** - Get current date/time using JARVIS time utility
5. **Project Management** - Create new JARVIS projects using templates
6. **Risk Register** - Update and manage the JARVIS risk register
7. **Directory Listing** - Explore JARVIS workspace structure
8. **Cursor Integration** - Access Cursor documentation and settings (via MCP client routing)

## Installation

### Prerequisites

- Node.js 18+ and npm
- TypeScript and tsx
- Python 3 (for time utility)
- Access to JARVIS workspace

### Setup

1. **Install dependencies:**
```bash
cd jarvis-mcp-server
npm install
```

2. **Configure MCP server in Cursor:**

   Add to `~/.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "Jarvis_MCP": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/jarvis-mcp-server/index.ts"
      ],
      "description": "Jarvis_MCP Server - Intelligent Project Manager AI Agent",
      "env": {
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS"
      }
    }
  }
}
```

3. **Restart Cursor** to load the MCP server

## Node.js Compatibility

Jarvis_MCP includes polyfills for Node.js 18.x compatibility. The server automatically provides:

- `File` global polyfill (required by undici/axios)
- `FormData` polyfill if needed

These polyfills ensure the server runs correctly on Node.js 18.x without requiring Node.js 20+.

## Available Tools

### `jarvis_web_search`
Search the web for information.

**Parameters:**
- `query` (required): Search query string

**Example:**
```json
{
  "query": "NIST CSF 2.0 compliance requirements"
}
```

### `jarvis_write_documentation`
Write or update markdown documentation files with automatic date insertion.

**Parameters:**
- `file_path` (required): Path to documentation file
- `content` (required): Markdown content
- `append` (optional): Append to existing file (default: false)

**Example:**
```json
{
  "file_path": "Projects/MyProject/documentation.md",
  "content": "# Project Documentation\n\nThis is the project documentation.",
  "append": false
}
```

### `jarvis_read_file`
Read a file from the JARVIS workspace.

**Parameters:**
- `file_path` (required): Path to file

**Example:**
```json
{
  "file_path": "RiskRegister/risk-register.md"
}
```

### `jarvis_write_file`
Write or update any file in the JARVIS workspace.

**Parameters:**
- `file_path` (required): Path to file
- `content` (required): File content
- `append` (optional): Append to existing file (default: false)

**Note:** Protected files require approval workflow (see JARVIS .cursorrules)

### `jarvis_get_current_time`
Get current date and time using JARVIS time awareness utility.

**Returns:** ISO date, readable format, timezone, and timestamp

### `jarvis_list_directory`
List files and directories in a path.

**Parameters:**
- `directory_path` (optional): Directory path (default: JARVIS root)

**Example:**
```json
{
  "directory_path": "Projects"
}
```

### `jarvis_create_project`
Create a new JARVIS project using the project template.

**Parameters:**
- `project_name` (required): Name of the project
- `domain` (required): Project domain (security, data-governance, development, research)
- `description` (required): Project description

**Example:**
```json
{
  "project_name": "MyNewProject",
  "domain": "security",
  "description": "A new security project"
}
```

### `jarvis_update_risk_register`
Update the JARVIS risk register with a new risk entry.

**Parameters:**
- `risk_description` (required): Description of the risk
- `severity` (required): CRITICAL, HIGH, MEDIUM, or LOW
- `category` (required): Risk category
- `mitigation` (optional): Mitigation strategy

**Example:**
```json
{
  "risk_description": "Potential security vulnerability in API",
  "severity": "HIGH",
  "category": "Security",
  "mitigation": "Implement input validation and rate limiting"
}
```

### `jarvis_search_cursor_docs`
Search Cursor documentation (requires cursor-docs-mcp-server or direct tool access).

**Parameters:**
- `query` (required): Search query
- `max_results` (optional): Maximum results (default: 10)

### `jarvis_get_cursor_settings`
Get current Cursor settings (requires Cursor MCP server or direct tool access).

## Protected Files

The following files are protected and require approval workflow before modification:

- `.cursorrules` (any location)
- `project-config.yaml`
- `synchronizations/*.yaml`
- `Integrations/synchronization-engine/*`
- `Automation/*.py`
- `Shared-Outputs/multi-agent-prd.md`
- `Shared-Outputs/qa-validation-framework.md`
- `Shared-Outputs/jarvis-identity-update.md`
- `RiskRegister/risk-register.md`

See JARVIS `.cursorrules` for the approval workflow.

## Resources

The server provides the following resources:

- `jarvis://risk-register` - Current JARVIS risk register
- `jarvis://time` - Current date/time from JARVIS time utility

## Environment Variables

- `JARVIS_ROOT`: Root directory of JARVIS workspace (defaults to parent directory)

## Testing

Test the MCP server using the MCP Inspector:

```bash
npm test
```

Or manually:

```bash
npx @modelcontextprotocol/inspector tsx index.ts
```

## Integration with Cursor MCP Servers

The Jarvis_MCP server is designed to work alongside Cursor's MCP servers. To access Cursor documentation and settings:

1. **Configure cursor-docs-mcp-server** in `~/.cursor/mcp.json`
2. **Use Cursor's built-in tools** directly (cursor_docs_search, cursor_settings_analyze, etc.)
3. **The MCP client** will route requests to the appropriate server

The `jarvis_search_cursor_docs` and `jarvis_get_cursor_settings` tools provide a unified interface, but the actual implementation should route to Cursor's MCP servers or use Cursor's built-in tools.

## Architecture

```
┌─────────────────┐
│   Cursor IDE    │
└────────┬────────┘
         │
         │ MCP Protocol
         │
┌────────▼─────────────────┐
│   Jarvis_MCP Server      │
│  - Web Search            │
│  - Documentation         │
│  - File Operations       │
│  - Project Management    │
│  - Risk Register         │
│  - Time Awareness        │
└──────────────────────────┘
         │
         │ File System
         │
┌────────▼─────────────────┐
│   JARVIS Workspace       │
│  - Projects/             │
│  - RiskRegister/         │
│  - Shared-Outputs/       │
│  - Automation/           │
└──────────────────────────┘
```

## Compliance & Security

- Follows JARVIS protected file rules
- Respects approval workflows
- Maintains audit trails through risk register
- Time-aware operations using JARVIS time utility

## Changelog

### v1.1.0 (2025-12-04)
- **Renamed:** Package renamed from `jarvis-mcp-server` to `Jarvis_MCP`
- **Fixed:** Node.js 18.x compatibility issue with `File` global (undici dependency)
- **Added:** Polyfills for `File` and `FormData` globals
- **Updated:** All documentation to reflect new package name
- **Improved:** Dependency versions for better stability

### v1.0.0
- Initial release with core JARVIS MCP capabilities

## Support

For issues or questions:
- Review JARVIS `.cursorrules` for operational guidelines
- Check `Shared-Outputs/jarvis-identity-update.md` for JARVIS identity
- See `Shared-Outputs/multi-agent-prd.md` for multi-agent methodology

## License

MIT

---

**Prepared By:** JARVIS (J.A.R.V.I.S.)
**For:** Augustine Jolliffe, AI Security Engineer
**Organization:** Candescent Financial Services
