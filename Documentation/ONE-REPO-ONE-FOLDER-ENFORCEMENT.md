# ONE REPO = ONE FOLDER Enforcement

**JARVIS Framework Rule Implementation**

## Overview

This document describes the hard-coded enforcement of the "ONE REPO = ONE FOLDER" rule in JARVIS Framework scripts. This ensures each GitHub repository has exactly one security assessment folder, preventing duplicates and maintaining project organization.

## The Rule

**ONE REPO = ONE FOLDER**: Each GitHub repository SHALL have exactly one security assessment project folder, regardless of how many times it's assessed.

### Why This Matters

- **Prevents Duplication**: No more `DBK-cbs2-Security-Assessment` and `DFH-dbk-cbs2-Security-Assessment` for the same repo
- **Maintains History**: All assessments, reports, and metrics stay in the same folder over time
- **Enforces Standards**: Automatic compliance with JARVIS Framework rules
- **Improves Tracking**: Time-series metrics and progress tracking work correctly

## Implementation

### Core Module: `assessment_folder_registry.py`

Central enforcement module providing:

1. **Folder Search**: Finds existing assessment folders by normalized repo name
2. **Folder Creation**: Creates new folders only when no existing folder found
3. **Naming Convention**: Generates standardized folder names (e.g., `DFH-{repo}-Security-Assessment`)
4. **Validation**: Validates all projects follow the rule

### Key Functions

#### `get_or_create_assessment_folder(owner, repo)`

Main entry point for enforcement. Returns existing folder or creates new one.

```python
from assessment_folder_registry import get_or_create_assessment_folder

# Automatically finds existing folder or creates new one
project_path = get_or_create_assessment_folder("dfh-digital-insight", "dbk-cbs2")
# Returns: /home/jarvis/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment (if exists)
```

#### `find_existing_assessment_folder(owner, repo)`

Searches for existing folders with flexible matching:
- Case-insensitive
- Handles various prefixes (DFH-, DBK-, etc.)
- Returns most recently modified if multiple found

#### `validate_one_repo_one_folder()`

Validates all projects follow the rule. Returns violations if found.

```bash
python3 Automation/assessment_folder_registry.py --validate
```

## Integration Points

### 1. `assess-github-repo.py`

**New Flag**: `--project-folder`

```bash
# Auto-save to correct project folder
python3 Automation/assess-github-repo.py dfh-digital-insight/dbk-cbs2 --project-folder
```

**Behavior**:
- Searches for existing assessment folder
- Creates new folder with 9-folder structure if none found
- Saves reports to `{project-folder}/reports/`
- Enforces ONE REPO = ONE FOLDER rule

### 2. `run-security-scan-pipeline.py`

**New Flag**: `--project-folder`

```bash
# Auto-use correct project folder for scan outputs
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate
```

**Behavior**:
- Searches for existing assessment folder
- Creates new folder with 9-folder structure if none found
- Saves scan artifacts to `{project-folder}/security-scan-repos/`
- Saves metrics to `{project-folder}/metrics/`
- Enforces ONE REPO = ONE FOLDER rule

### 3. `create_security_assessment_project.py`

**New Flag**: `--from-repo`

```bash
# Create project from repo (with enforcement)
python3 Automation/create_security_assessment_project.py dfh-digital-insight/dbk-cbs2 --from-repo
```

**Behavior**:
- Searches for existing assessment folder
- Creates new folder with 9-folder structure if none found
- Returns existing folder path if found
- Enforces ONE REPO = ONE FOLDER rule

## Folder Naming Convention (branch-aware)

The registry generates standardized names. One folder = one "repo we were asked to scan" (branch or main). When a branch is specified, the folder name includes a sanitized branch suffix so the same repo at different branches gets different folders.

**Sanitization:** `/` in branch names → `_` (e.g. `release/1.1.11.1` → `release_1.1.11.1`). Other filesystem-unsafe characters are stripped or replaced; length may be capped. Enforced by `Automation/assessment_folder_registry.py` (`sanitize_branch`, `generate_assessment_folder_name(owner, repo, branch=None)`).

| Repository | Branch | Generated Folder Name |
|-----------|--------|------------------------|
| `dfh-digital-insight/dbk-cbs2` | (default) | `DFH-dbk-cbs2-Security-Assessment` |
| `dfh-digital-insight/digital-banking` | `epoxy-master-merge-6.7.1` | `DFH-digital-banking-epoxy-master-merge-6.7.1-Security-Assessment` |
| `dfh-digital-insight/dbk-ts-pipeline-batch-importer` | `release/1.1.11.1` | `DFH-dbk-ts-pipeline-batch-importer-release_1.1.11.1-Security-Assessment` |
| `dfh-digital-insight/dx-docs` | (default) | `DFH-dx-docs-Security-Assessment` |
| `myorg/myrepo` | (default) | `MyOrg-myrepo-Security-Assessment` |

