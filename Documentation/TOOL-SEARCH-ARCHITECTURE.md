# Tool Search Architecture Documentation

**Version**: 1.0.0
**Date**: 2026-01-15
**Compliance**: NIST CSF 2.0, FFIEC, JARVIS Framework

## Architecture Overview

JARVIS Tool Search integration enables dynamic tool discovery through Anthropic's Tool Search capabilities, reducing context token usage and improving tool selection accuracy.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Cursor IDE / MCP Client                   │
│                  (Auto Model Selector)                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              JARVIS MCP Server (index.ts)                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Model Compatibility Detection                       │  │
│  │  - Runtime model detection                            │  │
│  │  - Feature flag support                              │  │
│  │  - Graceful degradation                              │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Tool Search Tool                                    │  │
│  │  - BM25 variant (preferred)                         │  │
│  │  - Regex variant (fallback)                         │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Tool List Generation                                │  │
│  │  - Always-loaded tools (5)                          │  │
│  │  - Deferred tools (87)                               │  │
│  │  - Defer_loading application                         │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   Logging    │ │    Error     │ │   Taxonomy   │
│  Infrastructure│ │   Handling   │ │  Management  │
└──────────────┘ └──────────────┘ └──────────────┘
```

## Component Architecture

### 1. Model Compatibility Layer

**File**: `utils/model-compatibility.ts`

**Responsibilities**:
- Detect model from Cursor context
- Check tool search support
- Select tool search variant (BM25/regex)
- Provide fallback configuration

**Key Functions**:
- `detectModelCompatibility()`: Detect and validate model
- `shouldEnableToolSearch()`: Determine if tool search should be enabled
- `getToolSearchConfig()`: Get complete configuration

### 2. Tool Categorization Layer

**File**: `utils/tool-categorization.ts`

**Responsibilities**:
- Load tool taxonomy
- Determine defer_loading status
- Apply defer_loading to tool definitions
- Cache taxonomy for performance

**Key Functions**:
- `shouldDeferTool()`: Determine if tool should be deferred
- `getAlwaysLoadedTools()`: Get always-loaded tools list
- `applyDeferLoading()`: Apply defer_loading to tool definition

### 3. Logging Infrastructure

**File**: `utils/tool-search-logger.ts`

**Responsibilities**:
- Structured JSON logging
- Log sanitization
- Correlation ID tracking
- Compliance audit trails

**Features**:
- Log levels: DEBUG, INFO, WARN, ERROR, CRITICAL
- Log categories: queries, discovery, compatibility, performance, errors
- Retention: 90 days (production), 7 years (audit)

### 4. Error Handling Infrastructure

**File**: `utils/tool-search-error-handler.ts`

**Responsibilities**:
- Error context tracking
- Recovery strategy execution
- Error logging
- Graceful degradation

**Recovery Strategies**:
- Model compatibility: Fallback to synchronous loading
- Tool search failure: Fallback to synchronous loading
- Taxonomy load failure: Use default taxonomy

### 5. Main Server Integration

**File**: `index.ts`

**Responsibilities**:
- Tool search tool registration
- Tool list generation with defer_loading
- Model compatibility detection
- Error handling and logging integration

## Data Flow

### Tool Discovery Flow

```
1. User Query → Cursor IDE
2. Cursor → JARVIS MCP Server (with model info)
3. JARVIS → Model Compatibility Check
   ├─ Supported → Enable Tool Search
   └─ Unsupported → Fallback to Synchronous
4. Tool Search → Search Tool Catalog
5. Tool Search → Return 3-5 Relevant Tools
6. Tool References → Expanded to Full Definitions
7. Claude → Selects and Invokes Tool
```

### Tool Loading Flow

```
1. Server Startup
2. Load Tool Taxonomy
3. Detect Model Compatibility
4. Generate Tool List:
   ├─ Tool Search Tool (if enabled)
   ├─ Always-Loaded Tools (5 tools)
   └─ Deferred Tools (87 tools with defer_loading: true)
