# Tool Description Enhancement Guide

**Purpose**: Enhance all tool descriptions for improved BM25 search discoverability
**Status**: In Progress
**Total Tools**: 83 tools in NEW_TOOL_DEFINITIONS

## Enhancement Pattern

### Template

```
[Action verb] [object] [for purpose]. [Use case examples].
Supports [capabilities]. Returns [output format].
Category: [category]. Plane: [plane].
```

### Example Enhancement

**Before**:
```
Create documentation with NIST CSF 2.0 alignment.
```

**After**:
```
Create compliance documentation with NIST CSF 2.0, FFIEC, and GRCM framework alignment. Automatically includes timestamps, compliance mapping, and framework-specific sections. Use for security documentation, audit reports, compliance deliverables, and regulatory documentation. Returns markdown file with embedded compliance controls. Supports NIST, FFIEC, PCI-DSS, OWASP, and SOC2 frameworks. Category: documentation. Plane: knowledge.
```

## Enhancement Status

### Completed ✅
- `jarvis_create_compliant_documentation` - Enhanced
- `jarvis_generate_mermaid_diagram` - Enhanced
- `jarvis_convert_to_word` - Enhanced

### In Progress ⏳
- Remaining 80 tools

## Enhancement Checklist Per Tool

For each tool, ensure description includes:
- [ ] Action verb (create, generate, search, update, etc.)
- [ ] Object (what the tool operates on)
- [ ] Purpose (why use this tool)
- [ ] Use case examples (2-3 specific examples)
- [ ] Capabilities (what it supports)
- [ ] Output format (what it returns)
- [ ] Category (from taxonomy)
- [ ] Plane (control, knowledge, remediation, execution)
- [ ] Keywords (from taxonomy category)

## Batch Enhancement Process

1. Load tool taxonomy
2. For each tool in NEW_TOOL_DEFINITIONS:
   - Find tool category
   - Extract keywords from category
   - Enhance description using template
   - Apply enhancement to tool definition
3. Verify all descriptions enhanced
4. Test tool discovery with sample queries

## Testing Enhanced Descriptions

After enhancement, test with queries like:
- "create compliance documentation"
- "generate diagram"
- "convert markdown to word"
- "search security vulnerabilities"
- "query compliance controls"

Expected: Enhanced descriptions should improve tool discovery accuracy.
