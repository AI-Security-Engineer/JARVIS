# Enterprise Application Inventory Analysis

## Overview
This tool analyzes your SharePoint Enterprise Application Inventory to:
1. **Categorize applications** by functionality (SAST, DAST, IAST, RASP, Artifact Repository, Code Repos, etc.)
2. **Identify redundant tools** within each category
3. **Generate comprehensive reports** for decision-making

## Prerequisites
- Python 3.7+
- Exported data from SharePoint list (CSV or JSON format)

## How to Export Data from SharePoint

### Option 1: Export to Excel/CSV
1. Navigate to your SharePoint list
2. Click the **Export** button (usually in the toolbar)
3. Select **Export to Excel** or **Export to CSV**
4. Save the file locally

### Option 2: Manual Data Entry
If export is not available, create a CSV file with these columns:
- `Title` or `Application Name` (required)
- `Vendor` or `Publisher` (optional)
- `Description` (optional)

## Usage

### Basic Usage
```bash
python sharepoint-app-inventory-analyzer.py <input_file> [output_file]
```

### Examples
```bash
# Analyze CSV export from SharePoint
python sharepoint-app-inventory-analyzer.py enterprise-apps.csv

# Specify custom output file
python sharepoint-app-inventory-analyzer.py enterprise-apps.csv analysis-report.json
```

## Output

The tool generates two files:
1. **JSON Report** (`analysis-report.json`) - Machine-readable format
2. **Markdown Report** (`analysis-report.md`) - Human-readable format

### Report Contents

#### Summary
- Total number of applications
- Number of categories identified
- Number of redundancy groups found

#### Applications by Category
Organized by functional category:
- **SAST** (Static Application Security Testing)
- **DAST** (Dynamic Application Security Testing)
- **IAST** (Interactive Application Security Testing)
- **RASP** (Runtime Application Self-Protection)
- **SCA** (Software Composition Analysis)
- **Secret Scanning**
- **Artifact Repository**
- **Code Repository**
- **CI/CD**
- **Container Security**
- **Infrastructure as Code**
- **Secrets Management**
- **Vulnerability Management**
- **SIEM**
- **SOAR**
- **Identity & Access Management**
- **Compliance & Governance**
- **Code Quality**
- **Performance Monitoring**
- **Log Management**
- **Other**

#### Redundancy Analysis
Identifies applications that serve similar functions and may be redundant.

## Categories Detected

The tool automatically categorizes applications based on:
- Application name
- Vendor/Publisher name
- Description text

### Common Tool Mappings

**SAST Tools:**
- SonarQube, Checkmarx, Veracode, Fortify, Coverity, Semgrep, CodeQL, Bandit, Brakeman

**DAST Tools:**
- Burp Suite, OWASP ZAP, Acunetix, AppScan, Netsparker, Rapid7, Qualys, Tenable

**SCA Tools:**
- Snyk, WhiteSource, Black Duck, FOSSA, Mend, Dependabot, Renovate

**Artifact Repositories:**
- Nexus, Artifactory, JFrog, Harbor, Docker Registry

**Code Repositories:**
- GitHub, GitLab, Bitbucket, Azure DevOps, SVN

**CI/CD Tools:**
- Jenkins, GitLab CI, GitHub Actions, Azure Pipelines, CircleCI, Travis, Bamboo, TeamCity

## Next Steps

After running the analysis:
1. Review the redundancy groups
2. Evaluate consolidation opportunities
3. Consider cost savings from tool consolidation
4. Assess security coverage gaps
5. Plan migration strategy for redundant tools

## Troubleshooting

### Authentication Required
If you cannot access the SharePoint list directly:
1. Export the list to CSV/Excel manually
2. Use the exported file with this tool

### Missing Categories
If applications are not properly categorized:
- Add more descriptive information to the SharePoint list
- Manually review and update categories in the output report

### No Redundancies Found
This may indicate:
- Good tool diversity
- Need for more detailed application descriptions
- Applications serving different use cases despite similar categories
