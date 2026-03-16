# Fabric Tools Reference

**Created**: 2026-01-06
**Purpose**: Complete API reference for Fabric tools

---

## Overview

Fabric tools provide access to 234+ AI patterns for structured task execution with Cursor AI.

---

## Core Fabric Tools

### `jarvis_fabric_list_patterns`

**Description**: List all available Fabric patterns.

**Parameters**: None (optional `patterns_path`)

**Returns**:
```typescript
{
  patterns_path: string,
  patterns: Array<{
    name: string,
    path: string,
    full_name: string,
    has_system: boolean,
    has_user: boolean
  }>,
  count: number
}
```

**Example**:
```typescript
const patterns = await jarvis_fabric_list_patterns();
console.log(`Available patterns: ${patterns.count}`);
patterns.patterns.forEach(p => console.log(p.name));
```

---

### `jarvis_fabric_validate_pattern`

**Description**: Validate pattern structure and availability.

**Parameters**:
```typescript
{
  pattern_name: string,
  patterns_path?: string
}
```

**Returns**:
```typescript
{
  pattern_name: string,
  pattern_file: string,
  valid: boolean
}
```

**Example**:
```typescript
const validation = await jarvis_fabric_validate_pattern({
  pattern_name: 'analyze_paper'
});
console.log(`Pattern valid: ${validation.valid}`);
```

---

### `jarvis_search_patterns`

**Description**: Search patterns by query, returns ranked results.

**Parameters**:
```typescript
{
  query: string  // e.g., 'security analysis', 'code review'
}
```

**Returns**:
```typescript
{
  query: string,
  results: Array<{
    name: string,
    description: string,
    relevance_score: number
  }>,
  count: number
}
```

**Example**:
```typescript
const results = await jarvis_search_patterns({
  query: 'security analysis'
});

// Top results:
// - analyze_threat_report (score: 15)
// - analyze_incident (score: 12)
// - analyze_logs (score: 10)
```

---

### `jarvis_list_patterns_by_category`

**Description**: List patterns organized by category.

**Parameters**: None

**Returns**:
```typescript
{
  categories: {
    analysis: string[],
    extraction: string[],
    creation: string[],
    improvement: string[],
    review: string[],
    transformation: string[],
    other: string[]
  },
  total: number
}
```

**Example**:
```typescript
const categorized = await jarvis_list_patterns_by_category();
console.log(`Analysis patterns: ${categorized.categories.analysis.length}`);
console.log(`Creation patterns: ${categorized.categories.creation.length}`);
```

---

## Cursor AI Integration Tools

### `jarvis_execute_fabric_pattern_cursor`

**Description**: Execute Fabric pattern with Cursor AI. Returns formatted prompt ready for Cursor execution.

**Parameters**:
```typescript
{
  pattern_name: string,          // Pattern to use (required)
  input_content: string,         // Content to process (required)
  agent_name?: string,           // Optional PAI agent
  context_files?: string[],      // Optional context files
  model?: string,                // Suggested Cursor model
  custom_instructions?: string   // Additional instructions
}
```

**Returns**:
```typescript
{
  success: boolean,
  formatted_prompt: string,      // Ready for Cursor AI
  metadata: {
    pattern_used: string,
    agent_used?: string,
    context_files_loaded?: string[],
    model_suggested: string,
    prompt_length: number,
    timestamp: string
  },
  instructions_for_user: string
}
```

**Example**:
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: 'Long article text...',
  model: 'claude-3-5-sonnet'
});

