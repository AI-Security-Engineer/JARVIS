# FAQ: PAI + Fabric + Cursor AI

**Created**: 2026-01-06
**Updated**: 2026-01-06

---

## General Questions

### Q: What's the difference between PAI, Fabric, and Cursor AI?

**A**:
- **Cursor AI**: The AI models (Claude, GPT-4) that do the thinking
- **Fabric**: Reusable prompts (patterns) for consistent, quality output
- **PAI**: Context and agent management system that provides knowledge

Think of it as:
- Cursor AI = The brain
- Fabric = The instructions
- PAI = The knowledge

### Q: Do I need all three?

**A**: No! Use what you need:
- **Just Cursor AI**: Quick questions, interactive work
- **Cursor + Fabric**: Structured, repeatable tasks
- **Cursor + PAI**: Domain-specific, expert responses
- **All three**: Complex workflows, high-stakes work

### Q: Which should I start with?

**A**: Start simple, add complexity:
1. Week 1: Use Cursor AI directly
2. Week 2: Add Fabric patterns for common tasks
3. Week 3: Add PAI context for your domain
4. Week 4: Create specialized agents
5. Month 2+: Build automated workflows

---

## Setup Questions

### Q: How long does setup take?

**A**:
- Basic setup: 5 minutes
- First pattern execution: 2 minutes
- Creating first agent: 10 minutes
- Full workflow: 30 minutes

### Q: Do I need to install Fabric CLI?

**A**: No! JARVIS MCP tools work without Fabric CLI. The CLI is optional for advanced use.

### Q: Do I need local AI services running?

**A**: No! You're using Cursor's AI models. Local AI is optional for offline work.

### Q: Where are patterns stored?

**A**: Two locations:
- JARVIS patterns: `JARVIS/Integrations/fabric-mcp-server/patterns/` (234 patterns)
- Fabric CLI patterns: `~/.config/fabric/patterns/` (233 patterns)

Both work fine!

---

## Usage Questions

### Q: How do I choose the right pattern?

**A**:
1. Use `jarvis_search_patterns({ query: 'your task' })`
2. Or browse by category: `jarvis_list_patterns_by_category()`
3. Or check [Pattern Catalog](Reference/Pattern-Catalog.md)

**Quick guide**:
- Need to understand? → `analyze_*`
- Need to extract? → `extract_*`
- Need to create? → `create_*`
- Need to improve? → `improve_*`

### Q: How do I use a pattern?

**A**: Three steps:
```typescript
// 1. Execute pattern
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: 'Your text'
});

// 2. Copy result.formatted_prompt
// 3. Paste into Cursor Chat
```

### Q: Can I customize patterns?

**A**: Yes! Two ways:
1. Add `custom_instructions` parameter
2. Create your own pattern (see [Custom Pattern Creation](How-To-Guides/custom-pattern-creation.md))

### Q: How do I create context files?

**A**:
```typescript
await jarvis_pai_manage_context({
  action: 'write',
  context_path: 'Work/mycontext.md',
  content: '# My Context\n\n...'
});
```

Or create manually in: `Integrations/PAI/Context/Work/`

### Q: How do I create agents?

**A**:
```typescript
await jarvis_pai_manage_agent({
  action: 'create',
  agent_name: 'my-agent',
  agent_content: '[Agent markdown]'
});
```

Or create manually in: `Integrations/PAI/Agents/`

---

## Workflow Questions

### Q: Can I chain multiple patterns?

**A**: Yes! Execute patterns sequentially:
```typescript
// Step 1
const analysis = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_paper',
  input_content: paper
});
// → Paste in Cursor → Get result

// Step 2
const wisdom = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: '[Result from Step 1]'
});
// → Paste in Cursor → Get insights
```

### Q: Can I save workflows?

**A**: Yes! Save as YAML or TypeScript function. See [Workflow Automation](How-To-Guides/workflow-automation.md).

### Q: How do I handle errors?

