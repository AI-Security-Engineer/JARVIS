---
name: jarvis-cli-workflow
description: Use Cursor CLI with JARVIS Framework for automation and scripting. Use for CI/CD pipelines, batch operations, automated testing, and command-line workflows. Supports all CLI modes (Agent, Ask, Plan, Manual) with JARVIS integration.
---

# JARVIS CLI Workflow Skill

Integrates Cursor CLI with JARVIS Framework for comprehensive automation and scripting.

## When to Use

- CI/CD pipeline automation
- Batch operations
- Automated testing
- Scheduled tasks
- Command-line workflows
- Server-side automation

## Instructions

### Step 1: Install Cursor CLI

```bash
curl https://cursor.com/install -fsS | bash
```

### Step 2: Choose CLI Mode

Cursor CLI supports multiple modes:

**Agent Mode** (`--mode=agent` or `/agent`):
- Complex features, refactoring
- Autonomous exploration
- Multi-file edits
- All tools enabled

**Ask Mode** (`--mode=ask` or `/ask`):
- Learning, planning, questions
- Read-only exploration
- Search tools only

**Plan Mode** (`--mode=plan` or `/plan`):
- Design approach before coding
- Ask clarifying questions
- Create detailed plans

**Manual Mode** (`--mode=manual`):
- Precise, targeted edits
- Direct file editing
- Explicit control

### Step 3: Use JARVIS MCP Tools

All JARVIS MCP tools are accessible via CLI:

```bash
# Example: Create project via CLI
cursor --mode=agent "Use jarvis_create_project to create a new project called 'Test-Project'"

# Example: Run capability discovery
cursor --mode=ask "What JARVIS tools are available for compliance validation?"

# Example: Generate documentation
cursor --mode=agent "Use jarvis_create_compliant_documentation to create a NIST CSF 2.0 assessment"
```

### Step 4: Integrate with JARVIS Scripts

CLI can execute JARVIS scripts:

```bash
# Run capability discovery
python3 Automation/capability-discovery.py --format json

# Run JARVIS project initialization
python3 Automation/jarvis-project-init.py --project-name "MyProject"

# Run compliance validation
python3 Automation/control_orchestration_engine.py --validate-all
```

### Step 5: Use Cloud Handoff

For long-running tasks, use Cloud Handoff:

```bash
# Push to Cloud Agent
cursor "& Create comprehensive security assessment for all repositories"
```

### Step 6: Automate with Scripts

Create automation scripts using CLI:

```bash
#!/bin/bash
# JARVIS CLI Automation Script

# Run capability discovery
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json

# Use Cursor CLI for project creation
cursor --mode=plan "Plan a new security assessment project"

# Execute plan
cursor --mode=agent "Execute the plan created above"
```

## Best Practices

1. **Use Appropriate Mode**: Choose mode based on task complexity
2. **Run Capability Discovery**: Always know what tools are available
3. **Follow Project Organization**: Save to `~/Cursor_Projects/Projects/`
4. **Document Automation**: Document CLI workflows in project docs
5. **Use Cloud Handoff**: For long-running tasks, use Cloud Agent

## CLI Mode Selection Guide

| Task Type | Recommended Mode | JARVIS Tools |
|-----------|------------------|--------------|
| Complex features | Agent Mode | All tools |
| Exploration | Ask Mode | Read-only tools |
| Planning | Plan Mode | Planning tools |
| Precise edits | Manual Mode | File editing tools |
| Long-running | Cloud Handoff | All tools |

## Example Workflows

### Automated Compliance Assessment

```bash
#!/bin/bash
# Automated compliance assessment workflow

# 1. Run capability discovery
python3 Automation/capability-discovery.py

# 2. Create assessment plan
cursor --mode=plan "Plan a comprehensive NIST CSF 2.0 compliance assessment"

# 3. Execute assessment
cursor --mode=agent "Execute the compliance assessment plan using JARVIS tools"

# 4. Generate report
cursor --mode=agent "Use jarvis_create_compliant_documentation to generate the assessment report"
```

### Batch Project Creation

```bash
#!/bin/bash
# Batch project creation

projects=("Project1" "Project2" "Project3")

for project in "${projects[@]}"; do
    cursor --mode=agent "Use jarvis_create_project to create project '$project'"
done
```

## Resources

- **Cursor CLI Docs**: https://cursor.com/blog/cli
- **JARVIS Scripts**: `Automation/`
- **Capability Discovery**: `Automation/capability-discovery.py`
- **JARVIS MCP Tools**: `jarvis-mcp-server/`
