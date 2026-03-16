---
name: jarvis-plan-mode-workflow
description: Use Cursor Plan Mode with JARVIS Framework for project planning and design. Use when starting new projects, planning features, or designing complex implementations. Integrates Plan Mode with JARVIS project templates and capability discovery.
---

# JARVIS Plan Mode Workflow Skill

Integrates Cursor Plan Mode with JARVIS Framework for comprehensive project planning and design.

## When to Use

- Starting new JARVIS projects
- Planning complex features
- Designing system architecture
- Planning compliance assessments
- Planning security reviews

## Instructions

### Step 1: Activate Plan Mode

In Cursor, activate Plan Mode:
- **Keyboard**: Shift + Tab in agent input
- **Or**: Type `/plan` in chat

### Step 2: Run JARVIS Capability Discovery

Before planning, discover available JARVIS capabilities:

```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

### Step 3: Use JARVIS Project Templates

When Plan Mode creates a plan, ensure it uses JARVIS project structure:

- **Project Location**: `~/Cursor_Projects/Projects/{Project-Name}/`
- **Template**: Use `Automation/jarvis-project-init.py` for project structure
- **Documentation**: Follow JARVIS documentation standards

### Step 4: Integrate with JARVIS Tools

Plan Mode plans should reference JARVIS MCP tools:

- **Documentation**: `jarvis_write_documentation`, `jarvis_create_compliant_documentation`
- **Compliance**: `jarvis_control_validate`, `jarvis_ecr_register_evidence`
- **Security**: `jarvis_contrast_vulns_by_app_latest`, `jarvis_unified_security_review`
- **Project Management**: `jarvis_create_project`, `jarvis_update_risk_register`

### Step 5: Review and Edit Plan

Plan Mode creates a Markdown plan file. Review and edit:

- Verify project paths are correct (`~/Cursor_Projects/Projects/`)
- Ensure JARVIS MCP tools are referenced
- Check compliance frameworks are included (NIST CSF 2.0, FFIEC, ASVS, MASVS)
- Verify project organization follows JARVIS standards

### Step 6: Execute Plan

After reviewing plan, execute:

- Plan Mode will use JARVIS MCP tools automatically
- Follow JARVIS project organization rules
- Register evidence in ECR as work progresses
- Document progress in project documentation

## Best Practices

1. **Always Run Capability Discovery**: Know what JARVIS tools are available
2. **Use JARVIS Templates**: Leverage existing project templates
3. **Follow Project Organization**: Save to `~/Cursor_Projects/Projects/{Project-Name}/`
4. **Include Compliance**: Plan should include compliance validation steps
5. **Document Progress**: Use JARVIS documentation tools throughout

## Example Plan Structure

```markdown
# Project Plan: [Project Name]

## Phase 1: Setup
- [ ] Run JARVIS capability discovery
- [ ] Create project structure using jarvis_create_project
- [ ] Initialize project documentation

## Phase 2: Implementation
- [ ] Use JARVIS MCP tools for [specific tasks]
- [ ] Validate against NIST CSF 2.0, FFIEC, ASVS, MASVS
- [ ] Register evidence in ECR

## Phase 3: Validation
- [ ] Run compliance validation
- [ ] Generate compliance report
- [ ] Document findings
```

## Resources

- **JARVIS Project Templates**: `Automation/jarvis-project-init.py`
- **Capability Discovery**: `Automation/capability-discovery.py`
- **JARVIS MCP Tools**: `jarvis-mcp-server/`
- **Documentation**: `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md`
