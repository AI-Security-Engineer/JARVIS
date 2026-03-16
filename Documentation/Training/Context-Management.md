# Training: Context Management

**Created**: 2026-01-06
**Time**: 15 minutes

---

## What is Context?

**Context** = Background knowledge that makes AI responses better.

Without context:
```
User: "Is this alert serious?"
AI: "It could be. Need more information."
```

With context:
```
User: "Is this alert serious?"
[Context: Current threats, company tools, procedures]
AI: "HIGH severity. This matches active Emotet campaign.
     Isolate host immediately per procedure SEC-001."
```

---

## Context File Structure

```
Context/
├── Work/
│   ├── _global/              # Always loaded
│   ├── domains/              # Domain-specific
│   ├── projects/             # Project-specific
│   └── tools/                # Tool-specific
└── Personal/
    └── preferences.md
```

---

## Creating Context Files

### Template
```markdown
# Context: [Name]

**Purpose**: [What this context provides]
**Updated**: [Date]
**Scope**: [When to use]

## Overview
[Brief description]

## Key Information
- [Info 1]
- [Info 2]

## References
- [Link 1]
- [Link 2]

## Related Context
- [Related file 1]
- [Related file 2]
```

### Example: Security Context
```markdown
# Context: Threat Intelligence

**Purpose**: Current threat landscape and IOCs
**Updated**: 2026-01-06
**Scope**: All security analysis tasks

## Current Threats
- Emotet malware campaign (active)
- PowerShell-based attacks (increasing)
- Phishing targeting finance dept

## Known IOCs
- IP: 192.168.1.100 (C2 server)
- Domain: malicious-domain.com
- Hash: abc123def456...

## Security Tools
- EDR: CrowdStrike Falcon
- SIEM: Splunk Enterprise
- Firewall: Palo Alto Networks

## Procedures
- Isolate first, investigate second
- Document all actions in JIRA
- Escalate CRITICAL within 15 minutes
- Follow runbook SEC-001 for malware

## Related Context
- procedures.md
- tools-guide.md
```

---

## Best Practices

### DO
- ✅ Keep files focused
- ✅ Update regularly
- ✅ Use hierarchical organization
- ✅ Version control with git
- ✅ Include timestamps

### DON'T
- ❌ Create huge monolithic files
- ❌ Mix unrelated topics
- ❌ Let context go stale
- ❌ Duplicate information

---

## Using Context

```typescript
// Load single context
jarvis_query_pai_cursor({
  prompt: 'Your question',
  context_files: ['Work/domains/security/threat-intel.md']
})

// Load multiple contexts
jarvis_query_pai_cursor({
  prompt: 'Your question',
  context_files: [
    'Work/_global/company-info.md',
    'Work/domains/security/threat-intel.md',
    'Work/projects/current/security-context.md'
  ]
})
```

---

**Created**: 2026-01-06
**Next**: [Agent Design](Agent-Design.md)
