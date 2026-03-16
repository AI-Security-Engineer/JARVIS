# JARVIS Parallel Agents Configuration Guide

**Date:** 2025-12-12
**Version:** 1.0
**Purpose:** Enable parallel agent execution using Cursor worktrees

---

## Overview

JARVIS is now configured to support **Cursor's Parallel Agents** feature, which allows you to:

1. **Run multiple agents in parallel** - Each agent works in its own isolated Git worktree
2. **Best-of-N execution** - Run a single prompt across multiple models simultaneously
3. **Isolated environments** - Each agent has its own dependencies and environment

This configuration ensures that when Cursor creates worktrees for parallel agents, they are properly initialized with JARVIS dependencies and structure.

---

## How It Works

### Worktree Configuration

JARVIS uses `.cursor/worktrees.json` to configure worktree initialization. When Cursor creates a worktree for a parallel agent:

1. **Automatic Setup**: The worktree setup script runs automatically
2. **Dependency Installation**: Python and Node.js dependencies are installed
3. **Environment Files**: `.env` files are copied from the root worktree
4. **Directory Structure**: JARVIS directories (`Projects/`, `Shared-Outputs/`, `RiskRegister/`) are created

### Configuration Files

- **`.cursor/worktrees.json`** - Main configuration file (references setup scripts)
- **`.cursor/setup-worktree-unix.sh`** - Unix/Linux/macOS setup script
- **`.cursor/setup-worktree-windows.ps1`** - Windows PowerShell setup script

---

## Using Parallel Agents with JARVIS

### Method 1: Single Agent in Worktree

1. In Cursor, open the agent dropdown
2. Select "Run in worktree"
3. The agent will run in an isolated worktree with JARVIS dependencies pre-installed
4. When complete, click "Apply" to merge changes back to your main branch

### Method 2: Best-of-N (Multiple Models)

1. In Cursor, select multiple models for the same prompt
2. Each model runs in its own worktree
3. Compare results across different models
4. Select the best solution and click "Apply"

### Method 3: Multiple Parallel Agents

1. Create multiple agents using `jarvis_create_agent`
2. Run each agent in its own worktree
3. Agents work independently without conflicts
4. Apply changes from each agent as needed

---

## What Gets Set Up Automatically

When a worktree is created, the setup script:

✅ **Installs Python dependencies** (from `requirements.txt`)
✅ **Creates Python virtual environment** (`venv/`)
✅ **Installs Node.js dependencies** (from `package.json`)
✅ **Installs JARVIS MCP Server dependencies** (from `jarvis-mcp-server/package.json`)
✅ **Copies environment files** (`.env`, `.env.local`)
✅ **Creates symlinks to shared directories** (`Projects/`, `Shared-Outputs/`, `RiskRegister/`)

**Important:** All worktrees share the same `Projects/`, `Shared-Outputs/`, and `RiskRegister/` directories via symlinks. This ensures:
- Projects are separated by directory (`Projects/{project-name}/`) but all worktrees see the same structure
- No duplicate directories are created
- All agents work with the same shared data
- `JARVIS_ROOT` environment variable ensures correct path resolution

---

## Example Workflows

### Workflow 1: Parallel Security Assessment

```bash
# Agent 1: Network security assessment (Claude Opus)
# Agent 2: Application security review (GPT-4o)
# Agent 3: Compliance validation (Gemini 2.0 Flash)

# All three agents run in parallel worktrees
# Each has isolated dependencies and environment
# Results are merged back to main branch
```

### Workflow 2: Best-of-N Documentation Generation

```bash
# Prompt: "Generate FFIEC compliance documentation"

# Run with multiple models:
# - Claude Sonnet 4.5
# - GPT-4o
# - Gemini 2.0 Flash

# Compare outputs and select best result
```

### Workflow 3: Multi-Agent Project Development

