# PAI MCP Server

Standalone Personal AI Infrastructure (PAI) MCP Server that works both in Cursor IDE and independently on-prem.

## Features

- **Dual Mode Operation**: Works in Cursor IDE (via MCP) and standalone on-prem
- **Multi-Host AI Routing**: Routes queries to Cursor, local AI, or NetBird mesh hosts
- **Context Management**: Manage PAI context files
- **Agent Routing**: Load and manage PAI agents
- **Skill Execution**: Execute PAI skills
- **Health Monitoring**: Automatic health checks for all AI hosts

## Installation

```bash
cd pai-mcp-server
npm install
```

## Usage

### In Cursor IDE

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "PAI": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/path/to/JARVIS/pai-mcp-server/index.ts"
      ],
      "env": {
        "JARVIS_ROOT": "/path/to/JARVIS"
      }
    }
  }
}
```

### Standalone (On-Prem)

Run directly:

```bash
npm start
```

Or use with MCP client:

```bash
npx @modelcontextprotocol/inspector tsx index.ts
```

## Configuration

Configure AI hosts in `Integrations/PAI/ai-hosts.yaml`:

- **Cursor**: Automatically detected when in Cursor IDE
- **Local AI**: Configured hosts (e.g., `10.20.30.12:8001`)
- **NetBird Hosts**: Static or dynamically discovered NetBird mesh hosts

## Tools

- `pai_manage_context`: Manage context files
- `pai_agent_router`: Manage agents
- `pai_run_skill`: Execute skills
- `pai_query_ai`: Query AI with routing
- `pai_list_hosts`: List available AI hosts

## Network Requirements

- **Standalone Mode**: Must be on same network as AI hosts or connected via NetBird mesh
- **NetBird**: Supports static host configuration and dynamic discovery (future)

## License

MIT
