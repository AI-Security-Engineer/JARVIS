# JARVIS Full Restore Instructions for RoguePurple

## Overview

This backup contains a **full personal backup** of JARVIS including:
- ✅ All JARVIS core framework components
- ✅ PAI core (agents, skills, hooks, context files)
- ✅ Fabric core (233+ patterns, MCP server)
- ✅ All MCP servers (Slack, Atlassian, QuickBase, Contrast, etc.)
- ✅ **Credentials and secrets** (API keys, tokens, passwords)
- ✅ MCP configuration with actual keys
- ✅ All configuration files

## Backup Location

The backup has been transferred to:
```
/home/tgg/Cursor_Projects/JARVIS-backup/
```

## Restoration Steps

### Step 1: Navigate to Backup Directory

```bash
cd ~/Cursor_Projects/JARVIS-backup
```

### Step 2: Run Restore Script

```bash
./scripts/restore-jarvis.sh
```

Or specify paths explicitly:
```bash
./scripts/restore-jarvis.sh ~/Cursor_Projects/JARVIS-backup ~/Cursor_Projects/JARVIS
```

### What the Restore Script Does

1. **Backs up existing JARVIS** (if present) to `~/Cursor_Projects/JARVIS.backup.TIMESTAMP`
2. **Restores JARVIS core** framework and all components
3. **Restores PAI core** (agents, skills, hooks, context files)
4. **Restores Fabric core** (patterns, MCP server)
5. **Restores all MCP servers** (Slack, Atlassian, QuickBase, Contrast, etc.)
6. **Restores MCP integrations** (harness, orchestration engine)
7. **Restores credentials and secrets** (jarvis-credentials, mcp-master.json)
8. **Restores MCP configuration** to `~/.cursor/mcp.json` (with path adjustments)
9. **Restores Cursor rules** to `.cursor/rules/`
10. **Installs dependencies** (Python packages, Node.js packages)
11. **Makes scripts executable**

### Step 3: Verify Installation

After restoration, verify all capabilities:

```bash
cd ~/Cursor_Projects/JARVIS
python3 Automation/jarvis-verify-capabilities.py
```

This will test:
- ✅ All JARVIS core tools (80+ tools)
- ✅ Fabric patterns availability (233 patterns)
- ✅ PAI infrastructure (agents, context, MCP server)
- ⚠️ Optional integrations (Slack, Atlassian, QuickBase, etc.)

### Step 4: Restart Cursor IDE

**Important**: Restart Cursor IDE to load the restored MCP configuration from `~/.cursor/mcp.json`.

### Step 5: Test JARVIS

Open Cursor and test JARVIS tools in the chat:
- Try: "List all JARVIS capabilities"
- Try: "List available Fabric patterns"
- Try: "List PAI agents"

## Backup Contents

The backup includes:

```
JARVIS-backup/
├── jarvis-core/          # JARVIS framework core
├── pai-core/             # PAI agents, skills, hooks, context
├── fabric-core/          # Fabric patterns and MCP server
├── mcp-servers/          # All MCP servers
├── mcp-integrations/     # MCP harness, orchestration
├── credentials/          # Credentials and secrets (PERSONAL)
│   ├── jarvis-credentials/
│   └── mcp-master.json
├── configs/              # Configuration files
│   ├── mcp.json          # MCP config with actual keys
│   └── cursor-rules/     # Cursor rules
├── Examples/             # Example workflows
├── schemas/              # Schema definitions
├── data/                 # Data files
├── runtime/              # Runtime files
├── scripts/              # Restore and install scripts
│   ├── restore-jarvis.sh
│   ├── install-jarvis-debian.sh
│   └── verify-capabilities.py
├── backup-metadata.json  # Backup metadata
└── README.md             # Backup README
```

## Troubleshooting

### If restore script fails

1. **Check backup directory exists**:
   ```bash
   ls -la ~/Cursor_Projects/JARVIS-backup
   ```

2. **Check backup metadata**:
   ```bash
   cat ~/Cursor_Projects/JARVIS-backup/backup-metadata.json
   ```

3. **Run restore with explicit paths**:
   ```bash
   ~/Cursor_Projects/JARVIS-backup/scripts/restore-jarvis.sh \
     ~/Cursor_Projects/JARVIS-backup \
     ~/Cursor_Projects/JARVIS
   ```

### If MCP config doesn't work

1. **Check MCP config exists**:
   ```bash
   ls -la ~/.cursor/mcp.json
   ```

2. **Verify paths in MCP config**:
   ```bash
   cat ~/.cursor/mcp.json | grep -i "command\|args"
   ```
   Paths should point to `~/Cursor_Projects/JARVIS/...`

3. **Restart Cursor IDE** after fixing paths

### If dependencies fail to install

1. **Install system dependencies first**:
   ```bash
   cd ~/Cursor_Projects/JARVIS
   ./scripts/install-jarvis-debian.sh
   ```

2. **Install Python dependencies manually**:
   ```bash
   pip3 install -r requirements.txt --user
   ```

3. **Install Node.js dependencies manually**:
   ```bash
   npm install
   ```

## Security Notes

⚠️ **This is a PERSONAL backup containing:**
- API keys and tokens
- Passwords and secrets
- Credentials for all integrations
- Personal context files

**Keep this backup secure and do not share it.**

## Next Steps After Restoration

1. ✅ Verify installation with verification script
2. ✅ Restart Cursor IDE
3. ✅ Test JARVIS tools in Cursor chat
4. ✅ Verify MCP servers are working
5. ✅ Test integrations (Slack, Atlassian, etc.) if needed

## Support

If you encounter issues:
1. Check the backup metadata: `cat backup-metadata.json`
2. Review restore script output for errors
3. Check Cursor logs for MCP connection issues
4. Verify all file paths are correct
