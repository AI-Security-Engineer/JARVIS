# Logging and Visibility Requirements

**Priority**: CRITICAL
**Compliance**: SDLC/SecDevOps Best Practices

## Rule

ALL operations MUST include:
1. **Logging**: Structured logs to `logs/` directory
2. **User Communication**: Clear, token-efficient status updates
3. **Error Handling**: Graceful failures with actionable messages
4. **Audit Trail**: Traceable actions for compliance

## Logging Standards

### Log Location
```
logs/
├── capability-discovery.log    # Discovery operations
├── agent-handoff.log           # Agent handoff operations
├── mcp-operations.log          # MCP tool calls
└── errors.log                  # All errors
```

### Log Format
```
TIMESTAMP - COMPONENT - LEVEL - MESSAGE
2026-01-07 10:30:15 - CapabilityDiscovery - INFO - Discovering tools...
2026-01-07 10:30:16 - CapabilityDiscovery - ERROR - Tool registry not found
```

### Log Levels
- **INFO**: Normal operations
- **WARNING**: Issues that don't prevent operation
- **ERROR**: Failures that prevent operation
- **CRITICAL**: System-level failures

## User Communication Standards

### Status Updates

**ALWAYS communicate:**
- What you're doing
- Progress indicators
- Results (success/warning/error)
- Next steps

**Format:**
```
🔍 Action in progress...
✓ Success message
⚠️ Warning message
❌ Error message
→ Next step
```

### Token Efficiency

Use concise, structured format:
```
✓ Tools: 80 (8 servers)
✓ Patterns: 234
⚠️ Registry: 35 days old
```

Not verbose:
```
I have discovered that there are 80 tools across 8 different servers.
The pattern count is 234 which matches expectations. However, I noticed
that the tool registry was last updated 35 days ago...
```

## Error Handling Standards

### Error Response Format
```typescript
{
  success: false,
  error: {
    code: 'ERROR_CODE',
    message: 'User-friendly message',
    details: 'Technical details',
    action: 'What user should do',
    logged_to: 'logs/errors.log'
  }
}
```

### Error Communication
```
❌ Discovery Failed
Reason: Tool registry not found
Action: Check if JARVIS_ROOT is set correctly
Log: logs/capability-discovery.log
```

## Audit Trail Requirements

### What to Log
- All capability discoveries
- All tool usage
- All agent handoffs
- All errors and warnings
- All user decisions

### Log Retention
- Keep logs for 90 days minimum
- Rotate logs weekly
- Compress old logs

## Compliance

This ensures:
- **SDLC**: Traceable development actions
- **SecDevOps**: Security audit trail
- **Debugging**: Clear error diagnosis
- **Transparency**: User always knows what's happening
