# JARVIS Common Library - Usage Examples

**Version:** 1.0.0
**Date:** 2025-12-31

---

## Quick Start

### Basic Import

```python
from jarvis_common import (
    JarvisLogger,
    ErrorHandler,
    Validator,
    TestFramework,
    SecretRedactor
)
```

---

## Examples

### 1. Logging

```python
from jarvis_common import JarvisLogger, LogLevel

# Initialize logger
logger = JarvisLogger(context_name="my-tool")

# Log messages
logger.info("operation_name", "Operation started", {"param": "value"})
logger.error("operation_name", "Operation failed", {"error": "details"})
logger.debug("operation_name", "Debug information")
```

### 2. Error Handling

```python
from jarvis_common import ErrorHandler, JarvisLogger

logger = JarvisLogger(context_name="my-tool")
error_handler = ErrorHandler(logger=logger)

# Use error handler context
with error_handler.handle("my_operation", {"context": "data"}):
    # Your code here
    result = risky_operation()
    logger.info("my_operation", "Operation successful")
```

### 3. Input Validation

```python
from jarvis_common import StringValidator, NumberValidator, ValidationError

# Validate string
string_validator = StringValidator(min_length=1, max_length=100)
if string_validator.validate(user_input):
    # Process input
    pass
else:
    raise ValidationError("Invalid input")

# Validate number
number_validator = NumberValidator(min_value=0, max_value=100)
number_validator.validate_or_raise(value, "Value must be between 0 and 100")
```

### 4. Testing

```python
from jarvis_common import JarvisTestCase, TestFramework
import unittest

class MyTest(JarvisTestCase):
    def test_something(self):
        self.log_test_result("test_something", True, "Test passed")
        self.assertEqual(1 + 1, 2)

# Run tests
if __name__ == '__main__':
    framework = TestFramework(output_dir="test-reports")
    framework.run_tests(__import__(__name__))
```

### 5. Secret Redaction

```python
from jarvis_common import SecretRedactor

redactor = SecretRedactor()
safe_text = redactor.redact("Token: ghp_ABC123XYZ")
# Returns: "Token: [REDACTED_GITHUB_TOKEN]"

safe_dict = redactor.redact_dict({
    "token": "ghp_ABC123",
    "data": "normal data"
})
```

### 6. File Operations

```python
from jarvis_common import safe_write, safe_read

# Safe write
safe_write("output.json", {"key": "value"}, format='json')
safe_write("output.yaml", {"key": "value"}, format='yaml')

# Safe read
data = safe_read("input.json", format='json')
```

### 7. API Helpers

```python
from jarvis_common import APIHelper

api = APIHelper(timeout=15)
result = api.call("repos/org/repo")
```

### 8. Documentation Generation

```python
from jarvis_common import DocumentationGenerator

generator = DocumentationGenerator()
md_content = generator.generate_markdown(
    title="My Document",
    content="Document content here",
    metadata={"version": "1.0.0", "date": "2025-12-31"},
    output_path="output.md"
)
```

---

## Integration with MCP Servers

### TypeScript Integration

```typescript
// TypeScript bindings (to be created)
import { JarvisLogger, ErrorHandler } from '@jarvis/common';

const logger = new JarvisLogger({ contextName: 'mcp-server' });
const errorHandler = new ErrorHandler({ logger });
```

---

## Best Practices

1. **Always use ErrorHandler** for operations that might fail
2. **Validate all inputs** before processing
3. **Use SecretRedactor** before logging sensitive data
4. **Use JarvisTestCase** for all tests
5. **Use safe file operations** for file I/O

---

**See:** [README.md](README.md) for full documentation
