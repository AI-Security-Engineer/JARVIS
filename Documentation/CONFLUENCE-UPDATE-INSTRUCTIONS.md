# Confluence AppSec Pages Update Instructions

**Created:** 2026-01-18
**Framework:** JARVIS
**Status:** Ready for execution

---

## Summary

Updated Confluence AppSec pages with comprehensive Snyk vs Contrast Security analysis, including:
- ✅ **NEW PAGE CREATED:** Security Tools Standardization Analysis (Page ID: 578258793)
- 📋 **READY FOR UPDATE:** Security Tools & Integration (Page ID: 546341005)
- 📋 **READY FOR UPDATE:** Secure Development Lifecycle (SDLC) (Page ID: 546340986)

---

## ✅ Completed: Security Tools Standardization Analysis Page

**Page ID:** 578258793
**URL:** https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/578258793/Security+Tools+Standardization+Analysis
**Status:** ✅ Created successfully

**Content Includes:**
- Executive summary with key findings
- Platform coverage comparison table
- Critical gap analysis (DAST vs RASP)
- Standardization options (Snyk Primary vs Contrast Primary)
- Fact-based evidence comparison table
- Platform strengths analysis
- Decision framework
- Implementation recommendations
- Latest 2025 features
- Cost and developer experience comparisons

**Next Step:** Upload images (see Image Upload section below)

---

## 📋 Pending: Update Security Tools & Integration Page

**Page ID:** 546341005
**Current URL:** https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/546341005/Security+Tools+Integration

### Update Method 1: Using Atlassian MCP Server

```bash
# Read updated content
UPDATED_CONTENT=$(cat data/confluence_pages/child_page_4_security_tools_and_integration_updated.json | jq -r '.content')

# Use Atlassian MCP tool (via JARVIS or directly):
atlassian_update_confluence_page
  page_id: "546341005"
  title: "Security Tools & Integration"
  content: [UPDATED_CONTENT]
  content_format: "wiki"
```

### Update Method 2: Using Python Script

```bash
cd /home/augustine/Cursor_Projects/JARVIS
python3 Automation/update_security_tools_page_with_snyk.py
```

**Note:** Script requires Atlassian credentials in `~/.cursor/mcp.json`

### Update Method 3: Manual Update

1. Navigate to: https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/546341005/Security+Tools+Integration
2. Click "Edit"
3. Replace content with content from: `data/confluence_pages/child_page_4_security_tools_and_integration_updated.json`
4. Save

**Key Changes:**
- Added Snyk to tool integration status table
- Updated Contrast status to "Leading Candidate (not finalized)"
- Added platform coverage comparison table
- Added Snyk section with full capabilities
- Added standardization options analysis
- Updated tool integration architecture
- Added link to Standardization Analysis page

---

## 📋 Pending: Update Secure Development Lifecycle (SDLC) Page

**Page ID:** 546340986
**Current URL:** https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/546340986/Secure+Development+Lifecycle+SDLC

### Update Method 1: Using Atlassian MCP Server

```bash
# Read updated content
UPDATED_CONTENT=$(cat data/confluence_pages/child_page_2_secure_development_lifecycle_\(sdlc\)_updated.json | jq -r '.content')

# Use Atlassian MCP tool:
atlassian_update_confluence_page
  page_id: "546340986"
  title: "Secure Development Lifecycle (SDLC)"
  content: [UPDATED_CONTENT]
  content_format: "wiki"
```

### Update Method 2: Manual Update

1. Navigate to: https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/546340986/Secure+Development+Lifecycle+SDLC
2. Click "Edit"
3. Replace "Security Testing" section with updated content from: `data/confluence_pages/child_page_2_secure_development_lifecycle_(sdlc)_updated.json`
4. Save

**Key Changes:**
- Updated security testing section to reflect standardization under evaluation
- Added note about Snyk vs Contrast decision pending
- Updated tool integration section
- Added info panel about standardization status
- Added link to Standardization Analysis page

---

## 📋 Image Upload Instructions

### Images to Upload

1. **security-tools-standardization-decision-flow.png**
   - Location: `mermaid_images/security-tools-standardization-decision-flow.png`
   - Upload to: Security Tools Standardization Analysis page (578258793)

