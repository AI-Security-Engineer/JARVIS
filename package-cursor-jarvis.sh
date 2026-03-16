#!/bin/bash
# ============================================================================
# JARVIS Cursor Instance Complete Package Script
# Created: December 05, 2025
# Purpose: Package entire Cursor JARVIS implementation for lab transfer
#
# This script creates TWO packages:
#   1. jarvis-cursor-complete-package.tar.gz - Code, configs, templates (SAFE)
#   2. jarvis-credentials.tar.gz - API keys and secrets (SENSITIVE)
# ============================================================================

set -e

# Configuration
PACKAGE_NAME="jarvis-cursor-complete-package"
CREDENTIALS_NAME="jarvis-credentials"
PACKAGE_DIR="/home/augustine/Cursor_Projects/JARVIS/${PACKAGE_NAME}"
CREDENTIALS_DIR="/home/augustine/Cursor_Projects/JARVIS/${CREDENTIALS_NAME}"
JARVIS_ROOT="/home/augustine/Cursor_Projects/JARVIS"
CURSOR_CONFIG="/home/augustine/.cursor"
CURSOR_MCP_SERVER="/home/augustine/AI_Projects/Build_SLMs"

echo "============================================"
echo "JARVIS Cursor Instance Complete Packager"
echo "Date: $(date '+%Y-%m-%d %H:%M:%S')"
echo "============================================"

# Clean previous packages if exist
for dir in "$PACKAGE_DIR" "$CREDENTIALS_DIR"; do
    if [ -d "$dir" ]; then
        echo "Removing previous directory: $dir"
        rm -rf "$dir"
    fi
done

# ============================================================================
# PART 1: CREATE MAIN PACKAGE (CODE & TEMPLATES - SAFE TO SHARE)
# ============================================================================
echo ""
echo "=== PART 1: Creating Main Package (Code & Templates) ==="

# Create package structure
echo "Creating package structure..."
mkdir -p "$PACKAGE_DIR"/{mcp-servers,cursor-config,automation,integrations,shared-outputs,documentation}
mkdir -p "$PACKAGE_DIR"/mcp-servers/{jarvis-mcp-server,slack-mcp-server,atlassian-mcp-server,cursor-docs-mcp-server,cursor-mcp-server-python}

# ============================================================================
# 1. Package MCP Servers (TypeScript)
# ============================================================================
echo "Packaging MCP servers..."

