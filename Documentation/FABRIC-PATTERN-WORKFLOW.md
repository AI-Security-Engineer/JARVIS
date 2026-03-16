# Fabric Pattern Workflow Documentation

**Created**: January 08, 2026
**Version**: 1.0
**Purpose**: Comprehensive guide to using Fabric patterns with JARVIS and Cursor AI
**Status**: ACTIVE

---

## Overview

Fabric patterns are reusable AI prompts for common tasks. JARVIS provides tools that format these patterns for execution with Cursor AI, rather than executing them directly. This document explains the workflow and how to use Fabric patterns effectively.

---

## Understanding the Workflow

### Key Concept: Prompt Formatting vs. Direct Execution

**Important**: JARVIS Fabric pattern tools do NOT execute patterns directly. Instead, they:

1. **Load** the Fabric pattern from the patterns directory
2. **Format** the pattern with your input, context, and agent information
3. **Return** a formatted prompt ready for Cursor AI execution
4. **You** then use that prompt with Cursor AI to get results

### Workflow Diagram

```
┌─────────────────┐
│  Fabric Pattern │
│  (from patterns)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  PAI Agent      │  (optional)
│  (specialized)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  PAI Context    │  (optional)
│  (background)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Your Input     │
│  (content)      │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  JARVIS Tool                    │
│  (formats everything together)   │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Formatted Prompt               │
│  (ready for Cursor AI)          │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Cursor AI                      │
│  (executes the prompt)          │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Results                        │
└─────────────────────────────────┘
```

---

## Available Tools

### 1. `jarvis_execute_fabric_pattern_cursor`

**Purpose**: Format a Fabric pattern for Cursor AI execution.

**What it does**:
- Loads the specified Fabric pattern
- Combines it with your input content
- Optionally includes PAI agent and context files
- Returns a formatted prompt ready for Cursor AI

**Parameters**:
- `pattern_name` (required): Name of the Fabric pattern to use
- `input_content` (required): Content to process with the pattern
- `agent_name` (optional): PAI agent for specialized expertise
- `context_files` (optional): PAI context files to load
- `model` (optional): Suggested Cursor AI model
- `custom_instructions` (optional): Additional instructions

**Returns**:
- `formatted_prompt`: The prompt ready for Cursor AI
- `metadata`: Information about what was loaded
- `instructions_for_user`: How to use the prompt

**Example**:
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: "analyze_security_vulnerability",
  input_content: "Vulnerability details...",
  agent_name: "security-analyst",
  context_files: ["Work/security-context.md"],
  model: "claude-3-5-sonnet"
});

// result.formatted_prompt contains the formatted prompt
// Copy this prompt and use it with Cursor AI
```

### 2. `jarvis_query_pai_cursor`

**Purpose**: Query PAI (Personal AI Infrastructure) with Cursor AI.

**What it does**:
- Loads PAI agent and context files
- Formats a query prompt for Cursor AI
- Returns formatted prompt ready for execution

**Parameters**:
- `prompt` (required): Your query/prompt
- `agent_name` (optional): PAI agent to use
- `context_files` (optional): PAI context files to load
- `model` (optional): Suggested Cursor AI model
- `include_examples` (optional): Include example interactions

**Example**:
```typescript
const result = await jarvis_query_pai_cursor({
  prompt: "What are the security best practices for API authentication?",
  agent_name: "security-analyst",
  context_files: ["Work/api-security.md"],
  model: "claude-3-5-sonnet"
});
```

### 3. `jarvis_fabric_pai_cursor_workflow`

**Purpose**: Complete workflow combining Fabric pattern, PAI agent, and context.

**What it does**:
- Combines all three components (Fabric pattern, PAI agent, PAI context)
- Formats comprehensive prompt for Cursor AI
- Returns formatted prompt with all context

**Parameters**:
- `pattern_name` (required): Fabric pattern to use
- `input_content` (required): Content to process
- `agent_name` (required): PAI agent for expertise
- `context_files` (required): PAI context files
- `model` (optional): Suggested Cursor AI model
- `workflow_name` (optional): Name for logging

**Example**:
```typescript
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: "analyze_threat_report",
  input_content: "Security alert details...",
  agent_name: "security-analyst",
  context_files: ["Work/domains/security/threat-intel.md"],
  model: "claude-3-5-sonnet"
});
```

---

## Step-by-Step Usage Guide

### Step 1: Choose Your Pattern

First, identify which Fabric pattern you need:

```bash
# List available patterns
jarvis_list_patterns_by_category

# Search for patterns
jarvis_search_patterns("security analysis")
```

Common pattern categories:
- `analyze_*` - Understand and analyze content
- `extract_*` - Extract specific information
- `create_*` - Generate new content
- `improve_*` - Enhance existing content
- `review_*` - Evaluate quality

### Step 2: Prepare Your Input

Gather the content you want to process:
- Code snippets
- Documentation
- Security reports
- Any text content

### Step 3: Format the Prompt

Use the appropriate JARVIS tool to format your prompt:

```typescript
// Simple pattern execution
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: "summarize",
  input_content: "Your long document here..."
});