2. **security-methodology-coverage-comparison.png**
   - Location: `mermaid_images/security-methodology-coverage-comparison.png`
   - Upload to: Security Tools Standardization Analysis page (578258793)

### Upload Method 1: Confluence UI

1. Navigate to: https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/578258793/Security+Tools+Standardization+Analysis
2. Click "Edit"
3. Click "Insert" → "Files and images" → "Upload files"
4. Upload both PNG files
5. Images will be automatically referenced in the page content

### Upload Method 2: Confluence REST API

```bash
# Upload image 1
curl -X POST \
  "https://candescentco.atlassian.net/wiki/rest/api/content/578258793/child/attachment" \
  -H "Authorization: Basic [base64_encoded_credentials]" \
  -H "X-Atlassian-Token: no-check" \
  -F "file=@mermaid_images/security-tools-standardization-decision-flow.png" \
  -F "comment=Security Tools Standardization Decision Flow diagram"

# Upload image 2
curl -X POST \
  "https://candescentco.atlassian.net/wiki/rest/api/content/578258793/child/attachment" \
  -H "Authorization: Basic [base64_encoded_credentials]" \
  -H "X-Atlassian-Token: no-check" \
  -F "file=@mermaid_images/security-methodology-coverage-comparison.png" \
  -F "comment=Security Methodology Coverage Comparison diagram"
```

### Image References in Page Content

The page content already includes image references:
- `!security-tools-standardization-decision-flow.png|width=100%!`
- `!security-methodology-coverage-comparison.png|width=100%!`

Once images are uploaded, they will automatically display.

---

## Content Files Ready

All content files are prepared and ready for update:

1. **New Page Content:**
   - `data/confluence_pages/security_tools_standardization_analysis.json` ✅ (Page created)

2. **Updated Page Content:**
   - `data/confluence_pages/child_page_4_security_tools_and_integration_updated.json` 📋 (Ready for update)
   - `data/confluence_pages/child_page_2_secure_development_lifecycle_(sdlc)_updated.json` 📋 (Ready for update)

3. **Visualizations:**
   - `mermaid_images/security-tools-standardization-decision-flow.png` ✅ (Generated)
   - `mermaid_images/security-methodology-coverage-comparison.png` ✅ (Generated)

---

## Key Findings Documented

### Critical Gaps:
1. **Contrast does NOT have DAST** - Fact-based evidence
2. **Snyk does NOT have RASP** - Fact-based evidence

### Coverage:
- **Snyk:** 86% (6/7 methodologies) - Missing RASP
- **Contrast:** 86% (6/7 methodologies) - Missing DAST

### Standardization Options:
1. **Option 1:** Snyk Primary (86%) + Contrast RASP (14%)
   - Better developer experience, lower cost, latest AI-driven DAST
2. **Option 2:** Contrast Primary (86%) + Snyk DAST (14%)
   - Unified platform, runtime-aware prioritization, RASP included

### Recommendation:
- **Recommended:** Snyk Primary + Contrast RASP (based on fresh assessment)
- **Alternative:** Contrast Primary + Snyk DAST (if unified platform preferred)

---

## Automation Scripts Created

1. `Automation/update_security_tools_page_with_snyk.py` - Script to update Security Tools & Integration page
2. `Automation/update_security_tools_confluence_page.py` - Helper script

**Note:** Scripts require Atlassian credentials in `~/.cursor/mcp.json`

---

## Next Steps

### Immediate:
1. ✅ **DONE:** Created Security Tools Standardization Analysis page
2. 📋 **TODO:** Update Security Tools & Integration page
3. 📋 **TODO:** Update Secure Development Lifecycle (SDLC) page
4. 📋 **TODO:** Upload Mermaid diagram images

### For Image Upload:
- Use Confluence UI (easiest) or REST API
- Images are in `mermaid_images/` directory
- Page content already references images

### For Page Updates:
- Use Atlassian MCP server tools
- Or use Python scripts (requires credentials)
- Or update manually via Confluence UI

---

**Last Updated:** 2026-01-18
**Framework:** JARVIS
**Status:** 1/3 pages complete, 2/3 ready for update, images ready for upload
