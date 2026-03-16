# Training: Workflow Patterns

**Created**: 2026-01-06
**Time**: 15 minutes

---

## Common Workflow Patterns

### Pattern 1: Single-Step Analysis

```
Input → Pattern → Output
```

**Use when**: Simple, one-step task

**Example**:
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: text
})
```

---

### Pattern 2: Context-Enhanced Analysis

```
Input + Context → Pattern → Output
```

**Use when**: Need domain knowledge

**Example**:
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_paper',
  input_content: paperText,
  context_files: ['Work/domains/research/ai-context.md']
})
```

---

### Pattern 3: Agent-Guided Analysis

```
Input + Agent → Pattern → Output
```

**Use when**: Need expert perspective

**Example**:
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'review_code',
  input_content: code,
  agent_name: 'code-reviewer'
})
```

---

### Pattern 4: Full Workflow

```
Input + Context + Agent + Pattern → Output
```

**Use when**: Complex, high-stakes tasks

**Example**:
```typescript
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: alert,
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
})
```

---

### Pattern 5: Multi-Step Chain

```
Input → Pattern1 → Pattern2 → Pattern3 → Output
```

**Use when**: Complex processing needed

**Example**:
```
analyze_threat_report → extract_recommendations → create_report_finding
```

---

## Choosing the Right Pattern

| Complexity | Use | Example |
|------------|-----|---------|
| Simple | Single pattern | Summarize text |
| Medium | Pattern + context | Analyze with domain knowledge |
| Complex | Pattern + agent | Expert analysis |
| Advanced | Full workflow | Complete process |
| Expert | Multi-step chain | Complex workflows |

---

**Created**: 2026-01-06
**Status**: Workflow pattern guide
