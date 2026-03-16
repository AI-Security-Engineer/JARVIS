# Test Projects Directory

**Purpose**: Standardized test project structure for JARVIS framework testing.

## Directory Structure

Test projects should follow this structure:

```
test-project-name/
├── README.md              # Project overview
├── project-config.yaml    # Project configuration
├── project-classification.yaml  # Project classification
├── agile-config.yaml      # Agile configuration (if applicable)
├── documentation/         # Project documentation
│   ├── requirements.md
│   ├── design.md
│   └── implementation.md
├── deliverables/          # Project deliverables
│   ├── reports/
│   └── presentations/
├── agents/                # Agent configurations
│   └── agent-configs/
├── workspace/            # Workspace files
│   └── notes/
└── images/                # Project images/diagrams
```

## Test Project Naming Convention

- Use prefix: `test-` for all test projects
- Format: `test-{category}-{description}`
- Examples:
  - `test-security-assessment`
  - `test-compliance-review`
  - `test-e2e-workflow`

## Test Project Lifecycle

1. **Creation**: Create project using JARVIS project creation tools
2. **Configuration**: Set up project configuration files
3. **Execution**: Run tests against project
4. **Validation**: Validate project structure and content
5. **Cleanup**: Remove test project after testing (automated)

## Cleanup

Test projects are automatically cleaned up after test execution. See `Automation/test-cleanup.py` for cleanup procedures.
