# JARVIS Common Library - Integration Guide

**Version:** 1.0.0
**Date:** 2025-12-31

---

## Integration with Existing Code

### 1. Update Existing Scripts

**Before:**
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "Automation"))
from logging_utility import JarvisLogger
```

**After:**
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "jarvis-common"))
from jarvis_common import JarvisLogger, ErrorHandler, Validator
```

### 2. Migrate Error Handling

**Before:**
```python
try:
    result = risky_operation()
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    raise
```

**After:**
```python
from jarvis_common import ErrorHandler, JarvisLogger

logger = JarvisLogger(context_name="my-script")
error_handler = ErrorHandler(logger=logger)

with error_handler.handle("risky_operation"):
    result = risky_operation()
```

### 3. Add Input Validation

**Before:**
```python
if not user_input or len(user_input) < 1:
    raise ValueError("Invalid input")
```

**After:**
```python
from jarvis_common import StringValidator, ValidationError

validator = StringValidator(min_length=1, max_length=100)
validator.validate_or_raise(user_input, "Input must be 1-100 characters")
```

### 4. Enhance Testing

**Before:**
```python
import unittest

class MyTest(unittest.TestCase):
    def test_something(self):
        self.assertEqual(1, 1)
```

**After:**
```python
from jarvis_common import JarvisTestCase

class MyTest(JarvisTestCase):
    def test_something(self):
        self.log_test_result("test_something", True, "Test passed")
        self.assertEqual(1, 1)
```

---

## MCP Server Integration

### TypeScript/Node.js

Create TypeScript bindings or use via Python subprocess:

```typescript
// Call Python utilities from TypeScript
import { exec } from 'child_process';

function logMessage(operation: string, message: string) {
    exec(`python3 -c "from jarvis_common import JarvisLogger; logger = JarvisLogger(); logger.info('${operation}', '${message}')"`);
}
```

---

## Benefits

1. **Reduced Code Duplication:** Use common utilities instead of copying code
2. **Consistency:** Same patterns across all tools
3. **Maintainability:** Update once, benefits all
4. **Context Window Savings:** Import instead of including full code
5. **Best Practices:** Built-in compliance with JARVIS rules

---

## Migration Checklist

- [ ] Update imports to use `jarvis_common`
- [ ] Replace custom error handling with `ErrorHandler`
- [ ] Add input validation using `Validator` classes
- [ ] Update tests to use `JarvisTestCase`
- [ ] Use `SecretRedactor` for sensitive data
- [ ] Use `safe_write`/`safe_read` for file operations
- [ ] Update documentation generation to use `DocumentationGenerator`

---

**Status:** ✅ Ready for Integration
