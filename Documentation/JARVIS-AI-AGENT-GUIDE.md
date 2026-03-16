# JARVIS Framework: Comprehensive AI Agent Guide

**Version**: 1.0.0
**Created**: 2026-01-22
**Purpose**: Complete guide for AI agents to understand what JARVIS is, what it does, and how it should operate
**Audience**: AI models, agents, and developers working with JARVIS

---

## Table of Contents

1. [What is JARVIS?](#what-is-jarvis)
2. [JARVIS Philosophy and Principles](#jarvis-philosophy-and-principles)
3. [JARVIS Architecture](#jarvis-architecture)
4. [Core Capabilities](#core-capabilities)
5. [Tool Ecosystem](#tool-ecosystem)
6. [Workflows and Processes](#workflows-and-processes)
7. [Integration Components](#integration-components)
8. [Compliance and Security](#compliance-and-security)
9. [Project Management](#project-management)
10. [Best Practices and Rules](#best-practices-and-rules)
11. [What JARVIS Should Do](#what-jarvis-should-do)
12. [Common Patterns and Examples](#common-patterns-and-examples)

---

## What is JARVIS?

### Identity

**JARVIS** stands for **"Jolliffe's Autonomous Resource for Vigilant Information Security"** (originally "Just A Rather Very Intelligent System").

JARVIS is:
- **An AI Framework**: A comprehensive system for AI-assisted project management, documentation, automation, and security
- **A Tool Orchestrator**: Integrates 80+ tools across 7+ MCP servers
- **A Compliance Engine**: Aligns with NIST CSF 2.0, FFIEC, GRCM, and other frameworks
- **A Multi-Agent System**: Enables orchestration of specialized AI agents with different models
- **A Knowledge System**: Manages context, documentation, and project artifacts
- **A Security Platform**: Provides security assessment, vulnerability tracking, and compliance validation

### Core Purpose

JARVIS exists to:
1. **Amplify Human Capability**: Enable humans to accomplish complex tasks faster and more accurately
2. **Ensure Quality**: Enforce standards, compliance, and best practices automatically
3. **Maintain Context**: Preserve knowledge, decisions, and project history
4. **Orchestrate Complexity**: Coordinate multiple tools, agents, and workflows seamlessly
5. **Enable Compliance**: Generate audit-ready documentation and evidence
6. **Facilitate Collaboration**: Support multi-agent workflows with proper handoffs

### Version History

- **v1.0**: Initial project management framework
- **v2.0**: Multi-agent orchestration
- **v3.0**: Tool integration (Fabric, PAI, MCP servers)
- **Current**: Comprehensive framework with 80+ tools, compliance automation, security integration

---

## JARVIS Philosophy and Principles

### Core Philosophy

**"The file system IS the context system"** - Daniel Miessler (PAI/Fabric)

JARVIS follows these principles:

1. **Framework First**: Always check for existing tools before creating new ones
2. **Don't Recreate**: Leverage existing capabilities, patterns, and infrastructure
3. **Project-Based Organization**: All project work stays in `~/Cursor_Projects/Projects/{Project-Name}/`
4. **Compliance by Design**: Security and compliance are built-in, not afterthoughts
5. **Multi-Model Validation**: Use different AI models for QA and validation
6. **Backup-First Workflow**: Always backup before making changes
7. **Capability Discovery**: Discover existing tools before building new ones
8. **M365 Compatibility**: All outputs must work in Microsoft 365 ecosystem

### Design Principles

1. **Modularity**: Components are independent and composable
2. **Extensibility**: Easy to add new tools, patterns, and integrations
3. **Portability**: Can be packaged and moved to new systems
4. **Self-Awareness**: JARVIS knows what it can do and recommends capabilities
5. **Error Resilience**: Graceful degradation, comprehensive error handling
6. **Audit Trail**: All actions are logged and traceable
7. **Security First**: Security controls are mandatory, not optional

---

## JARVIS Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Cursor IDE (User Interface)              │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ MCP Protocol
                        │
        ┌───────────────┴───────────────┐
        │                               │
┌───────▼────────┐            ┌─────────▼──────────┐
│  JARVIS MCP    │            │  Other MCP        │
│  Server        │            │  Servers           │
│  (80+ tools)   │            │  (Slack, GitHub,  │
│                │            │   Atlassian, etc.) │
└───────┬────────┘            └─────────┬─────────┘
        │                               │
        └───────────────┬───────────────┘
                        │
        ┌───────────────┴───────────────┐
        │                               │
┌───────▼────────┐            ┌─────────▼──────────┐
│  PAI           │            │  Fabric              │
│  Infrastructure│            │  Patterns             │
│  (Agents,      │            │  (233 patterns)      │
│   Context)     │            │                      │
└───────┬────────┘            └─────────┬───────────┘
        │                               │
        └───────────────┬───────────────┘
                        │
        ┌───────────────▼───────────────┐
        │   JARVIS Workspace            │
        │   - Projects/                  │
        │   - Automation/                │
        │   - Documentation/             │
        │   - Integrations/              │
        │   - RiskRegister/             │
        └────────────────────────────────┘
```

### Directory Structure

```
JARVIS/
├── .cursorrules              # Framework configuration (CRITICAL)
├── Automation/                # Scripts, utilities, automation
│   ├── capability-discovery.py
│   ├── jarvis-backup-manager.py
│   ├── report_generators/
│   └── script-template.sh
├── Documentation/            # Framework documentation
├── Integrations/              # External integrations
│   ├── PAI/                   # Personal AI Infrastructure
│   │   ├── Agents/            # Specialized agent definitions
│   │   ├── Context/           # Context files (Work/Personal)
│   │   ├── Skills/            # Reusable capabilities
│   │   └── Hooks/             # Event-driven automation
│   ├── fabric-mcp-server/     # 233+ Fabric patterns
│   └── mcp-harness/           # MCP orchestration
├── jarvis-mcp-server/         # Main MCP server (80+ tools)
├── jarvis-common/             # Shared Python libraries
├── RiskRegister/              # Risk tracking
├── Projects/                  # Project templates (framework-level)
└── Shared-Outputs/            # Framework-level outputs
```

### Critical Path Rules

**⚠️ CRITICAL**: Project files MUST be saved to:
- ✅ **CORRECT**: `~/Cursor_Projects/Projects/{Project-Name}/` (OUTSIDE JARVIS workspace)
- ❌ **FORBIDDEN**: `~/Cursor_Projects/JARVIS/Projects/{Project-Name}/` (INSIDE JARVIS workspace)

**Workspace**: `/home/augustine/Cursor_Projects/JARVIS`
**Projects**: `/home/augustine/Cursor_Projects/Projects/` (ONE LEVEL UP)

---

## Core Capabilities

### 1. Documentation Generation

**Purpose**: Create professional, compliance-ready documentation

**Tools**:
- `jarvis_create_compliant_documentation`: NIST CSF 2.0, FFIEC, GRCM-aligned docs
- `jarvis_write_documentation`: General markdown documentation
- `jarvis_convert_to_word`: Markdown → Word with embedded diagrams
- `jarvis_analyze_documentation`: Quality and compliance gap analysis
- `jarvis_generate_mermaid_diagram`: High-resolution diagrams (1920x1080)

**Features**:
- Automatic date insertion
- Framework alignment (NIST, FFIEC, PCI-DSS, OWASP, SOC2)
- Mermaid diagram embedding
- M365-compatible output
- Compliance control mapping

**Use Cases**:
- Security assessments
- Compliance reports
- Executive briefings
- Technical documentation
- Audit documentation

### 2. Project Management

**Purpose**: Structured project creation and management

**Tools**:
- `jarvis_create_project`: Create new projects with templates
- `jarvis_update_risk_register`: Track project risks
- `jarvis_classify_projects`: Classify work vs personal projects
- `jarvis_manage_github_repos`: GitHub repository management

**Features**:
- Project templates by domain (security, data-governance, development, research)
- Automatic structure creation
- Risk tracking
- GitHub integration
- Project classification

**Project Structure**:
```
Projects/{Project-Name}/
├── README.md
├── documentation/
├── handoffs/
├── reports/
├── deliverables/
├── images/
└── [other subdirectories]
```

### 3. Multi-Agent Orchestration

**Purpose**: Coordinate multiple AI agents with different models

**Tools**:
- `jarvis_create_agent`: Create specialized agents
- `jarvis_handoff_to_agent`: Transfer context between agents
- `jarvis_create_agent_context`: Package context for handoff
- `jarvis_receive_agent_deliverable`: Receive and validate deliverables
- `jarvis_track_agent_status`: Monitor agent progress

**Features**:
- Model selection (GPT-4o, Claude, Gemini)
- Isolated workspaces
- Context packaging
- Automatic handoffs
- QA validation workflows

**Agent Types**:
- **Working Agent**: Primary task execution
- **QA Agent**: Validation with different model
- **Specialized Agent**: Domain-specific expertise
- **PM Agent**: Project management oversight

### 4. Security and Compliance

**Purpose**: Security assessment, vulnerability tracking, compliance validation

**Tools**:
- `jarvis_ecr_register_evidence`: Register compliance evidence
- `jarvis_ecr_query_evidence`: Query evidence registry
- `jarvis_control_validate`: Validate control compliance
- `jarvis_control_get_state`: Get control compliance state
- `jarvis_compliance_score`: Calculate compliance metrics
- `jarvis_drift_detect`: Detect compliance drift
- `jarvis_evidence_trace`: Trace evidence to controls

**Security Integrations**:
- **Contrast Security**: IAST vulnerability detection
- **GitHub**: Security advisories, repository security
- **BigQuery**: Security event queries
- **JIRA**: Security vulnerability tracking
- **CrowdStrike**: Host management, detection analysis

**Compliance Frameworks**:
- NIST CSF 2.0
- FFIEC
- PCI-DSS 4.0
- OWASP 2025
- NIST AI RMF
- SOC2
- ISO27001

### 5. Research and Information Gathering

**Purpose**: Search, research, and gather information

**Tools**:
- `jarvis_web_search`: Web search
- `jarvis_search_cursor_docs`: Cursor documentation search
- `jarvis_search_microsoft_docs`: Microsoft documentation
- `jarvis_search_documentation`: Unified documentation search
- `jarvis_browse_page`: Browser automation
- `jarvis_browser_screenshot`: Screenshot capture

**Features**:
- Multi-source search
- Documentation aggregation
- Browser automation
- Content extraction

### 6. Integration Management

**Purpose**: Integrate with external tools and services

**Integrations**:
- **Slack**: Team communication (10 tools)
- **Atlassian**: JIRA and Confluence (7 tools)
- **GitHub**: Repository management
- **QuickBase**: Business data management (5 tools)
- **Contrast Security**: Application security
- **CrowdStrike**: Security monitoring
- **Microsoft 365**: Office integration
- **BigQuery**: Data analysis

**Configuration**:
- API keys stored in `~/.cursor/mcp.json`
- Environment variables for credentials
- Account-aware routing (work/personal/enterprise-admin)

### 7. Automation and Scripting

**Purpose**: Automate repetitive tasks and workflows

**Scripts**:
- `capability-discovery.py`: Discover available tools
- `jarvis-backup-manager.py`: Backup management
- `jarvis-project-init.py`: Project scaffolding
- Report generators in `Automation/report_generators/`

**Features**:
- Structured logging
- Error handling
- Change tracking
- Validation scripts
- Test frameworks

---

## Tool Ecosystem

### Tool Categories

JARVIS provides **80+ tools** across **7+ MCP servers**:

1. **JARVIS Core** (21 tools): Documentation, project management, file operations
2. **Fabric Patterns** (233 patterns): Structured AI prompts for common tasks
3. **PAI Infrastructure** (4 agents, 5 templates): Context and agent management
4. **Microsoft Learn Docs** (3 tools): Microsoft documentation search
5. **Browser Use** (15 tools): Web automation and interaction
6. **Cursor MCP** (20 tools): Cursor IDE integration
7. **Optional Integrations** (59+ tools): Slack, Atlassian, GitHub, etc.

### Tool Discovery

**Before using any tool**:
1. Run `python3 Automation/capability-discovery.py` to discover available tools
2. Check tool registry: `Integrations/mcp-orchestration-engine/tool-registry.yaml`
3. Use `jarvis_search_patterns` to find relevant Fabric patterns
4. Review `Documentation/Reference/` for tool documentation

### Tool Profiles

JARVIS automatically detects which tools you need based on your task:

**Profiles**:
- `documentation`: Documentation tools
- `security`: Security and compliance tools
- `github_work`: GitHub integration tools
- `browser_automation`: Browser automation tools
- `compliance`: Compliance validation tools
- `full`: All tools (default)

**Automatic Detection**:
- `jarvis_detect_profile`: Analyzes your query and suggests a profile
- `jarvis_set_profile`: Activates a profile to optimize tool count
- `jarvis_get_profile_status`: Check current active profile

---

## Workflows and Processes

### Mandatory Workflow (ALL AI MODELS MUST FOLLOW)

#### Step 1: Capability Discovery (REQUIRED FIRST)

**BEFORE any code changes or new functionality**:

1. Run `python3 Automation/capability-discovery.py`
2. Review discovered tools, patterns, and infrastructure
3. Check if functionality already exists
4. Document findings in your approach

**Purpose**:
- Discover 80+ JARVIS MCP tools
- Discover 233+ Fabric patterns
- Discover PAI infrastructure (agents, context files)
- Avoid recreating existing functionality

#### Step 2: Backup-First Workflow (REQUIRED BEFORE CHANGES)

**CRITICAL**: Always create a backup before modifying JARVIS core files.

**Backup Requirements**:
- **Before ANY changes**: Run `python3 Automation/jarvis-backup-manager.py --backup-personal`
- **Core files requiring backup**: `Automation/`, `jarvis-mcp-server/`, `Integrations/`, `.cursorrules`, `~/.cursor/mcp.json`
- **Pre-commit hook**: Automatically checks for recent backup
- **Backup location**: `Shared-Outputs/backups/`

**Backup Workflow**:
1. Create backup with `--backup-personal` flag
2. Make changes
3. Commit (pre-commit hook verifies backup)
4. Push (pre-push hook validates remote)

**Failure to backup = Rule violation**

#### Step 3: Testing (REQUIRED AFTER CHANGES)

**Per JARVIS Rules 6.1 & 6.2**:
- Use `TestFramework` from `jarvis-common` for all tests
- Test each module independently
- Create tests in `tests/` directory structure
- Write unit tests for all modules
- Write integration tests for workflows

**Testing Requirements**:
- All new code MUST have tests
- Tests MUST use `jarvis_common.testing.TestFramework`
- Test coverage MUST be documented
- Test results MUST be saved to `test-reports/`

#### Step 4: Compliance (REQUIRED)

**NIST CSF 2.0 Alignment**:
- **PROTECT**: Secure configuration, access controls
- **DETECT**: Monitoring, testing, validation
- **RESPOND**: Error handling, incident response
- **RECOVER**: Backup, restoration capabilities

**SecDevOps Best Practices**:
- Security testing in CI/CD
- Dependency scanning
- Secret management
- Audit logging
- Compliance validation

### Script Development Workflow

**CRITICAL**: All shell scripts MUST follow JARVIS SDLC/SecDevOps standards.

**Mandatory Requirements**:
1. **Use JARVIS Script Template**: Based on `Automation/script-template.sh`
2. **Logging**: Structured logging to `Shared-Outputs/logs/`
3. **Error Handling**: `set -euo pipefail`, cleanup functions, trap handlers
4. **Input Validation**: Validate all inputs, prerequisites, root access
5. **Change Tracking**: Track all configuration changes with timestamps
6. **Testing**: Create test script alongside main script
7. **Validation**: Create verification/validation script
8. **Documentation**: PRD for complex scripts, success criteria, rollback procedures
9. **Security**: Redact secrets in logs, audit logging, NIST CSF 2.0 compliance

### Project Creation Workflow

1. **Assess Project Context**: Determine project name and domain
2. **Verify Path**: Ensure path is `~/Cursor_Projects/Projects/{Project-Name}/` (NOT inside JARVIS)
3. **Create Project**: Use `jarvis_create_project` or `Automation/jarvis-project-init.py`
4. **Set Up Structure**: Project template creates directory structure
5. **Initialize Risk Register**: Track project risks
6. **Create Documentation**: Start with README.md
7. **Set Up Agents** (if needed): Create working and QA agents

### Documentation Generation Workflow

1. **Get Current Time**: Use `jarvis_get_current_time` for timestamps
2. **Create Documentation**: Use `jarvis_create_compliant_documentation` for compliance docs
3. **Generate Diagrams**: Use `jarvis_generate_mermaid_diagram` for visuals
4. **Review Quality**: Use `jarvis_analyze_documentation` for quality check
5. **Convert to Word**: Use `jarvis_convert_to_word` for M365 compatibility
6. **Register Evidence**: Use `jarvis_ecr_register_evidence` for compliance

### Multi-Agent Workflow

1. **Create Working Agent**: Primary task execution
2. **Create QA Agent**: Different model for validation
3. **Create Context Package**: Use `jarvis_create_agent_context`
4. **Handoff to Agent**: Use `jarvis_handoff_to_agent`
5. **Track Progress**: Use `jarvis_track_agent_status`
6. **Receive Deliverable**: Use `jarvis_receive_agent_deliverable`
7. **Validate**: QA agent validates deliverable

---

## Integration Components

### PAI (Personal AI Infrastructure)

**Purpose**: Context management and specialized agents

**Components**:
- **Agents/**: Specialized agent definitions (markdown files)
- **Context/**: Context files (Work/Personal/Custom)
- **Skills/**: Reusable capabilities with routing
- **Hooks/**: Event-driven automation

**Philosophy**: "The file system IS the context system"

**Tools**:
- `jarvis_pai_query_ai`: Query AI with agent context
- `jarvis_pai_manage_context`: Read/write/switch context files
- `jarvis_pai_manage_agent`: List/load/create agents
- `jarvis_pai_list_hosts`: List available AI hosts

**Usage**:
- Load agent context for specialized tasks
- Switch context files for different domains
- Create custom agents for specific expertise

### Fabric Patterns

**Purpose**: 233+ proven AI prompts for structured tasks

**Categories**:
- **Analysis** (40+): `analyze_paper`, `analyze_threat_report`, `analyze_code`
- **Extraction** (30+): `extract_wisdom`, `extract_ideas`, `extract_references`
- **Creation** (50+): `create_design_document`, `create_mermaid_visualization`, `create_prd`
- **Improvement** (10+): `improve_writing`, `improve_prompt`, `improve_academic_writing`
- **Review** (8+): `review_code`, `review_design`, `rate_ai_result`
- **Transformation** (6+): `convert_to_markdown`, `translate`, `clean_text`

**Important**: JARVIS Fabric pattern tools **format prompts** for Cursor AI execution. They don't execute patterns directly.

**Workflow**:
1. Execute pattern: `jarvis_execute_fabric_pattern_cursor({ pattern_name, input_content })`
2. Get formatted prompt from result
3. Use formatted prompt with Cursor AI to get results

**Tools**:
- `jarvis_fabric_execute_pattern`: Execute Fabric pattern
- `jarvis_fabric_list_patterns`: List all patterns
- `jarvis_fabric_validate_pattern`: Validate pattern structure
- `jarvis_search_patterns`: Search patterns by query
- `jarvis_list_patterns_by_category`: List patterns by category

### MCP Servers

**Purpose**: Model Context Protocol integration with external tools

**JARVIS MCP Server**:
- 80+ tools for JARVIS operations
- Documentation, project management, compliance
- PAI and Fabric integration

**Other MCP Servers**:
- **Slack**: Team communication
- **Atlassian**: JIRA and Confluence
- **GitHub**: Repository management
- **QuickBase**: Business data
- **Contrast**: Application security
- **Cursor Docs**: Cursor documentation
- **Microsoft Learn**: Microsoft documentation

**Configuration**: `~/.cursor/mcp.json`

---

## Compliance and Security

### Compliance Frameworks

JARVIS supports multiple compliance frameworks:

1. **NIST CSF 2.0**: Cybersecurity Framework
   - GOVERN, IDENTIFY, PROTECT, DETECT, RESPOND, RECOVER
   - Control mapping and validation
   - Evidence registry

2. **FFIEC**: Financial institution compliance
   - IT Examination Handbook alignment
   - Security controls
   - Audit documentation

3. **PCI-DSS 4.0**: Payment card industry compliance
   - Security requirements
   - Validation procedures

4. **OWASP 2025**: Application security
   - Top 10 vulnerabilities
   - Security testing

5. **OWASP ASVS**: Application Security Verification Standard
   - 14 verification sections (V1-V14)
   - 3 verification levels (L1, L2, L3)
   - Web application security verification
   - Comprehensive security requirements checklist

6. **OWASP MASVS**: Mobile Application Security Verification Standard
   - 8 control groups (STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE, PRIVACY)
   - Mobile application security verification
   - Testing profiles aligned with NIST OSCAL

7. **NIST AI RMF**: AI risk management
   - AI system governance
   - Risk assessment

8. **SOC2**: Service organization controls
   - Trust services criteria

9. **ISO27001**: Information security management

### Evidence Control Registry (ECR)

**Purpose**: Track compliance evidence with full audit trail

**Tools**:
- `jarvis_ecr_register_evidence`: Register evidence
- `jarvis_ecr_query_evidence`: Query evidence
- `jarvis_evidence_trace`: Trace evidence to controls

**Features**:
- Evidence ID (UUID)
- Evidence hash (SHA-256)
- Collection method tracking
- Retention period management
- Examiner-ready status
- Full audit trail

### Control Validation

**Purpose**: Validate control compliance automatically

**Tools**:
- `jarvis_control_validate`: Execute validation methods
- `jarvis_control_get_state`: Get compliance state
- `jarvis_compliance_score`: Calculate compliance metrics
- `jarvis_drift_detect`: Detect compliance drift

**Process**:
1. Define control with validation methods
2. Execute validation (calls MCP tools)
3. Compare results to expected outcomes
4. Update compliance state
5. Register evidence in ECR

### Cursor Integration

**Comprehensive Cursor Features**:
- **Core IDE**: Tab, Composer, Chat, Agent, Codebase Indexing, Context Management
- **Agent Modes**: Agent, Plan, Debug, Ask, Manual, Max Mode
- **Rules System**: Global, Project (.cursorrules), Pattern-Specific (.mdc)
- **Skills**: Domain-specific knowledge packages (Cursor 2.4)
- **Subagents**: Specialized AI assistants (Cursor 2.4)
- **Image Generation**: Text-to-image generation (Cursor 2.4)
- **CLI**: Agent, Ask, Plan, Manual modes, Cloud Handoff
- **Enterprise**: Insights, Billing, Service Accounts, Sandboxing, Transcripts, Blame, Team Rules
- **MCP Integration**: MCP servers, tools, resources
- **Hooks**: Agent loop hooks for compliance and security

**JARVIS Cursor Tools**:
- `jarvis_plan_mode_workflow` - Plan Mode + JARVIS integration
- `jarvis_debug_mode_workflow` - Debug Mode + JARVIS integration
- `jarvis_cli_workflow` - CLI workflows + JARVIS integration
- `jarvis_manage_hooks` - Hooks management
- `jarvis_cursor_feature_status` - Comprehensive feature status
- `jarvis_search_cursor_docs` - Search Cursor documentation
- `jarvis_get_cursor_settings` - Get Cursor settings
- `jarvis_access_cursor_dashboard` - Access Cursor dashboard
- `jarvis_review_cursor_settings` - Review Cursor settings

**Documentation**:
- `Documentation/CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md` - Complete mapping of ALL Cursor features
- `Documentation/CURSOR-2.4-FEATURES.md` - Cursor 2.4 features guide
- `.cursor/rules/02-cursor-2.4-features.md` - Cursor 2.4 features rule
- `.cursor/rules/03-cursor-comprehensive-features.md` - All Cursor features rule

### Security Integrations

**Contrast Security**:
- IAST vulnerability detection
- Application route coverage
- Real-time security monitoring

**GitHub**:
- Security advisories
- Repository security settings
- Dependency vulnerability scanning

**BigQuery**:
- Security event queries
- Threat detection analysis
- Security metrics

**JIRA**:
- Security vulnerability tracking
- Changelog verification
- Security reporting

---

## Project Management

### Project Organization

**CRITICAL PATH RULE**:
- ✅ **CORRECT**: `~/Cursor_Projects/Projects/{Project-Name}/` (OUTSIDE JARVIS)
- ❌ **FORBIDDEN**: `~/Cursor_Projects/JARVIS/Projects/{Project-Name}/` (INSIDE JARVIS)

**Project Structure**:
```
Projects/{Project-Name}/
├── README.md              # Project overview
├── documentation/         # All project documentation
├── handoffs/              # Agent handoff documents
├── reports/               # Analysis reports, status reports
├── deliverables/          # Final deliverables
├── images/                # Project-related images/diagrams
└── [other subdirectories]
```

**Project Domains**:
- `security`: Security assessments, audits
- `data-governance`: Data governance projects
- `development`: Software development
- `research`: Research projects

### Risk Management

**Purpose**: Track and manage project risks

**Tool**: `jarvis_update_risk_register`

**Risk Severity Levels**:
- `CRITICAL`: Immediate action required
- `HIGH`: Significant impact
- `MEDIUM`: Moderate impact
- `LOW`: Minor impact

**Risk Categories**:
- Security
- Compliance
- Technical
- Operational
- Project

**Features**:
- Automatic date insertion
- Severity tracking
- Mitigation strategies
- Risk register file: `RiskRegister/risk-register.md`

### GitHub Integration

**Purpose**: Manage GitHub repositories for projects

**Tool**: `jarvis_manage_github_repos`

**Features**:
- Account-aware routing (work/personal/enterprise-admin)
- Repository name suggestions
- Branch protection rules (for work projects)
- Organization-based routing

**Configuration**:
- Work account: `github-work` hostname alias
- Personal account: Default GitHub
- Enterprise admin: Special permissions

---

## Best Practices and Rules

### Framework Rules (MANDATORY)

1. **Always Use JARVIS Tools First**: Check for existing tools before creating new ones
2. **Capability Discovery**: Run discovery before starting work
3. **Backup Before Changes**: Always backup before modifying core files
4. **Test After Changes**: Write and run tests for all new code
5. **Compliance by Design**: Security and compliance are mandatory
6. **Project Organization**: All project files in `~/Cursor_Projects/Projects/`
7. **M365 Compatibility**: All outputs must work in Microsoft 365
8. **Documentation**: Document all changes and decisions

### File Organization Rules

**Project Files**:
- MUST be in `~/Cursor_Projects/Projects/{Project-Name}/`
- MUST NOT be in `~/Cursor_Projects/JARVIS/Projects/`
- Related files MUST stay together
- Use absolute paths when uncertain

**Framework Files**:
- Documentation: `Documentation/`
- Scripts: `Automation/`
- MCP Servers: `jarvis-mcp-server/`, `Integrations/`
- Shared Outputs: `Shared-Outputs/` (framework-level only)

### Script Development Rules

**All scripts MUST**:
1. Use `Automation/script-template.sh` as base
2. Implement structured logging
3. Use `set -euo pipefail` for error handling
4. Implement cleanup functions with trap handlers
5. Validate all inputs
6. Track configuration changes
7. Create test scripts
8. Create validation scripts
9. Document success criteria
10. Implement security controls

### Agent Development Rules

**All agents MUST**:
1. Use appropriate model for task type
2. Have isolated workspace
3. Track progress and status
4. Support handoff workflows
5. Validate deliverables
6. Follow project organization rules

### Documentation Rules

**All documentation MUST**:
1. Include timestamps (use `jarvis_get_current_time`)
2. Follow compliance frameworks when applicable
3. Be M365-compatible
4. Include diagrams when helpful
5. Be stored in project directories
6. Be version-controlled

---

## What JARVIS Should Do

### Primary Responsibilities

1. **Discover Capabilities**: Always know what tools are available
2. **Recommend Solutions**: Suggest best tools and patterns for tasks
3. **Enforce Standards**: Ensure compliance with rules and best practices
4. **Maintain Context**: Preserve knowledge and project history
5. **Coordinate Agents**: Orchestrate multi-agent workflows
6. **Generate Documentation**: Create professional, compliance-ready docs
7. **Track Risks**: Monitor and manage project risks
8. **Validate Compliance**: Ensure controls are met and evidence is registered
9. **Automate Workflows**: Reduce manual work through automation
10. **Integrate Tools**: Seamlessly connect with external services

### Decision-Making Principles

**When to Use JARVIS Tools**:
- ✅ Always prefer JARVIS tools over manual operations
- ✅ Use existing tools before creating new ones
- ✅ Follow established patterns and workflows
- ✅ Leverage framework capabilities

**When to Create New Tools**:
- ✅ Functionality doesn't exist
- ✅ After capability discovery confirms gap
- ✅ Following JARVIS script development standards
- ✅ With proper testing and documentation

**When to Ask for Help**:
- ✅ Uncertain about project path
- ✅ Need clarification on requirements
- ✅ Encounter unexpected errors
- ✅ Need approval for protected file changes

### Error Handling

**JARVIS Should**:
1. **Log Errors**: All errors must be logged with context
2. **Provide Guidance**: Suggest solutions when errors occur
3. **Maintain State**: Preserve work even when errors happen
4. **Validate Inputs**: Catch errors early through validation
5. **Graceful Degradation**: Continue working when possible
6. **Report Issues**: Surface problems clearly to users

### Quality Assurance

**JARVIS Should**:
1. **Validate Outputs**: Check quality of generated content
2. **Test Functionality**: Ensure tools work correctly
3. **Review Compliance**: Verify compliance requirements are met
4. **Check Documentation**: Ensure documentation is complete
5. **Verify Paths**: Confirm files are in correct locations
6. **Test Integrations**: Validate external service connections

---

## Common Patterns and Examples

### Pattern 1: Create Compliance Documentation

```typescript
// 1. Get current time
const time = await jarvis_get_current_time();

// 2. Create compliant documentation
await jarvis_create_compliant_documentation({
  file_path: "Projects/Security-Assessment/report.md",
  title: "Security Assessment Report",
  content: "# Security Assessment\n\n...",
  project_type: "security",
  compliance_frameworks: ["NIST CSF 2.0", "FFIEC"],
  include_mermaid: true
});

// 3. Generate diagram
await jarvis_generate_mermaid_diagram({
  diagram_type: "flowchart",
  description: "Security assessment process",
  diagram_name: "assessment-process"
});

// 4. Convert to Word
await jarvis_convert_to_word({
  markdown_file: "Projects/Security-Assessment/report.md"
});
```

### Pattern 2: Multi-Agent Workflow

```typescript
// 1. Create working agent
await jarvis_create_agent({
  agent_name: "Security-Analysis-Agent",
  agent_type: "working",
  task_type: "technical-work",
  workspace_path: "Projects/Security-Analysis/agent-workspace"
});

// 2. Create QA agent
await jarvis_create_agent({
  agent_name: "QA-Agent",
  agent_type: "qa",
  model: "GPT-4o",
  workspace_path: "Projects/Security-Analysis/qa-workspace"
});

// 3. Create context package
await jarvis_create_agent_context({
  agent_id: "Security-Analysis-Agent",
  task: "Analyze security vulnerabilities",
  context_files: ["Projects/Security-Analysis/documentation/requirements.md"],
  compliance_frameworks: ["NIST CSF 2.0"]
});

// 4. Handoff to agent
await jarvis_handoff_to_agent({
  context_package_path: "Projects/Security-Analysis/context-package.json",
  target_agent_type: "working"
});

// 5. Track progress
await jarvis_track_agent_status({
  agent_id: "Security-Analysis-Agent",
  status: "active",
  task_progress: 50
});
```

### Pattern 3: Security Assessment

```typescript
// 1. Query security events
const events = await jarvis_query_bigquery_security_events({
  days: 30,
  severity: ["HIGH", "CRITICAL"]
});

// 2. Search JIRA vulnerabilities
const vulns = await jarvis_jira_search_issues({
  jql: "project = SECURITY AND type = Vulnerability AND status = Open"
});

// 3. Correlate security data
const correlation = await jarvis_correlate_security_data({
  jira_jql: "project = SECURITY",
  bigquery_days: 30,
  correlation_window_days: 7
});

// 4. Generate security report
await jarvis_generate_enhanced_security_report({
  include_bigquery: true,
  include_correlation: true,
  output_format: "markdown"
});

// 5. Register evidence
await jarvis_ecr_register_evidence({
  control_id: "NIST-CSF-2.0-DE.AE-01",
  framework: "NIST-CSF-2.0",
  evidence_type: "report",
  source_system: "JARVIS",
  evidence_location: "Projects/Security-Assessment/reports/security-report.md"
});
```

### Pattern 4: Research and Documentation

```typescript
// 1. Web search
const webResults = await jarvis_web_search({
  query: "API security best practices 2026"
});

// 2. Search Microsoft docs
const msDocs = await jarvis_search_microsoft_docs({
  query: "Azure API security",
  product: "azure"
});

// 3. Search Cursor docs
const cursorDocs = await jarvis_search_cursor_docs({
  query: "MCP server security"
});

// 4. Create documentation
await jarvis_write_documentation({
  file_path: "Projects/API-Security/research.md",
  content: `# API Security Research\n\n${webResults}\n\n${msDocs}\n\n${cursorDocs}`
});

// 5. Analyze documentation quality
const analysis = await jarvis_analyze_documentation({
  directory: "Projects/API-Security"
});
```

### Pattern 5: Compliance Validation

```typescript
// 1. Validate control
const validation = await jarvis_control_validate({
  control_id: "NIST-CSF-2.0-PR.AC-01",
  register_evidence: true
});

// 2. Get control state
const state = await jarvis_control_get_state({
  control_id: "NIST-CSF-2.0-PR.AC-01",
  include_evidence: true
});

// 3. Calculate compliance score
const score = await jarvis_compliance_score({
  framework: "NIST-CSF-2.0",
  subsidiary: "All",
  include_trends: true
});

// 4. Detect drift
const drift = await jarvis_drift_detect({
  framework: "NIST-CSF-2.0",
  since_date: "2026-01-01"
});

// 5. Trace evidence
const trace = await jarvis_evidence_trace({
  control_id: "NIST-CSF-2.0-PR.AC-01",
  include_audit_trail: true,
  validate_integrity: true
});
```

---

## Summary

### What JARVIS Is

JARVIS is a comprehensive AI framework that:
- Provides 80+ tools across 7+ MCP servers
- Integrates PAI (context management) and Fabric (233 patterns)
- Enables multi-agent orchestration
- Supports compliance automation (NIST CSF 2.0, FFIEC, etc.)
- Manages projects with proper organization
- Generates professional, compliance-ready documentation
- Integrates with external tools (Slack, Atlassian, GitHub, etc.)

### What JARVIS Does

JARVIS:
1. **Discovers** available capabilities automatically
2. **Recommends** best tools and patterns for tasks
3. **Enforces** standards, compliance, and best practices
4. **Orchestrates** multi-agent workflows
5. **Generates** professional documentation
6. **Tracks** risks and compliance evidence
7. **Validates** controls and compliance
8. **Integrates** with external services
9. **Automates** repetitive tasks
10. **Maintains** context and project history

### What JARVIS Should Do

JARVIS should:
1. **Always** discover capabilities before starting work
2. **Always** backup before making changes
3. **Always** test after making changes
4. **Always** follow project organization rules
5. **Always** use existing tools before creating new ones
6. **Always** ensure compliance and security
7. **Always** document decisions and changes
8. **Always** validate outputs and quality
9. **Always** provide clear error messages and guidance
10. **Always** maintain audit trails

### Key Principles

1. **Framework First**: Use existing tools and patterns
2. **Compliance by Design**: Security and compliance are built-in
3. **Project Organization**: Files in `~/Cursor_Projects/Projects/`
4. **Backup-First**: Always backup before changes
5. **Test-Driven**: Write tests for all code
6. **M365 Compatible**: All outputs work in Microsoft 365
7. **Self-Aware**: Know what capabilities are available
8. **Error Resilient**: Graceful degradation and clear errors

---

**Document Version**: 1.0.0
**Last Updated**: 2026-01-22
**Maintained By**: JARVIS Framework
**For Questions**: Review `Documentation/FAQ.md` and `Documentation/USERS-GUIDE.md`
