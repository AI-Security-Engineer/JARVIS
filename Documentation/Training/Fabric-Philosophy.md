# Training: Fabric Philosophy

**Created**: 2026-01-06
**Time**: 10 minutes

---

## What is Fabric?

**Fabric** = Reusable AI prompts (patterns) for common tasks.

---

## Core Idea

**Don't write prompts from scratch. Use proven patterns.**

Bad:
```
User: "Can you summarize this?"
AI: [Variable quality response]
```

Good:
```
User: [Uses 'summarize' pattern]
AI: [Consistent, structured summary]
```

---

## Why Patterns Work

1. **Consistency**: Same prompt every time
2. **Quality**: Community-tested and refined
3. **Reusability**: Write once, use forever
4. **Shareability**: Team uses same patterns
5. **Composability**: Chain patterns together

---

## Pattern Types

- **analyze_*** - Understand content
- **extract_*** - Get specific info
- **create_*** - Generate new content
- **improve_*** - Enhance existing content
- **review_*** - Evaluate quality

---

## Using Patterns

```typescript
// Simple
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: 'Your text'
})

// With context
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_paper',
  input_content: 'Paper text',
  context_files: ['Work/research-context.md']
})

// Full workflow
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: 'Alert',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
})
```

---

**Created**: 2026-01-06
**Next**: [Context Management](Context-Management.md)
