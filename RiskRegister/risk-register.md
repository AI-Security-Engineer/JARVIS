# Risk Register
**Project:** Multi-Agent IAM & Governance Orchestration
**Maintained By:** JARVIS (Jolliffe's Autonomous Resource for Vigilant Information Security)
**Last Updated:** 2025-12-10

## Purpose
This Risk Register tracks all quality assurance findings, agent issues, and remediation activities across all subsidiary agents. All risks must be tracked through to closure.

## Recent Changes Since Inception (2025-11-07)

### Project Infrastructure Updates
1. **Universal MD→Word Conversion Script** - Enhanced and standardized
   - Location: `Automation/convert_all_md_to_word_with_mermaid.py`
   - Status: ✅ COMPLETE
   - Changes: Added audit trail, retry logic, process flow detection, Candescent branding

2. **HOW-TO-CONVERT-MD-TO-WORD Guide** - Created comprehensive documentation
   - Location: `Automation/HOW-TO-CONVERT-MD-TO-WORD.md`
   - Status: ✅ COMPLETE
   - Changes: Full technical guide with troubleshooting, best practices, compliance requirements

3. **JARVIS Identity Update** - New acronym and model configuration
   - Acronym: "Jolliffe's Autonomous Resource for Vigilant Information Security"
   - Model: Claude Sonnet 4.5 (200K tokens - largest context window)
   - Status: ✅ COMPLETE

4. **Executive-Report-Writer Agent** - New specialized agent created
   - Model: GPT-4o (OpenAI)
   - Workspace: `./Executive-Report-Agent/`
   - Purpose: Generate executive reports and status updates
   - Status: ✅ CONFIGURED, READY FOR TASKS

5. **Excel-WBS-Creator Agent** - New specialized agent created
   - Model: Gemini 2.0 Flash (Google)
   - Workspace: `./Excel-WBS-Agent/`
   - Purpose: Generate WBS timelines and resource allocations
   - Status: ✅ CONFIGURED, READY FOR TASKS

## Risk Tracking Table

| RiskID | Date | Agent | QA Agent | Description | Status | Notes |
|--------|------|-------|----------|-------------|--------|-------|
| RISK-001 | 2025-11-07 | IAM-EntraID | QA-GPT4o | Missing mermaid diagrams in process flow documents | Open | `owner-communication-workflow.md` detected as process flow but no diagram present. Remediation assigned. |
| RISK-002 | 2025-11-07 | JARVIS | Self-Review | Duplicate conversion scripts across repository | Open | Found 3+ conversion scripts with overlapping functionality. Consolidated to single universal script. Weekend cleanup task scheduled. |
| RISK-003 | 2025-11-07 | JARVIS | Self-Review | Mermaid diagram requirement not formalized in PRD | Closed | Updated PRD section 15 with comprehensive mermaid diagram requirements. |
| RISK-004 | 2025-11-08 | Remote-Deployment-Agent | Self-Review | SSH command freeze - terminal unresponsive during password prompt | Open | SSH command executed without non-interactive handling, causing terminal freeze. Analysis: `Projects/Moo-Chatbot/SSH-FREEZE-ANALYSIS.md`. Solution: Implement SSH key auth and enterprise-grade deployment script. Priority: P0 (Critical). |
| RISK-005 | 2025-11-09 | JARVIS | Self-Review | Send button not working - variable scope/timing issue | Closed | Send button in Mo'o chatbot web interface failed silently due to variable scope issue. `sendMessage()` function referenced `TOKEN`, `API_URL`, and `sessionId` variables that were defined in a different script tag after the button. Root cause: Variables defined after function that uses them. Fix: Moved variable definitions to first script tag (before `sendMessage()`). Analysis: `Projects/Moo-Chatbot/SEND-BUTTON-DEEP-DIVE-ANALYSIS.md`. Fix script: `Projects/Moo-Chatbot/fix-send-button-variable-scope.sh`. Status: ✅ FIXED AND DEPLOYED. |
| RISK-006 | 2025-12-02 | JARVIS | Self-Review | Cursor: Excessive Administrative Privileges (10 admins) | Open | 10 administrative accounts identified with no documented business justification or role-based differentiation. Violates NIST CSF 2.0 PR.AC-4 (Least Privilege), NIST AI RMF, FFIEC requirements. Analysis: `Shared-Outputs/cursor-security-risk-assessment.md`. Priority: P0 (Critical). |
| RISK-007 | 2025-12-02 | JARVIS | Self-Review | Cursor: Missing Audit Trail | Open | Audit Log feature not enabled, preventing visibility into administrative actions. Cannot demonstrate compliance with audit requirements. Violates NIST CSF 2.0 PR.AA-1, FFIEC audit evidence requirements. Analysis: `Shared-Outputs/cursor-security-risk-assessment.md`. Priority: P0 (Critical). |
| RISK-008 | 2025-12-02 | JARVIS | Self-Review | Cursor: Lack of Security Requirements Documentation | Open | No documented security requirements for Cursor deployment, as noted by Interim CISO Kelvin Arcelay. Cannot demonstrate security due diligence. Analysis: `Shared-Outputs/cursor-security-risk-assessment.md`. Priority: P1 (High). |
| RISK-009 | 2025-12-02 | JARVIS | Self-Review | Cursor: Inactive Administrative Accounts (6 of 10) | Open | 6 out of 10 administrative accounts (60%) have zero usage, indicating potential stale accounts. Increases attack surface. Analysis: `Shared-Outputs/cursor-security-risk-assessment.md`. Priority: P1 (High). |
| RISK-010 | 2025-12-02 | JARVIS | Self-Review | Cursor: Missing Enterprise Security Features | Open | Enterprise security features (Team Rules, Hooks, Sandbox Mode) not configured. Cannot enforce compliance policies or control agent execution. Analysis: `Shared-Outputs/cursor-security-risk-assessment.md`. Priority: P1 (High). |
| RISK-011 | 2025-12-03 | JARVIS | Self-Review | MCP Integration: Credential Exposure Risk | Open | MCP servers require credentials (Slack token, Atlassian API token) stored in configuration. Risk of credential exposure if not properly secured. Mitigation: Environment variables, no hardcoded credentials, credential rotation policies. Analysis: `Shared-Outputs/mcp-integration-plan.md`. Priority: P0 (Critical). |
| RISK-012 | 2025-12-03 | JARVIS | Self-Review | MCP Integration: Protected File Violations | Open | MCP tools may attempt to modify protected files without approval workflow. Risk of unauthorized changes to critical configuration files. Mitigation: Protected file checks in all MCP tools, approval workflow enforcement. Analysis: `Shared-Outputs/mcp-integration-plan.md`. Priority: P1 (High). |
| RISK-013 | 2025-12-03 | JARVIS | Self-Review | MCP Integration: Network Failures | Open | Remote MCP servers (MS Learn Docs, Browser Use) and external APIs (Slack, Atlassian) subject to network failures. Risk of workflow interruption. Mitigation: Retry logic, graceful degradation, health monitoring. Analysis: `Shared-Outputs/mcp-integration-plan.md`. Priority: P2 (Medium). |
| RISK-014 | 2025-12-03 | JARVIS | Self-Review | MCP Integration: Compliance Violations | Open | MCP tools may process or transmit data without proper classification or audit trails. Risk of compliance violations (NIST CSF 2.0, GLBA, CCPA/CPRA). Mitigation: Compliance tags, audit trails, data classification enforcement. Analysis: `Shared-Outputs/mcp-integration-plan.md`. Priority: P0 (Critical). |
| RISK-015 | 2025-12-04 | JARVIS | Self-Review | Cursor: Lack of Clear Ownership Structure | In-Progress | Tool Owner identified: Dennis White (owns tool, responsible for configuration). Security role clarified: Information Security provides oversight (not ownership). Remaining roles to be assigned: Procurement Owner, Operational Owner, Cursor Administrator. Analysis: `Shared-Outputs/cursor-governance-analysis-for-ife.md`. Priority: P1 (High - partially resolved). |

## Risk Status Summary
- **Total Risks:** 15
- **Open:** 12
- **In-Progress:** 1
- **Closed:** 2

## Risk Categories
- **QA-FINDING:** Quality assurance identified issue
- **AGENT-ERROR:** Agent execution or logic error
- **COMPLIANCE:** Compliance or governance violation
- **INTEGRATION:** Cross-agent integration issue
- **SECURITY:** Security concern identified

## Risk Severity Levels
- **CRITICAL:** Immediate action required, blocks progress
- **HIGH:** Significant impact, requires priority attention
- **MEDIUM:** Moderate impact, should be addressed soon
- **LOW:** Minor impact, can be addressed in normal workflow

---

*This register is automatically maintained by Jarvis (Project Manager AI Agent) and updated after each QA validation cycle.*
### Risk: MCP Tool Overload - 87 tools configured exceeds Cursor's 80-tool limit causing performance degradation and errors
**Severity:** HIGH
**Category:** Technical
**Date Identified:** 2025-12-05
**Mitigation:** Implemented MCP Tool Harness with progressive tool discovery. Use profile-based loading via Integrations/mcp-harness/generate-mcp-config.py. Apply documentation profile for immediate relief: python3 generate-mcp-config.py documentation --apply
**Status:** OPEN

---

### Risk: Unrestricted command execution via cursor_execute_command tool - allows arbitrary system command execution without controls
**Severity:** CRITICAL
**Category:** Security
**Date Identified:** 2025-12-08
**Mitigation:** Disable cursor_execute_command or implement strict command whitelisting with sandboxing. Require explicit approval for any command execution.
**Status:** OPEN

---

### Risk: API credentials stored in plain text in mcp.json configuration file - exposes sensitive credentials to unauthorized access
**Severity:** HIGH
**Category:** Security
**Date Identified:** 2025-12-08
**Mitigation:** Move all API credentials (Slack, Atlassian, Contrast, etc.) from mcp.json to secure credential store (environment variables, keychain, or secrets manager). Implement credential rotation policy.
**Status:** OPEN

---

### Risk: Unrestricted browser automation capabilities - Browser Use MCP tools can navigate to any URL, execute JavaScript, and interact with forms without controls
**Severity:** CRITICAL
**Category:** Security
**Date Identified:** 2025-12-08
**Mitigation:** Implement URL whitelisting, require user approval for critical browser actions (form submission, JavaScript execution), and add session isolation for browser automation.
**Status:** OPEN

---

### Risk: File system write operations lack path traversal protection - potential for directory traversal attacks via ../../ patterns
**Severity:** HIGH
**Category:** Security
**Date Identified:** 2025-12-08
**Mitigation:** Implement path validation and sanitization in all file operation tools. Add path whitelisting to restrict file access to JARVIS workspace only.
**Status:** OPEN

---

### Risk: No audit logging for MCP tool operations - cannot track file operations, API calls, or command executions for security monitoring
**Severity:** MEDIUM
**Category:** Security
**Date Identified:** 2025-12-08
**Mitigation:** Implement comprehensive audit logging for all MCP tool operations including file reads/writes, API calls, command execution, and browser automation. Store logs securely with retention policy.
**Status:** OPEN

---

### Risk: GitHub Source Code Exfiltration - No detection mechanisms in place for bulk repository downloads from unknown/non-compliant devices. Employee downloaded entire source code repository using credentials from non-domain-joined laptop with no alarms triggered. Detection gaps: No Entra ID Sign-In Log monitoring for GitHub app, no device compliance enforcement, no GitHub API activity monitoring, no automated alerting.
**Severity:** CRITICAL
**Category:** Security
**Date Identified:** 2025-12-10
**Mitigation:** Implement multi-layer detection: 1) Entra ID Sign-In Log monitoring for unknown device logins to GitHub app, 2) Conditional Access policy blocking non-compliant devices, 3) GitHub API activity monitoring for bulk downloads, 4) Anomaly detection for unusual patterns, 5) Automated alerting via JARVIS MCP to Slack/email. See: Projects/GitHub-Organization-Security/reports/github-source-code-exfiltration-detection-strategy.md
**Status:** OPEN

