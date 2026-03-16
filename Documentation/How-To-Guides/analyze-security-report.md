# How-To: Analyze Security Reports with PAI + Fabric + Cursor

**Use Case**: Analyze security threat reports, alerts, or incidents
**Time**: 2-5 minutes
**Difficulty**: Beginner

---

## Overview

This guide shows you how to analyze security reports using:
- **Fabric Pattern**: `analyze_threat_report` (structured analysis)
- **PAI Agent**: `security-analyst` (expert perspective)
- **PAI Context**: Threat intelligence and security procedures
- **Cursor AI**: Execution engine

---

## Prerequisites

- Security threat report, alert, or incident data
- (Optional) Security context files
- (Optional) Security analyst agent

---

## Method 1: Quick Analysis (No Context)

### Step 1: Prepare Your Input

Copy your security report/alert text.

### Step 2: Execute Pattern

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_threat_report',
  input_content: `
    [Paste your security report here]

    Example:
    Alert: Suspicious PowerShell execution detected
    Host: DESKTOP-ABC123
    User: john.doe
    Command: powershell.exe -encodedCommand [base64]
    Timestamp: 2026-01-06 10:30:00
  `
});
```

### Step 3: Use the Prompt

1. Copy `result.formatted_prompt`
2. Open Cursor Chat
3. Paste the prompt
4. Review Cursor AI's analysis

### Expected Output

```markdown
## Threat Analysis

### Severity: HIGH

### Threat Type:
- Potential malware execution
- Encoded PowerShell suggests obfuscation

### Indicators of Compromise:
- Encoded PowerShell command
- Suspicious execution context

### Recommended Actions:
1. Isolate affected host
2. Decode base64 command
3. Check for lateral movement
4. Review user account activity

### Investigation Steps:
1. Decode PowerShell command
2. Check process tree
3. Review network connections
4. Scan for persistence mechanisms
```

---

## Method 2: Analysis with Context (Recommended)

### Step 1: Prepare Context

Create or use existing security context:

```markdown
# Security Context: Threat Intelligence

## Current Threats
- Emotet malware campaign active
- PowerShell-based attacks increasing
- Phishing campaigns targeting employees

## Known IOCs
- IP: 192.168.1.100 (C2 server)
- Domain: malicious-domain.com
- Hash: abc123def456...

## Security Tools
- EDR: CrowdStrike
- SIEM: Splunk
- Firewall: Palo Alto

## Procedures
- Isolate first, investigate second
- Document all actions
- Escalate CRITICAL within 15 minutes
```

Save as: `Integrations/PAI/Context/Work/domains/security/threat-intel.md`

### Step 2: Execute with Context

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_threat_report',
  input_content: '[Your security alert]',
  context_files: ['Work/domains/security/threat-intel.md']
});
```

### Step 3: Review Enhanced Analysis

Cursor AI now considers:
- Current threat landscape
- Known IOCs
- Available security tools
- Your procedures

---

## Method 3: Expert Analysis (Full Workflow)

### Step 1: Create Security Analyst Agent

```markdown
# Security Analyst Agent

## System Prompt
You are an experienced security analyst with expertise in:
- Threat intelligence analysis
- Incident response
- Malware analysis
- Security operations

You approach security analysis systematically:
1. Assess severity first
2. Identify threat type
3. Extract IOCs
4. Recommend immediate actions
5. Provide investigation steps

## User Instructions
Provide security alerts or threat reports.
Expect structured analysis with severity, IOCs, and recommendations.

## Context Files (Auto-loaded)
- Work/domains/security/threat-intel.md
- Work/domains/security/procedures.md
```

Save as: `Integrations/PAI/Agents/security-analyst.md`

### Step 2: Execute Full Workflow

```typescript
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: '[Your security alert]',
  agent_name: 'security-analyst',
  context_files: [
    'Work/domains/security/threat-intel.md',
    'Work/domains/security/procedures.md',
    'Work/projects/current/security-context.md'
  ],
  workflow_name: 'security-incident-analysis'
});
```

### Step 3: Get Expert Analysis

Cursor AI provides:
- Expert security analyst perspective
- Current threat intelligence
- Organization-specific procedures
- Structured Fabric pattern output
- Actionable recommendations

---

## Real-World Example

### Scenario: Suspicious Email Alert

**Input**:
```
Alert: Potential phishing email
From: ceo@company-name.com (spoofed)
To: finance@company.com
Subject: Urgent: Wire Transfer Required
Body: Please process this wire transfer immediately...
Attachment: invoice.pdf.exe
```

**Execution**:
```typescript
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: `[Alert details above]`,
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
});
```

**Analysis Result**:
```markdown
## Threat Analysis

### Severity: CRITICAL

### Threat Type: Phishing / Business Email Compromise

### Indicators:
- CEO impersonation (spoofed sender)
- Urgency tactics
- Financial target (wire transfer)
- Malicious attachment (.exe disguised as PDF)
- Targets finance department

### Immediate Actions:
1. BLOCK sender domain immediately
2. Quarantine email from all mailboxes
3. Alert finance team - DO NOT process transfer
4. Scan all systems that opened attachment
5. Reset credentials for targeted users

### Investigation:
1. Check email headers for true origin
2. Analyze invoice.pdf.exe in sandbox
3. Search SIEM for similar emails
4. Review recent wire transfers
5. Check for compromised accounts

### Estimated Impact: HIGH
### Time to Contain: 30 minutes
### Escalation: Immediate (CRITICAL severity)
```

---

## Tips for Better Results

### 1. Provide Complete Information
Include all relevant details in your input.

### 2. Use Appropriate Context
Load context relevant to the specific threat.

### 3. Keep Context Current
Update threat intelligence regularly.

### 4. Use the Right Pattern
- `analyze_threat_report` - General threats
- `analyze_incident` - Active incidents
- `analyze_logs` - Log analysis
- `analyze_malware` - Malware samples

### 5. Chain Patterns for Complete Workflow
```
analyze_threat_report
  → extract_recommendations
  → create_report_finding
```

---

## Common Workflows

### Workflow 1: Alert Triage
```typescript
// Quick triage
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_threat_report',
  input_content: '[alert]'
})
```

### Workflow 2: Incident Response
```typescript
// Full incident analysis
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_incident',
  input_content: '[incident details]',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/incident-response.md']
})
```

### Workflow 3: Threat Intelligence
```typescript
// Analyze threat intel report
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: '[threat intel report]',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
})
```

---

## Next Steps

1. Try analyzing a real security alert
2. Create your security-analyst agent
3. Build your security context files
4. Set up automated workflows
5. Integrate with your SIEM/EDR

**Related Guides**:
- [Create Threat Model](create-threat-model.md)
- [Improve Security Findings](improve-writing.md)
- [Extract Code Insights](extract-code-insights.md)

---

**Created**: 2026-01-06
**Use Case**: Security report analysis
**Success Rate**: >95% with proper context
