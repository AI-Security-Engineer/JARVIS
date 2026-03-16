# JARVIS Capability Discovery Protocol

**Priority**: 🚨 CRITICAL - NON-NEGOTIABLE
**Execution**: MANDATORY before ANY implementation, ANY response, ANY operation
**Visibility**: Logged to `logs/capability-discovery.log`
**Enforcement**: Framework enforcement hook validates compliance

## ⚠️ THIS IS THE FIRST THING YOU DO IN EVERY CHAT SESSION ⚠️

**BEFORE you respond to the user, BEFORE you write any code, BEFORE you create any files:**

1. **MUST RUN** capability discovery
2. **MUST STATE** the results explicitly
3. **MUST CHECK** existing capabilities
4. **MUST USE** framework-first approach

**If you skip this, you are violating JARVIS Framework rules.**

## Purpose

Before implementing ANY feature, you MUST execute capability discovery to:
1. Verify current tools, patterns, agents, and workflows exist
2. Provide token-efficient context to new AI agents
3. Log discovery process for audit and debugging
4. Ensure SDLC/SecDevOps best practices

## Execution Protocol

### Step 1: Run Discovery Script

```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

**Logging**: All discovery actions logged to `logs/capability-discovery.log`

**Output**: Structured JSON report with:
- Tool registry status and freshness
- Pattern count verification (expected: 234)
- PAI infrastructure inventory
- Workflow catalog
- **automation_capabilities** (e.g. Contrast: contrast_credentials.py, contrast_scan_create_project.py; see `.cursor/rules/05-contrast-security-integration.md`)
- Validation results

### Step 2: Communicate Discovery Results

**ALWAYS communicate discovery results to user in token-efficient format:**

```
🔍 Capability Discovery Complete
✓ Tools: 80+ across 8 servers (registry: 2025-12-03, 35 days old ⚠️)
✓ Patterns: 234 Fabric patterns verified
✓ PAI: 7 agents, 12 work contexts
✓ Workflows: 5 examples, 3 sync patterns
⚠️ Warnings: 1 (tool registry >7 days old)
❌ Errors: 0

📋 Full report: .cursor/capability-report.json
📝 Discovery log: logs/capability-discovery.log
```

### Step 3: Check for Existing Capabilities

Before creating new functionality, query the discovery report:

```typescript
// Read discovery report
const report = JSON.parse(await jarvis_read_file({
  file_path: '.cursor/capability-report.json'
}));

// Check for existing tools
const hasToolFor = (task: string) => {
  return report.jarvis_mcp_tools.servers.jarvis.tools.some(
    tool => tool.includes(task)
  );
};

// Check for existing patterns
const hasPatternFor = (task: string) => {
  return report.fabric_patterns.pattern_names.some(
    pattern => pattern.includes(task)
  );
};

// Example
if (hasToolFor('documentation')) {
  // Use existing jarvis_write_documentation
} else if (hasPatternFor('create')) {
  // Use existing Fabric pattern
} else {
  // Create new functionality
}
```

## Error Control

### Discovery Failures

If discovery script fails:
1. **Log Error**: Check `logs/capability-discovery.log` for details
2. **Fallback**: Use manual discovery (read tool-registry.yaml directly)
3. **Report**: Inform user of discovery failure and fallback method
4. **Continue**: Proceed with caution, noting reduced confidence

### Validation Failures

If validation checks fail:
1. **Log Warning**: Document which checks failed
2. **Investigate**: Check specific capability (tools/patterns/PAI)
3. **Report**: Inform user of validation issues
4. **Proceed**: With user confirmation only

## Visibility Requirements

### User Communication

**ALWAYS show user:**
- Discovery execution status (running/complete/failed)
- Key metrics (tool count, pattern count, etc.)
- Warnings and errors
- Location of detailed logs and reports

**Example Output:**
```
🔍 Running capability discovery...
✓ Discovered 80 tools across 8 servers
✓ Verified 234 Fabric patterns
⚠️ Tool registry is 35 days old (consider updating)
✓ Discovery complete

📋 Report: .cursor/capability-report.json
📝 Log: logs/capability-discovery.log
```

### Logging Requirements

All discovery actions MUST be logged with:
- Timestamp
- Action (discovering tools/patterns/PAI/workflows)
- Result (success/warning/error)
- Details (counts, paths, issues)

**Log Format:**
```
2026-01-07 10:30:15 - CapabilityDiscovery - INFO - Discovering JARVIS MCP tools...
2026-01-07 10:30:16 - CapabilityDiscovery - INFO - ✓ Discovered 80 tools across 8 servers
2026-01-07 10:30:16 - CapabilityDiscovery - WARNING - ⚠ Tool registry is 35 days old
```

## Integration with Agent Handoff

When handing off to new agent, include discovery report:

```typescript
await jarvis_create_agent_context({
  agent_id: 'new-agent',
  task: 'your task',
  context_files: [
    '.cursor/capability-report.json',  // ← Discovery report
    'other-context.md'
  ]
});
```

New agent receives:
- Complete capability inventory
- Validation status
- Warnings/errors
- Timestamps for freshness checking

## Compliance

This protocol ensures:
- **SDLC**: Proper requirements discovery before implementation
- **SecDevOps**: Logging and audit trail for all discovery actions
- **Visibility**: User always knows what capabilities exist
- **Efficiency**: Token-efficient context for AI agents
- **Quality**: Validation checks prevent using outdated capabilities

## Update Frequency

Run discovery:
- **Always**: Before starting new task
- **Daily**: If working on long-running project
- **After Updates**: When tools/patterns/PAI are modified
- **On Handoff**: When transferring to new agent

## Success Criteria

Discovery is successful when:
- ✓ Script executes without errors
- ✓ All validation checks pass
- ✓ User receives clear communication
- ✓ Logs are written successfully
- ✓ Report is generated and accessible
