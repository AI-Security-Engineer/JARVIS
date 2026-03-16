#!/usr/bin/env bash
# Add missing Slack and QuickBase MCP servers to MCP configuration
# This script adds the server configurations, tokens need to be added manually

set -euo pipefail

MCP_CONFIG="${HOME}/.cursor/mcp.json"
JARVIS_ROOT="${HOME}/Cursor_Projects/JARVIS"

if [[ ! -f "${MCP_CONFIG}" ]]; then
    echo "Error: MCP config not found at ${MCP_CONFIG}"
    exit 1
fi

echo "→ Adding Slack and QuickBase MCP servers to configuration..."

python3 << 'PYTHON_SCRIPT'
import json
import os

mcp_config_path = os.path.expanduser("~/.cursor/mcp.json")
jarvis_root = os.path.expanduser("~/Cursor_Projects/JARVIS")

# Load existing config
with open(mcp_config_path, 'r') as f:
    mcp_config = json.load(f)

if 'mcpServers' not in mcp_config:
    mcp_config['mcpServers'] = {}

# Add Slack MCP server if not present
if 'slack' not in mcp_config['mcpServers']:
    mcp_config['mcpServers']['slack'] = {
        "command": "npx",
        "args": [
            "-y",
            "tsx",
            f"{jarvis_root}/slack-mcp-server/index.ts"
        ],
        "description": "Slack MCP Server - Search messages, send messages, manage canvases",
        "env": {
            "SLACK_BOT_TOKEN": "",
            "SLACK_USER_TOKEN": ""
        }
    }
    print("✓ Added Slack MCP server configuration")
else:
    print("ℹ Slack MCP server already configured")

# Add QuickBase MCP server if not present
if 'quickbase' not in mcp_config['mcpServers']:
    mcp_config['mcpServers']['quickbase'] = {
        "command": "npx",
        "args": [
            "-y",
            "tsx",
            f"{jarvis_root}/quickbase-mcp-server/index.ts"
        ],
        "description": "QuickBase MCP Server - Query, navigate, update QuickBase",
        "env": {
            "QUICKBASE_REALM": "",
            "QUICKBASE_USER_TOKEN": "",
            "QUICKBASE_APP_TOKEN": ""
        }
    }
    print("✓ Added QuickBase MCP server configuration")
else:
    print("ℹ QuickBase MCP server already configured")

# Add Wiz MCP server if not present (cloud security, issues, assets, access)
if 'wiz' not in mcp_config['mcpServers']:
    mcp_config['mcpServers']['wiz'] = {
        "command": "npx",
        "args": ["-y", "wiz-mcp-server"],
        "description": "Wiz MCP Server — Cloud security, issues, attack paths, assets, and access. See Documentation/WIZ-MCP-SETUP.md.",
        "env": {
            "WIZ_CLIENT_ID": "",
            "WIZ_CLIENT_SECRET": "",
            "WIZ_AUTH_URL": "",
            "WIZ_API_URL": "",
            "JARVIS_ROOT": jarvis_root
        }
    }
    print("✓ Added Wiz MCP server configuration")
else:
    print("ℹ Wiz MCP server already configured")

# Save updated config
with open(mcp_config_path, 'w') as f:
    json.dump(mcp_config, f, indent=2)

print("✓ MCP configuration updated")
PYTHON_SCRIPT

echo ""
echo "→ Loading credentials from credentials.env (if available)..."

if [[ -f "${JARVIS_ROOT}/jarvis-credentials/credentials.env" ]]; then
    source "${JARVIS_ROOT}/jarvis-credentials/credentials.env"

    # Update MCP config with credentials from file
    python3 << PYTHON_SCRIPT
import json
import os

