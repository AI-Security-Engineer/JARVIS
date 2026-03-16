# Cursor AI Bridge Reference

**Created**: 2026-01-06
**Purpose**: API reference for Cursor AI Bridge

---

## Overview

The Cursor AI Bridge enables seamless integration between Fabric patterns, PAI context/agents, and Cursor's AI models.

---

## Architecture

```
Fabric Pattern + PAI Context + PAI Agent
              ↓
    Cursor AI Bridge (Formatter)
              ↓
      Formatted Prompt
              ↓
        Cursor AI
              ↓
         Response
```

---

## Core Functions

### `executeFabricPatternWithCursor()`

Executes Fabric pattern with optional PAI context/agent.

**Signature**:
```typescript
async executeFabricPatternWithCursor(options: {
  pattern_name: string;
  input_content: string;
  agent_name?: string;
  context_files?: string[];
  model?: string;
  custom_instructions?: string;
}): Promise<CursorAIResponse>
```

**Returns**: `CursorAIResponse` with formatted prompt

---

### `queryPAIWithCursor()`

Queries PAI with Cursor AI execution.

**Signature**:
```typescript
async queryPAIWithCursor(options: {
  prompt: string;
  agent_name?: string;
  context_files?: string[];
  model?: string;
  include_examples?: boolean;
}): Promise<CursorAIResponse>
```

---

### `executeCombinedWorkflow()`

Executes complete Fabric + PAI + Cursor workflow.

**Signature**:
```typescript
async executeCombinedWorkflow(options: {
  pattern_name: string;
  input_content: string;
  agent_name: string;
  context_files: string[];
  model?: string;
  workflow_name?: string;
}): Promise<CursorAIResponse>
```

---

## Response Format

```typescript
interface CursorAIResponse {
  success: boolean;
  formatted_prompt: string;      // Ready for Cursor AI
  metadata: {
    pattern_used?: string;
    agent_used?: string;
    context_files_loaded?: string[];
    model_suggested?: string;
    prompt_length: number;
    timestamp: string;
  };
  instructions_for_user: string;
  error?: string;
}
```

---

## Utility Functions

### `getPatternMetadata()`
Get pattern information.

### `listPatternsByCategory()`
List patterns organized by category.

### `searchPatterns()`
Search patterns by query.

---

**Created**: 2026-01-06
**Version**: 1.0
