#!/usr/bin/env bash
# ============================================================================
# Create ThinkBlack MCP Configuration File
# Purpose:
#   Creates a path-adjusted mcp.json for ThinkBlack
#   Can be manually transferred if SSH automation fails
#
# Created: 2025-01-05
# ============================================================================

set -euo pipefail

LOCAL_MCP_CONFIG="${HOME}/.cursor/mcp.json"
OUTPUT_DIR="${HOME}/Cursor_Projects/JARVIS/Shared-Outputs/packages"
OUTPUT_FILE="${OUTPUT_DIR}/mcp.json.thinkblack"

# Create output directory
mkdir -p "${OUTPUT_DIR}"

if [[ ! -f "${LOCAL_MCP_CONFIG}" ]]; then
  echo "❌ Error: ${LOCAL_MCP_CONFIG} not found"
  exit 1
fi

echo "Creating ThinkBlack MCP configuration..."
echo "Source: ${LOCAL_MCP_CONFIG}"
echo "Output: ${OUTPUT_FILE}"
echo ""

# Copy and adjust paths
sed "s|${HOME}|/home/abcinc|g" "${LOCAL_MCP_CONFIG}" > "${OUTPUT_FILE}"

echo "✅ Configuration file created: ${OUTPUT_FILE}"
echo ""
echo "To transfer manually:"
echo "  scp ${OUTPUT_FILE} abcinc@192.168.1.251:~/.cursor/mcp.json"
echo "  # or via NetBird:"
echo "  scp ${OUTPUT_FILE} abcinc@100.127.57.9:~/.cursor/mcp.json"
echo ""
echo "On ThinkBlack, after transfer:"
echo "  1. Restart Cursor IDE to load the new configuration"
echo "  2. Verify JARVIS MCP servers are working"
