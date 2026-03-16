# PAI Tools Reference

**Created**: 2026-01-06
**Purpose**: Complete API reference for PAI tools

---

## Overview

PAI (Personal AI Infrastructure) tools provide context management, agent management, and AI query routing capabilities within JARVIS.

---

## Core PAI Tools

### `jarvis_pai_list_hosts`

**Description**: List available AI hosts and their health status.

**Parameters**: None

**Returns**:
```typescript
{
  in_cursor: boolean,
  available_hosts: Array<{
    name: string,
    type: 'cursor' | 'local' | 'netbird',
    priority: number,
    health_status: 'healthy' | 'unhealthy' | 'unknown',
    base_url?: string,
    models?: string[],
    capabilities?: string[]
  }>
}
```

**Example**:
```typescript
const hosts = await jarvis_pai_list_hosts();
console.log(`Running in Cursor: ${hosts.in_cursor}`);
console.log(`Available hosts: ${hosts.available_hosts.length}`);
```

---

### `jarvis_pai_manage_context`

**Description**: Manage PAI context files (read, write, list, switch).

**Parameters**:
```typescript
{
  action: 'read' | 'write' | 'list' | 'switch',
  context_path?: string,      // For read/write
  content?: string,            // For write
  context_type?: 'work' | 'personal' | 'custom'  // For list/switch
}
```

**Returns**:
```typescript
// For 'read'
{
  path: string,
  content: string
}

// For 'write'
{
  path: string,
  written: boolean
}

// For 'list'
{
  context_type: string,
  files: string[]
}

// For 'switch'
{
  active_context: string
}
```

**Examples**:
```typescript
// List work context files
const files = await jarvis_pai_manage_context({
  action: 'list',
  context_type: 'work'
});

// Read a context file
const context = await jarvis_pai_manage_context({
  action: 'read',
  context_path: 'Work/domains/security/threat-intel.md'
});

// Write a context file
await jarvis_pai_manage_context({
  action: 'write',
  context_path: 'Work/projects/myproject/context.md',
  content: '# Project Context\n\n...'
});

// Switch active context
await jarvis_pai_manage_context({
  action: 'switch',
  context_type: 'personal'
});
```

---

### `jarvis_pai_manage_agent`

**Description**: Manage PAI agents (list, load, create).

**Parameters**:
```typescript
{
  action: 'list' | 'load' | 'create',
  agent_name?: string,      // For load/create
  agent_content?: string    // For create
}
```

**Returns**:
```typescript
// For 'list'
{
  agents: string[]
}

// For 'load'
{
  agent_name: string,
  content: string
}

// For 'create'
{
  agent_name: string,
  created: boolean
}
```

**Examples**:
```typescript
// List all agents
const agents = await jarvis_pai_manage_agent({
  action: 'list'
});

// Load an agent
const agent = await jarvis_pai_manage_agent({
  action: 'load',
  agent_name: 'security-analyst'
});

// Create new agent
await jarvis_pai_manage_agent({
  action: 'create',
  agent_name: 'my-custom-agent',
  agent_content: `
# My Custom Agent

## System Prompt
You are a...
  `
});
```

---

## Cursor AI Integration Tools

### `jarvis_query_pai_cursor`

**Description**: Query PAI with Cursor AI. Loads agent and context, formats prompt for Cursor execution.

**Parameters**:
```typescript
{
  prompt: string,                // User query (required)
  agent_name?: string,           // PAI agent to use
  context_files?: string[],      // Context files to load
  model?: string,                // Suggested model
  include_examples?: boolean     // Include agent examples
}
```

**Returns**:
```typescript
{
  success: boolean,
  formatted_prompt: string,      // Ready for Cursor AI
  metadata: {
    agent_used?: string,
    context_files_loaded?: string[],
    model_suggested?: string,
    prompt_length: number,
    timestamp: string
  },
  instructions_for_user: string
}
```

**Example**:
```typescript
const result = await jarvis_query_pai_cursor({
  prompt: 'How should I handle this security alert?',
  agent_name: 'security-analyst',
  context_files: [
    'Work/domains/security/threat-intel.md',
    'Work/domains/security/procedures.md'
  ],
  model: 'claude-3-5-sonnet'
});

// Copy result.formatted_prompt
// Paste into Cursor Chat
// Get expert response
```

---

## Legacy PAI Tools (Direct AI Query)

### `jarvis_pai_query_ai`

**Description**: Query AI with PAI context (routes to local/NetBird hosts).

**Note**: Use `jarvis_query_pai_cursor` for Cursor AI execution.

**Parameters**:
```typescript
{
  prompt: string,
  agent_name?: string,
  context_files?: string[],
  model?: string,
  prefer_cursor?: boolean,
  prefer_local?: boolean,
  prefer_netbird?: boolean
}
```

---

## Context File Paths

### Relative Paths
```typescript
// Relative to PAI/Context/
'Work/domains/security/threat-intel.md'
'Personal/preferences.md'
```

### Absolute Paths
```typescript
// Full JARVIS paths
'Integrations/PAI/Context/Work/domains/security/threat-intel.md'
```

### Recommended Structure
```
Context/
├── Work/
│   ├── _global/           # Always relevant
│   ├── domains/           # Domain-specific
│   ├── projects/          # Project-specific
│   └── tools/             # Tool-specific
└── Personal/
    ├── preferences.md
    └── knowledge/
```

---

## Agent File Format

```markdown
# Agent Name

## Role
[One sentence describing role]

## Expertise
- [Domain 1]
- [Domain 2]

## System Prompt
You are a [role] with expertise in [domains].
[Detailed instructions...]

## User Instructions
When interacting:
- [Instruction 1]
- [Instruction 2]

## Context Files (Auto-loaded)
- [context file 1]
- [context file 2]

## Examples

### Example 1
**User**: [query]
**Agent**: [response]
```

---

## Error Handling

All PAI tools return structured errors:

```typescript
{
  success: false,
  error: {
    code: string,
    message: string,
    context: object
  },
  timestamp: string
}
```

**Common Error Codes**:
- `PAI_CONTEXT_ERROR` - Context file issues
- `PAI_AGENT_ERROR` - Agent issues
- `PAI_HOST_LIST_ERROR` - Host detection issues
- `PAI_QUERY_ERROR` - Query execution issues

---

## Best Practices

### Context Management
1. Keep context files focused
2. Use hierarchical organization
3. Update regularly
4. Version control with git

### Agent Management
1. Create specialized agents
2. Document agent purpose
3. Include examples
4. Test thoroughly

### Query Optimization
1. Load only needed context
2. Use appropriate agent
3. Be specific in prompts
4. Cache frequent queries

---

**Created**: 2026-01-06
**Version**: 1.0
**Status**: Complete API reference
