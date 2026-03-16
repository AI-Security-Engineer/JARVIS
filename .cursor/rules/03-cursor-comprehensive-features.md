# Cursor Comprehensive Features Integration Rule

**Priority**: HIGH
**Execution**: APPLY when using ANY Cursor feature
**Compatibility**: Cursor 2.4+ (all features)

---

## Purpose

Ensure proper integration of ALL Cursor capabilities with JARVIS Framework. This rule ensures:

1. All Cursor features are mapped to JARVIS capabilities
2. Cursor features enhance existing JARVIS functionality
3. New JARVIS features are created where Cursor provides new capabilities
4. Proper integration patterns are followed

---

## Cursor Feature Categories

### 1. Core IDE Features

**Features**: Tab, Composer, Chat, Agent, Codebase Indexing, Context Management, Checkpoints, History, Layout Options

**JARVIS Integration**:
- ✅ All features enhance existing JARVIS capabilities
- ✅ Work automatically with JARVIS MCP tools
- ✅ Respect JARVIS project organization rules
- ✅ Follow JARVIS `.cursorrules`

**Best Practices**:
- Use Tab completions with JARVIS context
- Use Composer with JARVIS capability discovery
- Use Chat/Agent with JARVIS MCP tools
- Configure indexing for JARVIS project structure

### 2. Agent Modes

**Features**: Agent Mode, Plan Mode, Debug Mode, Ask Mode, Manual Mode, Max Mode

**JARVIS Integration**:
- ✅ Agent Mode: Primary JARVIS interaction method
- ⚠️ Plan Mode: Needs JARVIS workflow integration
- ⚠️ Debug Mode: Needs JARVIS workflow integration
- ✅ Ask Mode: Perfect for JARVIS exploration
- ✅ Manual Mode: Use for JARVIS critical operations
- ✅ Max Mode: Use for JARVIS complex workflows

**Best Practices**:
- Use Plan Mode with JARVIS project templates
- Use Debug Mode with JARVIS logging infrastructure
- Use Ask Mode for JARVIS capability discovery
- Use Manual Mode for JARVIS configuration files

### 3. Rules System

**Features**: Global Rules, Project Rules (.cursorrules), Pattern-Specific Rules (.mdc)

**JARVIS Integration**:
- ✅ Global Rules: JARVIS rules in Cursor Settings
- ✅ Project Rules: JARVIS `.cursorrules` file
- ⚠️ Pattern Rules: Create `.mdc` files for JARVIS file patterns

**Best Practices**:
- Use `.cursorrules` for JARVIS framework rules
- Create `.mdc` files for JARVIS compliance files
- Version control all rules in projects

### 4. Skills (Cursor 2.4)

**Status**: ✅ Integrated - See `Documentation/CURSOR-2.4-FEATURES.md`

**JARVIS Skills**:
- `jarvis-compliance-validator` - Compliance validation
- More skills to be created

### 5. Subagents (Cursor 2.4)

**Status**: ✅ Integrated - See `Documentation/CURSOR-2.4-FEATURES.md`

**JARVIS Subagents**:
- `security-auditor` - Security auditing
- More subagents to be created

### 6. Image Generation (Cursor 2.4)

**Status**: ✅ Integrated - See `Documentation/CURSOR-2.4-FEATURES.md`

**JARVIS Integration**:
- Use for UI mockups, architecture diagrams
- Save to `~/Cursor_Projects/Projects/{Project-Name}/assets/`

### 7. CLI Features

**Features**: Agent Mode, Ask Mode, Plan Mode, Manual Mode, Cloud Handoff

**JARVIS Integration**:
- ⚠️ Needs workflow integration
- ✅ All JARVIS tools accessible via CLI
- ⚠️ Cloud Handoff needs JARVIS context preservation

**Best Practices**:
- Use CLI for JARVIS automation
- Use Cloud Handoff for long-running JARVIS tasks

### 8. Enterprise Features

**Features**: Conversation Insights, Billing Groups, Service Accounts, Sandboxing, Shared Transcripts, Cursor Blame, Team Rules

**JARVIS Integration**:
- ⚠️ Requires Enterprise plan
- ⚠️ Needs JARVIS-specific integration
- ✅ Shared Transcripts enhance JARVIS documentation

**Best Practices**:
- Use Insights for JARVIS compliance reporting
- Use Service Accounts for JARVIS automation
- Use Sandboxing for JARVIS security

### 9. MCP Integration

**Features**: MCP Servers, MCP Tools, MCP Resources

**JARVIS Integration**:
- ✅ JARVIS is an MCP server
- ✅ 80+ JARVIS MCP tools available
- ⚠️ MCP Resources not yet implemented

**Best Practices**:
- Use JARVIS MCP tools via Cursor
- Run capability discovery to find tools
- Configure MCP servers properly

### 10. Hooks (Beta)

**Features**: Custom scripts to observe, control, and extend Agent loop

**JARVIS Integration**:
- ❌ Not yet integrated
- ⚠️ Needs implementation for JARVIS compliance

**JARVIS Hooks to Create**:
- `jarvis_audit_hook` - Log all agent actions
- `jarvis_secret_redaction_hook` - Redact secrets
- `jarvis_compliance_hook` - Track compliance actions
- `jarvis_project_organization_hook` - Enforce project organization

---

## Feature Mapping Reference

See `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md` for complete mapping of:
- Cursor features → JARVIS enhancements
- Cursor features → New JARVIS features
- Integration points
- Implementation priorities

---

## Enforcement Protocol

### Before Using ANY Cursor Feature

1. **Run Capability Discovery**:
   ```bash
   python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
   ```

2. **Check Feature Mapping**:
   - Read `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md`
   - Check if feature enhances existing JARVIS capability
   - Check if feature requires new JARVIS feature

3. **Verify Integration**:
   - Check if JARVIS tools/workflows exist for feature
   - Create missing workflows if needed
   - Document integration pattern

4. **Follow JARVIS Framework**:
   - Use JARVIS MCP tools when available
   - Follow JARVIS project organization
   - Respect JARVIS `.cursorrules`

---

## Implementation Checklist

### High Priority
- [ ] Hooks integration for JARVIS compliance
- [ ] Plan Mode workflows for JARVIS projects
- [ ] Debug Mode workflows for JARVIS troubleshooting
- [ ] CLI workflows for JARVIS automation
- [ ] Pattern-specific rules (.mdc) for JARVIS files

### Medium Priority
- [ ] Cloud Handoff workflows
- [ ] Conversation Insights integration
- [ ] MCP Resources implementation
- [ ] Enterprise features integration

### Low Priority
- [ ] Billing Groups integration
- [ ] Service Accounts setup
- [ ] Sandboxing configuration
- [ ] Cursor Blame analysis

---

## Resources

- **Comprehensive Mapping**: `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md`
- **Cursor 2.4 Features**: `Documentation/CURSOR-2.4-FEATURES.md`
- **Capability Discovery**: `Automation/capability-discovery.py`
- **JARVIS MCP Tools**: `jarvis-mcp-server/`

---

_Last Updated: 2026-01-23_
_Cursor Version: 2.4_
_JARVIS Framework Version: 2.0_
