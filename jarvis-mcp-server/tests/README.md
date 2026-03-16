# Tool Search Test Suite

**Purpose**: Comprehensive testing for Tool Search integration
**Framework**: Jest (TypeScript)
**Compliance**: NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2

## Test Structure

### Unit Tests
- `tool-search.test.ts`: Core tool search functionality
- `model-compatibility.test.ts`: Model detection and compatibility
- `tool-categorization.test.ts`: Tool taxonomy and defer_loading logic

### Integration Tests (To Be Created)
- `integration/tool-search-workflow.test.ts`: End-to-end workflows
- `integration/model-selector-compatibility.test.ts`: Cursor auto-selector compatibility
- `integration/mcp-toolset.test.ts`: MCP server integration

### Performance Tests (To Be Created)
- `performance/tool-search-benchmark.test.ts`: Performance benchmarks

### Security Tests (To Be Created)
- `security/tool-search-security.test.ts`: Security validation

### Compliance Tests (To Be Created)
- `compliance/tool-search-compliance.test.ts`: Compliance validation

## Running Tests

```bash
# Run all tests
npm test

# Run specific test file
npm test -- tool-search.test.ts

# Run with coverage
npm test -- --coverage

# Run in watch mode
npm test -- --watch
```

## Test Coverage Requirements

- **Target**: ≥80% code coverage
- **Critical Paths**: 100% coverage required
- **Report Location**: `test-reports/coverage/`

## Success Criteria

All tests must pass before production deployment:
- ✅ All unit tests passing
- ✅ All integration tests passing
- ✅ Performance benchmarks within targets
- ✅ Security tests passing
- ✅ Compliance tests passing
- ✅ Code coverage ≥80%
