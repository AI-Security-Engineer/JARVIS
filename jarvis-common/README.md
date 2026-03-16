# JARVIS Common Library

**Version:** 1.0.0
**Date:** 2025-12-31
**Purpose:** Shared utilities framework for JARVIS MCP Harness and MCP Server tools

---

## Overview

The JARVIS Common Library provides reusable components, utilities, and frameworks that can be imported and used across all JARVIS tools, scripts, and MCP servers. This eliminates code duplication, reduces context window usage, and ensures consistent implementation of best practices.

---

## Architecture

```
jarvis-common/
├── __init__.py                 # Main package initialization
├── core/                       # Core framework components
│   ├── __init__.py
│   ├── base.py                # Base classes and interfaces
│   └── config.py              # Configuration management
├── logging/                    # Enhanced logging utilities
│   ├── __init__.py
│   ├── logger.py              # Enhanced JarvisLogger
│   └── formatters.py          # Log formatters
├── error_control/              # Error handling framework
│   ├── __init__.py
│   ├── handlers.py            # Error handlers
│   ├── exceptions.py          # Custom exceptions
│   └── recovery.py            # Error recovery strategies
├── validation/                 # Validation utilities
│   ├── __init__.py
│   ├── validators.py          # Input validators
│   ├── schemas.py             # Schema validation
│   └── sanitizers.py          # Input sanitization
├── testing/                    # Testing framework
│   ├── __init__.py
│   ├── base.py                # Base test classes
│   ├── fixtures.py            # Test fixtures
│   └── assertions.py          # Custom assertions
├── documentation/             # Documentation generation
│   ├── __init__.py
│   ├── generators.py          # Doc generators
│   ├── templates.py           # Doc templates
│   └── formatters.py          # Output formatters
├── security/                   # Security utilities
│   ├── __init__.py
│   ├── redaction.py           # Secret redaction
│   └── sanitizers.py         # Security sanitization
└── utils/                      # General utilities
    ├── __init__.py
    ├── time.py                # Time utilities
    ├── file.py                # File operations
    └── api.py                 # API utilities
```

---

## Quick Start

### Installation

```python
# Add to Python path
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "jarvis-common"))
```

### Basic Usage

```python
from jarvis_common import JarvisLogger, ErrorHandler, Validator, TestFramework

# Initialize logger
logger = JarvisLogger(context_name="my-tool")

# Use error handler
with ErrorHandler(logger):
    # Your code here
    pass

# Validate input
validator = Validator()
validator.validate_string("input", min_length=1, max_length=100)

# Run tests
test_framework = TestFramework()
test_framework.run_tests()
```

---

## Modules

### Core Framework (`core/`)
- Base classes for all JARVIS components
- Configuration management
- Common interfaces

### Logging (`logging/`)
- Enhanced structured logging
- Secret redaction
- Multiple output formats
- Log rotation and management

### Error Control (`error_control/`)
- Comprehensive error handling
- Custom exception hierarchy
- Error recovery strategies
- Error context tracking

### Validation (`validation/`)
- Input validation
- Schema validation
- Data sanitization
- Type checking

### Testing (`testing/`)
- Test framework base classes
- Test fixtures and utilities
- Custom assertions
- Test reporting

### Documentation (`documentation/`)
- Documentation generation
- Template management
- Multiple output formats (Markdown, Word, etc.)
- Compliance-aware documentation

### Security (`security/`)
- Secret redaction
- Input sanitization
- Security best practices

### Utils (`utils/`)
- Time utilities
- File operations
- API helpers
- Common utilities

---

## Benefits

1. **Code Reusability:** Write once, use everywhere
2. **Consistency:** Same patterns across all tools
3. **Reduced Context Window:** Import utilities instead of copying code
4. **Maintainability:** Update once, benefits all tools
5. **Best Practices:** Built-in SDLC/SecDevOps compliance
6. **Testing:** Comprehensive test framework included

---

## Integration

### With Python Scripts
```python
from jarvis_common import JarvisLogger, ErrorHandler
```

### With MCP Servers (TypeScript)
```typescript
// TypeScript bindings available
import { JarvisLogger, ErrorHandler } from '@jarvis/common';
```

### With Shell Scripts
```bash
# Use Python utilities from shell
python3 -c "from jarvis_common import JarvisLogger; logger = JarvisLogger(); logger.info('test', 'message')"
```

---

## Compliance

All utilities follow:
- ✅ JARVIS MCP Harness Rules
- ✅ SDLC Best Practices
- ✅ SecDevOps Standards
- ✅ Error Control Patterns
- ✅ Logging Standards
- ✅ Testing Requirements

---

## Documentation

See individual module documentation:
- [Core Framework](core/README.md)
- [Logging](logging/README.md)
- [Error Control](error_control/README.md)
- [Validation](validation/README.md)
- [Testing](testing/README.md)
- [Documentation](documentation/README.md)
- [Security](security/README.md)

---

**Status:** ✅ Active Development
**Maintainer:** JARVIS AI Agent
**License:** Internal Use