mcp_config_path = os.path.expanduser("~/.cursor/mcp.json")
credentials = {
    "SLACK_BOT_TOKEN": os.environ.get("SLACK_BOT_TOKEN", "").strip('"').strip("'"),
    "SLACK_USER_TOKEN": os.environ.get("SLACK_USER_TOKEN", "").strip('"').strip("'"),
    "QUICKBASE_REALM": os.environ.get("QUICKBASE_REALM", "").strip('"').strip("'"),
    "QUICKBASE_USER_TOKEN": os.environ.get("QUICKBASE_USER_TOKEN", "").strip('"').strip("'"),
    "QUICKBASE_APP_TOKEN": os.environ.get("QUICKBASE_APP_TOKEN", "").strip('"').strip("'"),
    "WIZ_CLIENT_ID": os.environ.get("WIZ_CLIENT_ID", "").strip('"').strip("'"),
    "WIZ_CLIENT_SECRET": os.environ.get("WIZ_CLIENT_SECRET", "").strip('"').strip("'"),
    "WIZ_AUTH_URL": os.environ.get("WIZ_AUTH_URL", "").strip('"').strip("'"),
    "WIZ_API_URL": os.environ.get("WIZ_API_URL", "").strip('"').strip("'"),
}

with open(mcp_config_path, 'r') as f:
    mcp_config = json.load(f)

updated = False
if 'slack' in mcp_config.get('mcpServers', {}):
    if credentials.get('SLACK_BOT_TOKEN'):
        mcp_config['mcpServers']['slack']['env']['SLACK_BOT_TOKEN'] = credentials['SLACK_BOT_TOKEN']
        updated = True
    if credentials.get('SLACK_USER_TOKEN'):
        mcp_config['mcpServers']['slack']['env']['SLACK_USER_TOKEN'] = credentials['SLACK_USER_TOKEN']
        updated = True

# Jarvis_MCP has QuickBase tools (jarvis_quickbase_*); push to Jarvis_MCP.env when present
for server_key in ['Jarvis_MCP', 'jarvis', 'quickbase']:
    if server_key not in mcp_config.get('mcpServers', {}):
        continue
    s = mcp_config['mcpServers'][server_key]
    if 'env' not in s:
        s['env'] = {}
    if credentials.get('QUICKBASE_REALM'):
        s['env']['QUICKBASE_REALM'] = credentials['QUICKBASE_REALM']
        updated = True
    if credentials.get('QUICKBASE_USER_TOKEN'):
        s['env']['QUICKBASE_USER_TOKEN'] = credentials['QUICKBASE_USER_TOKEN']
        updated = True
    if credentials.get('QUICKBASE_APP_TOKEN'):
        s['env']['QUICKBASE_APP_TOKEN'] = credentials['QUICKBASE_APP_TOKEN']
        updated = True

# Wiz MCP: push WIZ_* from credentials.env when wiz server present
if 'wiz' in mcp_config.get('mcpServers', {}):
    s = mcp_config['mcpServers']['wiz']
    if 'env' not in s:
        s['env'] = {}
    for key in ('WIZ_CLIENT_ID', 'WIZ_CLIENT_SECRET', 'WIZ_AUTH_URL', 'WIZ_API_URL'):
        if credentials.get(key):
            s['env'][key] = credentials[key]
            updated = True

if updated:
    with open(mcp_config_path, 'w') as f:
        json.dump(mcp_config, f, indent=2)
    print("✓ Updated MCP config with credentials from credentials.env")
else:
    print("⚠ No credentials found in credentials.env (tokens may be empty)")
PYTHON_SCRIPT
else
    echo "⚠ credentials.env not found"
fi

echo ""
echo "============================================"
echo "✅ Configuration updated!"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. If tokens are empty, edit ~/.cursor/mcp.json and add your tokens:"
echo "     - SLACK_BOT_TOKEN"
echo "     - SLACK_USER_TOKEN"
echo "     - QUICKBASE_REALM"
echo "     - QUICKBASE_USER_TOKEN"
echo ""
echo "  2. Or update ~/Cursor_Projects/JARVIS/jarvis-credentials/credentials.env"
echo "     and run this script again"
echo ""
echo "  3. Restart Cursor IDE to load the updated configuration"
