---
name: jarvis-debug-mode-workflow
description: Use Cursor Debug Mode with JARVIS Framework for troubleshooting and bug fixing. Use when encountering errors, test failures, or runtime issues. Integrates Debug Mode with JARVIS logging infrastructure and error tracking.
---

# JARVIS Debug Mode Workflow Skill

Integrates Cursor Debug Mode with JARVIS Framework for comprehensive debugging and troubleshooting.

## When to Use

- Encountering runtime errors
- Test failures
- Debugging security issues
- Troubleshooting compliance validation
- Investigating system issues

## Instructions

### Step 1: Activate Debug Mode

In Cursor, activate Debug Mode:
- **Keyboard**: Enable Debug Mode in agent settings
- **Or**: Request debug mode in chat: "Debug this issue"

### Step 2: Gather Runtime Logs

Debug Mode provides runtime logs. Integrate with JARVIS logging:

- **JARVIS Logs**: Check `Shared-Outputs/logs/` for JARVIS-specific logs
- **Capability Discovery Logs**: Check `logs/capability-discovery.log`
- **Error Logs**: Check application-specific error logs

### Step 3: Use JARVIS Tools for Analysis

Use JARVIS MCP tools to analyze issues:

- **Read Files**: `jarvis_read_file` to examine code
- **Search Documentation**: `jarvis_search_cursor_docs` for Cursor-specific issues
- **Check Settings**: `jarvis_get_cursor_settings` for configuration issues
- **Review History**: `jarvis_access_chat_history` for previous context

### Step 4: Reproduce Issue

Debug Mode helps reproduce issues:

- Review runtime logs provided by Debug Mode
- Check JARVIS logs for related errors
- Verify JARVIS configuration
- Test with JARVIS capability discovery

### Step 5: Fix and Validate

After identifying root cause:

- Fix using JARVIS MCP tools
- Validate fix with JARVIS testing tools
- Register evidence in ECR if compliance-related
- Document fix in project documentation

### Step 6: Document Resolution

Document the debugging process:

- Use `jarvis_write_documentation` to document issue
- Include root cause analysis
- Document fix and validation
- Add to project troubleshooting guide

## Best Practices

1. **Check JARVIS Logs First**: Often issues are logged in JARVIS logs
2. **Use Capability Discovery**: Ensure all tools are available
3. **Document Process**: Document debugging steps for future reference
4. **Register Evidence**: If compliance-related, register in ECR
5. **Follow JARVIS Standards**: Use JARVIS project organization

## Debugging Checklist

- [ ] Check JARVIS logs (`Shared-Outputs/logs/`)
- [ ] Run capability discovery to verify tools
- [ ] Check Cursor settings for configuration issues
- [ ] Review runtime logs from Debug Mode
- [ ] Use JARVIS tools to investigate
- [ ] Document root cause
- [ ] Fix and validate
- [ ] Document resolution

## Resources

- **JARVIS Logs**: `Shared-Outputs/logs/`
- **Capability Discovery**: `Automation/capability-discovery.py`
- **JARVIS MCP Tools**: `jarvis-mcp-server/`
- **Documentation**: `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md`
