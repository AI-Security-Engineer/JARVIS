# Tool Search User Guide

**Version**: 1.0.0
**Date**: 2026-01-15
**Compliance**: NIST CSF 2.0, FFIEC

## Overview

JARVIS Tool Search enables dynamic tool discovery through natural language queries. Instead of loading all 92+ tools at startup, JARVIS discovers tools on-demand based on what you're trying to accomplish.

## How It Works

### Automatic Tool Discovery

When you describe what you want to do, JARVIS automatically searches for relevant tools:

**Example Queries**:
- "create compliance documentation" → Discovers `jarvis_create_compliant_documentation`
- "query security vulnerabilities" → Discovers security scanning tools
- "register evidence" → Discovers `jarvis_ecr_register_evidence`
- "create Jira issue" → Discovers `jarvis_jira_create_issue`
- "generate diagram" → Discovers `jarvis_generate_mermaid_diagram`

### Model Compatibility

Tool search automatically works with:
- ✅ Claude Sonnet 4.0+
- ✅ Claude Opus 4.0+
- ❌ Claude Haiku (automatic fallback to synchronous loading)

**Cursor Auto-Selector**: Fully compatible - JARVIS automatically detects which model is selected and enables/disables tool search accordingly.

## Benefits

### Context Efficiency
- **Before**: 10-20K tokens for all tool definitions
- **After**: Only 3-5 relevant tools loaded (50-70% reduction)

### Improved Accuracy
- **Before**: ~60-70% tool selection accuracy with large tool sets
- **After**: 85%+ accuracy with tool search

### Better Discoverability
- No need to know exact tool names
- Natural language queries work
- Tools discovered by intent

## Always-Loaded Tools

These 5 core tools are always available (not deferred):
1. `jarvis_read_file` - Read files
2. `jarvis_write_file` - Write files
3. `jarvis_get_current_time` - Get current time
4. `jarvis_list_directory` - List directories
5. `jarvis_web_search` - Web search

All other tools are discovered on-demand via tool search.

## Configuration

### Automatic Configuration

Tool search is automatically configured based on:
1. Model compatibility (detected at runtime)
2. Feature flag: `JARVIS_TOOL_SEARCH_ENABLED` (auto/enabled/disabled)

### Manual Configuration

Set environment variable:
```bash
export JARVIS_TOOL_SEARCH_ENABLED=auto  # Auto-detect (default)
export JARVIS_TOOL_SEARCH_ENABLED=enabled  # Force enable
export JARVIS_TOOL_SEARCH_ENABLED=disabled  # Force disable
```

### MCP Configuration

For external MCP servers, see `jarvis-mcp-server/MCP-TOOLSET-CONFIGURATION.md`.

## Usage Examples

### Example 1: Create Compliance Documentation

**Query**: "I need to create compliance documentation for a security project"

**Result**: JARVIS discovers `jarvis_create_compliant_documentation` and uses it automatically.

### Example 2: Security Vulnerability Analysis

**Query**: "Query security vulnerabilities from BigQuery"

**Result**: JARVIS discovers `jarvis_query_bigquery_security_events` and related security tools.

### Example 3: Evidence Registration

**Query**: "Register evidence for NIST CSF 2.0 control"

**Result**: JARVIS discovers `jarvis_ecr_register_evidence` and compliance tools.

## Troubleshooting

### Tool Search Not Working

**Symptoms**: Tools not discovered, fallback to synchronous loading

**Solutions**:
1. Check model: Must be Sonnet 4.0+ or Opus 4.0+
2. Check feature flag: `echo $JARVIS_TOOL_SEARCH_ENABLED`
3. Check logs: `data/tool-search-logs/tool-search-*.log`
4. Verify MCP server is running

### Tools Not Discovered

**Symptoms**: Relevant tools not found in search results

**Solutions**:
1. Try different query phrasings
2. Use more specific keywords (e.g., "compliance", "security", "documentation")
3. Check tool descriptions include relevant keywords
4. Review taxonomy: `jarvis-mcp-server/tool-taxonomy.json`

### Performance Issues

**Symptoms**: Slow tool discovery, high latency

**Solutions**:
1. Check log files for errors
2. Verify model compatibility
3. Review performance metrics in logs
4. Check network connectivity (for external MCP servers)

## Best Practices

1. **Use Natural Language**: Describe what you want to do, not tool names
2. **Be Specific**: Include domain keywords (security, compliance, documentation)
3. **Use Framework Names**: Mention NIST, FFIEC, PCI-DSS for compliance tools
4. **Use Service Names**: Mention Jira, Confluence, GitHub for integration tools

## Logs and Monitoring

### Log Locations
- Main log: `data/tool-search-logs/tool-search-YYYY-MM-DD.log`
- Error log: `data/tool-search-logs/errors.log`
- Performance log: `data/tool-search-logs/performance.log`

### Log Format
Structured JSON with:
- Timestamp
- Log level
- Operation
- Message
- Context (sanitized)
- Correlation ID

### Monitoring

Key metrics tracked:
- Tool search success rate
- Tool discovery latency
- Context token reduction
- Tool selection accuracy
- Model compatibility rate

## Support

For issues or questions:
1. Check troubleshooting guide: `jarvis-mcp-server/TOOL-SEARCH-IMPLEMENTATION-COMPREHENSIVE.md`
2. Review logs: `data/tool-search-logs/`
3. Check configuration: `jarvis-mcp-server/config/tool-search-config.json`
4. Review taxonomy: `jarvis-mcp-server/tool-taxonomy.json`

## References

- Implementation Plan: `jarvis-mcp-server/TOOL-SEARCH-IMPLEMENTATION-COMPREHENSIVE.md`
- MCP Configuration: `jarvis-mcp-server/MCP-TOOLSET-CONFIGURATION.md`
- Architecture: `jarvis-mcp-server/COMPREHENSIVE-IMPLEMENTATION-SUMMARY.md`
- Tool Taxonomy: `jarvis-mcp-server/tool-taxonomy.json`
