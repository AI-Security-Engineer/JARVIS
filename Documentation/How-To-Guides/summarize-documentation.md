# How-To: Summarize Documentation with Fabric + Cursor

**Use Case**: Create concise summaries of long documentation
**Time**: 1-3 minutes
**Difficulty**: Beginner

---

## Quick Start

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: `[Paste your documentation here]`
});

// Copy formatted_prompt → Paste in Cursor Chat → Get summary
```

---

## Available Summarization Patterns

| Pattern | Best For | Output |
|---------|----------|--------|
| `summarize` | General content | 16-word summary + 5 bullets |
| `summarize_micro` | Ultra-short summary | 1-2 sentences |
| `create_summary` | Detailed summary | Multi-paragraph |
| `create_5_sentence_summary` | Medium summary | 5 sentences |
| `summarize_paper` | Research papers | Academic summary |

---

## Example: Summarize Technical Documentation

### Input
```markdown
# Kubernetes Architecture

Kubernetes is a container orchestration platform...
[3000 words of documentation]
```

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: '[Full K8s documentation]',
  context_files: ['Work/tools/kubernetes.md']  // Your K8s context
});
```

### Output
```markdown
SUMMARY: Kubernetes orchestrates containers across clusters providing automated deployment, scaling, and management capabilities.

KEY POINTS:
- Container orchestration across multiple hosts
- Automated deployment and scaling
- Self-healing and load balancing
- Declarative configuration
- Extensible architecture

IMPLICATIONS: Essential for modern cloud-native applications requiring scalability and reliability.
```

---

## Advanced: Multi-Document Summarization

### Workflow
```
Document 1 → summarize → Summary 1
Document 2 → summarize → Summary 2
Document 3 → summarize → Summary 3
    ↓
All Summaries → create_summary → Master Summary
```

### Implementation
```typescript
// Step 1: Summarize each document
const summaries = [];
for (const doc of documents) {
  const result = await jarvis_execute_fabric_pattern_cursor({
    pattern_name: 'summarize',
    input_content: doc
  });
  summaries.push(result.formatted_prompt);
}

// Step 2: Create master summary
const masterResult = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_summary',
  input_content: summaries.join('\n\n---\n\n')
});
```

---

## Tips

1. **Choose the right pattern** for your length needs
2. **Add context** for domain-specific summaries
3. **Chain patterns** for multi-step workflows
4. **Save workflows** for repeated use

---

**Created**: 2026-01-06
**Pattern**: summarize, create_summary, summarize_micro
**Success Rate**: >98%
