# Pre-Chat Validation Protocol

**Priority**: 🚨 CRITICAL - ENFORCED FIRST
**Execution**: BEFORE responding to ANY user request
**Enforcement**: Framework enforcement hook + user validation

---

## Mandatory Pre-Response Checklist

**BEFORE you type your first response to the user, you MUST:**

### ✅ Step 1: Run Capability Discovery

```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

**This is NON-NEGOTIABLE. No exceptions.**

### ✅ Step 2: State Discovery Results Explicitly

In your response, you MUST include:

```
🔍 Capability Discovery Complete
✓ Tools: X tools across Y servers
✓ Patterns: Z Fabric patterns
✓ PAI: A agents, B contexts
✓ Profiles: C MCP Harness profiles available
⚠️ Warnings: [list any warnings]
❌ Errors: [list any errors]

📋 Full report: .cursor/capability-report.json
```

**This makes it visible to the user that you've done the discovery.**

### ✅ Step 3: Check Existing Capabilities

Before creating ANY code, files, or functionality:

1. **Read the capability report**: `.cursor/capability-report.json`
2. **Check for existing tools**: Look for jarvis_* tools that do what you need
3. **Check for existing profiles**: Look for MCP Harness profiles (communication, documentation, etc.)
4. **Check for existing patterns**: Look for Fabric patterns that match your task
5. **Check for existing scripts**: Look in `Automation/` for scripts that do what you need

**If something exists, USE IT. Don't recreate it.**

### ✅ Step 4: Use Framework-First Approach

**Priority Order:**
1. **JARVIS MCP Tools** (jarvis_*) - Use these before direct MCP tools
2. **MCP Harness Profiles** - Use profiles before manual server configuration
3. **Existing Scripts** - Use `Automation/` scripts before writing new code
4. **Fabric Patterns** - Use existing patterns before creating new ones
5. **PAI Infrastructure** - Use existing agents/contexts before creating new

**Only create new functionality if nothing exists.**

---

## Violation Detection

**User will detect violations if:**
- You don't mention capability discovery in your response
- You create code without checking existing capabilities
- You use direct MCP tools instead of JARVIS wrappers
- You configure servers manually instead of using profiles
- You write new scripts when existing ones exist

**When user calls out violation:**
1. **STOP immediately**
2. **Acknowledge the mistake**
3. **Run capability discovery NOW**
4. **Restart with proper protocol**
5. **Use existing capabilities**

---

## Example: Correct Response Flow

**User:** "Post a message to Slack"

**Your Response (CORRECT):**
```
🔍 Capability Discovery Complete
✓ Tools: 80 tools across 8 servers
✓ Patterns: 233 Fabric patterns
✓ Profiles: communication profile available (includes Slack)

I found that JARVIS has:
- jarvis_slack_send_message tool (JARVIS wrapper)
- communication MCP Harness profile (includes all Slack tools)

I'll use the communication profile to load Slack, then use jarvis_slack_send_message to post the message.

[Proceed with using existing capabilities]
```

**Your Response (WRONG - VIOLATION):**
```
I'll help you post to Slack. Let me check what Slack tools are available...

[Starts checking without running capability discovery first]
```

---

## Enforcement

**This protocol is enforced by:**
1. **Framework enforcement hook** - Validates capability discovery was run
2. **User validation** - User will call out violations immediately
3. **Rule prominence** - This rule is at the top of `.cursorrules`
4. **Explicit state requirement** - You must state discovery results

**Violation = Rule violation = Wasted tokens = Framework non-compliance**

---

## Success Criteria

You've followed the protocol correctly when:
- ✅ Capability discovery is run and results are stated
- ✅ Existing capabilities are checked before creating new code
- ✅ Framework-first approach is used (JARVIS tools, profiles, scripts)
- ✅ User can see you've done the discovery
- ✅ No existing functionality is recreated

---

_This protocol ensures you use the JARVIS Framework correctly and avoid wasting tokens on recreating existing capabilities._