// With agent and context
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: "analyze_security_vulnerability",
  input_content: vulnerabilityDetails,
  agent_name: "security-analyst",
  context_files: ["Work/security-context.md"]
});
```

### Step 4: Use with Cursor AI

Copy the `formatted_prompt` from the result and use it with Cursor AI:

1. Open Cursor AI chat
2. Paste the formatted prompt
3. Review the suggested model (if provided)
4. Execute the prompt
5. Review results

### Step 5: Iterate and Refine

Based on results:
- Adjust the pattern if needed
- Add more context files
- Try different agents
- Refine custom instructions

---

## Example Workflows

### Example 1: Security Vulnerability Analysis

**Goal**: Analyze a security vulnerability with expert context

**Steps**:
1. Use `jarvis_execute_fabric_pattern_cursor` with:
   - Pattern: `analyze_security_vulnerability`
   - Input: Vulnerability details
   - Agent: `security-analyst`
   - Context: `["Work/security-context.md"]`

2. Copy the formatted prompt to Cursor AI

3. Review the analysis results

**Result**: Comprehensive vulnerability analysis with expert context

### Example 2: Code Review

**Goal**: Review code for security issues

**Steps**:
1. Use `jarvis_execute_fabric_pattern_cursor` with:
   - Pattern: `review_code_security`
   - Input: Code snippet
   - Agent: `security-engineer`

2. Use formatted prompt with Cursor AI

3. Address identified issues

**Result**: Security-focused code review

### Example 3: Documentation Generation

**Goal**: Generate compliance documentation

**Steps**:
1. Use `jarvis_fabric_pai_cursor_workflow` with:
   - Pattern: `create_compliance_doc`
   - Input: Project details
   - Agent: `compliance-specialist`
   - Context: `["Work/compliance-requirements.md"]`

2. Execute formatted prompt with Cursor AI

3. Review and refine documentation

**Result**: Compliance-aligned documentation

---

## Understanding the Formatted Prompt

The formatted prompt includes several sections:

### 1. Agent Context (if provided)
```
# Agent: security-analyst

[Agent system prompt and capabilities]
```

### 2. Background Context (if provided)
```
# Background Context

[Content from PAI context files]
```

### 3. Task Instructions (Fabric Pattern)
```
# Task Instructions (Fabric Pattern)

[The Fabric pattern instructions]
```

### 4. Additional Instructions (if provided)
```
# Additional Instructions

[Custom instructions]
```

### 5. Input to Process
```
# Input to Process

[Your input content]
```

---

## Best Practices

### 1. Choose the Right Pattern
- Match pattern to your task type
- Use specific patterns for better results
- Combine patterns for complex tasks

### 2. Leverage Agents
- Use specialized agents for domain expertise
- Match agent to task type
- Consider agent examples and context

### 3. Provide Context
- Include relevant context files
- Provide background information
- Add domain-specific knowledge

### 4. Iterate and Refine
- Start simple, add complexity as needed
- Refine based on results
- Adjust patterns and context

### 5. Model Selection
- Follow suggested models when provided
- Consider task complexity
- Use appropriate model for task type

---

## Troubleshooting

### Issue: Pattern Not Found

**Solution**:
- Verify pattern name spelling
- Check pattern exists in patterns directory
- Use `jarvis_list_patterns_by_category` to find patterns

### Issue: Formatted Prompt Too Long

**Solution**:
- Reduce context files
- Simplify input content
- Use more focused patterns

### Issue: Results Not Relevant

**Solution**:
- Try different agent
- Add more specific context
- Refine custom instructions
- Use more specific pattern

### Issue: Context Files Not Loading

**Solution**:
- Verify file paths are correct
- Check files exist in PAI Context directory
- Ensure proper file format

---

## Advanced Usage

### Combining Multiple Patterns

You can chain patterns together:

1. Format first pattern
2. Use results as input for second pattern
3. Continue as needed

### Custom Pattern Creation

Create custom patterns in your patterns directory:

1. Write pattern following Fabric format
2. Save in patterns directory
3. Use with JARVIS tools

### Workflow Automation

For repeated workflows:

1. Create workflow scripts
2. Use JARVIS tools programmatically
3. Automate prompt formatting
4. Integrate with Cursor AI API

---

## Integration with Cursor AI

### Using Formatted Prompts

1. **Copy the formatted prompt** from tool result
2. **Open Cursor AI chat**
3. **Paste the prompt**
4. **Select suggested model** (if provided)
5. **Execute and review results**

### Model Recommendations

JARVIS tools suggest models based on:
- Task complexity
- Pattern requirements
- Agent capabilities
- Input size

Common recommendations:
- `claude-3-5-sonnet` - General purpose
- `gpt-4o` - Complex reasoning
- `claude-opus` - Executive communication

---

## Reference

### Related Documentation

- [Fabric Philosophy](Training/Fabric-Philosophy.md)
- [Cursor AI Bridge Reference](Reference/Cursor-Bridge-Reference.md)
- [Fabric Tools Reference](Reference/Fabric-Tools-Reference.md)
- [Workflow Patterns](Training/Workflow-Patterns.md)

### Tool Definitions

See `jarvis-mcp-server/enhanced-tools.ts` for complete tool definitions and implementations.

---

## Summary

**Key Takeaways**:

1. **JARVIS tools format prompts** - They don't execute patterns directly
2. **Use formatted prompts with Cursor AI** - Copy and paste into Cursor AI
3. **Combine patterns, agents, and context** - For best results
4. **Iterate and refine** - Adjust based on results
5. **Follow best practices** - Choose right pattern, agent, and context

**Workflow**:
```
Pattern + Agent + Context + Input
         ↓
   JARVIS Tool (formats)
         ↓
   Formatted Prompt
         ↓
   Cursor AI (executes)
         ↓
   Results
```

---

**Maintained By**: JARVIS
**Last Updated**: January 08, 2026
**Version**: 1.0