### Rules:
1. If repo starts with known prefix (`dbk-`, `dx-`, etc.), use org prefix (`DFH-`, `DBK-`)
2. Otherwise, capitalize owner name and use: `{Owner}-{repo}-Security-Assessment`
3. When branch is specified, append `-{sanitized_branch}` before `-Security-Assessment` (e.g. `/` → `_`)

## Search Logic

### Flexible Matching

The search is case-insensitive and matches normalized repo names:

| Repo | Matches These Folder Names |
|------|---------------------------|
| `dbk-cbs2` | `DBK-cbs2-Security-Assessment`<br>`DFH-dbk-cbs2-Security-Assessment`<br>`dbk-cbs2-Security-Assessment` |
| `dx-docs` | `DFH-dx-docs-Security-Assessment`<br>`DX-docs-Security-Assessment` |

### Normalization

```python
normalize_repo_name("dbk-cbs2")     # -> "dbk-cbs2"
normalize_repo_name("DBK-CBS2")     # -> "dbk-cbs2"
normalize_repo_name("dbk_cbs2")     # -> "dbk-cbs2"
```

## Multiple Matches Handling

If multiple folders found for the same repo:
1. Prints warning with all matches
2. Returns most recently modified folder
3. User can manually consolidate if desired

```
⚠️  WARNING: Found 2 assessment folders for dfh-digital-insight/dbk-cbs2:
    - DBK-cbs2-Security-Assessment
    - DFH-dbk-cbs2-Security-Assessment
    → Using most recent: DBK-cbs2-Security-Assessment
```

## Validation

### Manual Validation

```bash
python3 Automation/assessment_folder_registry.py --validate
```

**Output (Success)**:
```
Validating ONE REPO = ONE FOLDER rule...
✅ All repositories follow ONE REPO = ONE FOLDER rule
```

**Output (Violations)**:
```
Validating ONE REPO = ONE FOLDER rule...
❌ Found 1 violations:

  Repository: cbs2
  Folders (2):
    - DBK-cbs2-Security-Assessment
    - DFH-dbk-cbs2-Security-Assessment
```

## Migration Guide

### For Existing Projects

If you have duplicate folders for the same repo:

1. **Identify duplicates**:
   ```bash
   python3 Automation/assessment_folder_registry.py --validate
   ```

2. **Decide which to keep** (usually most recent or most complete)

3. **Consolidate manually**:
   ```bash
   # Move content from duplicate to primary
   rsync -av DFH-dbk-cbs2-Security-Assessment/ DBK-cbs2-Security-Assessment/

   # Remove duplicate
   rm -rf DFH-dbk-cbs2-Security-Assessment
   ```

4. **Validate**:
   ```bash
   python3 Automation/assessment_folder_registry.py --validate
   ```

### For New Assessments

Always use `--project-folder` flag:

```bash
# Initial assessment
python3 Automation/assess-github-repo.py dfh-digital-insight/dbk-cbs2 --project-folder

# Security scan
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate

# The enforcement module ensures the same folder is used for both
```

## Benefits

### 1. Automatic Compliance
- No manual folder name decisions
- Consistent naming across all assessments
- Framework rules enforced at code level

### 2. Historical Tracking
- All assessments stay in same folder
- Metrics time-series works correctly
- Easy to see progress over time

### 3. Prevents Mistakes
- Can't accidentally create duplicate folders
- Existing folders always reused
- Framework violations caught early

### 4. Better Organization
- Clean project structure
- Easy to find assessment data
- Standardized across all repos

## Examples

### Example 1: First Assessment

```bash
# First time assessing dbk-cbs2
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate
```

**Output**:
```
✓ Creating new assessment folder: DFH-dbk-cbs2-Security-Assessment
  (no existing folder found for dfh-digital-insight/dbk-cbs2)
  ✓ Created deliverables/
  ✓ Created docs/
  ...
✓ Using project folder: DFH-dbk-cbs2-Security-Assessment (ONE REPO = ONE FOLDER enforced)
```

### Example 2: Reassessment (3 Months Later)

```bash
# Reassessing dbk-cbs2 after code changes
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/dbk-cbs2 \
  --project-folder \
  --correlate
```

