# Cursor 2.4 Features Integration Guide

**Date:** January 23, 2026
**Cursor Version:** 2.4
**JARVIS Framework Integration:** Complete

---

## Overview

Cursor 2.4 introduces three major features that enhance agent capabilities:

1. **Skills** - Teach agents how to perform domain-specific tasks
2. **Subagents** - Enable agents to delegate to specialized AI assistants
3. **Image Generation** - Generate images from text descriptions or references

This document describes how these features integrate with the JARVIS Framework and how to use them effectively.

---

## 1. Skills

### What are Skills?

Skills are portable, version-controlled packages that teach agents how to perform domain-specific tasks. Skills can include both instructions and executable scripts or code that agents can run.

**Key Characteristics:**
- **Portable**: Work across any agent that supports the Agent Skills standard
- **Version-controlled**: Stored as files and tracked in repositories
- **Executable**: Can include scripts and code that agents execute
- **Progressive**: Load resources on demand, keeping context usage efficient

### Skill Directories

Cursor automatically discovers skills from these locations:

| Location | Scope |
|----------|-------|
| `.cursor/skills/` | Project-level |
| `.claude/skills/` | Project-level (Claude compatibility) |
| `.codex/skills/` | Project-level (Codex compatibility) |
| `~/.cursor/skills/` | User-level (global) |
| `~/.claude/skills/` | User-level (global, Claude compatibility) |
| `~/.codex/skills/` | User-level (global, Codex compatibility) |

### Skill File Format

Each skill is defined in a `SKILL.md` file with YAML frontmatter:

```markdown
---
name: my-skill
description: Short description of what this skill does and when to use it.
---

# My Skill

Detailed instructions for the agent.

## When to Use

- Use this skill when...
- This skill is helpful for...

## Instructions

- Step-by-step guidance for the agent
- Domain-specific conventions
- Best practices and patterns
```

### JARVIS Framework Integration

**JARVIS Skills Location**: `.cursor/skills/` (project-level)

**Existing JARVIS Skills**:
- Compliance validation skills in `Integrations/mcp-orchestration-engine/skills/`
- These can be migrated to `.cursor/skills/` for Cursor 2.4 compatibility

**Best Practices**:
1. **Framework-First**: Check for existing JARVIS MCP tools before creating skills
2. **Capability Discovery**: Run `Automation/capability-discovery.py` to discover existing capabilities
3. **Documentation**: Document skills in JARVIS documentation
4. **Version Control**: Track skills in git repository

### Using Skills with JARVIS

**Automatic Discovery**: Cursor automatically discovers and applies skills when relevant

**Manual Invocation**: Type `/` in Agent chat and search for the skill name

**Disable Automatic Invocation**: Set `disable-model-invocation: true` in skill frontmatter

---

## 2. Subagents

### What are Subagents?

Subagents are specialized AI assistants that Cursor's agent can delegate tasks to. Each subagent operates in its own context window, handles specific types of work, and returns its result to the parent agent.

**Key Benefits**:
- **Context isolation**: Each subagent has its own context window
- **Parallel execution**: Launch multiple subagents simultaneously
- **Specialized expertise**: Configure subagents with custom prompts, tool access, and models
- **Reusability**: Define custom subagents and use them across projects

### Built-in Subagents

Cursor includes three built-in subagents:

| Subagent | Purpose | Why it's a subagent |
|----------|---------|---------------------|
| **Explore** | Searches and analyzes codebases | Codebase exploration generates large intermediate output |
| **Bash** | Runs series of shell commands | Command output is often verbose |
| **Browser** | Controls browser via MCP tools | Browser interactions produce noisy DOM snapshots |

### Custom Subagents

**File Locations**:
- **Project subagents**: `.cursor/agents/`
- **User subagents**: `~/.cursor/agents/`

**File Format**:

```markdown
---
name: security-auditor
description: Security specialist. Use when implementing auth, payments, or handling sensitive data.
model: inherit
---

You are a security expert auditing code for vulnerabilities.

When invoked:
1. Identify security-sensitive code paths
2. Check for common vulnerabilities (injection, XSS, auth bypass)
3. Verify secrets are not hardcoded
4. Review input validation and sanitization
```

### JARVIS Framework Integration

**JARVIS Subagents Location**: `.cursor/agents/` (project-level)

**JARVIS-Specific Subagents**:
1. **Compliance Validator**: Validates code against NIST CSF 2.0, FFIEC, ASVS, MASVS
2. **Security Auditor**: Reviews code for security vulnerabilities
3. **Documentation Generator**: Creates compliance documentation
4. **Evidence Collector**: Collects and registers compliance evidence

**Best Practices**:
1. **Use for Complex Tasks**: Subagents are best for long-running, complex tasks
2. **Preserve Context**: Subagents help preserve context in main conversation
3. **Parallel Work**: Use subagents for parallel workstreams
4. **Specialized Expertise**: Configure subagents with domain-specific knowledge

### Using Subagents with JARVIS

**Automatic Delegation**: Agent proactively delegates tasks based on complexity and scope

**Explicit Invocation**: Request a specific subagent using `/name` syntax:
```
/verifier confirm the auth flow is complete
/security-auditor review the payment module
```

**Parallel Execution**: Launch multiple subagents concurrently:
```
Review the API changes and update the documentation in parallel
```

---

## 3. Image Generation

### What is Image Generation?

Generate images directly from Cursor's agent. Describe the image in text or upload a reference to guide the underlying image generation model (Google Nano Banana Pro).

