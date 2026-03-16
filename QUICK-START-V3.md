# JARVIS v3.0 Quick Start Guide
**Version:** 3.0
**Updated:** 2025-11-08

---

## What is JARVIS v3.0?

JARVIS is now a **portable, multi-domain problem-solving framework** that can:
- Solve problems across security, data governance, development, research, and more
- Integrate with external tools: Fabric, EXO, Docker, MCP servers
- Orchestrate multi-agent workflows
- Generate comprehensive deliverables

---

## Quick Commands

### Create a New Project

**Option 1: Using the Initialization Script (Recommended)**

```bash
# Basic usage
python3 Automation/jarvis-project-init.py my-project

# With options
python3 Automation/jarvis-project-init.py security-audit \
  --domain security \
  --description "Security audit project"
```

The script automatically:
- Creates project directory structure (`agents/`, `deliverables/`, `synchronization/`)
- Copies and customizes `project-template.yaml` with current date
- Creates `.cursorrules` placeholder
- Generates project `README.md`

**Option 2: Via Cursor Chat**

```
"JARVIS, create a new project called 'my-project' for [problem description]"
```

JARVIS will:
- Create project structure in `Projects/my-project/`
- Generate `project-config.yaml`
- Set up agents and workspace

### Use Specific Tools

**With Fabric:**
```
"JARVIS, create a code security audit project using Fabric"
```

**With EXO:**
```
"JARVIS, create a data discovery project using EXO"
```

**With Docker:**
```
"JARVIS, create a project that needs Docker containers"
```

**With MCP:**
```
"JARVIS, create a project using MCP servers"
```

### Start Working on a Project

```
"JARVIS, begin work on project 'my-project'"
```

### Check Project Status

```
"JARVIS, what's the status of project 'my-project'?"
```

---

## Project Structure

```
Projects/
└── my-project/
    ├── project-config.yaml    # Tool configuration
    ├── agents/                # Project agents
    └── deliverables/          # Outputs
```

---

## Tool Selection Quick Reference

| Tool | Best For | Example Use Case |
|------|----------|------------------|
| **Fabric** | Code analysis, patterns | Security code review |
| **EXO** | Data exploration | PII discovery |
| **Docker** | Environment isolation | Reproducible workflows |
| **MCP** | API integration | Filesystem + GitHub access |

---

## Example Projects

See `Integrations/example-project-configs/` for:
- `fabric-code-analysis.yaml` - Code security audit
- `exo-data-exploration.yaml` - Data discovery
- `mcp-integration.yaml` - MCP server integration

---

## Documentation

- **Full Guide:** `Shared-Outputs/JARVIS-V3-PORTABILITY-GUIDE.md`
- **Tool Framework:** `Integrations/tool-integration-framework.md`
- **Migration Guide:** `Integrations/migration-guide.md`
- **Project Template:** `Integrations/project-template.yaml`

---

## Need Help?

Just ask JARVIS:
```
"JARVIS, help me create a project for [your problem]"
```

JARVIS will guide you through tool selection and project setup.
