# Tool Search Troubleshooting Guide

**Version**: 1.0.0
**Date**: 2026-01-15

## Common Issues and Solutions

### Issue 1: Tool Search Not Working

**Symptoms**:
- Tools not discovered via search
- Fallback to synchronous tool loading
- No tool search tool in available tools

**Diagnosis**:
```bash
# Check model compatibility
echo $CURSOR_MODEL
echo $ANTHROPIC_MODEL

# Check feature flag
echo $JARVIS_TOOL_SEARCH_ENABLED

# Check logs
tail -f data/tool-search-logs/tool-search-*.log
```

**Solutions**:

1. **Model Not Supported**:
   - **Cause**: Model doesn't support tool search (e.g., Haiku)
   - **Solution**: Use Sonnet 4.0+ or Opus 4.0+. Tool search automatically falls back to synchronous loading for unsupported models.

2. **Feature Flag Disabled**:
   - **Cause**: `JARVIS_TOOL_SEARCH_ENABLED=disabled`
   - **Solution**: Set to `auto` or `enabled`:
     ```bash
     export JARVIS_TOOL_SEARCH_ENABLED=auto
     ```

3. **MCP Server Not Running**:
   - **Cause**: JARVIS MCP server not started
   - **Solution**: Restart Cursor IDE or MCP server

### Issue 2: Tools Not Discovered

**Symptoms**:
- Relevant tools not found in search results
- Search returns empty results
- Wrong tools discovered

**Diagnosis**:
```bash
# Check tool taxonomy
cat jarvis-mcp-server/tool-taxonomy.json | jq '.tool_categories'

# Check tool descriptions
grep -A 5 "name: \"jarvis_your_tool\"" jarvis-mcp-server/enhanced-tools.ts
```

**Solutions**:

1. **Query Too Generic**:
   - **Cause**: Query doesn't match tool descriptions
   - **Solution**: Use more specific queries with keywords:
     - ❌ "do something"
     - ✅ "create compliance documentation"
     - ✅ "query security vulnerabilities"
     - ✅ "register evidence for NIST control"

2. **Tool Description Missing Keywords**:
   - **Cause**: Tool description doesn't include relevant keywords
   - **Solution**: Enhance tool description (see `TOOL-DESCRIPTION-ENHANCEMENT-GUIDE.md`)

3. **Tool Not in Taxonomy**:
   - **Cause**: New tool not categorized
   - **Solution**: Add tool to `tool-taxonomy.json`

### Issue 3: Performance Degradation

**Symptoms**:
- Slow tool discovery
- High latency
- Timeout errors

**Diagnosis**:
```bash
# Check performance logs
tail -f data/tool-search-logs/performance.log

# Check analytics
cat data/tool-search-metrics.json | jq '.average_response_time_ms'
```

**Solutions**:

1. **Too Many Always-Loaded Tools**:
   - **Cause**: More than 5 always-loaded tools
   - **Solution**: Review and reduce always-loaded tools

2. **Tool Descriptions Too Long**:
   - **Cause**: Long descriptions increase search time
   - **Solution**: Optimize tool descriptions (keep under 500 characters)

3. **Network Latency**:
   - **Cause**: External MCP server latency
   - **Solution**: Check network connectivity, use local MCP servers when possible

### Issue 4: Model Compatibility Issues

**Symptoms**:
- Tool search disabled for certain models
- Inconsistent behavior across models

**Diagnosis**:
```bash
# Check model detection
grep "Model Compatibility" data/tool-search-logs/tool-search-*.log

# Check compatibility info
cat data/tool-search-logs/tool-search-*.log | jq 'select(.operation == "model_compatibility")'
```

**Solutions**:

1. **Model Not Detected**:
   - **Cause**: Model name not in supported list
   - **Solution**: Update `utils/model-compatibility.ts` with new model patterns

2. **Auto-Selector Choosing Unsupported Model**:
   - **Cause**: Cursor auto-selector chose Haiku or older model
   - **Solution**: Automatic fallback to synchronous loading (expected behavior)

### Issue 5: Backward Compatibility Issues

**Symptoms**:
- Existing tools not working
- Tool handlers failing
- Workflows broken

**Diagnosis**:
```bash
# Check tool definitions
grep "name:" jarvis-mcp-server/enhanced-tools.ts | head -20

# Check error logs
tail -f data/tool-search-logs/errors.log
```

**Solutions**:

1. **Tool Handler Missing**:
   - **Cause**: Tool handler not implemented in `index.ts`
   - **Solution**: Add handler to switch statement in `index.ts`

2. **Tool Definition Changed**:
   - **Cause**: Tool schema modified
   - **Solution**: Verify tool definition matches handler expectations

## Debugging Tools

### Scripts

**Check Tool Search Status**:
```bash
./scripts/check-tool-search-status.sh
```

**Test Tool Discovery**:
```bash
./scripts/test-tool-discovery.sh "create documentation"
```

**Analyze Search Patterns**:
```bash
./scripts/analyze-search-patterns.sh --days 7
```

**View Real-Time Metrics**:
```bash
./scripts/monitor-tool-search.sh
```

### Log Analysis

**View Recent Queries**:
```bash
cat data/tool-search-logs/tool-search-*.log | jq 'select(.operation == "tool_search_query")' | tail -20
```

**View Errors**:
```bash
cat data/tool-search-logs/tool-search-*.log | jq 'select(.level == "ERROR")' | tail -20
```

**View Performance Metrics**:
```bash
cat data/tool-search-metrics.json | jq '.average_response_time_ms'
```

## Diagnostic Checklist

Before reporting an issue, check:

- [ ] Model supports tool search (Sonnet 4.0+, Opus 4.0+)
- [ ] Feature flag is set correctly
- [ ] MCP server is running
- [ ] Tool taxonomy is loaded
- [ ] Logs show no errors
- [ ] Tool descriptions include keywords
- [ ] Query is specific enough

## Getting Help

1. **Check Documentation**:
   - User Guide: `Documentation/TOOL-SEARCH-USER-GUIDE.md`
   - Architecture: `Documentation/TOOL-SEARCH-ARCHITECTURE.md`
   - Implementation: `jarvis-mcp-server/TOOL-SEARCH-IMPLEMENTATION-COMPREHENSIVE.md`

2. **Review Logs**:
   - Main log: `data/tool-search-logs/tool-search-*.log`
   - Error log: `data/tool-search-logs/errors.log`
   - Performance log: `data/tool-search-logs/performance.log`

3. **Check Configuration**:
   - Config: `jarvis-mcp-server/config/tool-search-config.json`
   - Taxonomy: `jarvis-mcp-server/tool-taxonomy.json`
   - MCP Config: `~/.cursor/mcp.json`

## Error Codes

| Code | Meaning | Solution |
|------|---------|----------|
| MODEL_COMPATIBILITY_ERROR | Model doesn't support tool search | Use supported model or accept fallback |
| TOOL_SEARCH_ERROR | Tool search operation failed | Check logs, verify configuration |
| TOOL_DISCOVERY_ERROR | No tools found | Refine query, check tool descriptions |
| CONFIGURATION_ERROR | Invalid configuration | Check config files, use defaults |
| TAXONOMY_ERROR | Taxonomy load failed | Check taxonomy file, use default |

## Performance Targets

If performance is below targets:

- **Response Time**: Target <500ms, Acceptance <1s
- **Success Rate**: Target ≥95%, Acceptance ≥90%
- **Token Reduction**: Target ≥50%, Acceptance ≥40%

Check logs and analytics to identify bottlenecks.