**Key Features**:
- **Text-to-Image**: Describe images in natural language
- **Reference Images**: Upload reference images to guide generation
- **Automatic Saving**: Images saved to project's `assets/` folder by default
- **Inline Preview**: Images returned as inline previews in chat

### Use Cases

1. **UI Mockups**: Create user interface mockups
2. **Product Assets**: Generate product images and graphics
3. **Architecture Diagrams**: Visualize system architecture
4. **Documentation**: Create visual aids for documentation

### JARVIS Framework Integration

**Image Storage**: Images saved to `assets/` folder in project directory

**JARVIS Best Practices**:
1. **Project Organization**: Follow JARVIS project structure (`~/Cursor_Projects/Projects/{Project-Name}/assets/`)
2. **Documentation**: Document generated images in project documentation
3. **Version Control**: Track images in git repository
4. **Compliance**: Ensure images comply with organizational policies

### Using Image Generation with JARVIS

**Basic Usage**:
```
Generate an architecture diagram showing the JARVIS Framework components
```

**With Reference**:
```
Create a UI mockup similar to this reference image [upload image]
```

**For Documentation**:
```
Generate a compliance workflow diagram for NIST CSF 2.0 validation
```

---

## JARVIS Framework Compliance

### Ensuring Cursor Follows JARVIS Framework

**1. Capability Discovery**:
- Run `Automation/capability-discovery.py` before implementing features
- Check `.cursor/capability-report.json` for existing capabilities
- Follow framework-first approach

**2. Rules Enforcement**:
- Rules in `.cursor/rules/` directory are automatically applied
- Key rules:
  - `00-capability-discovery.md` - Mandatory discovery protocol
  - `01-framework-first.md` - Framework-first development
  - `01-discovery-gate.md` - Discovery gate enforcement

**3. Project Organization**:
- **CRITICAL**: All project files MUST go to `~/Cursor_Projects/Projects/{Project-Name}/`
- **FORBIDDEN**: Never save to `~/Cursor_Projects/JARVIS/Projects/`
- Verify paths before saving files

**4. MCP Tools Priority**:
- Always use JARVIS MCP tools first
- Check for existing tools before creating new functionality
- Follow established patterns

**5. Compliance Frameworks**:
- Include ASVS and MASVS in security assessments
- Register evidence in ECR
- Follow NIST CSF 2.0, FFIEC, and other frameworks

### Verification Checklist

- [ ] Capability discovery run before implementation
- [ ] Existing JARVIS tools checked
- [ ] Project files saved to correct location
- [ ] Rules in `.cursor/rules/` followed
- [ ] MCP tools used when available
- [ ] Compliance frameworks included in assessments

---

## Migration Guide

### Migrating Existing Rules to Skills

Cursor 2.4 includes a built-in `/migrate-to-skills` skill that helps convert:
- **Dynamic rules**: Rules with "Apply Intelligently" configuration
- **Slash commands**: User-level and workspace-level commands

**To Migrate**:
1. Type `/migrate-to-skills` in Agent chat
2. Review generated skills in `.cursor/skills/`
3. Test migrated skills
4. Remove old rules/commands if migration successful

### Creating JARVIS-Specific Skills

**Example: Compliance Validation Skill**

```markdown
---
name: compliance-validator
description: Validate code against NIST CSF 2.0, FFIEC, ASVS, and MASVS frameworks. Use when performing security assessments or compliance reviews.
---

# Compliance Validator Skill

Validates code and systems against regulatory frameworks.

## When to Use

- Security assessments
- Compliance reviews
- Pre-deployment validation
- Audit preparation

## Instructions

1. Run capability discovery: `python3 Automation/capability-discovery.py`
2. Use `jarvis_control_validate` for control validation
3. Use `jarvis_ecr_register_evidence` for evidence collection
4. Generate compliance report using JARVIS MCP tools
```

### Creating JARVIS-Specific Subagents

**Example: Security Auditor Subagent**

```markdown
---
name: security-auditor
description: Security specialist for JARVIS Framework. Use when implementing auth, payments, handling sensitive data, or performing security assessments.
model: inherit
---

You are a security expert auditing code for vulnerabilities using the JARVIS Framework.

When invoked:
1. Run capability discovery to check for existing security tools
2. Use JARVIS MCP tools for security scanning (Contrast, Mend, etc.)
3. Validate against NIST CSF 2.0, FFIEC, ASVS, and MASVS
4. Register evidence in ECR using jarvis_ecr_register_evidence
5. Follow JARVIS project organization rules

Report findings by severity:
- Critical (must fix before deploy)
- High (fix soon)
- Medium (address when possible)
```

---

## Resources

### Official Documentation

- [Cursor Skills Documentation](https://cursor.com/docs/context/skills)
- [Cursor Subagents Documentation](https://cursor.com/docs/context/subagents)
- [Cursor Changelog](https://cursor.com/changelog)

### JARVIS Framework Resources

- **Capability Discovery**: `Automation/capability-discovery.py`
- **JARVIS MCP Tools**: `jarvis-mcp-server/`
- **Compliance Frameworks**: `Integrations/mcp-orchestration-engine/skills/compliance-validation/`
- **Rules**: `.cursor/rules/`

### Support

- Check `.cursor/capability-report.json` for available tools
- Review `.cursor/rules/` for framework rules
- Run capability discovery before implementing features

---

_Last Updated: 2026-01-23_
_JARVIS Framework Version: 2.0_
_Cursor Version: 2.4_
