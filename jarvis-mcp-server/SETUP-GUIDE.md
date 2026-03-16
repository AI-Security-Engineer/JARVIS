# Jarvis_MCP Server Setup Guide

**Date:** 2025-12-04
**Version:** 1.1.0
**Quick Start Guide**

---

## Quick Setup (5 minutes)

### Step 1: Install Dependencies

```bash
cd /home/augustine/Cursor_Projects/JARVIS/jarvis-mcp-server
npm install
```

### Step 2: Configure Cursor

Edit `~/.cursor/mcp.json` (create if it doesn't exist):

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

**Note:** If you already have other MCP servers configured, add `"Jarvis_MCP"` to the existing `mcpServers` object.

### Step 3: Restart Cursor

1. Close Cursor completely
2. Reopen Cursor
3. Go to Settings > Tools & MCP
4. Verify "Jarvis_MCP" appears in "Installed MCP Servers"

### Step 4: Test

In Cursor chat, try:
```
Use jarvis_get_current_time to get the current date
```

You should see the current date/time returned.

---

## What Jarvis_MCP Server Provides

### Available Tools

1. **jarvis_web_search** - Search the web
2. **jarvis_write_documentation** - Write markdown docs with auto-dating
3. **jarvis_read_file** - Read files from JARVIS workspace
4. **jarvis_write_file** - Write files (with protection checks)
5. **jarvis_get_current_time** - Get current date/time
6. **jarvis_list_directory** - List directory contents
7. **jarvis_create_project** - Create new JARVIS project
8. **jarvis_update_risk_register** - Add risks to risk register
9. **jarvis_search_cursor_docs** - Search Cursor documentation
10. **jarvis_get_cursor_settings** - Get Cursor settings

### Example Usage

**Create a new project:**
```
Use jarvis_create_project with project_name="TestProject", domain="development", description="A test project"
```

**Write documentation:**
```
Use jarvis_write_documentation to create a file at "Projects/TestProject/README.md" with content "# Test Project\n\nThis is a test."
```

**Get current time:**
```
Use jarvis_get_current_time
```

**List projects:**
```
Use jarvis_list_directory with directory_path="Projects"
```

---

## Troubleshooting

### Server Not Appearing

1. Check `~/.cursor/mcp.json` syntax (valid JSON)
2. Verify file path in `args` is correct
3. Ensure `npm install` completed successfully
4. Check Cursor console for errors (Help > Toggle Developer Tools)

### Tools Not Working

1. Verify JARVIS_ROOT environment variable is set correctly
2. Check file permissions on JARVIS workspace
3. Ensure Python 3 is available for time utility

### Protected File Errors

If you get "protected file" errors:
- This is expected behavior
- Follow JARVIS approval workflow (see `.cursorrules`)
- Create a change proposal document first

### Node.js Version Issues

Jarvis_MCP is compatible with Node.js 18.x and later. If you encounter `File is not defined` errors:
- The polyfills should handle this automatically
- If issues persist, upgrade to Node.js 20+ or ensure polyfills.ts is imported first

---

## Integration with Other MCP Servers

The Jarvis_MCP server works alongside other MCP servers. To use Cursor documentation:

1. **Option 1:** Use Cursor's built-in tools directly:
   - `cursor_docs_search` (available in Cursor environment)
   - `cursor_settings_analyze` (available in Cursor environment)

2. **Option 2:** Configure cursor-docs-mcp-server separately in `~/.cursor/mcp.json`

The `jarvis_search_cursor_docs` tool provides a unified interface, but routes to Cursor's tools or MCP server.

---

## Parallel Agents Support

JARVIS is configured to work with Cursor's **Parallel Agents** feature, which allows running multiple agents simultaneously in isolated Git worktrees.

### Quick Start with Parallel Agents

1. **Single Agent in Worktree**: Select "Run in worktree" from the agent dropdown
2. **Best-of-N**: Select multiple models for the same prompt to compare results
3. **Multiple Parallel Agents**: Create multiple agents using `jarvis_create_agent` and run them in parallel

### Configuration

JARVIS automatically configures worktrees via `.cursor/worktrees.json`. When a worktree is created:
- Python and Node.js dependencies are installed automatically
- Environment files (`.env`) are copied
- JARVIS directory structure is created

**For detailed parallel agents documentation, see:** `.cursor/PARALLEL-AGENTS-GUIDE.md`

---

## Next Steps

1. **Test basic tools** - Try `jarvis_get_current_time` and `jarvis_list_directory`
2. **Create a test project** - Use `jarvis_create_project`
3. **Write documentation** - Use `jarvis_write_documentation`
4. **Explore workspace** - Use `jarvis_list_directory` to explore
5. **Try parallel agents** - Run multiple agents simultaneously using worktrees

---

**For detailed documentation, see README.md**
**For implementation details, see IMPLEMENTATION.md**
**For parallel agents guide, see .cursor/PARALLEL-AGENTS-GUIDE.md**
