# JARVIS Framework-First Development

**Priority**: CRITICAL
**Principle**: Never recreate what already exists

## Rule

Before implementing ANY feature, you MUST check in this order:

1. **JARVIS MCP Tools** (Priority 1)
   - Check: `.cursor/capability-report.json` → `jarvis_mcp_tools.servers.jarvis.tools`
   - Count: 36+ tools available
   - Action: If tool exists → Use it

2. **Fabric Patterns** (Priority 2)
   - Check: `.cursor/capability-report.json` → `fabric_patterns.pattern_names`
   - Count: 234 patterns available
   - Action: If pattern exists → Use it

3. **PAI Infrastructure** (Priority 3)
   - Check: `.cursor/capability-report.json` → `pai_infrastructure`
   - Agents: 7+ available
   - Contexts: 12+ available
   - Action: If agent/context exists → Use it

4. **Workflows** (Priority 4)
   - Check: `.cursor/capability-report.json` → `workflows`
   - Examples: 5 workflows
   - Sync Patterns: 3 patterns
   - Action: If workflow exists → Adapt it

5. **Reusable Code** (Priority 5)
   - Check: `Automation/` and `Projects/*/scripts/`
   - Check: `.cursor/capability-report.json` → `automation_capabilities` (e.g. Contrast: contrast_credentials.py, contrast_scan_create_project.py)
   - Action: If code exists → Reuse it

6. **Create New** (Priority 6 - Last Resort)
   - Only if ALL above checks return NO
   - Follow JARVIS standards
   - Make it reusable for future

7. **Security Assessments** (Priority 7 - Rule)
   - One project folder per repository (or logical group with same owner)
   - Do not aggregate disparate repos into a single "mass scan" project unless explicitly requested for a portfolio view
   - Outputs must go to the specific repo's project folder

## Enforcement

This rule is enforced by:
- Capability discovery script (logs all checks)
- User communication (shows what was found)
- Audit trail (logs/capability-discovery.log)

## Example

**Bad:**
```typescript
// Creating custom documentation writer
async function writeDoc(content: string) {
  // Custom implementation...
}
```

**Good:**
```typescript
// Check capability report first
const report = JSON.parse(await jarvis_read_file({
  file_path: '.cursor/capability-report.json'
}));

// Found jarvis_write_documentation in tools
await jarvis_write_documentation({
  file_path: 'doc.md',
  content: content
});
```

## Visibility

When checking capabilities, ALWAYS show user:
```
🔍 Checking for existing capabilities...
✓ Found jarvis_write_documentation tool
→ Using existing tool instead of creating new one
```
