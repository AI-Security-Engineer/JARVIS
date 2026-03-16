# Cursor 2.4 Features Integration Rule

**Priority**: HIGH
**Execution**: APPLY when using Cursor 2.4 features (Skills, Subagents, Image Generation)
**Compatibility**: Cursor 2.4+

---

## Purpose

Ensure proper integration of Cursor 2.4 features (Skills, Subagents, Image Generation) with JARVIS Framework. This rule ensures:

1. Cursor features are used in compliance with JARVIS Framework principles
2. Capability discovery is performed before using new features
3. Project organization rules are followed
4. Existing JARVIS tools are prioritized over creating new functionality

---

## Cursor 2.4 Features

### 1. Skills

**Location**: `.cursor/skills/` (project-level) or `~/.cursor/skills/` (user-level)

**When to Use**:
- Domain-specific knowledge and workflows
- Procedural "how-to" instructions
- Single-purpose, repeatable actions

**JARVIS Integration**:
- Check for existing JARVIS MCP tools before creating skills
- Run capability discovery: `python3 Automation/capability-discovery.py`
- Follow framework-first approach
- Document skills in JARVIS documentation

**Example**:
```markdown
---
name: compliance-validator
description: Validate code against NIST CSF 2.0, FFIEC, ASVS, and MASVS frameworks.
---

# Compliance Validator Skill

1. Run capability discovery
2. Use jarvis_control_validate for control validation
3. Use jarvis_ecr_register_evidence for evidence collection
```

### 2. Subagents

**Location**: `.cursor/agents/` (project-level) or `~/.cursor/agents/` (user-level)

**When to Use**:
- Complex, long-running tasks
- Tasks requiring context isolation
- Parallel workstreams
- Specialized expertise needed

**JARVIS Integration**:
- Use for compliance validation, security auditing, documentation generation
- Configure with JARVIS Framework knowledge
- Follow project organization rules
- Use JARVIS MCP tools within subagents

**Example**:
```markdown
---
name: security-auditor
description: Security specialist for JARVIS Framework. Use for security assessments.
model: inherit
---

You are a security expert using the JARVIS Framework.

When invoked:
1. Run capability discovery
2. Use JARVIS MCP tools for security scanning
3. Validate against NIST CSF 2.0, FFIEC, ASVS, MASVS
4. Register evidence in ECR
5. Follow JARVIS project organization rules
```

### 3. Image Generation

**Location**: Images saved to `assets/` folder in project directory

**When to Use**:
- UI mockups
- Architecture diagrams (Mermaid, Figma)
- Security scan coverage maps
- Compliance heat maps
- Process flow diagrams
- Product assets
- Documentation visuals

**JARVIS Integration**:
- **CRITICAL**: Save images to `~/Cursor_Projects/Projects/{Project-Name}/assets/`
- **FORBIDDEN**: Never save to `~/Cursor_Projects/JARVIS/Projects/`
- Document generated images in project documentation
- Track images in git repository

**Mermaid Diagrams**:
- **Validate syntax** before rendering (see `07-diagram-and-version-validation.md`)
- **Use `<br/>` not `\n`** for multi-line node labels
- **Render at 2x scale** (1920x1080 min, `-s 2` for 3840x2160 effective)
- **White background** for print/Word compatibility (`-b white`)
- **Save to**: `assets/mermaid_images/`

**Figma Integration** (CommandCenter):
- When Figma MCP is available, export Mermaid PNGs to Figma for professional styling
- Generate high-res process flow diagrams at 2x resolution minimum
- Save Figma exports to `assets/figma/` alongside `assets/mermaid_images/`
- Embed Figma-styled versions in M365 Word documents when available
- Fallback to Mermaid PNGs when Figma is unavailable

---

## Enforcement Protocol

### Before Using Cursor 2.4 Features

1. **Run Capability Discovery**:
   ```bash
   python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
   ```

2. **Check Existing Capabilities**:
   - Read `.cursor/capability-report.json`
   - Check for existing JARVIS MCP tools
   - Check for existing patterns and workflows

3. **Verify Project Organization**:
   - Confirm project files go to `~/Cursor_Projects/Projects/{Project-Name}/`
   - Never save to `~/Cursor_Projects/JARVIS/Projects/`

4. **Follow Framework-First**:
   - Use JARVIS MCP tools when available
   - Follow established patterns
   - Don't recreate existing functionality

### When Creating Skills

- [ ] Check for existing JARVIS MCP tools
- [ ] Run capability discovery
- [ ] Follow skill format (YAML frontmatter + markdown)
- [ ] Document in JARVIS documentation
- [ ] Test skill functionality

### When Creating Subagents

- [ ] Check for existing JARVIS tools/patterns
- [ ] Configure with JARVIS Framework knowledge
- [ ] Follow project organization rules
- [ ] Use JARVIS MCP tools within subagent
- [ ] Document subagent purpose and usage

### When Generating Images

- [ ] Verify save location: `~/Cursor_Projects/Projects/{Project-Name}/assets/`
- [ ] **Validate Mermaid syntax** before rendering (no `\n`, no parse errors)
- [ ] **Render at high-res** (2x scale, 1920x1080 minimum)
- [ ] **Use `<br/>` for line breaks** in Mermaid node labels (never `\n`)
- [ ] Document image purpose in project documentation
- [ ] Track in git repository
- [ ] Ensure compliance with organizational policies
- [ ] If Figma available: export and style in Figma, save to `assets/figma/`

---

## Verification Checklist

Before using any Cursor 2.4 feature:

- [ ] Capability discovery run
- [ ] Existing JARVIS tools checked
- [ ] Project organization rules verified
- [ ] Framework-first approach followed
- [ ] Documentation updated

---

## Resources

- **Cursor Skills Docs**: https://cursor.com/docs/context/skills
- **Cursor Subagents Docs**: https://cursor.com/docs/context/subagents
- **JARVIS Integration Guide**: `Documentation/CURSOR-2.4-FEATURES.md`
- **Capability Discovery**: `Automation/capability-discovery.py`
- **JARVIS MCP Tools**: `jarvis-mcp-server/`

---

_Last Updated: 2026-02-06_
_Cursor Version: 2.4_
_JARVIS Framework Version: 2.0_