```bash
# Using JARVIS MCP tools:
jarvis_create_agent(agent_name="Frontend-Agent", agent_type="working", task_type="technical-work")
jarvis_create_agent(agent_name="Backend-Agent", agent_type="working", task_type="technical-work")
jarvis_create_agent(agent_name="QA-Agent", agent_type="qa", model="GPT-4o")

# Each agent runs in parallel worktree
# Frontend and Backend agents work simultaneously
# QA agent validates both deliverables
```

---

## Troubleshooting

### Issue: Dependencies Not Installing

**Solution**: Check that `requirements.txt` and `package.json` exist in the root worktree.

### Issue: Environment Variables Missing

**Solution**: Ensure `.env` files exist in the root worktree. They will be automatically copied.

### Issue: Script Execution Fails

**Solution**:
- **Unix**: Ensure `setup-worktree-unix.sh` has execute permissions: `chmod +x .cursor/setup-worktree-unix.sh`
- **Windows**: Ensure PowerShell execution policy allows scripts: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Issue: Symlinks Not Created

**Solution**:
- **Unix**: Ensure you have write permissions in the worktree directory
- **Windows**: Ensure you're running PowerShell as Administrator (required for symlink creation)
- Check that `$ROOT_WORKTREE_PATH` (Unix) or `$env:ROOT_WORKTREE_PATH` (Windows) is set correctly
- Verify that `Projects/`, `Shared-Outputs/`, and `RiskRegister/` exist in the root worktree

### Issue: Cannot Access Shared Directories

**Solution**:
- Verify symlinks point to correct paths: `ls -la Projects` (Unix) or `Get-Item Projects` (Windows)
- Check that `JARVIS_ROOT` environment variable is set to the absolute path
- Ensure the root worktree directories exist and are accessible

### Issue: Worktree Cleanup

**Solution**: Cursor automatically manages worktrees:
- Maximum 20 worktrees per workspace
- Oldest worktrees are removed when limit is reached
- Configure cleanup interval in Cursor settings:
  ```json
  {
    "cursor.worktreeCleanupIntervalHours": 6,
    "cursor.worktreeMaxCount": 20
  }
  ```

---

## Advanced Configuration

### Custom Setup Scripts

You can customize the setup by editing:
- `.cursor/setup-worktree-unix.sh` (Unix/Linux/macOS)
- `.cursor/setup-worktree-windows.ps1` (Windows)

### Adding Project-Specific Setup

To add project-specific initialization, modify the setup scripts to check for project configuration files:

```bash
# Example: Run project-specific migrations
if [ -f "project-config.yaml" ]; then
  python3 Automation/jarvis-project-init.py --migrate
fi
```

---

## Integration with JARVIS MCP Tools

Parallel agents work seamlessly with JARVIS MCP tools:

- **`jarvis_create_agent`** - Creates agents that can run in parallel worktrees
- **`jarvis_create_project`** - Creates projects that support parallel agent workflows
- **`jarvis_update_risk_register`** - All agents can update the shared risk register
- **`jarvis_write_documentation`** - Agents can write documentation in parallel

---

## Best Practices

1. **Use Best-of-N for Critical Tasks**: Run important prompts across multiple models
2. **Isolate Agent Work**: Each agent should work in its own worktree
3. **Review Before Applying**: Always review agent changes before clicking "Apply"
4. **Use Different Models**: For validation, use different models than the primary agent
5. **Track Worktrees**: Use `git worktree list` to see all active worktrees

---

## References

- [Cursor Parallel Agents Documentation](https://cursor.com/docs/configuration/worktrees#parallel-agents)
- [JARVIS MCP Server Setup Guide](../jarvis-mcp-server/SETUP-GUIDE.md)
- [JARVIS Agent Creation Guide](../jarvis-mcp-server/IMPLEMENTATION-COMPLETE.md)

---

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Cursor worktree documentation
3. Check JARVIS MCP server logs in Cursor's Output panel (select "Worktrees Setup")