**Output**:
```
✓ Found existing assessment folder: DFH-dbk-cbs2-Security-Assessment
  (enforcing ONE REPO = ONE FOLDER rule)
✓ Using project folder: DFH-dbk-cbs2-Security-Assessment (ONE REPO = ONE FOLDER enforced)
```

**Result**: All new scan data, metrics, and reports saved to the SAME folder, preserving history.

### Example 3: Manual Folder Creation

```bash
# Create project folder for new repo
python3 Automation/create_security_assessment_project.py \
  dfh-digital-insight/dbk-new-service \
  --from-repo
```

**Output**:
```
✓ Creating new assessment folder: DFH-dbk-new-service-Security-Assessment
  (no existing folder found for dfh-digital-insight/dbk-new-service)
...
✓ ONE REPO = ONE FOLDER rule enforced
```

## Configuration

### Environment Variables

- `JARVIS_PROJECTS_DIR`: Override default projects directory
  ```bash
  export JARVIS_PROJECTS_DIR=~/CustomProjects
  ```

### Default Location

Projects are created in:
```
~/Cursor_Projects/Projects/
```

**NOT** in:
```
~/Cursor_Projects/JARVIS/Projects/  # ❌ WRONG - inside JARVIS workspace
```

## Troubleshooting

### Issue: Folder Not Found

**Problem**: Registry doesn't find existing folder

**Solution**: Check folder name matches normalized repo name
```bash
# Check what the registry is looking for
python3 Automation/assessment_folder_registry.py dfh-digital-insight/dbk-cbs2
```

### Issue: Multiple Folders

**Problem**: Validation reports multiple folders for same repo

**Solution**: Manually consolidate (see Migration Guide)

### Issue: Wrong Location

**Problem**: Folders created in `~/Cursor_Projects/JARVIS/Projects/`

**Solution**: Check `JARVIS_PROJECTS_DIR` environment variable
```bash
echo $JARVIS_PROJECTS_DIR  # Should be empty or ~/Cursor_Projects/Projects
```

## Best Practices

1. **Always Use `--project-folder`**: When running assessments or scans
2. **Validate Regularly**: Run `--validate` to catch duplicates early
3. **Consolidate Quickly**: Don't let duplicate folders accumulate
4. **Use Registry Module**: Import and use in custom scripts
5. **Check Before Creating**: Always search before manually creating folders

## API Reference

### `assessment_folder_registry.py`

```python
from assessment_folder_registry import (
    get_or_create_assessment_folder,
    find_existing_assessment_folder,
    generate_assessment_folder_name,
    validate_one_repo_one_folder,
    normalize_repo_name
)

# Get or create folder (main function)
folder = get_or_create_assessment_folder(
    owner="dfh-digital-insight",
    repo="dbk-cbs2",
    create_structure=True,  # Create 9-folder structure
    verbose=True            # Print status messages
)

# Search only (don't create)
existing = find_existing_assessment_folder(
    owner="dfh-digital-insight",
    repo="dbk-cbs2"
)

# Generate name (don't create)
name = generate_assessment_folder_name(
    owner="dfh-digital-insight",
    repo="dbk-cbs2"
)

# Validate all projects
is_valid, violations = validate_one_repo_one_folder()
```

## Related Documentation

- `.cursorrules`: JARVIS Framework rules
- `Documentation/DEVSECOPS-METRICS-IMPLEMENTATION-COMPLETE.md`: Metrics system
- `Automation/create_security_assessment_project.py`: Project structure

## Enforcement Status

✅ **Implemented in**:
- `Automation/assessment_folder_registry.py` (core module)
- `Automation/assess-github-repo.py` (--project-folder flag)
- `Automation/run-security-scan-pipeline.py` (--project-folder flag)
- `Automation/create_security_assessment_project.py` (--from-repo flag)

✅ **Validated**: All existing projects comply with rule

✅ **Documented**: This document, .cursorrules, inline comments

## Summary

The "ONE REPO = ONE FOLDER" rule is now **hard-coded** into JARVIS Framework scripts:

1. ✅ Core enforcement module created (`assessment_folder_registry.py`)
2. ✅ Integration in 3 key scripts (assess, scan, create)
3. ✅ Validation tool available (`--validate`)
4. ✅ Flexible search with case-insensitive matching
5. ✅ Standardized naming convention
6. ✅ Comprehensive documentation

**Result**: Framework violations are now prevented at the code level, ensuring consistency and maintainability across all security assessments.
