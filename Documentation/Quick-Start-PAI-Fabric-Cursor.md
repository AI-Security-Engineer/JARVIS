# Quick-Start: PAI + Fabric + Cursor AI
**Time to Complete**: 5 minutes
**Created**: 2026-01-06

---

## What You'll Learn

In 5 minutes, you'll:
1. ✅ Execute your first Fabric pattern with Cursor AI
2. ✅ Use PAI context to enhance AI responses
3. ✅ Combine Fabric + PAI for powerful workflows

---

## Prerequisites Check

Before starting, verify you have:
- ✅ Cursor IDE installed and running
- ✅ JARVIS MCP server configured
- ✅ Fabric patterns imported (234 patterns)
- ✅ PAI directory structure in place

**Quick Verification**:
```typescript
// Run in Cursor
jarvis_fabric_list_patterns()
// Should show 234 patterns

jarvis_pai_manage_agent({ action: 'list' })
// Should show available agents
```

---

## Step 1: Your First Fabric Pattern (2 minutes)

### Execute a Simple Pattern

```typescript
// Use the summarize pattern
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: `
    Artificial Intelligence is transforming how we work.
    Large language models can understand context, generate code,
    and assist with complex reasoning tasks. The key is providing
    good prompts and context.
  `
});

// Copy the formatted_prompt from result
// Paste into Cursor Chat
// Cursor AI will execute and return a summary
```

**What Happens**:
1. JARVIS loads the `summarize` Fabric pattern
2. Combines pattern with your input
3. Returns formatted prompt
4. You paste into Cursor Chat
5. Cursor AI executes using its models
6. You get a structured summary

**Expected Output**:
- 16-word summary
- 5 key bullet points
- One sentence about implications

---

## Step 2: Add PAI Context (1 minute)

### Use Context to Enhance Results

```typescript
// Execute pattern with context
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_paper',
  input_content: '[Your paper text here]',
  context_files: ['Work/jarvis-integration-testing.md']
});

// Copy formatted_prompt
// Paste into Cursor Chat
// Get context-aware analysis
```

**What's Different**:
- Cursor AI now has background context
- Results are more relevant to your work
- Analysis considers your specific domain

---

## Step 3: Use a Specialized Agent (2 minutes)

### Combine Pattern + Agent + Context

```typescript
// Full workflow with agent
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: '[Security alert or threat report]',
  agent_name: 'security-analyst',  // Specialized agent
  context_files: [
    'Work/domains/security/threat-intel.md',
    'Work/projects/current/security-context.md'
  ]
});

// Copy formatted_prompt
// Paste into Cursor Chat
// Get expert security analysis
```

**What You Get**:
- Security expert perspective (from agent)
- Relevant threat intelligence (from context)
- Structured analysis (from pattern)
- Cursor AI execution (using Claude/GPT-4)

---

## Quick Reference Commands

### List All Patterns
```typescript
jarvis_fabric_list_patterns()
```

### Search for Patterns
```typescript
jarvis_search_patterns({ query: 'security analysis' })
```

### List by Category
```typescript
jarvis_list_patterns_by_category()
```

### Execute Pattern (Simple)
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: 'Your content here'
})
```

### Execute with Agent
```typescript
jarvis_query_pai_cursor({
  prompt: 'Your question here',
  agent_name: 'test-agent',
  context_files: ['Work/jarvis-integration-testing.md']
})
```

### Full Workflow
```typescript
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_paper',
  input_content: 'Paper text',
  agent_name: 'researcher',
  context_files: ['Work/research-context.md']
})
```

---

## Common Patterns to Try

### For Security Work
- `analyze_threat_report` - Analyze security threats
- `analyze_incident` - Incident analysis
- `create_report_finding` - Create security findings
- `analyze_logs` - Log analysis

### For Code Work
- `explain_code` - Understand code
- `review_code` - Code review
- `coding_master` - Advanced coding help
- `create_design_document` - Design docs

### For Documentation
- `summarize` - Summarize content
- `improve_writing` - Improve text
- `create_summary` - Create summaries
- `extract_wisdom` - Extract insights

### For Research
- `analyze_paper` - Analyze papers
- `extract_wisdom` - Extract insights
- `extract_references` - Extract citations
- `summarize_paper` - Summarize papers

---

## Troubleshooting

### Issue: Pattern not found
**Solution**: Check pattern name
```typescript
jarvis_fabric_list_patterns()
// Find correct pattern name
```

### Issue: Context file not found
**Solution**: Use full path
```typescript
// Instead of: 'jarvis-integration-testing.md'
// Use: 'Work/jarvis-integration-testing.md'
```

### Issue: Agent not found
**Solution**: List available agents
```typescript
jarvis_pai_manage_agent({ action: 'list' })
```

### Issue: Prompt too long
**Solution**: Reduce context files or use summary

---

## Next Steps

### Learn More
1. Read [How-To Guides](How-To-Guides/) for specific use cases
2. Review [Pattern Catalog](Reference/Pattern-Catalog.md) for all patterns
3. Study [PAI Concepts](Training/PAI-Concepts.md) for deeper understanding

### Create Your Own
1. Create custom agent for your domain
2. Add context files for your projects
3. Build workflows for common tasks
4. Share with team

### Advanced Usage
1. Chain multiple patterns
2. Create custom patterns
3. Build automation workflows
4. Integrate with other tools

---

## Success Checklist

After completing this quick-start, you should be able to:
- ✅ Execute Fabric patterns with Cursor AI
- ✅ Load and use PAI context
- ✅ Use specialized agents
- ✅ Combine patterns + agents + context
- ✅ Find patterns for your needs
- ✅ Troubleshoot common issues

---

## Quick Wins

### 5-Second Summary
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: '[paste long text]'
})
```

### 10-Second Code Explanation
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'explain_code',
  input_content: '[paste code]'
})
```

### 30-Second Security Analysis
```typescript
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: '[security alert]',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
})
```

---

## Help and Support

### Documentation
- [How-To Guides](How-To-Guides/) - Specific use cases
- [Reference Docs](Reference/) - Complete API documentation
- [Training Materials](Training/) - Conceptual guides
- [FAQ](FAQ.md) - Common questions

### Examples
- [Workflow Examples](../Examples/Workflows/) - Complete workflows
- [Agent Templates](../Integrations/PAI/Agents/templates/) - Agent templates
- [Context Templates](../Integrations/PAI/Context/templates/) - Context templates

---

**Congratulations!** You're now ready to use PAI + Fabric + Cursor AI! 🎉

**Next**: Try the [Security Analysis How-To](How-To-Guides/analyze-security-report.md) or [Code Review How-To](How-To-Guides/extract-code-insights.md)

---

**Created**: 2026-01-06
**Status**: Quick-start guide for immediate productivity
**Time**: 5 minutes to first success
