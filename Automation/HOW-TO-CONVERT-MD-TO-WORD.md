# How to Convert Markdown to Word Documents with Mermaid Diagrams

**Document Type:** Technical Guide
**Author:** Augustine Jolliffe, AI Security Engineer
**Organization:** Candescent Financial Services
**Framework:** NIST CSF 2.0
**Version:** 2.0
**Last Updated:** 2025-11-07

---

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [Detailed Usage](#detailed-usage)
5. [Features](#features)
6. [Troubleshooting](#troubleshooting)
7. [Advanced Configuration](#advanced-configuration)
8. [Audit Trail](#audit-trail)

---

## Overview

The JARVIS Universal Markdown to Word Converter (`convert_all_md_to_word_with_mermaid.py`) is a comprehensive automation tool that:

- ✅ Converts Markdown files to professionally formatted Word documents
- ✅ Renders Mermaid diagrams as high-resolution PNG images (1920x1080)
- ✅ Embeds rendered diagrams directly into Word documents
- ✅ Detects process flows and warns if diagrams are missing
- ✅ Generates audit trails for compliance
- ✅ Handles tables, code blocks, lists, and complex formatting
- ✅ Places output files alongside source Markdown files

---

## Prerequisites

### Required Software

#### 1. Python 3.7+
```bash
python3 --version
```

#### 2. Python Packages
```bash
pip install python-docx markdown markdown2
```

#### 3. Mermaid CLI (for diagram rendering)

**Global Installation (Recommended):**
```bash
npm install -g @mermaid-js/mermaid-cli
```

**Local Installation (Project-specific):**
```bash
cd /path/to/Candescent_AI_Folders/010_AI-Governance\ \(Org-wide\)/Application-Security-Strategy
npm install --save-dev @mermaid-js/mermaid-cli
```

**Verification:**
```bash
mmdc --version
# OR
npx mmdc --version
```

### File Structure

```
JARVIS/
├── Automation/
│   ├── convert_all_md_to_word_with_mermaid.py  ← Main script
│   ├── HOW-TO-CONVERT-MD-TO-WORD.md            ← This guide
│   └── conversion_audit_log.txt                ← Generated audit trail
└── [Project Folders]/
    ├── document.md                             ← Source Markdown
    ├── document.docx                           ← Generated Word doc
    └── mermaid_images/                         ← Generated diagrams
        └── document_diagram_0.png
```

---

## Quick Start

### Option 1: Convert All Markdown Files (Repository-wide)

```bash
cd /home/tgg/Cursor_Projects/JARVIS/Automation

python3 convert_all_md_to_word_with_mermaid.py
```

### Option 2: Convert Single File (Modify script)

Edit the script's `main()` function to process a single file:

```python
# In convert_all_md_to_word_with_mermaid.py
def main():
    # Replace find_markdown_files() with:
    md_files = [Path("/path/to/specific/file.md")]

    # ... rest of script
```

Then run:
```bash
python3 convert_all_md_to_word_with_mermaid.py
```

---

## Detailed Usage

### Step-by-Step Conversion Process

#### Step 1: Navigate to Automation Directory

```bash
cd /home/tgg/Cursor_Projects/JARVIS/Automation
```

#### Step 2: Run the Conversion Script

```bash
python3 convert_all_md_to_word_with_mermaid.py
```

#### Step 3: Monitor Progress

The script will display:
- Total files found
- Current file being processed
- Progress percentage
- Mermaid diagram rendering status
- Success/failure for each file

**Example Output:**
```
================================================================================
JARVIS Universal Markdown to Word Converter v2.0
With High-Resolution Mermaid Diagram Rendering
================================================================================
Author: Augustine Jolliffe, AI Security Engineer
Organization: Candescent Financial Services
Framework: NIST CSF 2.0
================================================================================

Scanning for Markdown files...
Found 319 Markdown files to process

[1/319] (0%)
  Processing: risky-data-exposure-inventory.md
    Rendering mermaid diagram 1/2... ✓
    Rendering mermaid diagram 2/2... ✓
    ✓ Converted to Word: risky-data-exposure-inventory.docx

[2/319] (1%)
  Processing: owner-communication-workflow.md
    ⚠️  WARNING: Process flow detected but no mermaid diagram found
    ✓ Converted to Word: owner-communication-workflow.docx

...

================================================================================
Conversion Summary
================================================================================
Total files:     319
✓ Successful:    317
✗ Failed:        2
Time elapsed:    1847.32 seconds

Word documents and Mermaid images saved alongside their source MD files
================================================================================

✓ Audit log saved to: .../Automation/conversion_audit_log.txt
```

#### Step 4: Verify Output

Generated files are placed alongside source Markdown files:

```bash
# Example structure after conversion
IAM-EntraID/
├── risky-data-exposure-inventory.md      ← Source
├── risky-data-exposure-inventory.docx    ← Generated Word doc
└── mermaid_images/                       ← Generated diagrams
    ├── risky-data-exposure-inventory_diagram_0.png
    └── risky-data-exposure-inventory_diagram_1.png
```

---

## Features

### 1. High-Resolution Mermaid Diagram Rendering

**Configuration:**
- Width: 1920px
- Height: 1080px
- Background: White (for Word compatibility)
- Format: PNG

**Supported Mermaid Diagram Types:**
- Flowcharts
- Sequence diagrams
- Class diagrams
- State diagrams
- Entity-relationship diagrams
- Gantt charts
- And more...

**Example Markdown:**
````markdown
```mermaid
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
    C --> E[End]
    D --> E
```
````

**Generated Word Output:**
- Embedded high-res PNG image
- Centered alignment
- Figure caption (e.g., "Figure 1: Process Flow Diagram")

---

### 2. Process Flow Detection

The script automatically detects documents describing process flows based on keywords:

- workflow
- process
- procedure
- step-by-step
- remediation
- incident response
- playbook
- runbook
- architecture
- flow diagram
- data flow
- sequence

**If a process flow is detected but NO mermaid diagram is present:**
```
⚠️  WARNING: Process flow detected but no mermaid diagram found
```

**Action Required:**
- Add a mermaid diagram to visualize the process flow
- OR acknowledge that the process is simple enough not to require a diagram

---

### 3. Comprehensive Markdown Conversion

**Supported Elements:**

| Markdown Element | Word Output |
|-----------------|-------------|
| Headers (`#`, `##`, etc.) | Styled headings (H1-H6) |
| Bold text (`**text**`) | Bold formatting |
| Italic text (`*text*`) | Italic formatting |
| Code blocks (` ``` `) | Monospace font, gray background |
| Inline code (`` `code` ``) | Monospace font |
| Bullet lists (`-`, `*`) | Bulleted lists |
| Numbered lists (`1.`) | Numbered lists |
| Tables | Formatted tables (Light Grid Accent 1 style) |
| Horizontal rules (`---`) | Underline separator |
| Links (`[text](url)`) | Plain text (URL removed) |

---

### 4. Candescent Branding

Word documents are styled with Candescent branding:

- **Heading Color:** RGB(0, 51, 102) - Candescent blue
- **Document Metadata:**
  - Source filename
  - Generation timestamp
  - Framework reference (NIST CSF 2.0)

---

### 5. Audit Trail Generation

Every conversion run generates an audit log:

**Location:** `Automation/conversion_audit_log.txt`

**Log Contents:**
- Timestamp for each action
- File being processed
- Action taken (RENDER_MERMAID, CONVERT_TO_WORD, etc.)
- Status (SUCCESS, FAILED, WARNING)
- Error details (if applicable)

**Example Log Entry:**
```
================================================================================
Conversion Run: 2025-11-07 15:23:45
================================================================================

[2025-11-07 15:23:46] RENDER_MERMAID - risky-data-exposure-inventory_diagram_0.png
  Status: SUCCESS
  Details: Diagram 0 for risky-data-exposure-inventory.md

[2025-11-07 15:23:48] CONVERT_TO_WORD - risky-data-exposure-inventory.md
  Status: SUCCESS
  Details: Output: risky-data-exposure-inventory.docx

[2025-11-07 15:23:50] PROCESS_FLOW_CHECK - owner-communication-workflow.md
  Status: WARNING
  Details: Process flow detected but no mermaid diagram
```

---

## Troubleshooting

### Issue 1: `mermaid-cli not found`

**Error Message:**
```
ERROR: mermaid-cli not found. Install: npm install -g @mermaid-js/mermaid-cli
```

**Solution:**
```bash
# Install globally
npm install -g @mermaid-js/mermaid-cli

# OR use npx (no installation required)
# The script will automatically try npx if global install not found
```

**Verify Installation:**
```bash
mmdc --version
```

---

### Issue 2: `Timeout rendering mermaid diagram`

**Error Message:**
```
ERROR: Timeout rendering mermaid diagram after 3 attempts: diagram_0.png
```

**Causes:**
- Complex diagram with many nodes/edges
- System resource constraints
- Network issues (if using online fonts)

**Solutions:**

1. **Increase Timeout:**
   Edit `convert_all_md_to_word_with_mermaid.py`:
   ```python
   MERMAID_TIMEOUT = 180  # Increase from 120 to 180 seconds
   ```

2. **Simplify Diagram:**
   Break complex diagrams into multiple smaller diagrams

3. **Check System Resources:**
   ```bash
   htop  # Monitor CPU/memory usage
   ```

---

### Issue 3: `python-docx not installed`

**Error Message:**
```
ModuleNotFoundError: No module named 'docx'
```

**Solution:**
```bash
pip install python-docx markdown markdown2
```

**Verify Installation:**
```bash
pip show python-docx
```

---

### Issue 4: Word Document Formatting Issues

**Problem:** Tables or code blocks not displaying correctly

**Solution:**
1. **Update python-docx:**
   ```bash
   pip install --upgrade python-docx
   ```

2. **Check Markdown Syntax:**
   - Ensure tables have proper header separator (`|---|---|`)
   - Ensure code blocks use triple backticks (` ``` `)

3. **Manual Formatting:**
   - Open generated Word document
   - Apply desired styles manually
   - Save as template for future use

---

### Issue 5: Mermaid Diagram Not Embedded

**Problem:** Word document shows placeholder text instead of diagram

**Possible Causes:**
- Mermaid CLI failed to render
- Image file not found
- Incorrect file path

**Solution:**
1. **Check Audit Log:**
   ```bash
   cat Automation/conversion_audit_log.txt | grep RENDER_MERMAID
   ```

2. **Verify Image Files:**
   ```bash
   ls -lh [document-folder]/mermaid_images/
   ```

3. **Test Mermaid CLI Manually:**
   ```bash
   echo 'graph TD; A-->B;' | mmdc -i - -o test.png
   ```

4. **Check Mermaid Syntax:**
   - Validate at https://mermaid.live/
   - Fix any syntax errors

---

## Advanced Configuration

### Customize Output Directories

**Default Behavior:** Output files placed alongside source Markdown files

**To Change:**
Edit `convert_all_md_to_word_with_mermaid.py`:

```python
def process_markdown_file(md_file: Path) -> Tuple[bool, str]:
    # ...

    # CUSTOM OUTPUT DIRECTORY
    output_dir = ROOT_DIR / "Automation" / "Generated-Artifacts" / "Word-Documents"
    output_dir.mkdir(parents=True, exist_ok=True)
    word_file = output_dir / f"{md_file.stem}.docx"

    # ... rest of function
```

---

### Exclude Additional Directories

**To exclude specific directories from processing:**

Edit the `EXCLUDE_DIRS` configuration:

```python
EXCLUDE_DIRS = {
    '.git', 'node_modules', '.venv', '__pycache__',
    'Generated-Artifacts', 'word_documents',
    'mermaid_images', 'onedrive', '.cursor', '.vscode',
    'OLD-ARCHIVES',  # Add custom exclusion
    'DRAFTS',        # Add custom exclusion
}
```

---

### Adjust Image Size in Word Documents

**To change embedded image width:**

Edit `WORD_IMAGE_WIDTH` configuration:

```python
WORD_IMAGE_WIDTH = 6.5  # inches (default)
# Change to:
WORD_IMAGE_WIDTH = 5.0  # Smaller images
# OR
WORD_IMAGE_WIDTH = 7.0  # Larger images (may exceed page width)
```

---

### Change Mermaid Diagram Resolution

**To adjust diagram resolution:**

Edit mermaid rendering configuration:

```python
MERMAID_WIDTH = 1920   # pixels (default)
MERMAID_HEIGHT = 1080  # pixels (default)

# For higher resolution (4K):
MERMAID_WIDTH = 3840
MERMAID_HEIGHT = 2160

# For lower resolution (HD):
MERMAID_WIDTH = 1280
MERMAID_HEIGHT = 720
```

---

## Audit Trail

### Location

```
Automation/conversion_audit_log.txt
```

### Purpose

- **Compliance:** Track all document conversions for NIST CSF 2.0 compliance
- **Troubleshooting:** Identify failed conversions and error patterns
- **Quality Assurance:** Verify successful conversion of all documents

### Log Retention

- Audit log is **append-only** (never overwritten)
- Each conversion run adds a new section
- Manually archive/rotate log file as needed:

```bash
# Archive old log
mv conversion_audit_log.txt conversion_audit_log_$(date +%Y%m%d).txt

# Script will create a new log automatically
```

---

## Best Practices

### 1. Always Include Mermaid Diagrams for Process Flows

**Requirement:** All documents describing workflows, procedures, or processes SHALL include mermaid diagrams.

**Example:**
````markdown
## Remediation Workflow

The following diagram illustrates the 4-phase remediation workflow:

```mermaid
graph LR
    A[Identify Risk] --> B[Notify Owner]
    B --> C[Remediate]
    C --> D[Validate]
    D --> E[Close]
```

### Phase 1: Identify Risk
...
````

---

### 2. Test Mermaid Diagrams Before Conversion

**Best Practice:** Validate mermaid syntax at https://mermaid.live/ before running conversion

**Benefits:**
- Catch syntax errors early
- Preview diagram layout
- Optimize diagram complexity

---

### 3. Run Conversion in Batches

**For large repositories (300+ files):**

1. **Convert by folder:**
   ```python
   # Modify find_markdown_files() to target specific folder
   md_files = list(Path("/path/to/specific/folder").rglob("*.md"))
   ```

2. **Monitor system resources**
3. **Review audit log after each batch**

---

### 4. Version Control

**Commit converted Word documents to Git:**

```bash
cd /path/to/Candescent_AI_Folders
git add **/*.docx
git add **/mermaid_images/*.png
git commit -m "docs: regenerate Word documents with updated diagrams"
git push origin main
```

---

## Contact & Support

**Author:** Augustine Jolliffe
**Title:** AI Security Engineer
**Organization:** Candescent Financial Services

**For issues or questions:**
- Review this guide
- Check audit log (`conversion_audit_log.txt`)
- Consult JARVIS (Project Manager AI Agent)

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 2.0 | 2025-11-07 | Enhanced script with audit trail, process flow detection, retry logic |
| 1.0 | 2024-10-31 | Initial version with basic mermaid rendering |

---

**Document Status:** Production-Ready
**Compliance Framework:** NIST CSF 2.0
**Last Reviewed:** 2025-11-07