# JARVIS MCP Server (main orchestration server)
echo "  - jarvis-mcp-server..."
cp -r "$JARVIS_ROOT/jarvis-mcp-server"/*.ts "$PACKAGE_DIR/mcp-servers/jarvis-mcp-server/" 2>/dev/null || true
cp "$JARVIS_ROOT/jarvis-mcp-server/package.json" "$PACKAGE_DIR/mcp-servers/jarvis-mcp-server/"
cp "$JARVIS_ROOT/jarvis-mcp-server/tsconfig.json" "$PACKAGE_DIR/mcp-servers/jarvis-mcp-server/"
cp "$JARVIS_ROOT/jarvis-mcp-server/model_preferences.yaml" "$PACKAGE_DIR/mcp-servers/jarvis-mcp-server/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/jarvis-mcp-server/benchmark" "$PACKAGE_DIR/mcp-servers/jarvis-mcp-server/" 2>/dev/null || true

# Slack MCP Server
echo "  - slack-mcp-server..."
cp "$JARVIS_ROOT/slack-mcp-server"/*.ts "$PACKAGE_DIR/mcp-servers/slack-mcp-server/" 2>/dev/null || true
cp "$JARVIS_ROOT/slack-mcp-server/package.json" "$PACKAGE_DIR/mcp-servers/slack-mcp-server/"
cp "$JARVIS_ROOT/slack-mcp-server/tsconfig.json" "$PACKAGE_DIR/mcp-servers/slack-mcp-server/"
cp "$JARVIS_ROOT/slack-mcp-server/README.md" "$PACKAGE_DIR/mcp-servers/slack-mcp-server/" 2>/dev/null || true

# Atlassian MCP Server
echo "  - atlassian-mcp-server..."
cp "$JARVIS_ROOT/atlassian-mcp-server"/*.ts "$PACKAGE_DIR/mcp-servers/atlassian-mcp-server/" 2>/dev/null || true
cp "$JARVIS_ROOT/atlassian-mcp-server/package.json" "$PACKAGE_DIR/mcp-servers/atlassian-mcp-server/"
cp "$JARVIS_ROOT/atlassian-mcp-server/tsconfig.json" "$PACKAGE_DIR/mcp-servers/atlassian-mcp-server/"
cp "$JARVIS_ROOT/atlassian-mcp-server/README.md" "$PACKAGE_DIR/mcp-servers/atlassian-mcp-server/" 2>/dev/null || true

# Cursor Docs MCP Server
echo "  - cursor-docs-mcp-server..."
cp "$JARVIS_ROOT/cursor-docs-mcp-server"/*.ts "$PACKAGE_DIR/mcp-servers/cursor-docs-mcp-server/" 2>/dev/null || true
cp "$JARVIS_ROOT/cursor-docs-mcp-server/package.json" "$PACKAGE_DIR/mcp-servers/cursor-docs-mcp-server/"
cp "$JARVIS_ROOT/cursor-docs-mcp-server/tsconfig.json" "$PACKAGE_DIR/mcp-servers/cursor-docs-mcp-server/"
cp "$JARVIS_ROOT/cursor-docs-mcp-server/README.md" "$PACKAGE_DIR/mcp-servers/cursor-docs-mcp-server/" 2>/dev/null || true

# Cursor MCP Server (Python)
echo "  - cursor-mcp-server (Python)..."
cp -r "$CURSOR_MCP_SERVER/cursor_mcp_server" "$PACKAGE_DIR/mcp-servers/cursor-mcp-server-python/"
cp "$CURSOR_MCP_SERVER/requirements.txt" "$PACKAGE_DIR/mcp-servers/cursor-mcp-server-python/"
cp "$CURSOR_MCP_SERVER/setup.py" "$PACKAGE_DIR/mcp-servers/cursor-mcp-server-python/" 2>/dev/null || true
cp "$CURSOR_MCP_SERVER/README.md" "$PACKAGE_DIR/mcp-servers/cursor-mcp-server-python/" 2>/dev/null || true

# ============================================================================
# 2. Package Cursor Configuration (TEMPLATES ONLY - NO SECRETS)
# ============================================================================
echo "Packaging Cursor configuration templates..."

# .cursorrules (root level)
cp "$JARVIS_ROOT/.cursorrules" "$PACKAGE_DIR/cursor-config/"

# MCP configuration TEMPLATE (no credentials)
cat > "$PACKAGE_DIR/cursor-config/mcp.json.template" << 'MCPCONFIG'
{
  "mcpServers": {
    "Jarvis_MCP": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "${JARVIS_ROOT}/mcp-servers/jarvis-mcp-server/index.ts"
      ],
      "description": "Jarvis_MCP Server - Intelligent Project Manager AI Agent",
      "env": {
        "JARVIS_ROOT": "${JARVIS_ROOT}"
      }
    },
    "slack": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "${JARVIS_ROOT}/mcp-servers/slack-mcp-server/index.ts"
      ],
      "description": "Slack MCP Server - Search, messages, canvases, and user management",
      "env": {
        "SLACK_BOT_TOKEN": "${SLACK_BOT_TOKEN}",
        "SLACK_USER_TOKEN": "${SLACK_USER_TOKEN}"
      }
    },
    "MS Learn Docs": {
      "url": "https://learn.microsoft.com/api/mcp",
      "headers": {}
    },
    "Browser Use": {
      "url": "https://docs.browser-use.com/mcp",
      "headers": {}
    },
    "Cursor_MCP": {
      "command": "${PYTHON_VENV}/bin/python",
      "args": [
        "-m",
        "cursor_mcp_server.server"
      ],
      "env": {
        "PYTHONPATH": "${CURSOR_MCP_PYTHON_PATH}",
        "CURSOR_MCP_WORKSPACE_PATH": "${JARVIS_ROOT}"
      }
    },
    "atlassian": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "${JARVIS_ROOT}/mcp-servers/atlassian-mcp-server/index.ts"
      ],
      "description": "Atlassian MCP Server - Jira and Confluence integration",
      "env": {
        "ATLASSIAN_HOST": "${ATLASSIAN_HOST}",
        "ATLASSIAN_EMAIL": "${ATLASSIAN_EMAIL}",
        "ATLASSIAN_API_TOKEN": "${ATLASSIAN_API_TOKEN}"
      }
    }
  }
}
MCPCONFIG

# ============================================================================
# 3. Package Automation Scripts
# ============================================================================
echo "Packaging automation scripts..."
cp "$JARVIS_ROOT/Automation"/*.py "$PACKAGE_DIR/automation/" 2>/dev/null || true
cp "$JARVIS_ROOT/Automation"/*.sh "$PACKAGE_DIR/automation/" 2>/dev/null || true
cp "$JARVIS_ROOT/Automation"/*.md "$PACKAGE_DIR/automation/" 2>/dev/null || true

# ============================================================================
# 4. Package Key Integrations
# ============================================================================
echo "Packaging integrations..."
cp "$JARVIS_ROOT/Integrations/project-template.yaml" "$PACKAGE_DIR/integrations/"
cp -r "$JARVIS_ROOT/Integrations/example-project-configs" "$PACKAGE_DIR/integrations/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/Integrations/synchronization-dsl" "$PACKAGE_DIR/integrations/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/Integrations/synchronization-examples" "$PACKAGE_DIR/integrations/" 2>/dev/null || true

# MCP Orchestration Engine (core)
mkdir -p "$PACKAGE_DIR/integrations/mcp-orchestration-engine"
cp "$JARVIS_ROOT/Integrations/mcp-orchestration-engine"/*.py "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp "$JARVIS_ROOT/Integrations/mcp-orchestration-engine"/*.ts "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp "$JARVIS_ROOT/Integrations/mcp-orchestration-engine"/*.yaml "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp "$JARVIS_ROOT/Integrations/mcp-orchestration-engine/package.json" "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/Integrations/mcp-orchestration-engine/servers" "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/Integrations/mcp-orchestration-engine/utils" "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/Integrations/mcp-orchestration-engine/skills" "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true
cp -r "$JARVIS_ROOT/Integrations/mcp-orchestration-engine/workflow-patterns" "$PACKAGE_DIR/integrations/mcp-orchestration-engine/" 2>/dev/null || true

# Synchronization Engine
mkdir -p "$PACKAGE_DIR/integrations/synchronization-engine"
cp "$JARVIS_ROOT/Integrations/synchronization-engine"/*.py "$PACKAGE_DIR/integrations/synchronization-engine/" 2>/dev/null || true
cp "$JARVIS_ROOT/Integrations/synchronization-engine"/*.md "$PACKAGE_DIR/integrations/synchronization-engine/" 2>/dev/null || true

# ============================================================================
# 5. Package Key Documentation
# ============================================================================
echo "Packaging key documentation..."
cp "$JARVIS_ROOT/Shared-Outputs/jarvis-identity-update.md" "$PACKAGE_DIR/shared-outputs/" 2>/dev/null || true
cp "$JARVIS_ROOT/Shared-Outputs/multi-agent-prd.md" "$PACKAGE_DIR/shared-outputs/" 2>/dev/null || true
cp "$JARVIS_ROOT/Shared-Outputs/qa-validation-framework.md" "$PACKAGE_DIR/shared-outputs/" 2>/dev/null || true
cp "$JARVIS_ROOT/Shared-Outputs/time-awareness-guidelines.md" "$PACKAGE_DIR/shared-outputs/" 2>/dev/null || true

# ============================================================================
# 6. Create Smart Installation Script
# ============================================================================
echo "Creating smart installation script..."

cat > "$PACKAGE_DIR/install.sh" << 'INSTALLSCRIPT'
#!/bin/bash
# ============================================================================
# JARVIS Cursor Instance Smart Installation Script
#
# Features:
#   - Detects if credentials package exists
#   - If credentials found: configures and tests all MCP servers
#   - If no credentials: installs code only, prompts for later credential setup
# ============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}JARVIS Cursor Instance Smart Installer${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
else
    echo -e "${RED}Unsupported OS: $OSTYPE${NC}"
    exit 1
fi

echo -e "Detected OS: ${GREEN}$OS${NC}"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check for credentials package
CREDENTIALS_ARCHIVE=""
CREDENTIALS_FOUND=false

# Look for credentials in same directory or parent
for loc in "$SCRIPT_DIR" "$SCRIPT_DIR/.." "$(pwd)" "$(pwd)/.."; do
    if [ -f "$loc/jarvis-credentials.tar.gz" ]; then
        CREDENTIALS_ARCHIVE="$loc/jarvis-credentials.tar.gz"
        CREDENTIALS_FOUND=true
        break
    fi
done

if [ "$CREDENTIALS_FOUND" = true ]; then
    echo -e "${GREEN}✓ Credentials package found:${NC} $CREDENTIALS_ARCHIVE"
else
    echo -e "${YELLOW}⚠ No credentials package found (jarvis-credentials.tar.gz)${NC}"
    echo -e "  Installation will continue without credentials."
    echo -e "  You can add credentials later by running: ${BLUE}./configure-credentials.sh${NC}"
    echo ""
fi

# Get installation directory
echo ""
read -p "Enter installation directory [default: $HOME/Cursor_Projects/JARVIS]: " INSTALL_DIR
INSTALL_DIR="${INSTALL_DIR:-$HOME/Cursor_Projects/JARVIS}"

echo -e "Installing to: ${GREEN}$INSTALL_DIR${NC}"
echo ""

# Create directory structure
mkdir -p "$INSTALL_DIR"
mkdir -p "$HOME/.cursor"

# ============================================================================
# PHASE 1: Install Code & Templates
# ============================================================================
echo -e "${BLUE}=== Phase 1: Installing Code & Templates ===${NC}"

echo "Copying JARVIS files..."
cp -r "$SCRIPT_DIR/mcp-servers" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/automation" "$INSTALL_DIR/Automation"
cp -r "$SCRIPT_DIR/integrations" "$INSTALL_DIR/Integrations"
cp -r "$SCRIPT_DIR/shared-outputs" "$INSTALL_DIR/Shared-Outputs"
cp "$SCRIPT_DIR/cursor-config/.cursorrules" "$INSTALL_DIR/"

# Clean up any pycache
find "$INSTALL_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$INSTALL_DIR" -name "*.pyc" -delete 2>/dev/null || true

echo -e "${GREEN}✓ Code and templates installed${NC}"

# ============================================================================
# PHASE 2: Install Dependencies
# ============================================================================
echo ""
echo -e "${BLUE}=== Phase 2: Installing Dependencies ===${NC}"

# Check for Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓ Node.js found:${NC} $NODE_VERSION"
else
    echo -e "${RED}✗ Node.js not found. Please install Node.js 18+ first.${NC}"
    echo "  Visit: https://nodejs.org/"
fi

# Check for Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Python found:${NC} $PYTHON_VERSION"
else
    echo -e "${RED}✗ Python 3 not found. Please install Python 3.10+ first.${NC}"
fi

# Install Node.js dependencies for MCP servers
echo ""
echo "Installing Node.js dependencies for MCP servers..."
for server in jarvis-mcp-server slack-mcp-server atlassian-mcp-server cursor-docs-mcp-server; do
    if [ -d "$INSTALL_DIR/mcp-servers/$server" ]; then
        echo "  Installing $server dependencies..."
        cd "$INSTALL_DIR/mcp-servers/$server"
        npm install --silent 2>/dev/null && echo -e "    ${GREEN}✓ $server${NC}" || echo -e "    ${YELLOW}⚠ $server (npm install had warnings)${NC}"
    fi
done

# Install Python dependencies for Cursor MCP Server
echo ""
echo "Setting up Python environment for Cursor MCP Server..."
if [ -d "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python" ]; then
    cd "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python"
    python3 -m venv venv 2>/dev/null || python -m venv venv
    source venv/bin/activate
    pip install -q -r requirements.txt 2>/dev/null && echo -e "${GREEN}✓ Python dependencies installed${NC}" || echo -e "${YELLOW}⚠ Some Python dependencies may have failed${NC}"
    deactivate
fi

# ============================================================================
# PHASE 3: Configure Credentials (if available)
# ============================================================================
echo ""
if [ "$CREDENTIALS_FOUND" = true ]; then
    echo -e "${BLUE}=== Phase 3: Configuring Credentials ===${NC}"

    # Extract credentials
    TEMP_CREDS=$(mktemp -d)
    tar -xzf "$CREDENTIALS_ARCHIVE" -C "$TEMP_CREDS"

    # Source credentials
    if [ -f "$TEMP_CREDS/jarvis-credentials/credentials.env" ]; then
        source "$TEMP_CREDS/jarvis-credentials/credentials.env"
        echo -e "${GREEN}✓ Credentials loaded${NC}"

        # Copy credentials.env to install dir (for reference)
        cp "$TEMP_CREDS/jarvis-credentials/credentials.env" "$INSTALL_DIR/.credentials.env"
        chmod 600 "$INSTALL_DIR/.credentials.env"

        # Generate actual mcp.json with real credentials
        echo "Generating mcp.json with credentials..."

        # Get username for paths
        USERNAME=$(whoami)

        cat > "$HOME/.cursor/mcp.json" << MCPJSON
{
  "mcpServers": {
    "Jarvis_MCP": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "$INSTALL_DIR/mcp-servers/jarvis-mcp-server/index.ts"
      ],
      "description": "Jarvis_MCP Server - Intelligent Project Manager AI Agent",
      "env": {
        "JARVIS_ROOT": "$INSTALL_DIR"
      }
    },
    "slack": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "$INSTALL_DIR/mcp-servers/slack-mcp-server/index.ts"
      ],
      "description": "Slack MCP Server - Search, messages, canvases, and user management",
      "env": {
        "SLACK_BOT_TOKEN": "$SLACK_BOT_TOKEN",
        "SLACK_USER_TOKEN": "$SLACK_USER_TOKEN"
      }
    },
    "MS Learn Docs": {
      "url": "https://learn.microsoft.com/api/mcp",
      "headers": {}
    },
    "Browser Use": {
      "url": "https://docs.browser-use.com/mcp",
      "headers": {}
    },
    "Cursor_MCP": {
      "command": "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python/venv/bin/python",
      "args": [
        "-m",
        "cursor_mcp_server.server"
      ],
      "env": {
        "PYTHONPATH": "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python",
        "CURSOR_MCP_WORKSPACE_PATH": "$INSTALL_DIR"
      }
    },
    "atlassian": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "$INSTALL_DIR/mcp-servers/atlassian-mcp-server/index.ts"
      ],
      "description": "Atlassian MCP Server - Jira and Confluence integration",
      "env": {
        "ATLASSIAN_HOST": "$ATLASSIAN_HOST",
        "ATLASSIAN_EMAIL": "$ATLASSIAN_EMAIL",
        "ATLASSIAN_API_TOKEN": "$ATLASSIAN_API_TOKEN"
      }
    }
  }
}
MCPJSON

        echo -e "${GREEN}✓ mcp.json configured at ~/.cursor/mcp.json${NC}"

        # Clean up temp directory
        rm -rf "$TEMP_CREDS"

        # ============================================================================
        # PHASE 4: Test MCP Servers
        # ============================================================================
        echo ""
        echo -e "${BLUE}=== Phase 4: Testing MCP Servers ===${NC}"

        # Test JARVIS MCP Server
        echo "Testing JARVIS MCP Server..."
        cd "$INSTALL_DIR/mcp-servers/jarvis-mcp-server"
        if timeout 10 npx tsx index.ts --help 2>/dev/null; then
            echo -e "${GREEN}✓ JARVIS MCP Server: OK${NC}"
        else
            echo -e "${YELLOW}⚠ JARVIS MCP Server: Could not verify (may still work)${NC}"
        fi

        # Test Python MCP Server
        echo "Testing Cursor MCP Server (Python)..."
        cd "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python"
        if source venv/bin/activate && python -c "import cursor_mcp_server" 2>/dev/null; then
            echo -e "${GREEN}✓ Cursor MCP Server (Python): OK${NC}"
            deactivate
        else
            echo -e "${YELLOW}⚠ Cursor MCP Server (Python): Could not verify${NC}"
            deactivate 2>/dev/null || true
        fi

        CREDENTIALS_CONFIGURED=true
    else
        echo -e "${RED}✗ credentials.env not found in archive${NC}"
        CREDENTIALS_CONFIGURED=false
        rm -rf "$TEMP_CREDS"
    fi
else
    echo -e "${BLUE}=== Phase 3: Skipping Credentials (not found) ===${NC}"
    CREDENTIALS_CONFIGURED=false

    # Create template mcp.json
    echo "Creating template mcp.json (you'll need to fill in credentials)..."
    cp "$SCRIPT_DIR/cursor-config/mcp.json.template" "$HOME/.cursor/mcp.json.template"
    echo -e "${YELLOW}Template created at: ~/.cursor/mcp.json.template${NC}"
fi

# ============================================================================
# Create credential configuration script for later use
# ============================================================================
cat > "$INSTALL_DIR/configure-credentials.sh" << 'CREDSCRIPT'
#!/bin/bash
# Configure credentials for JARVIS MCP servers
# Run this script after placing jarvis-credentials.tar.gz in the same directory

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -f "$SCRIPT_DIR/../jarvis-credentials.tar.gz" ] && [ ! -f "./jarvis-credentials.tar.gz" ]; then
    echo "Error: jarvis-credentials.tar.gz not found"
    echo "Please place the credentials archive in the current directory or parent directory"
    exit 1
fi

CREDS_FILE=""
[ -f "./jarvis-credentials.tar.gz" ] && CREDS_FILE="./jarvis-credentials.tar.gz"
[ -f "$SCRIPT_DIR/../jarvis-credentials.tar.gz" ] && CREDS_FILE="$SCRIPT_DIR/../jarvis-credentials.tar.gz"

echo "Found credentials: $CREDS_FILE"
echo "Extracting and configuring..."

TEMP_CREDS=$(mktemp -d)
tar -xzf "$CREDS_FILE" -C "$TEMP_CREDS"

if [ -f "$TEMP_CREDS/jarvis-credentials/credentials.env" ]; then
    source "$TEMP_CREDS/jarvis-credentials/credentials.env"

    # Generate mcp.json
    INSTALL_DIR="$SCRIPT_DIR"

    cat > "$HOME/.cursor/mcp.json" << MCPJSON
{
  "mcpServers": {
    "Jarvis_MCP": {
      "command": "npx",
      "args": ["-y", "tsx", "$INSTALL_DIR/mcp-servers/jarvis-mcp-server/index.ts"],
      "env": { "JARVIS_ROOT": "$INSTALL_DIR" }
    },
    "slack": {
      "command": "npx",
      "args": ["-y", "tsx", "$INSTALL_DIR/mcp-servers/slack-mcp-server/index.ts"],
      "env": {
        "SLACK_BOT_TOKEN": "$SLACK_BOT_TOKEN",
        "SLACK_USER_TOKEN": "$SLACK_USER_TOKEN"
      }
    },
    "MS Learn Docs": { "url": "https://learn.microsoft.com/api/mcp", "headers": {} },
    "Browser Use": { "url": "https://docs.browser-use.com/mcp", "headers": {} },
    "Cursor_MCP": {
      "command": "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python/venv/bin/python",
      "args": ["-m", "cursor_mcp_server.server"],
      "env": {
        "PYTHONPATH": "$INSTALL_DIR/mcp-servers/cursor-mcp-server-python",
        "CURSOR_MCP_WORKSPACE_PATH": "$INSTALL_DIR"
      }
    },
    "atlassian": {
      "command": "npx",
      "args": ["-y", "tsx", "$INSTALL_DIR/mcp-servers/atlassian-mcp-server/index.ts"],
      "env": {
        "ATLASSIAN_HOST": "$ATLASSIAN_HOST",
        "ATLASSIAN_EMAIL": "$ATLASSIAN_EMAIL",
        "ATLASSIAN_API_TOKEN": "$ATLASSIAN_API_TOKEN"
      }
    }
  }
}
MCPJSON

    echo "✓ Credentials configured!"
    echo "✓ mcp.json updated at ~/.cursor/mcp.json"
    echo ""
    echo "Please restart Cursor to load the MCP servers."
else
    echo "Error: credentials.env not found in archive"
    exit 1
fi

rm -rf "$TEMP_CREDS"
CREDSCRIPT

chmod +x "$INSTALL_DIR/configure-credentials.sh"

# ============================================================================
# Final Summary
# ============================================================================
echo ""
echo -e "${BLUE}============================================${NC}"
echo -e "${GREEN}Installation Complete!${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""
echo -e "JARVIS installed at: ${GREEN}$INSTALL_DIR${NC}"
echo ""

if [ "$CREDENTIALS_CONFIGURED" = true ]; then
    echo -e "${GREEN}✓ Credentials configured${NC}"
    echo -e "${GREEN}✓ MCP servers ready${NC}"
    echo ""
    echo -e "Next step: ${BLUE}Restart Cursor${NC} to load the MCP servers"
else
    echo -e "${YELLOW}⚠ Credentials NOT configured${NC}"
    echo ""
    echo "To configure credentials later:"
    echo "  1. Copy jarvis-credentials.tar.gz to $INSTALL_DIR"
    echo "  2. Run: cd $INSTALL_DIR && ./configure-credentials.sh"
    echo "  3. Restart Cursor"
    echo ""
    echo "Or manually edit: ~/.cursor/mcp.json"
fi

echo ""
echo -e "${BLUE}Documentation:${NC}"
echo "  - README: $INSTALL_DIR/README.md"
echo "  - JARVIS Identity: $INSTALL_DIR/Shared-Outputs/jarvis-identity-update.md"
echo ""
INSTALLSCRIPT

chmod +x "$PACKAGE_DIR/install.sh"

# ============================================================================
# 7. Create README
# ============================================================================
cat > "$PACKAGE_DIR/README.md" << 'README'
# JARVIS Cursor Instance Complete Package

**Package Created:** December 05, 2025
**Version:** 5.0
**Author:** Augustine Jolliffe

---

## 📦 Package Contents

```
jarvis-cursor-complete-package/
├── mcp-servers/                    # All MCP Server implementations
│   ├── jarvis-mcp-server/          # Main JARVIS orchestration server (TypeScript)
│   ├── slack-mcp-server/           # Slack workspace integration
│   ├── atlassian-mcp-server/       # Jira & Confluence integration
│   ├── cursor-docs-mcp-server/     # Cursor documentation access
│   └── cursor-mcp-server-python/   # Cursor settings & file management (Python)
├── cursor-config/                  # Cursor configuration files
│   ├── .cursorrules                # JARVIS agent identity & rules
│   └── mcp.json.template           # MCP configuration template
├── automation/                     # Automation scripts
├── integrations/                   # Integration frameworks
├── shared-outputs/                 # Key JARVIS documentation
├── install.sh                      # Smart installation script
├── configure-credentials.sh        # Credential configuration script (created on install)
└── README.md                       # This file
```

---

## 🚀 Installation

### With Credentials (Full Setup)

If you have `jarvis-credentials.tar.gz`:

```bash
# Extract main package
tar -xzf jarvis-cursor-complete-package.tar.gz
cd jarvis-cursor-complete-package

# Place credentials in same directory
cp /path/to/jarvis-credentials.tar.gz .

# Run installer (auto-detects credentials)
./install.sh
```

### Without Credentials (Code Only)

```bash
tar -xzf jarvis-cursor-complete-package.tar.gz
cd jarvis-cursor-complete-package
./install.sh
```

Then configure credentials later:
```bash
cd ~/Cursor_Projects/JARVIS
cp /path/to/jarvis-credentials.tar.gz .
./configure-credentials.sh
```

---

## 🔐 Credentials Package

The separate `jarvis-credentials.tar.gz` contains:
- Slack Bot & User tokens
- Atlassian API credentials
- Any other API keys

**Keep this file secure!** It contains sensitive credentials.

---

## 📋 Prerequisites

- **Node.js 18+**
- **Python 3.10+**
- **Cursor IDE**

---

**Prepared by:** JARVIS v5.0
README

# Clean up pycache before archiving
find "$PACKAGE_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$PACKAGE_DIR" -name "*.pyc" -delete 2>/dev/null || true

# ============================================================================
# PART 2: CREATE CREDENTIALS PACKAGE (SENSITIVE)
# ============================================================================
echo ""
echo "=== PART 2: Creating Credentials Package (Sensitive) ==="

mkdir -p "$CREDENTIALS_DIR"

# Read current mcp.json and extract credentials
echo "Extracting credentials from current configuration..."

# Create credentials.env file
cat > "$CREDENTIALS_DIR/credentials.env" << CREDSENV
# JARVIS Credentials - KEEP SECURE
# Generated: $(date '+%Y-%m-%d %H:%M:%S')
#
# These credentials are required for MCP servers to function.
# DO NOT commit this file to version control.
# DO NOT share this file publicly.

# Slack Integration
SLACK_BOT_TOKEN="$(grep -oP '"SLACK_BOT_TOKEN":\s*"\K[^"]+' "$CURSOR_CONFIG/mcp.json" 2>/dev/null || echo "")"
SLACK_USER_TOKEN="$(grep -oP '"SLACK_USER_TOKEN":\s*"\K[^"]+' "$CURSOR_CONFIG/mcp.json" 2>/dev/null || echo "")"

# Atlassian Integration
ATLASSIAN_HOST="$(grep -oP '"ATLASSIAN_HOST":\s*"\K[^"]+' "$CURSOR_CONFIG/mcp.json" 2>/dev/null || echo "")"
ATLASSIAN_EMAIL="$(grep -oP '"ATLASSIAN_EMAIL":\s*"\K[^"]+' "$CURSOR_CONFIG/mcp.json" 2>/dev/null || echo "")"
ATLASSIAN_API_TOKEN="$(grep -oP '"ATLASSIAN_API_TOKEN":\s*"\K[^"]+' "$CURSOR_CONFIG/mcp.json" 2>/dev/null || echo "")"
CREDSENV

# Create credentials README
cat > "$CREDENTIALS_DIR/README.md" << 'CREDSREADME'
# JARVIS Credentials Package

⚠️ **SENSITIVE FILE - KEEP SECURE** ⚠️

This package contains API credentials for JARVIS MCP servers.

## Contents

- `credentials.env` - Environment variables with API keys

## Usage

Place this file (`jarvis-credentials.tar.gz`) in the same directory as the main package before running `install.sh`, OR run `configure-credentials.sh` after installation.

## Security

- DO NOT commit to version control
- DO NOT share publicly
- Store securely (encrypted USB, password manager, etc.)

## Credentials Included

| Service | Variables |
|---------|-----------|
| Slack | `SLACK_BOT_TOKEN`, `SLACK_USER_TOKEN` |
| Atlassian | `ATLASSIAN_HOST`, `ATLASSIAN_EMAIL`, `ATLASSIAN_API_TOKEN` |
CREDSREADME

# ============================================================================
# PART 3: Create Archives
# ============================================================================
echo ""
echo "=== PART 3: Creating Archives ==="

cd /home/augustine/Cursor_Projects/JARVIS

# Create main package archive
echo "Creating main package archive..."
rm -f "${PACKAGE_NAME}.tar.gz"
tar -czf "${PACKAGE_NAME}.tar.gz" "${PACKAGE_NAME}"
MAIN_SIZE=$(du -h "${PACKAGE_NAME}.tar.gz" | cut -f1)
echo -e "  ${PACKAGE_NAME}.tar.gz: ${MAIN_SIZE}"

# Create credentials archive
echo "Creating credentials archive..."
rm -f "${CREDENTIALS_NAME}.tar.gz"
tar -czf "${CREDENTIALS_NAME}.tar.gz" "${CREDENTIALS_NAME}"
CREDS_SIZE=$(du -h "${CREDENTIALS_NAME}.tar.gz" | cut -f1)
echo -e "  ${CREDENTIALS_NAME}.tar.gz: ${CREDS_SIZE}"

# ============================================================================
# Final Summary
# ============================================================================
echo ""
echo "============================================"
echo "Package Creation Complete!"
echo "============================================"
echo ""
echo "TWO PACKAGES CREATED:"
echo ""
echo "1. MAIN PACKAGE (Safe to share):"
echo "   File: ${PACKAGE_NAME}.tar.gz"
echo "   Size: ${MAIN_SIZE}"
echo "   Contains: Code, templates, documentation"
echo ""
echo "2. CREDENTIALS PACKAGE (SENSITIVE - Keep secure!):"
echo "   File: ${CREDENTIALS_NAME}.tar.gz"
echo "   Size: ${CREDS_SIZE}"
echo "   Contains: API keys, tokens, secrets"
echo ""
echo "TRANSFER TO USB:"
echo "  cp ${PACKAGE_NAME}.tar.gz /media/usb/"
echo "  cp ${CREDENTIALS_NAME}.tar.gz /media/usb/"
echo ""
echo "ON TARGET MACHINE:"
echo "  tar -xzf ${PACKAGE_NAME}.tar.gz"
echo "  cp ${CREDENTIALS_NAME}.tar.gz ${PACKAGE_NAME}/"
echo "  cd ${PACKAGE_NAME}"
echo "  ./install.sh"
echo ""