// 1. Copy result.formatted_prompt
// 2. Paste into Cursor Chat
// 3. Get AI response
```

---

### `jarvis_fabric_pai_cursor_workflow`

**Description**: Execute complete Fabric + PAI + Cursor workflow.

**Parameters**:
```typescript
{
  pattern_name: string,      // Fabric pattern (required)
  input_content: string,     // Content to process (required)
  agent_name: string,        // PAI agent (required)
  context_files: string[],   // Context files (required)
  model?: string,            // Suggested model
  workflow_name?: string     // Workflow identifier
}
```

**Returns**:
```typescript
{
  success: boolean,
  formatted_prompt: string,
  metadata: {
    pattern_used: string,
    agent_used: string,
    context_files_loaded: string[],
    model_suggested: string,
    prompt_length: number,
    timestamp: string
  },
  instructions_for_user: string
}
```

**Example**:
```typescript
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: securityAlert,
  agent_name: 'security-analyst',
  context_files: [
    'Work/domains/security/threat-intel.md',
    'Work/domains/security/procedures.md'
  ],
  workflow_name: 'security-incident-analysis'
});
```

---

## Pattern Categories

### Analysis Patterns (40+)
- `analyze_paper` - Research papers
- `analyze_threat_report` - Security threats
- `analyze_incident` - Security incidents
- `analyze_code` - Code analysis
- `analyze_logs` - Log analysis
- `analyze_claims` - Claim verification
- `analyze_debate` - Debate analysis
- `analyze_email_headers` - Email analysis
- ...and 32 more

### Extraction Patterns (30+)
- `extract_wisdom` - Key insights
- `extract_ideas` - Actionable ideas
- `extract_recommendations` - Action items
- `extract_references` - Citations
- `extract_patterns` - Recurring themes
- `extract_questions` - Key questions
- `extract_poc` - Proof of concept
- ...and 23 more

### Creation Patterns (50+)
- `create_summary` - Summaries
- `create_report_finding` - Security findings
- `create_keynote` - Presentations
- `create_threat_model` - Threat models
- `create_design_document` - Design docs
- `create_mermaid_visualization` - Diagrams
- `create_prd` - Product requirements
- ...and 43 more

### Improvement Patterns (10+)
- `improve_writing` - General writing
- `improve_prompt` - AI prompts
- `improve_report_finding` - Security findings
- `improve_academic_writing` - Academic text
- ...and 6 more

### Review Patterns (8+)
- `review_code` - Code review
- `review_design` - Design review
- `rate_content` - Content rating
- `rate_value` - Value assessment
- ...and 4 more

### Transformation Patterns (6+)
- `convert_to_markdown` - To markdown
- `export_data_as_csv` - To CSV
- `translate` - Language translation
- ...and 3 more

---

## Pattern Structure

All patterns follow this structure:

```
pattern_name/
├── system.md    # Main pattern instructions
└── user.md      # Additional user guidance (optional)
```

**system.md format**:
```markdown
# IDENTITY and PURPOSE
[Who the AI should be]

# STEPS
[How to approach the task]

# OUTPUT
[What format to return]
```

---

## Error Handling

**Common Errors**:

```typescript
// Pattern not found
{
  error: "Pattern not found: pattern_name",
  tool: "jarvis_fabric_validate_pattern"
}

// Invalid pattern structure
{
  error: "Pattern structure invalid: reason",
  tool: "jarvis_fabric_validate_pattern"
}

// Execution error
{
  success: false,
  error: "Error message",
  metadata: { ... }
}
```

---

## Best Practices

### Pattern Selection
1. Use `jarvis_search_patterns` to find relevant patterns
2. Use `jarvis_list_patterns_by_category` to browse by type
3. Use `jarvis_fabric_validate_pattern` before execution
4. Read pattern content to understand output format

### Execution
1. Provide complete input content
2. Add relevant context files
3. Use appropriate agent
4. Specify model if needed
5. Review formatted prompt before sending to Cursor

### Optimization
1. Cache pattern content for repeated use
2. Reuse formatted prompts for similar inputs
3. Save successful workflows
4. Monitor execution time

---

## Pattern Naming Conventions

**Prefixes**:
- `analyze_*` - Analysis tasks
- `extract_*` - Extraction tasks
- `create_*` - Creation tasks
- `improve_*` - Improvement tasks
- `review_*` - Review tasks
- `rate_*` - Rating tasks
- `summarize_*` - Summarization tasks
- `t_*` - Therapy/personal development patterns

---

## Integration with PAI

### Combining Fabric + PAI

```typescript
// Method 1: Pattern with context
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_paper',
  input_content: paperText,
  context_files: ['Work/domains/research/ai-context.md']
});

// Method 2: Pattern with agent
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'review_code',
  input_content: codeText,
  agent_name: 'code-reviewer'
});

// Method 3: Full workflow (pattern + agent + context)
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: alertText,
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
});
```

---

## Further Reading

- [Pattern Catalog](Pattern-Catalog.md) - All 234 patterns
- [Cursor Bridge Reference](Cursor-Bridge-Reference.md) - Bridge API
- [Agent Reference](Agent-Reference.md) - Agent documentation

---

**Created**: 2026-01-06
**Version**: 1.0
**Patterns**: 234 total