---

### Risk: Unsecured AI/ML Repository (risk-engine): Contains potential PII in training data, missing model governance (NIST AI RMF violation), and critical vulnerabilities.
**Severity:** CRITICAL
**Category:** Security
**Date Identified:** 2025-12-10
**Mitigation:** Remove data from repo, implement Git LFS, add model cards, enable Dependabot.
**Status:** OPEN

---

### Risk: PCI DSS Violation (customer-portal): Lack of branch protection and over-privileged access for Developers team.
**Severity:** HIGH
**Category:** Compliance
**Date Identified:** 2025-12-10
**Mitigation:** Enable Branch Protection Rules, implement Least Privilege (downgrade permissions).
**Status:** OPEN

---

### Risk: Tenant Data in Source Control (csp-tenant-data): Repository explicitly holds tenant onboarding data, violating data separation principles.
**Severity:** CRITICAL
**Category:** Data Security
**Date Identified:** 2025-12-10
**Mitigation:** Audit repo content. Move data to S3. Scrub git history.
**Status:** OPEN

---

### Risk: Unregulated Test Environments: Proliferation of 'Dry Run' organizations increases attack surface and management overhead.
**Severity:** MEDIUM
**Category:** Operational
**Date Identified:** 2025-12-10
**Mitigation:** Consolidate dry-run organizations. Implement lifecycle policy for test environments.
**Status:** OPEN

---
