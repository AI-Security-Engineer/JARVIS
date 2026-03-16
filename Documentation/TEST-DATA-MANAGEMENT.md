# Test Data Management Guide

**Purpose**: Guide for managing test data, reusable test sets, and cleanup procedures for JARVIS framework testing
**Last Updated**: January 08, 2026
**Status**: Production Ready

---

## Overview

This guide provides comprehensive information about managing test data for JARVIS framework testing, including reusable test data sets, standardized test project structures, and automated cleanup procedures.

---

## Table of Contents

1. [Test Data Directory Structure](#test-data-directory-structure)
2. [Reusable Test Data Sets](#reusable-test-data-sets)
3. [Standardized Test Project Structure](#standardized-test-project-structure)
4. [Test Cleanup Procedures](#test-cleanup-procedures)
5. [Test Data Catalog](#test-data-catalog)
6. [Best Practices](#best-practices)

---

## Test Data Directory Structure

### Directory Layout

```
tests/
├── test-data/
│   ├── test-code-samples/      # Reusable code samples for testing
│   │   ├── sample-python.py
│   │   ├── sample-javascript.js
│   │   └── sample-typescript.ts
│   ├── test-docs/              # Reusable documentation samples
│   │   ├── sample-documentation.md
│   │   ├── sample-compliant-doc.md
│   │   └── sample-gap-analysis.md
│   └── test-projects/          # Test project templates
│       └── README.md
└── __init__.py
```

### Directory Purposes

- **test-code-samples/**: Code files for testing code analysis capabilities
- **test-docs/**: Documentation files for testing documentation analysis
- **test-projects/**: Templates and examples for test project structure

---

## Reusable Test Data Sets

### Code Samples

#### Python Sample (`test-code-samples/sample-python.py`)

**Purpose**: Test Python code analysis capabilities

**Contents**:
- Class definitions
- Function definitions
- Type hints
- Error handling
- Documentation strings

**Usage**:
```python
# In test scripts
from pathlib import Path
code_sample = Path("tests/test-data/test-code-samples/sample-python.py")
# Use for code analysis tests
```

#### JavaScript Sample (`test-code-samples/sample-javascript.js`)

**Purpose**: Test JavaScript code analysis capabilities

**Contents**:
- ES6 class syntax
- Async/await patterns
- Module exports
- JSDoc comments

**Usage**:
```python
# In test scripts
js_sample = Path("tests/test-data/test-code-samples/sample-javascript.js")
# Use for JavaScript code analysis tests
```

### Documentation Samples

#### Sample Documentation (`test-docs/sample-documentation.md`)

**Purpose**: Test documentation analysis capabilities

**Contents**:
- Multiple sections
- Compliance references (NIST CSF 2.0, FFIEC)
- Technical details
- Configuration examples

**Usage**:
```python
# In test scripts
doc_sample = Path("tests/test-data/test-docs/sample-documentation.md")
# Use for documentation gap analysis tests
```

---

## Standardized Test Project Structure

### Test Project Template

Test projects should follow this structure:

```
test-project-name/
├── README.md                    # Project overview
├── project-config.yaml          # Project configuration
├── project-classification.yaml # Project classification (work/personal)
├── agile-config.yaml           # Agile configuration (if applicable)
├── documentation/              # Project documentation
│   ├── requirements.md
│   ├── design.md
│   └── implementation.md
├── deliverables/               # Project deliverables
│   ├── reports/
│   └── presentations/
├── agents/                     # Agent configurations
│   └── agent-configs/
├── workspace/                  # Workspace files
│   └── notes/
└── images/                     # Project images/diagrams
```

### Test Project Naming Convention

**Format**: `test-{category}-{description}`

**Examples**:
- `test-security-assessment`
- `test-compliance-review`
- `test-e2e-workflow`
- `test-documentation-generation`

**Rules**:
- Always use `test-` prefix
- Use lowercase with hyphens
- Be descriptive but concise
- Avoid special characters

### Creating Test Projects

#### Manual Creation

1. Create directory in `Projects/`:
   ```bash
   mkdir -p Projects/test-security-assessment
   ```

2. Create required files:
   ```bash
   touch Projects/test-security-assessment/README.md
   touch Projects/test-security-assessment/project-config.yaml
   ```

3. Populate with test data

#### Using JARVIS Tools

Use JARVIS project creation tools:

```python
# Using JARVIS MCP tools
jarvis_create_project(
    project_name="test-security-assessment",
    domain="security",
    description="Test project for security assessment testing"
)
```

---

## Test Cleanup Procedures

### Automated Cleanup

The test cleanup script (`Automation/test-cleanup.py`) provides automated cleanup of test artifacts.

#### Basic Usage

```bash
# Dry run (show what would be cleaned)
python3 Automation/test-cleanup.py --dry-run

# Clean test projects (keep recent)
python3 Automation/test-cleanup.py

# Clean everything including recent items
python3 Automation/test-cleanup.py --no-keep-recent

# Clean only test projects
python3 Automation/test-cleanup.py --projects-only

# Clean only test reports
python3 Automation/test-cleanup.py --reports-only
```

#### Cleanup Options

| Option | Description | Default |
|--------|-------------|---------|
| `--dry-run` | Show what would be cleaned | False |
| `--keep-artifacts` | Keep test artifacts (reports) | False |
| `--projects-only` | Clean only test projects | False |
| `--reports-only` | Clean only test reports | False |
| `--no-keep-recent` | Remove all items regardless of age | False |

#### What Gets Cleaned

1. **Test Projects**: Projects with `test-` prefix in `Projects/` directory
   - Default: Keeps projects from last 7 days
   - Can be configured with `--no-keep-recent`

2. **Test Artifacts**: Files matching test patterns
   - Test markdown files: `test-*.md`
   - Test documents: `test-*.docx`
   - Test JSON files: `test-*.json`
   - Test images: `test-*.png`, `test-*.jpg`

3. **Test Reports**: Test execution reports in `test-reports/`
   - Default: Keeps reports from last 30 days
   - Can be configured with `--no-keep-recent`

4. **Empty Directories**: Removes empty test-related directories

### Manual Cleanup

For manual cleanup:

```bash
# Remove specific test project
rm -rf Projects/test-security-assessment

# Remove test artifacts
rm -f Shared-Outputs/assessment/test-*.md
rm -f mermaid_images/test-*.png

# Remove old test reports
find test-reports/ -name "test-*.json" -mtime +30 -delete
```

### Cleanup Verification

After cleanup, verify:

1. **Test Projects Removed**: Check `Projects/` directory
2. **Artifacts Removed**: Check artifact directories
3. **Reports Preserved**: Verify important reports kept
4. **No Errors**: Check cleanup script output

---

## Test Data Catalog

### Code Samples

| File | Language | Purpose | Size |
|------|----------|---------|------|
| `sample-python.py` | Python | Code analysis testing | ~2 KB |
| `sample-javascript.js` | JavaScript | JS analysis testing | ~2 KB |
| `sample-typescript.ts` | TypeScript | TS analysis testing | ~2 KB |

### Documentation Samples

| File | Purpose | Compliance | Size |
|------|---------|------------|------|
| `sample-documentation.md` | General doc analysis | NIST CSF 2.0, FFIEC | ~1 KB |
| `sample-compliant-doc.md` | Compliance testing | NIST CSF 2.0 | ~2 KB |
| `sample-gap-analysis.md` | Gap analysis testing | Multiple frameworks | ~1 KB |

### Test Project Templates

| Template | Purpose | Structure |
|----------|---------|-----------|
| `test-security-assessment/` | Security testing | Full project structure |
| `test-compliance-review/` | Compliance testing | Documentation focus |
| `test-e2e-workflow/` | End-to-end testing | Complete lifecycle |

---

## Best Practices

### Test Data Management

1. **Version Control**: Keep test data in version control
2. **Documentation**: Document purpose of each test data file
3. **Naming**: Use consistent naming conventions
4. **Organization**: Organize by test category
5. **Updates**: Update test data as framework evolves

### Test Project Management

1. **Naming**: Always use `test-` prefix
2. **Isolation**: Keep test projects separate from real projects
3. **Cleanup**: Regularly clean up old test projects
4. **Templates**: Use templates for consistent structure
5. **Documentation**: Document test project purpose

### Cleanup Best Practices

1. **Regular Cleanup**: Run cleanup after test execution
2. **Dry Run First**: Always use `--dry-run` first
3. **Keep Recent**: Keep recent test data for debugging
4. **Backup Important**: Backup important test results
5. **Verify**: Always verify cleanup results

### Security Considerations

1. **No Sensitive Data**: Never include sensitive data in test files
2. **Credentials**: Never commit credentials to test data
3. **Sanitization**: Sanitize any real data used in tests
4. **Access Control**: Limit access to test data directories
5. **Audit**: Log test data access and modifications

---

## Maintenance

### Regular Tasks

1. **Weekly**: Review and clean up old test projects
2. **Monthly**: Update test data catalog
3. **Quarterly**: Review and update test data sets
4. **As Needed**: Add new test data for new capabilities

### Adding New Test Data

1. **Create File**: Add new test data file to appropriate directory
2. **Document**: Add entry to test data catalog
3. **Test**: Verify test data works with test scripts
4. **Commit**: Commit to version control

### Updating Test Data

1. **Review**: Review existing test data for updates
2. **Update**: Update test data as needed
3. **Test**: Verify updated test data works
4. **Document**: Update documentation if needed

---

## Troubleshooting

### Test Data Not Found

**Issue**: Test scripts can't find test data files

**Solutions**:
1. Verify test data directory exists
2. Check file paths in test scripts
3. Verify file permissions
4. Check working directory

### Cleanup Not Working

**Issue**: Cleanup script not removing files

**Solutions**:
1. Check file permissions
2. Verify file patterns match
3. Run with `--dry-run` to see what would be cleaned
4. Check for errors in script output

### Test Projects Accumulating

**Issue**: Test projects not being cleaned up

**Solutions**:
1. Run cleanup script regularly
2. Check cleanup script configuration
3. Verify project naming follows convention
4. Review cleanup script logs

---

## Quick Reference

### Test Data Locations

- **Code Samples**: `tests/test-data/test-code-samples/`
- **Documentation**: `tests/test-data/test-docs/`
- **Project Templates**: `tests/test-data/test-projects/`

### Cleanup Commands

```bash
# Dry run
python3 Automation/test-cleanup.py --dry-run

# Clean projects
python3 Automation/test-cleanup.py --projects-only

# Clean everything
python3 Automation/test-cleanup.py --no-keep-recent
```

### Test Project Naming

- Format: `test-{category}-{description}`
- Examples: `test-security-assessment`, `test-e2e-workflow`

---

**Related Documentation**:
- [Test Authentication Setup Guide](TEST-AUTHENTICATION-SETUP.md)
- [Test Execution Framework](../Automation/test-execution-runner.py)
- [Test Cleanup Script](../Automation/test-cleanup.py)

---

**Last Updated**: January 08, 2026
**Maintained By**: JARVIS Framework Team
