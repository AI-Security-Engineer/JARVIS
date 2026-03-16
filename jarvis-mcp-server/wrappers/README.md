# JARVIS Wrapper Layer for Miessler Workflows

**Version:** 1.0.0
**Purpose:** Provide JARVIS code quality standards (error handling, logging, portability) for Miessler workflow integrations

---

## Overview

The wrapper layer ensures all Miessler workflow integrations (PAI, Fabric, etc.) adhere to JARVIS code quality standards while leveraging their mature implementations.

### Architecture

```
JARVIS MCP Server
    ↓
JARVIS Wrapper Layer (JARVIS Standards)
    ├── Error Handling (structured responses)
    ├── Logging (JarvisLogger integration)
    ├── Portability (environment variables)
    └── Enterprise Features (audit trails)
    ↓
Miessler Official Implementations
    ├── PAI (file system structure)
    └── Fabric (CLI tool)
```

---

## Available Wrappers

### 1. Base Wrapper (`base-wrapper.ts`)

Base class providing common functionality:
- Path validation and resolution
- Structured response creation
- Error response formatting
- Logging interface (ready for JarvisLogger integration)

### 2. PAI Wrapper (`pai-wrapper.ts`)

Wraps Personal AI Infrastructure operations:
- **Query AI:** Query with agent context and routing
- **Manage Context:** Read, write, list, switch contexts
- **Manage Agents:** List, load, create agents
- **List Hosts:** List available AI hosts

**Features:**
- ✅ JARVIS error handling
- ✅ Structured logging
- ✅ Portability (environment variables)
- ✅ Fallback host support
- ✅ Agent and context management

### 3. Fabric Wrapper (`fabric-wrapper.ts`)

Wraps Fabric CLI operations:
- **Execute Pattern:** Execute Fabric patterns with JARVIS standards
- **List Patterns:** List available Fabric patterns
- **Validate Pattern:** Validate pattern structure

**Features:**
- ✅ Installation validation
- ✅ Pattern discovery
- ✅ Timeout handling
- ✅ Error recovery
- ✅ Structured output

---

## Usage Examples

### PAI Wrapper

```typescript
import { JARVISPAIWrapper } from './wrappers/pai-wrapper.js';

const paiWrapper = new JARVISPAIWrapper();

// Query AI with agent context
const result = await paiWrapper.queryAI({
  prompt: 'Analyze this code for security issues',
  agent_name: 'security-analyst',
  context_files: ['Work/security-context.md'],
  prefer_local: true
});

if (result.success) {
  console.log('Response:', result.data.response);
} else {
  console.error('Error:', result.error);
}

// Manage context
const contextResult = await paiWrapper.manageContext({
  action: 'read',
  context_path: 'Work/project-context.md'
});
```

### Fabric Wrapper

```typescript
import { JARVISFabricWrapper } from './wrappers/fabric-wrapper.js';

const fabricWrapper = new JARVISFabricWrapper();

// Execute pattern
const result = await fabricWrapper.executePattern({
  pattern_name: 'security-scan',
  target_path: './Projects/MyProject/src',
  timeout: 300000
});

if (result.success) {
  console.log('Pattern output:', result.data.output);
} else {
  console.error('Error:', result.error);
}

// List patterns
const patterns = await fabricWrapper.listPatterns();
console.log('Available patterns:', patterns.data.patterns);
```

---

## Integration with JARVIS MCP Server

To integrate wrappers into JARVIS MCP server tools:

```typescript
// In jarvis-mcp-server/index.ts or enhanced-tools.ts
import { JARVISPAIWrapper } from './wrappers/pai-wrapper.js';
import { JARVISFabricWrapper } from './wrappers/fabric-wrapper.js';

const paiWrapper = new JARVISPAIWrapper();
const fabricWrapper = new JARVISFabricWrapper();

// In tool handler
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  switch (name) {
    case 'jarvis_pai_query': {
      const result = await paiWrapper.queryAI(args);
      return {
        content: [{ type: 'text', text: JSON.stringify(result, null, 2) }],
        isError: !result.success
      };
    }
    case 'jarvis_fabric_execute': {
      const result = await fabricWrapper.executePattern(args);
      return {
        content: [{ type: 'text', text: JSON.stringify(result, null, 2) }],
        isError: !result.success
      };
    }
  }
});
```

---

## Code Quality Standards

All wrappers ensure:

### 1. Error Handling
- ✅ Structured error responses
- ✅ Error codes for programmatic handling
- ✅ No sensitive data in errors
- ✅ Fallback mechanisms

### 2. Logging
- ✅ Structured logging (ready for JarvisLogger)
- ✅ Context-aware logging
- ✅ Operation tracking
- ⚠️ **TODO:** Integrate with `Automation/logging_utility.py`

### 3. Portability
- ✅ Environment variable configuration
- ✅ Cross-platform path handling
- ✅ No hardcoded paths
- ✅ Path validation

### 4. Modularity
- ✅ Clear separation of concerns
- ✅ Reusable base class
- ✅ TypeScript interfaces
- ✅ Tool-based architecture

---

## Next Steps

### Immediate (TODO)
1. **Integrate JarvisLogger:**
   - Replace console.error with JarvisLogger
   - Add structured JSON logging
   - Implement secret redaction

2. **Add to JARVIS MCP Server:**
   - Create MCP tools using wrappers
   - Add to tool registry
   - Update MCP harness profiles

3. **Testing:**
   - Unit tests for wrapper classes
   - Integration tests with PAI/Fabric
   - Error scenario testing

### Future Enhancements
1. **TELOS Wrapper:** When TELOS structure is determined
2. **Substrate Wrapper:** When Substrate structure is determined
3. **Unified Configuration:** Single config for all Miessler workflows
4. **Performance Monitoring:** Add performance metrics
5. **Caching:** Add result caching for repeated operations

---

## File Structure

```
jarvis-mcp-server/
├── wrappers/
│   ├── README.md              # This file
│   ├── base-wrapper.ts        # Base wrapper class
│   ├── pai-wrapper.ts          # PAI wrapper
│   └── fabric-wrapper.ts      # Fabric wrapper
└── index.ts                   # MCP server (uses wrappers)
```

---

## Dependencies

- **PAI:** Uses existing PAI structure in `Integrations/PAI/`
- **Fabric:** Requires Fabric CLI installed (`pip install fabric-mcp`)

---

**Prepared By:** JARVIS
**For:** Augustine Jolliffe, AI Security Engineer
**Organization:** Candescent Financial Services
**Date:** 2026-01-05
