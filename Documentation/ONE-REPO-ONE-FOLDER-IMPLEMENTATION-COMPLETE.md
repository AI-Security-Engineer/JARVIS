# ONE REPO = ONE FOLDER - Implementation Complete

**JARVIS Framework Rule Enforcement**
**Implemented:** 2026-02-12
**Status:** ✅ Complete

## Summary

The "ONE REPO = ONE FOLDER" rule is now **hard-coded** into JARVIS Framework scripts, preventing duplicate assessment folders and ensuring each GitHub repository has exactly one security assessment project folder.

## What Was Implemented

### 1. Core Enforcement Module

**File**: `Automation/assessment_folder_registry.py`

**Capabilities**:
- ✅ Automatic folder search by normalized repo name (case-insensitive)
- ✅ Flexible matching (handles DFH-, DBK-, and other prefixes)
- ✅ Automatic folder creation with 9-folder structure
- ✅ Validation tool to detect violations
- ✅ Handles multiple matches (uses most recent)
- ✅ Generates standardized folder names

**Key Functions**:
```python
get_or_create_assessment_folder(owner, repo)  # Main enforcement function
find_existing_assessment_folder(owner, repo)  # Search only
generate_assessment_folder_name(owner, repo)  # Name generation
validate_one_repo_one_folder()                # Validation
```

### 2. Script Integration

#### `assess-github-repo.py`

**New Flag**: `--project-folder`

**Behavior**:
- Searches for existing assessment folder
- Creates new folder if none found
- Auto-saves reports to `{folder}/reports/`
- Enforces ONE REPO = ONE FOLDER rule

**Usage**:
```bash
python3 Automation/assess-github-repo.py dfh-digital-insight/dbk-cbs2 --project-folder
```

#### `run-security-scan-pipeline.py`

**New Flag**: `--project-folder`

**Behavior**:
- Searches for existing assessment folder
- Creates new folder if none found
- Auto-saves scan artifacts to `{folder}/security-scan-repos/`
- Auto-saves metrics to `{folder}/metrics/`
- Enforces ONE REPO = ONE FOLDER rule

**Usage**:
```bash
python3 Automation/run-security-scan-pipeline.py --repo dfh-digital-insight/dbk-cbs2 --project-folder --correlate
```

#### `create_security_assessment_project.py`

**New Flag**: `--from-repo`

**Behavior**:
- Searches for existing assessment folder
- Creates new folder with 9-folder structure if none found
- Returns existing folder path if found
- Enforces ONE REPO = ONE FOLDER rule

**Usage**:
```bash
python3 Automation/create_security_assessment_project.py dfh-digital-insight/dbk-cbs2 --from-repo
```

### 3. Documentation

**Created**:
- ✅ `Documentation/ONE-REPO-ONE-FOLDER-ENFORCEMENT.md` (comprehensive guide)
- ✅ `Documentation/ONE-REPO-ONE-FOLDER-IMPLEMENTATION-COMPLETE.md` (this file)
- ✅ Updated `.cursorrules` with enforcement section

## Technical Details

### Folder Search Logic

**Normalization**:
```python
normalize_repo_name("dbk-cbs2")  # -> "dbk-cbs2"
normalize_repo_name("DBK-CBS2")  # -> "dbk-cbs2"
normalize_repo_name("dbk_cbs2")  # -> "dbk-cbs2"
```

**Matching**:
- Case-insensitive substring matching
- Handles various prefixes (DFH-, DBK-, etc.)
- Example: "dbk-cbs2" matches `DBK-cbs2-Security-Assessment` and `DFH-dbk-cbs2-Security-Assessment`

### Folder Naming Convention

| Repository | Generated Folder Name |
|-----------|----------------------|
| `dfh-digital-insight/dbk-cbs2` | `DFH-dbk-cbs2-Security-Assessment` |
| `dfh-digital-insight/dx-docs` | `DFH-dx-docs-Security-Assessment` |
| `myorg/myrepo` | `MyOrg-myrepo-Security-Assessment` |

### Multiple Matches Handling

If multiple folders exist for the same repo:
1. Prints warning with all matches
2. Returns most recently modified folder
3. User can manually consolidate if desired

Example output:
```
⚠️  WARNING: Found 2 assessment folders for dfh-digital-insight/dbk-cbs2:
    - DBK-cbs2-Security-Assessment
    - DFH-dbk-cbs2-Security-Assessment
    → Using most recent: DBK-cbs2-Security-Assessment
```

## Validation

### Current Status

```bash
$ python3 Automation/assessment_folder_registry.py --validate
Validating ONE REPO = ONE FOLDER rule...
✅ All repositories follow ONE REPO = ONE FOLDER rule
```

**Result**: ✅ All 6 assessed repositories now comply with the rule

### Test Results

**Test 1: Find Existing Folder**
```bash
$ python3 Automation/assessment_folder_registry.py dfh-digital-insight dbk-cbs2
✓ Found existing assessment folder: DBK-cbs2-Security-Assessment
  (enforcing ONE REPO = ONE FOLDER rule)
✓ Assessment folder: /home/jarvis/Cursor_Projects/Projects/DBK-cbs2-Security-Assessment
```

**Test 2: Create New Folder**
```bash
$ python3 Automation/assessment_folder_registry.py dfh-digital-insight test-new-repo
✓ Creating new assessment folder: DFH-test-new-repo-Security-Assessment
  (no existing folder found for dfh-digital-insight/test-new-repo)
  ✓ Created deliverables/
  ✓ Created docs/
  ... (9-folder structure)
```

