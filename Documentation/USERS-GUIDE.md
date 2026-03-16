# JARVIS User's Guide

**Version**: 1.0.0
**Last Updated**: 2026-01-07
**Status**: Production-Ready

---

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Core Capabilities (No Configuration Required)](#core-capabilities-no-configuration-required)
4. [Optional Integrations (Requires Configuration)](#optional-integrations-requires-configuration)
5. [Use Cases and Examples](#use-cases-and-examples)
6. [Configuration Guide](#configuration-guide)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)

---

## Introduction

### What is JARVIS?

**JARVIS** (Just A Rather Very Intelligent System) is an umbrella framework that combines:

- **JARVIS Core**: Intelligent project management, documentation, and automation
- **PAI** (Personal AI Infrastructure): Context management and specialized agents
- **Fabric Patterns**: 233+ proven AI prompts for structured tasks
- **MCP Integration**: Seamless connection with Cursor IDE and other tools

### What Can You Do with JARVIS?

JARVIS enables you to:

- ✅ **Create Projects**: Structured project management with templates
- ✅ **Generate Documentation**: NIST CSF 2.0, FFIEC, and compliance-ready docs
- ✅ **Create Diagrams**: High-resolution Mermaid diagrams (1920x1080)
- ✅ **Manage Agents**: Multi-agent orchestration with different AI models
- ✅ **Track Risks**: Automated risk register management
- ✅ **Search & Research**: Web search, documentation search, code analysis
- ✅ **Automate Workflows**: Pattern-based automation with Fabric
- ✅ **Integrate Tools**: Slack, Atlassian, GitHub, QuickBase, and more
- ✅ **Browser Automation**: Web scraping, dashboard access, testing
- ✅ **Document Conversion**: Markdown to Word with embedded diagrams

### Capability Overview

**Total Capabilities**: 80+ tools across 7 MCP servers

- **JARVIS Core**: 21 tools (no config needed)
- **Fabric Patterns**: 233 patterns (no config needed)
- **PAI Infrastructure**: 4 agents, 5 templates (no config needed)
- **Optional Integrations**: 59+ tools (require API keys/credentials)

---

## Getting Started

### Prerequisites

- **Cursor IDE** 0.40+ installed
- **Node.js** 18+ installed
- **Python** 3.8+ installed
- **Git** installed

### Quick Setup (5 Minutes)

1. **Restart Cursor IDE** to load MCP servers
2. **Verify Installation**:
   ```bash
   python3 Automation/capability-discovery.py --summary
   ```
3. **Test Core Tools**:
   ```bash
   # In Cursor Chat, try:
   "JARVIS, what time is it?"
   "JARVIS, create a new project called 'Test-Project'"
   ```

### Discovery Gate

JARVIS automatically runs capability discovery at the start of every chat session. This ensures you always know what tools are available.

**What It Does**:
- Discovers all available tools
- Checks for updates
- Recommends capabilities for your task
- Presents findings for your review

---

## Core Capabilities (No Configuration Required)

These capabilities work immediately without any setup:

### 1. JARVIS Core Tools (21 Tools)

#### Documentation Tools

**`jarvis_write_documentation`**
- **What**: Write markdown documentation with automatic date insertion
- **Use Case**: Create project docs, README files, guides
- **Example**: "Create documentation for my project"
- **Config Required**: ❌ None

**`jarvis_create_compliant_documentation`**
- **What**: Create compliance-ready documentation (NIST CSF 2.0, FFIEC, GRCM)
- **Use Case**: Security assessments, compliance reports, executive briefings
- **Example**: "Create a NIST CSF 2.0 security assessment document"
- **Config Required**: ❌ None

**`jarvis_convert_to_word`**
- **What**: Convert Markdown to Word with embedded Mermaid diagrams
- **Use Case**: Create presentations, reports for stakeholders
- **Example**: "Convert my markdown report to Word"
- **Config Required**: ❌ None

**`jarvis_analyze_documentation`**
- **What**: Analyze documentation quality and compliance gaps
- **Use Case**: Quality assurance, compliance validation
- **Example**: "Analyze all documentation in Projects/"
- **Config Required**: ❌ None

**`jarvis_generate_mermaid_diagram`**
- **What**: Generate high-resolution Mermaid diagrams (1920x1080)
- **Use Case**: Architecture diagrams, flowcharts, system designs
- **Example**: "Create a flowchart diagram for my system"
- **Config Required**: ❌ None

#### Project Management Tools

**`jarvis_create_project`**
- **What**: Create new JARVIS projects with templates
- **Use Case**: Start new projects with proper structure
- **Example**: "Create a project called 'Security-Audit'"
- **Config Required**: ❌ None

**`jarvis_update_risk_register`**
- **What**: Update and manage the JARVIS risk register
- **Use Case**: Track project risks, security issues
- **Example**: "Add a HIGH severity security risk"
- **Config Required**: ❌ None

#### Agent Management Tools

**`jarvis_create_agent`**
- **What**: Create specialized AI agents with different models
- **Use Case**: Multi-agent workflows, QA validation
- **Example**: "Create a QA agent using GPT-4o"
- **Config Required**: ❌ None

**`jarvis_list_available_models`**
- **What**: List all available AI models from Cursor
- **Use Case**: Choose the right model for your task
- **Example**: "What AI models are available?"
- **Config Required**: ❌ None

#### Research Tools

**`jarvis_web_search`**
- **What**: Search the web for information
- **Use Case**: Research, fact-checking, finding examples
- **Example**: "Search for best practices on API security"
- **Config Required**: ❌ None

**`jarvis_search_cursor_docs`**
- **What**: Search Cursor documentation
- **Use Case**: Learn about Cursor features, MCP servers
- **Example**: "Search Cursor docs for MCP configuration"
- **Config Required**: ❌ None

#### File Operations

**`jarvis_read_file`**, **`jarvis_write_file`**, **`jarvis_list_directory`**
- **What**: Read, write, and list files/directories
- **Use Case**: File management, code analysis
- **Example**: "Read the README.md file"
- **Config Required**: ❌ None

#### Configuration Tools

**`jarvis_get_cursor_settings`**
- **What**: Get current Cursor settings
- **Use Case**: Review configuration, troubleshoot
- **Example**: "Show me my Cursor settings"
- **Config Required**: ❌ None

**`jarvis_analyze_local_settings`**
- **What**: Analyze local Cursor configuration
- **Use Case**: Configuration validation, migration
- **Example**: "Analyze my local settings"
- **Config Required**: ❌ None

**`jarvis_recommend_settings`**
- **What**: Get tailored configuration recommendations
- **Use Case**: Optimize Cursor setup
- **Example**: "Recommend settings for security engineering"
- **Config Required**: ❌ None

**`jarvis_explain_setting`**
- **What**: Explain what a Cursor setting does
- **Use Case**: Understand configuration options
- **Example**: "Explain the mcpServers setting"
- **Config Required**: ❌ None

#### Utility Tools

**`jarvis_get_current_time`**
- **What**: Get current date/time (time-aware operations)
- **Use Case**: Timestamp documents, schedule tasks
- **Example**: "What's the current date?"
- **Config Required**: ❌ None

**`jarvis_package_mcp_servers`**
- **What**: Package MCP servers for migration
- **Use Case**: Move JARVIS to another system
- **Example**: "Package all MCP servers"
- **Config Required**: ❌ None

**`jarvis_access_cursor_dashboard`**
- **What**: Access Cursor dashboard data
- **Use Case**: Monitor usage, extract statistics
- **Example**: "Get my Cursor dashboard stats"
- **Config Required**: ❌ None

### 2. Fabric Patterns (233 Patterns)

**What**: Proven AI prompts for structured tasks

**Important**: JARVIS Fabric pattern tools **format prompts** for Cursor AI execution. They don't execute patterns directly. See [Fabric Pattern Workflow](FABRIC-PATTERN-WORKFLOW.md) for complete documentation.

**Categories**:
- **Analysis** (40+): `analyze_paper`, `analyze_threat_report`, `analyze_code`
- **Extraction** (30+): `extract_wisdom`, `extract_ideas`, `extract_references`
- **Creation** (50+): `create_design_document`, `create_mermaid_visualization`, `create_prd`
- **Improvement** (10+): `improve_writing`, `improve_prompt`, `improve_academic_writing`
- **Review** (8+): `review_code`, `review_design`, `rate_ai_result`
- **Transformation** (6+): `convert_to_markdown`, `translate`, `clean_text`

**How to Use**:
```typescript
// Step 1: Format the prompt (JARVIS tool)
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: "summarize",
  input_content: "Your content here",
  agent_name: "technical-writer",  // optional
  context_files: ["Work/context.md"]  // optional
});

// Step 2: Use formatted prompt with Cursor AI
// Copy result.formatted_prompt and use it in Cursor AI chat
```

**Workflow**:
1. JARVIS tool formats the pattern with your input
2. Returns a formatted prompt ready for Cursor AI
3. You use that prompt with Cursor AI to get results

**See Also**: [Fabric Pattern Workflow Documentation](FABRIC-PATTERN-WORKFLOW.md) for detailed workflow, examples, and best practices.

**Config Required**: ❌ None

### 3. PAI Infrastructure

**PAI Agents** (4 agents, 5 templates):
- `sysadmin-architect-agent`: System architecture expertise
- `example-agent`: Template for creating new agents
- `test-agent`: Testing and validation
- Templates: `researcher-agent`, `technical-writer-agent`, `code-reviewer-agent`, `security-analyst-agent`, `custom-agent-template`

**PAI Context**:
- `Context/templates/`: Project, security, technical context templates
- `Context/Work/`: Your work-related context (empty by default)
- `Context/Personal/`: Your personal context (empty by default)

**PAI Tools**:
- `pai_manage_context`: Read/write/switch context files
- `pai_agent_router`: Find and load agents
- `pai_run_skill`: Execute PAI skills
- `pai_query_local_ai`: Query local AI with agent context

**Config Required**:
- ❌ Core PAI: None
- ⚠️ Local AI: Requires local AI server (optional)

### 4. Microsoft Learn Docs (3 Tools)

**Tools**:
- `microsoft_docs_search`: Search Microsoft documentation
- `microsoft_code_sample_search`: Find code samples
- `microsoft_docs_fetch`: Fetch documentation pages

**Use Case**: Research Microsoft/Azure technologies

**Config Required**: ❌ None

### 5. Browser Use (15 Tools)

**Tools**: Navigate, click, type, screenshot, console access, network monitoring

**Use Case**: Web automation, testing, dashboard access

**Config Required**: ❌ None

### 6. Cursor MCP (20 Tools)

**Tools**: Cursor documentation, settings management, file operations, model listing

**Use Case**: Cursor IDE integration and management

**Config Required**: ❌ None

---

## Optional Integrations (Requires Configuration)

These capabilities require API keys, tokens, or credentials:

### 1. Slack Integration (10 Tools)

**Status**: ⚠️ **Requires Credentials**

**Tools**:
- `slack_search_messages`: Search Slack messages
- `slack_search_files`: Search Slack files
- `slack_search_users`: Search Slack users
- `slack_search_channels`: Search Slack channels
- `slack_send_message`: Send messages
- `slack_read_channel`: Read channel messages
- `slack_read_thread`: Read thread messages
- `slack_create_canvas`: Create Slack canvases
- `slack_read_canvas`: Read Slack canvases
- `slack_get_user_profile`: Get user profiles

**What You Can Do**:
- Search team communications
- Send project updates
- Create documentation canvases
- Monitor channels
- Share reports with team

**Configuration Required**:
- `SLACK_BOT_TOKEN`: Bot token from Slack API
- `SLACK_USER_TOKEN`: User token from Slack API

**Setup Guide**: See [Configuration Guide - Slack](#slack-configuration)

### 2. Atlassian Integration (7 Tools)

**Status**: ⚠️ **Requires Verification**

**Tools**:
- `atlassian_search_jira_issues`: Search Jira issues
- `atlassian_get_jira_issue`: Get Jira issue details
- `atlassian_create_jira_issue`: Create Jira issues
- `atlassian_update_jira_issue`: Update Jira issues
- `atlassian_search_confluence`: Search Confluence
- `atlassian_get_confluence_page`: Get Confluence pages
- `atlassian_create_confluence_page`: Create Confluence pages

**What You Can Do**:
- Track issues in Jira
- Create tickets from JARVIS
- Search and update Confluence documentation
- Automate project management workflows

**Configuration Required**:
- `ATLASSIAN_HOST`: Your Atlassian host (e.g., `yourcompany.atlassian.net`)
- `ATLASSIAN_EMAIL`: Your Atlassian email
- `ATLASSIAN_API_TOKEN`: API token from Atlassian

**Setup Guide**: See [Configuration Guide - Atlassian](#atlassian-configuration)

### 3. QuickBase Integration

**Status**: ⚠️ **Requires Credentials**

**Tools**:
- `jarvis_quickbase_query_records`: Query QuickBase records
- `jarvis_quickbase_get_record`: Get specific record
- `jarvis_quickbase_create_record`: Create records
- `jarvis_quickbase_update_record`: Update records
- `jarvis_quickbase_get_table_schema`: Get table schema

**What You Can Do**:
- Query business data
- Create/update records
- Integrate with business systems
- Automate data workflows

**Configuration Required**:
- `QUICKBASE_REALM`: Your QuickBase realm
- `QUICKBASE_USER_TOKEN`: QuickBase user token

**Setup Guide**: See [Configuration Guide - QuickBase](#quickbase-configuration)

### 4. GitHub Integration

**Status**: ⚠️ **Requires Credentials**

**Tools**: Repository management, issue tracking, code search

**What You Can Do**:
- Manage repositories
- Create issues and PRs
- Search code
- Automate GitHub workflows

**Configuration Required**:
- GitHub Personal Access Token
- Organization access (if needed)

**Setup Guide**: See [Configuration Guide - GitHub](#github-configuration)

### 5. CrowdStrike Falcon Integration

**Status**: ⚠️ **Requires Credentials**

**Tools**: Host management, detection analysis, vulnerability tracking

**What You Can Do**:
- Monitor security hosts
- Analyze detections
- Track vulnerabilities
- Security automation

**Configuration Required**:
- `FALCON_CLIENT_ID`: CrowdStrike API client ID
- `FALCON_CLIENT_SECRET`: CrowdStrike API client secret
- `FALCON_BASE_URL`: CrowdStrike region URL

**Setup Guide**: See [Configuration Guide - CrowdStrike](#crowdstrike-configuration)

### 6. Contrast Security Integration

**Status**: ⚠️ **Requires Credentials**

**Tools**: IAST vulnerability detection, application security

**What You Can Do**:
- Detect vulnerabilities
- Security scanning
- Application security monitoring

**Configuration Required**:
- `CONTRAST_HOST_NAME`: Contrast host
- `CONTRAST_API_KEY`: API key
- `CONTRAST_SERVICE_KEY`: Service key
- `CONTRAST_USERNAME`: Username
- `CONTRAST_ORG_ID`: Organization ID

**Setup Guide**: See [Configuration Guide - Contrast](#contrast-configuration)

### 7. Microsoft 365 Integration

**Status**: ⚠️ **Requires Credentials**

**Tools**: Office 365, SharePoint, Teams integration

**What You Can Do**:
- Access SharePoint
- Manage Teams
- Office 365 automation

**Configuration Required**:
- Microsoft 365 credentials
- Azure AD app registration

**Setup Guide**: See [Configuration Guide - Microsoft 365](#microsoft-365-configuration)

### 8. BigQuery Integration

**Status**: ⚠️ **Requires Credentials**

**Tools**: Security event queries, data analysis

**What You Can Do**:
- Query security events
- Analyze data trends
- Generate security reports

**Configuration Required**:
- GCP credentials
- BigQuery project access

**Setup Guide**: See [Configuration Guide - BigQuery](#bigquery-configuration)

---

## Use Cases and Examples

### Use Case 1: Create Compliance Documentation

**Scenario**: Create a NIST CSF 2.0 security assessment document

**Steps**:
1. **Get Current Time**:
   ```
   jarvis_get_current_time
   ```

2. **Create Compliant Documentation**:
   ```
   jarvis_create_compliant_documentation({
     file_path: "Projects/Security-Assessment/report.md",
     title: "Security Assessment Report",
     project_type: "security",
     compliance_frameworks: ["NIST CSF 2.0"],
     include_mermaid: true
   })
   ```

3. **Generate Architecture Diagram**:
   ```
   jarvis_generate_mermaid_diagram({
     diagram_type: "flowchart",
     description: "Security assessment process"
   })
   ```

4. **Convert to Word**:
   ```
   jarvis_convert_to_word({
     markdown_file: "Projects/Security-Assessment/report.md"
   })
   ```

**Result**: Professional compliance document with diagrams, ready for presentation.

**Config Required**: ❌ None

---

### Use Case 2: Multi-Agent Project Workflow

**Scenario**: Create a project with working agent and QA agent

**Steps**:
1. **List Available Models**:
   ```
   jarvis_list_available_models
   ```

2. **Create Working Agent**:
   ```
   jarvis_create_agent({
     agent_name: "Security-Analysis-Agent",
     agent_type: "working",
     task_type: "technical-work",
     workspace_path: "Projects/Security-Analysis/agent-workspace"
   })
   ```

3. **Create QA Agent** (different model):
   ```
   jarvis_create_agent({
     agent_name: "QA-Agent",
     agent_type: "qa",
     model: "GPT-4o",
     workspace_path: "Projects/Security-Analysis/qa-workspace"
   })
   ```

4. **Track Risks**:
   ```
   jarvis_update_risk_register({
     description: "Potential security vulnerability identified",
     severity: "HIGH",
     category: "Security"
   })
   ```

**Result**: Isolated agent workspaces with different models, QA validation, risk tracking.

**Config Required**: ❌ None

---

### Use Case 3: Research and Documentation

**Scenario**: Research a topic and create documentation

**Steps**:
1. **Web Search**:
   ```
   jarvis_web_search({
     query: "API security best practices 2026"
   })
   ```

2. **Search Microsoft Docs**:
   ```
   microsoft_docs_search({
     query: "Azure API security"
   })
   ```

3. **Search Cursor Docs**:
   ```
   jarvis_search_cursor_docs({
     query: "MCP server security"
   })
   ```

4. **Create Documentation**:
   ```
   jarvis_create_compliant_documentation({
     file_path: "Projects/API-Security/research.md",
     title: "API Security Best Practices",
     content: "[research findings]"
   })
   ```

**Result**: Comprehensive documentation with multiple sources.

**Config Required**: ❌ None

---

### Use Case 4: Fabric Pattern Workflow

**Scenario**: Use Fabric patterns to analyze and improve content

**Steps**:
1. **Analyze Content**:
   ```
   jarvis_execute_fabric_pattern_cursor({
     pattern_name: "analyze_paper",
     input_content: "[paper content]"
   })
   ```

2. **Extract Key Points**:
   ```
   jarvis_execute_fabric_pattern_cursor({
     pattern_name: "extract_wisdom",
     input_content: "[content]"
   })
   ```

3. **Improve Writing**:
   ```
   jarvis_execute_fabric_pattern_cursor({
     pattern_name: "improve_writing",
     input_content: "[draft content]"
   })
   ```

**Result**: Structured analysis and improved content.

**Config Required**: ❌ None

---

### Use Case 5: Browser Automation

**Scenario**: Extract data from a web dashboard

**Steps**:
1. **Navigate**:
   ```
   browser_navigate({
     url: "https://example.com/dashboard"
   })
   ```

2. **Take Snapshot**:
   ```
   browser_snapshot
   ```

3. **Extract Data**:
   ```
   browser_click({
     element: "Export button"
   })
   ```

**Result**: Automated web data extraction.

**Config Required**: ❌ None

---

## Configuration Guide

### Slack Configuration

**Required**: `SLACK_BOT_TOKEN`, `SLACK_USER_TOKEN`

**Steps**:
1. Go to [Slack API](https://api.slack.com/apps)
2. Create a new app
3. Get Bot Token (OAuth & Permissions → Bot User OAuth Token)
4. Get User Token (OAuth & Permissions → User OAuth Token)
5. Add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "slack": {
         "command": "npx",
         "args": ["-y", "tsx", "/path/to/slack-mcp-server/index.ts"],
         "env": {
           "SLACK_BOT_TOKEN": "xoxb-your-bot-token",
           "SLACK_USER_TOKEN": "xoxp-your-user-token"
         }
       }
     }
   }
   ```
6. Restart Cursor

**What You Get**: 10 Slack tools for team communication

---

### Atlassian Configuration

**Required**: `ATLASSIAN_HOST`, `ATLASSIAN_EMAIL`, `ATLASSIAN_API_TOKEN`

**Steps**:
1. Go to [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Create API token
3. Add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "atlassian": {
         "command": "npx",
         "args": ["-y", "tsx", "/path/to/atlassian-mcp-server/index.ts"],
         "env": {
           "ATLASSIAN_HOST": "yourcompany.atlassian.net",
           "ATLASSIAN_EMAIL": "your-email@company.com",
           "ATLASSIAN_API_TOKEN": "your-api-token"
         }
       }
     }
   }
   ```
4. Restart Cursor

**What You Get**: 7 tools for Jira and Confluence integration

---

### QuickBase Configuration

**Required**: `QUICKBASE_REALM`, `QUICKBASE_USER_TOKEN`

**Steps**:
1. Log in to QuickBase
2. Go to Account Settings → Security
3. Generate User Token
4. Add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "Jarvis_MCP": {
         "env": {
           "QUICKBASE_REALM": "your-realm",
           "QUICKBASE_USER_TOKEN": "your-token"
         }
       }
     }
   }
   ```
5. Restart Cursor

**What You Get**: 5 tools for QuickBase data management

---

### GitHub Configuration

**Required**: GitHub Personal Access Token

**Steps**:
1. Go to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
2. Generate token with `repo`, `read:org` scopes
3. Add your token to **`jarvis-credentials/credentials.env`** only (single source): `GITHUB_PERSONAL_ACCESS_TOKEN`, `GITHUB_WORK_TOKEN`, or `GITHUB_ENTERPRISE_ADMIN_TOKEN`. Run `Automation/update-mcp-with-credentials.sh`, then restart Cursor. Do not paste tokens into `mcp.json`.

**What You Get**: Repository management, issue tracking, code search

---

### CrowdStrike Configuration

**Required**: `FALCON_CLIENT_ID`, `FALCON_CLIENT_SECRET`, `FALCON_BASE_URL`

**Steps**:
1. Log in to [CrowdStrike Console](https://falcon.crowdstrike.com)
2. Go to Support → API Clients and Keys
3. Create API client with scopes: Hosts:Read, Detections:Read, Spotlight:Read
4. Add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "falcon": {
         "env": {
           "FALCON_CLIENT_ID": "your-client-id",
           "FALCON_CLIENT_SECRET": "your-client-secret",
           "FALCON_BASE_URL": "https://api.us-2.crowdstrike.com"
         }
       }
     }
   }
   ```
5. Restart Cursor

**What You Get**: Security host management, detection analysis

---

### Contrast Configuration

**Required**: `CONTRAST_HOST_NAME`, `CONTRAST_API_KEY`, `CONTRAST_SERVICE_KEY`, `CONTRAST_USERNAME`, `CONTRAST_ORG_ID`

**Steps**:
1. Log in to Contrast Security
2. Get API credentials from Settings
3. Add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "contrast": {
         "command": "java",
         "args": [
           "-jar",
           "/path/to/mcp-contrast.jar",
           "--CONTRAST_HOST_NAME=your-host",
           "--CONTRAST_API_KEY=your-api-key",
           "--CONTRAST_SERVICE_KEY=your-service-key",
           "--CONTRAST_USERNAME=your-username",
           "--CONTRAST_ORG_ID=your-org-id"
         ]
       }
     }
   }
   ```
4. Restart Cursor

**What You Get**: IAST vulnerability detection, application security

---

### Microsoft 365 Configuration

**Required**: Azure AD app registration, credentials

**Steps**:
1. Register app in [Azure Portal](https://portal.azure.com)
2. Configure API permissions
3. Get client ID and secret
4. Add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "Microsoft365": {
         "env": {
           "MICROSOFT_CLIENT_ID": "your-client-id",
           "MICROSOFT_CLIENT_SECRET": "your-client-secret",
           "MICROSOFT_TENANT_ID": "your-tenant-id"
         }
       }
     }
   }
   ```
5. Restart Cursor

**What You Get**: Office 365, SharePoint, Teams integration

---

### BigQuery Configuration

**Required**: GCP credentials, BigQuery access

**Steps**:
1. Create GCP service account
2. Grant BigQuery access
3. Download credentials JSON
4. Set environment variable:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
   ```
5. Restart Cursor

**What You Get**: Security event queries, data analysis

---

## Advanced Features

### Discovery Gate

JARVIS automatically runs capability discovery at the start of every chat:

1. **Static Discovery**: Scans for all available tools
2. **PAI Analysis**: AI recommends capabilities for your task
3. **Fabric Analysis**: Patterns suggest best approaches
4. **Combined Recommendations**: Merged suggestions with confidence scores

**Result**: You always know what's available and what's recommended.

### Backup System

**Create Portable Backup**:
```bash
python3 Automation/jarvis-backup-manager.py
```

**Create Full Backup** (includes secrets):
```bash
python3 Automation/jarvis-backup-manager.py --backup-personal
```

**What's Backed Up**:
- JARVIS core (MCP servers, tools, automation)
- PAI core (agents, skills, hooks, templates)
- Fabric core (all patterns)
- Projects structure (as template)
- Configuration templates (redacted)

**Use Case**: Test JARVIS on another system, migrate to new laptop

### Update Management

JARVIS can check for and apply updates to:
- PAI (from GitHub repo)
- Fabric (from GitHub repo)
- JARVIS tools
- OS packages
- Node.js/Python packages

**Features**:
- Automatic backups before updates
- Rollback if updates break
- Version history tracking
- Change tracking

### Multi-Agent Orchestration

Create multiple agents working in parallel:

1. **Working Agent**: Performs primary task
2. **QA Agent**: Validates with different model
3. **Specialized Agents**: Domain-specific expertise

**Benefits**:
- Model diversity for validation
- Parallel execution
- Isolated workspaces
- Risk tracking

---

## Troubleshooting

### Tools Not Available

**Problem**: Tool shows as "needs_credentials" or "needs_verification"

**Solution**:
1. Check `~/.cursor/mcp.json` configuration
2. Verify API keys/tokens are correct
3. Restart Cursor IDE
4. Run capability discovery: `python3 Automation/capability-discovery.py`

### MCP Server Not Starting

**Problem**: MCP server fails to start

**Solution**:
1. Check Node.js version: `node --version` (need 18+)
2. Check dependencies: `npm install` in server directory
3. Check logs: `~/.cursor/logs/`
4. Verify MCP config syntax: `~/.cursor/mcp.json`

### Pattern Not Found

**Problem**: Fabric pattern not found

**Solution**:
1. List all patterns: `jarvis_fabric_list_patterns()`
2. Search patterns: `jarvis_search_patterns({ query: "your task" })`
3. Verify pattern name spelling
4. Check pattern exists: `ls Integrations/fabric-mcp-server/patterns/`

### Documentation Not Generating

**Problem**: Documentation tools fail

**Solution**:
1. Check Python dependencies: `pip install -r requirements.txt`
2. Verify file paths are correct
3. Check write permissions
4. Review error logs

---

## Quick Reference

### No Configuration Required (Start Here)

✅ **JARVIS Core** (21 tools)
✅ **Fabric Patterns** (233 patterns)
✅ **PAI Infrastructure** (4 agents, templates)
✅ **Microsoft Learn Docs** (3 tools)
✅ **Browser Use** (15 tools)
✅ **Cursor MCP** (20 tools)

**Total**: 80+ tools ready to use immediately

### Requires Configuration

⚠️ **Slack** (10 tools) - Team communication
⚠️ **Atlassian** (7 tools) - Jira/Confluence
⚠️ **QuickBase** (5 tools) - Business data
⚠️ **GitHub** - Repository management
⚠️ **CrowdStrike** - Security monitoring
⚠️ **Contrast** - Application security
⚠️ **Microsoft 365** - Office integration
⚠️ **BigQuery** - Data analysis

---

## Next Steps

1. **Start with Core Tools**: Try JARVIS core tools (no config needed)
2. **Explore Fabric Patterns**: Browse 233 patterns for your use case
3. **Set Up PAI**: Create your first agent and context file
4. **Configure Integrations**: Add API keys for tools you need
5. **Create Your First Project**: Use `jarvis_create_project`
6. **Read Advanced Docs**: See `Documentation/How-To-Guides/`

---

## Support

- **Documentation**: `Documentation/` directory
- **How-To Guides**: `Documentation/How-To-Guides/`
- **Reference**: `Documentation/Reference/`
- **Examples**: `Examples/` directory
- **FAQ**: `Documentation/FAQ.md`

---

**JARVIS** = JARVIS + PAI + Fabric + All Enhancements

**Version**: 1.0.0
**Last Updated**: 2026-01-07