5. Return Tool List to MCP Client
```

## Tool Taxonomy Structure

```json
{
  "always_loaded_tools": ["jarvis_read_file", ...],
  "tool_categories": {
    "documentation": {
      "defer_loading": true,
      "keywords": ["document", "report", ...],
      "tools": ["jarvis_create_compliant_documentation", ...],
      "plane": "knowledge"
    },
    ...
  }
}
```

## Configuration

### Environment Variables

- `JARVIS_TOOL_SEARCH_ENABLED`: auto/enabled/disabled
- `CURSOR_MODEL`: Model name (auto-detected)
- `ANTHROPIC_MODEL`: Model name (fallback)
- `JARVIS_LOG_LEVEL`: DEBUG/INFO/WARN/ERROR/CRITICAL
- `JARVIS_LOG_MODEL_COMPATIBILITY`: true/false

### Configuration Files

- `config/tool-search-config.json`: Feature configuration
- `tool-taxonomy.json`: Tool categorization
- `~/.cursor/mcp.json`: MCP server configuration (user-level)

## Security Architecture

### Input Validation
- Model name sanitization
- Query sanitization
- Tool name validation

### Log Sanitization
- Sensitive data redaction
- Credential masking
- PII removal

### Access Control
- Error handling for unauthorized access
- Configuration validation
- Audit logging

## Compliance Architecture

### NIST CSF 2.0

**PROTECT**:
- Secure configuration management
- Access controls
- Input validation

**DETECT**:
- Logging all operations
- Monitoring tool usage
- Anomaly detection (via logs)

**RESPOND**:
- Error recovery strategies
- Incident response (via error handling)

**RECOVER**:
- Fallback mechanisms
- Continuous operation

### FFIEC

- Audit logging: 90-day retention
- Change management: Documentation
- Testing: Test infrastructure
- Evidence: Log-based evidence

## Performance Architecture

### Caching
- Taxonomy caching (in-memory)
- Model compatibility caching
- Tool list caching (planned)

### Optimization
- Lazy taxonomy loading
- Async log writing
- Efficient tool categorization

### Metrics
- Context token reduction
- Tool selection accuracy
- Search response time
- Tool discovery success rate

## Monitoring Architecture

### Logging
- Structured JSON logs
- Correlation IDs
- Performance metrics
- Error tracking

### Analytics (Planned)
- Tool usage statistics
- Search query patterns
- Model selection patterns
- Performance trends

### Alerting (Planned)
- Tool search failure alerts
- Performance degradation alerts
- Error rate alerts

## Error Recovery Architecture

### Recovery Strategies

1. **Model Compatibility Error**
   - Detection: Unsupported model
   - Recovery: Fallback to synchronous loading
   - Logging: Compatibility info logged

2. **Tool Search Failure**
   - Detection: Search error/timeout
   - Recovery: Fallback to synchronous loading
   - Logging: Error logged with context

3. **Taxonomy Load Failure**
   - Detection: File read error
   - Recovery: Use default taxonomy
   - Logging: Warning logged

4. **Configuration Error**
   - Detection: Invalid configuration
   - Recovery: Use default configuration
   - Logging: Error logged

## Integration Points

### MCP Protocol
- Tool search tool registration
- Defer_loading flag support
- Tool_reference expansion

### Cursor IDE
- Model auto-detection
- MCP server communication
- Tool discovery UI

### External MCP Servers
- mcp_toolset configuration
- Defer_loading for external tools
- Multi-server tool discovery

## Scalability

### Current Capacity
- 92 tools supported
- 5 always-loaded
- 87 deferred

### Future Capacity
- Up to 10,000 tools (per Anthropic documentation)
- Scalable taxonomy structure
- Efficient search algorithms

## Dependencies

### Internal
- `jarvis-common`: Logging, error handling patterns
- `tool-taxonomy.json`: Tool categorization
- `config/tool-search-config.json`: Configuration

### External
- Anthropic Tool Search API
- MCP SDK
- Cursor IDE

## References

- Implementation: `jarvis-mcp-server/TOOL-SEARCH-IMPLEMENTATION-COMPREHENSIVE.md`
- Configuration: `jarvis-mcp-server/MCP-TOOLSET-CONFIGURATION.md`
- User Guide: `Documentation/TOOL-SEARCH-USER-GUIDE.md`
- Tool Taxonomy: `jarvis-mcp-server/tool-taxonomy.json`