**A**: All tools return structured errors. Check `success` field:
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({...});
if (!result.success) {
  console.error(result.error);
}
```

---

## Performance Questions

### Q: How long does execution take?

**A**:
- Pattern loading: < 1 second
- Context loading: < 2 seconds
- Prompt formatting: < 1 second
- Cursor AI execution: 5-30 seconds (depends on complexity)
- **Total**: Usually < 35 seconds

### Q: Can I speed it up?

**A**: Yes:
1. Load less context
2. Use simpler patterns
3. Cache formatted prompts
4. Use faster models (gpt-4o-mini)

### Q: Does it work offline?

**A**: Partially:
- Pattern/context loading: ✅ Works offline
- Cursor AI execution: ❌ Requires internet (Cursor AI is cloud-based)

---

## Troubleshooting

### Q: Pattern not found error?

**A**:
1. Check pattern name: `jarvis_fabric_list_patterns()`
2. Verify spelling
3. Use exact name (case-sensitive)

### Q: Context file not found?

**A**:
1. Use full path: `Work/domains/security/threat-intel.md`
2. Or absolute path: `Integrations/PAI/Context/Work/...`
3. List files: `jarvis_pai_manage_context({ action: 'list' })`

### Q: Agent not found?

**A**:
1. List agents: `jarvis_pai_manage_agent({ action: 'list' })`
2. Check spelling
3. Create agent if needed

### Q: Poor quality output?

**A**:
1. Add more context
2. Use more specific pattern
3. Try different agent
4. Improve input quality
5. Add custom instructions

### Q: Prompt too long?

**A**:
1. Reduce context files
2. Use summary context
3. Split into multiple queries

---

## Advanced Questions

### Q: Can I use with other AI models?

**A**: The formatted prompts work with any AI! Copy the `formatted_prompt` and use with:
- ChatGPT
- Claude.ai
- Local AI models
- Any AI interface

### Q: Can I integrate with CI/CD?

**A**: Yes! Use JARVIS MCP tools in automation scripts. See [Workflow Automation](How-To-Guides/workflow-automation.md).

### Q: Can teams share context/agents?

**A**: Yes! Store in git, share repository. Everyone gets same context and agents.

### Q: How do I version control?

**A**:
```bash
cd JARVIS/Integrations/PAI
git add Context/ Agents/
git commit -m "Update security context"
git push
```

---

## Best Practices Questions

### Q: How often should I update context?

**A**:
- Critical context: Weekly
- Domain context: Monthly
- Project context: As needed
- Tool context: When tools change

### Q: How many agents should I create?

**A**: Start with 3-5 specialized agents:
- Your primary role (e.g., security-analyst)
- Secondary role (e.g., code-reviewer)
- Support roles (e.g., technical-writer)

Don't create too many! Specialize, don't proliferate.

### Q: Should I customize patterns?

**A**: Only if:
- You use it frequently (>10 times)
- Existing patterns don't fit
- You have specific requirements
- You want team standards

Otherwise, use existing patterns!

---

## Integration Questions

### Q: Does this work with JARVIS workflows?

**A**: Yes! PAI + Fabric integrate with JARVIS synchronization engine, agent handoffs, and other JARVIS features.

### Q: Can I use with other MCP servers?

**A**: Yes! The Cursor AI Bridge returns formatted prompts that work with any AI interface.

### Q: Does it work in VS Code?

**A**: The patterns and context work anywhere. The JARVIS MCP tools require Cursor, but you can use patterns manually in VS Code.

---

## Cost Questions

### Q: Does this cost money?

**A**:
- JARVIS MCP tools: Free
- Fabric patterns: Free
- PAI context/agents: Free
- Cursor AI execution: Included with Cursor subscription

### Q: Are there API costs?

**A**: No! You're using Cursor's AI (included in subscription), not external APIs.

---

## Support Questions

### Q: Where do I get help?

**A**:
1. Read [Quick-Start Guide](Quick-Start-PAI-Fabric-Cursor.md)
2. Check [How-To Guides](How-To-Guides/)
3. Review [Reference Docs](Reference/)
4. Check this FAQ

### Q: How do I report issues?

**A**: Create issue in JARVIS repository with:
- What you tried
- What happened
- Error messages
- Expected behavior

### Q: Can I contribute patterns/agents?

**A**: Yes! Create PR with:
- New pattern/agent
- Documentation
- Usage examples
- Test results

---

## Quick Answers

**Q**: What's the fastest way to get started?
**A**: Read [Quick-Start Guide](Quick-Start-PAI-Fabric-Cursor.md) (5 minutes)

**Q**: What's the most useful pattern?
**A**: `summarize` - works for almost everything

**Q**: What's the most useful agent?
**A**: Create one for YOUR primary role

**Q**: Should I use PAI or Fabric first?
**A**: Start with Fabric (simpler), add PAI later

**Q**: Is this production-ready?
**A**: Yes! All tools tested and documented

---

**Created**: 2026-01-06
**Questions**: 35+ answered
**Status**: Comprehensive FAQ
