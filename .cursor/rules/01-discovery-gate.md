# Discovery Gate Enforcement Rule

**Priority**: CRITICAL
**Execution**: MANDATORY at START of every chat/conversation
**Compatibility**: Cursor IDE (interactive) + Cursor-Agent (automated)

---

## Purpose

Enforce capability discovery and user acknowledgement before ANY implementation work begins. Ensures:
1. Agent always checks existing capabilities first
2. User is aware of available tools/patterns before work starts
3. Framework-first approach is followed
4. No work proceeds without explicit user acknowledgement

---

## Execution Protocol

### Step 1: Run Discovery (Automatic)

At the START of every chat/conversation, agent MUST:

```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

**Logging**: All actions logged to `logs/capability-discovery.log`

### Step 2: Read Discovery Report

```typescript
const report = await jarvis_read_file({
  file_path: '.cursor/capability-report.json'
});
```

### Step 3: Format and Present Results

Agent MUST present discovery results in this format:

```
## 🔍 Capability Discovery Results

**Task**: [Brief description of current task]

### JARVIS MCP Tools Found:
- ✅ `jarvis_tool_name` - [description]
- ✅ `jarvis_tool_name` - [description]

### Fabric Patterns Found:
- ✅ `pattern_name` (relevance: X) - [description]
- ✅ `pattern_name` (relevance: X) - [description]

### PAI Infrastructure Found:
- ✅ Agent: `agent_name` - [description]
- ✅ Context: `context_name` - [description]

### Existing Scripts Found:
- ✅ `script_name.py` - [description]
- ✅ `workflow_name.yaml` - [description]

### Automation Capabilities Found (report.automation_capabilities):
- ✅ Contrast: `contrast_credentials.py`, `contrast_scan_create_project.py` — use for Contrast API auth and adding repos to Contrast Scan; see `.cursor/rules/05-contrast-security-integration.md`

### Proposed Approach:
[How I plan to use the discovered capabilities]

**⚠️ ACKNOWLEDGEMENT REQUIRED**
Please acknowledge that you've reviewed these findings before I proceed.
Type "acknowledged" or "proceed" to continue.
```

### Step 4: BLOCK Until Acknowledged

**Cursor IDE (Interactive)**:
- Agent presents results
- Agent explicitly requests acknowledgement
- Agent WAITS for user response
- Only proceeds after user types: "acknowledged", "proceed", "yes", or similar

**Cursor-Agent (Automated)**:
- Agent writes results to `.cursor/discovery-acknowledgement-required.md`
- Agent throws `DiscoveryGateError` to block execution
- Execution resumes only after acknowledgement flag is set in context

### Step 5: Proceed After Acknowledgement

Once acknowledged:
- Log acknowledgement timestamp
- Continue with implementation
- Reference discovered capabilities in work

---

## Enforcement

### Blocking Mechanism

**NO implementation work** until:
1. ✅ Discovery completed
2. ✅ Results presented to user
3. ✅ User explicitly acknowledges
4. ✅ Acknowledgement logged

### Error Handling

If discovery fails:
1. Log error to `logs/capability-discovery.log`
2. Present error to user
3. Offer fallback (manual discovery)
4. Still require acknowledgement before proceeding

### Validation Failures

If validation checks fail:
1. Present warnings to user
2. Still require acknowledgement
3. Note reduced confidence in capabilities
4. Proceed with caution

---

## Integration with Existing Rules

This rule **extends** `.cursor/rules/00-capability-discovery.md` by:
- Adding user acknowledgement requirement
- Adding blocking mechanism
- Supporting both interactive and automated modes

---

## Success Criteria

Discovery gate is successful when:
- ✅ Discovery script executes
- ✅ Results presented to user
- ✅ User acknowledges findings
- ✅ Acknowledgement logged
- ✅ Work proceeds with discovered capabilities

---

## Examples

### Example 1: Cursor IDE Chat

```
User: "Create a diagram"

Agent: [Runs discovery automatically]
Agent: [Presents discovery results]
Agent: "Please acknowledge that you've reviewed these findings."

User: "acknowledged"

Agent: [Proceeds with diagram creation using discovered tools]
```

### Example 2: Cursor-Agent Workflow

```
Workflow starts → Discovery runs → Results written to file →
Gate blocks → User reviews → User sets flag → Workflow continues
```

---

## Compliance

This rule ensures:
- **Framework-First**: Always check existing capabilities
- **Transparency**: User always knows what's available
- **Quality**: No work without proper discovery
- **Audit Trail**: All discovery and acknowledgements logged