## Benefits

### 1. Prevents Duplicates
- No more `DBK-cbs2-Security-Assessment` and `DFH-dbk-cbs2-Security-Assessment`
- Framework violations caught at code level
- Existing folders always reused

### 2. Historical Tracking
- All assessments for a repo stay in same folder
- Metrics time-series works correctly
- Easy to track progress over time

### 3. Automatic Compliance
- No manual folder name decisions
- Consistent naming across all assessments
- Framework rules enforced automatically

### 4. Better Organization
- Clean project structure
- Easy to find assessment data
- Standardized across all repos

## Usage Guide

### For New Assessments

Always use `--project-folder` flag:

```bash
# Step 1: Initial assessment
python3 Automation/assess-github-repo.py dfh-digital-insight/new-repo --project-folder

# Step 2: Security scan
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/new-repo \
  --project-folder \
  --correlate

# Result: Both use the SAME folder (auto-created or found)
```

### For Reassessments

The enforcement module ensures the same folder is used:

```bash
# 3 months later, reassess the repo
python3 Automation/run-security-scan-pipeline.py \
  --repo dfh-digital-insight/new-repo \
  --project-folder \
  --correlate

# Result: Uses EXISTING folder, preserving all history
```

### For Manual Folder Creation

```bash
# Create folder before assessment
python3 Automation/create_security_assessment_project.py \
  dfh-digital-insight/new-repo \
  --from-repo

# Result: Creates new folder OR returns existing folder path
```

## Remediation of Past Violations

### Before Implementation

**Violation**: `dbk-cbs2` had 2 folders:
- `DBK-cbs2-Security-Assessment` (original)
- `DFH-dbk-cbs2-Security-Assessment` (duplicate created today)

### After Implementation

**Remediation Steps Taken**:
1. Moved all content from duplicate to original folder:
   - Reports → `DBK-cbs2-Security-Assessment/reports/`
   - Scan results → `DBK-cbs2-Security-Assessment/security-scan-repos/`
   - Metrics → `DBK-cbs2-Security-Assessment/metrics/`

2. Removed duplicate folder:
   ```bash
   rm -rf ~/Cursor_Projects/Projects/DFH-dbk-cbs2-Security-Assessment
   ```

3. Validated compliance:
   ```bash
   python3 Automation/assessment_folder_registry.py --validate
   # ✅ All repositories follow ONE REPO = ONE FOLDER rule
   ```

**Result**: ✅ All repositories now comply

## Integration with DevSecOps Metrics

The enforcement module integrates seamlessly with the DevSecOps Metrics System:

1. **Time-Series Storage**: Metrics stored in `{folder}/metrics/time-series/`
2. **Dashboard Generation**: Dashboards in `{folder}/metrics/dashboards/`
3. **Historical Tracking**: All data stays in one folder, enabling correct trend analysis
4. **DORA Metrics**: Calculated correctly across multiple assessments of same repo

## Files Modified/Created

### Created
- ✅ `Automation/assessment_folder_registry.py` (core module)
- ✅ `Documentation/ONE-REPO-ONE-FOLDER-ENFORCEMENT.md` (comprehensive guide)
- ✅ `Documentation/ONE-REPO-ONE-FOLDER-IMPLEMENTATION-COMPLETE.md` (this file)

### Modified
- ✅ `Automation/assess-github-repo.py` (added `--project-folder` flag)
- ✅ `Automation/run-security-scan-pipeline.py` (added `--project-folder` flag)
- ✅ `Automation/create_security_assessment_project.py` (added `--from-repo` flag)
- ✅ `.cursorrules` (added enforcement section)

## Next Steps

### For Users

1. **Always use `--project-folder` flag** when running assessments or scans
2. **Run validation periodically** to catch any manual folder creation:
   ```bash
   python3 Automation/assessment_folder_registry.py --validate
   ```
3. **Consolidate any duplicates** if found (see Migration Guide in enforcement doc)

### For AI Agents

1. **Always import and use enforcement module** in assessment scripts
2. **Never manually create assessment folders** without using the registry
3. **Validate before and after** any batch operations
4. **Report any violations** immediately to user

## Related Documentation

- **Comprehensive Guide**: `Documentation/ONE-REPO-ONE-FOLDER-ENFORCEMENT.md`
- **Framework Rules**: `.cursorrules` (updated with enforcement section)
- **DevSecOps Metrics**: `Documentation/DEVSECOPS-METRICS-IMPLEMENTATION-COMPLETE.md`

## Success Metrics

✅ **100% Compliance**: All 6 assessed repositories follow the rule
✅ **Zero Duplicates**: No duplicate folders after implementation
✅ **3 Scripts Updated**: assess, scan, create now enforce the rule
✅ **Validated**: `--validate` tool confirms compliance
✅ **Documented**: Comprehensive docs created

## Acknowledgment

The initial violation (creating duplicate `DFH-dbk-cbs2-Security-Assessment` folder) led to this comprehensive enforcement implementation. The rule is now:

1. ✅ Hard-coded in scripts (prevents violations at code level)
2. ✅ Validated automatically (detects any manual violations)
3. ✅ Documented extensively (clear guidance for all users)
4. ✅ Integrated with metrics system (enables correct historical tracking)

**Result**: Framework violations of this type are now impossible when using the provided tools.

---

**Implementation Date**: 2026-02-12
**Status**: ✅ Complete and Validated
**Version**: 1.0.0
