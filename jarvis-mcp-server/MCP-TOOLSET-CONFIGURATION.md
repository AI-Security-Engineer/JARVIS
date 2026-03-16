# MCP Toolset Configuration Guide

**Purpose**: Configure tool search with defer_loading for external MCP servers
**Target**: Cursor's `~/.cursor/mcp.json` configuration file
**Compliance**: NIST CSF 2.0, JARVIS Framework

## Overview

The `mcp_toolset` configuration allows you to set `defer_loading: true` for tools from external MCP servers, enabling tool search to discover them on-demand instead of loading all tools at startup.

## Configuration Location

**File**: `~/.cursor/mcp.json` (or workspace-specific MCP configuration)

## JARVIS MCP Server Configuration

JARVIS MCP server already includes tool search integration. No additional configuration needed in `mcp.json` for JARVIS tools - they are automatically configured with defer_loading based on taxonomy.

## External MCP Server Configuration

### Example: Atlassian MCP

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "npx",
      "args": ["mcp-remote", "https://mcp.atlassian.com/v1/sse"]
    }
  },
  "tools": [
    {
      "type": "tool_search_tool_bm25_20251119",
      "name": "tool_search_tool_bm25"
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "atlassian",
      "default_config": {
        "defer_loading": true
      },
      "configs": {
        "atlassian_search_confluence": {
          "defer_loading": false
        }
      }
    }
  ]
}
```

### Example: GitHub MCP

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"]
    }
  },
  "tools": [
    {
      "type": "tool_search_tool_bm25_20251119",
      "name": "tool_search_tool_bm25"
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "github",
      "default_config": {
        "defer_loading": true
      },
      "configs": {
        "github_list_repositories": {
          "defer_loading": false
        }
      }
    }
  ]
}
```

### Example: Cursor Docs MCP

```json
{
  "mcpServers": {
    "cursor-docs": {
      "command": "npx",
      "args": ["-y", "tsx", "${JARVIS_ROOT}/cursor-docs-mcp-server/index.ts"]
    }
  },
  "tools": [
    {
      "type": "tool_search_tool_bm25_20251119",
      "name": "tool_search_tool_bm25"
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "cursor-docs",
      "default_config": {
        "defer_loading": true
      }
    }
  ]
}
```

### Example: Browser MCP

```json
{
  "mcpServers": {
    "browser": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-browser-use"]
    }
  },
  "tools": [
    {
      "type": "tool_search_tool_bm25_20251119",
      "name": "tool_search_tool_bm25"
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "browser",
      "default_config": {
        "defer_loading": true
      }
    }
  ]
}
```

### Example: MS Learn Docs MCP

```json
{
  "mcpServers": {
    "ms-learn-docs": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-ms-learn-docs"]
    }
  },
  "tools": [
    {
      "type": "tool_search_tool_bm25_20251119",
      "name": "tool_search_tool_bm25"
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "ms-learn-docs",
      "default_config": {
        "defer_loading": true
      }
    }
  ]
}
```

## Complete Configuration Example

```json
{
  "mcpServers": {
    "jarvis": {
      "command": "npx",
      "args": ["-y", "tsx", "${JARVIS_ROOT}/jarvis-mcp-server/index.ts"],
      "env": {
        "JARVIS_ROOT": "${JARVIS_ROOT}",
        "JARVIS_TOOL_SEARCH_ENABLED": "auto"
      }
    },
    "atlassian": {
      "command": "npx",
      "args": ["mcp-remote", "https://mcp.atlassian.com/v1/sse"]
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"]
    },
    "cursor-docs": {
      "command": "npx",
      "args": ["-y", "tsx", "${JARVIS_ROOT}/cursor-docs-mcp-server/index.ts"]
    },
    "browser": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-browser-use"]
    },
    "ms-learn-docs": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-ms-learn-docs"]
    }
  },
  "tools": [
    {
      "type": "tool_search_tool_bm25_20251119",
      "name": "tool_search_tool_bm25"
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "jarvis",
      "default_config": {
        "defer_loading": true
      },
      "configs": {
        "jarvis_read_file": {
          "defer_loading": false
        },
        "jarvis_write_file": {
          "defer_loading": false
        },
        "jarvis_get_current_time": {
          "defer_loading": false
        },
        "jarvis_list_directory": {
          "defer_loading": false
        },
        "jarvis_web_search": {
          "defer_loading": false
        }
      }
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "atlassian",
      "default_config": {
        "defer_loading": true
      },
      "configs": {
        "atlassian_search_confluence": {
          "defer_loading": false
        }
      }
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "github",
      "default_config": {
        "defer_loading": true
      },
      "configs": {
        "github_list_repositories": {
          "defer_loading": false
        }
      }
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "cursor-docs",
      "default_config": {
        "defer_loading": true
      }
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "browser",
      "default_config": {
        "defer_loading": true
      }
    },
    {
      "type": "mcp_toolset",
      "mcp_server_name": "ms-learn-docs",
      "default_config": {
        "defer_loading": true
      }
    }
  ]
}
```

## Configuration Notes

1. **Tool Search Tool**: Must be included in tools array (never deferred)
2. **Default Config**: Set `defer_loading: true` for most tools
3. **Specific Overrides**: Use `configs` to override for frequently-used tools
4. **JARVIS Tools**: Already configured in server code, but can be overridden in mcp.json
5. **Model Compatibility**: Tool search automatically disabled for unsupported models

## Verification

After configuration:
1. Restart Cursor IDE
2. Check logs for model compatibility detection
3. Verify tool search is enabled (if model supports)
4. Test tool discovery with natural language queries

## Troubleshooting

**Issue**: Tool search not working
- **Check**: Model compatibility (must be Sonnet 4.0+ or Opus 4.0+)
- **Check**: Feature flag (`JARVIS_TOOL_SEARCH_ENABLED`)
- **Check**: Tool search tool in tools array
- **Check**: At least one tool without defer_loading

**Issue**: Tools not discovered
- **Check**: Tool descriptions include relevant keywords
- **Check**: Search query matches tool descriptions
- **Check**: Tool taxonomy includes the tool

**Issue**: Performance degradation
- **Check**: Too many always-loaded tools
- **Check**: Tool descriptions too long
- **Check**: Search query patterns
