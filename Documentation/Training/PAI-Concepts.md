# Training: PAI Concepts

**Created**: 2026-01-06
**Audience**: New users
**Time**: 15 minutes

---

## What is PAI?

**Personal AI Infrastructure** - A file-system based context orchestration system that makes AI smarter through better organization, not better models.

---

## Core Concepts

### 1. System Over Intelligence

**The system matters more than the AI model.**

Bad approach:
```
User → Powerful AI Model → Generic Response
```

Good approach:
```
User → Context + Agent + Pattern → Any AI Model → Expert Response
```

### 2. File System as Database

**Your file system IS your AI's memory.**

```
PAI/
├── Context/     # What the AI knows
├── Agents/      # Who the AI is
├── Skills/      # What the AI can do
└── Hooks/       # When the AI acts
```

### 3. Context Over Training

**Don't train models. Provide perfect context.**

Training:
- Expensive
- Slow
- Model-specific
- Becomes outdated

Context:
- Free
- Instant
- Model-agnostic
- Always current

---

## How PAI Works

### Context Files

**What**: Markdown files containing knowledge

**Where**: `PAI/Context/Work/` or `PAI/Context/Personal/`

**Example**:
```markdown
# Security Context: Threat Intelligence

## Current Threats
- Emotet malware active
- PowerShell attacks increasing

## Known IOCs
- IP: 192.168.1.100
- Domain: malicious.com

## Tools
- EDR: CrowdStrike
- SIEM: Splunk
```

**Usage**:
```typescript
jarvis_query_pai_cursor({
  prompt: 'Analyze this alert',
  context_files: ['Work/domains/security/threat-intel.md']
})
```

### Agents

**What**: AI personalities with specific expertise

**Where**: `PAI/Agents/`

**Example**:
```markdown
# Security Analyst

## System Prompt
You are an expert security analyst...

## User Instructions
Provide security alerts...
```

**Usage**:
```typescript
jarvis_query_pai_cursor({
  prompt: 'Analyze this alert',
  agent_name: 'security-analyst'
})
```

---

## Benefits

1. **Consistency**: Same context = same quality
2. **Portability**: Works with any AI model
3. **Maintainability**: Update once, use everywhere
4. **Shareability**: Team can use same context
5. **Auditability**: Version controlled with git

---

## Getting Started

1. Create context file
2. Create agent
3. Test with query
4. Iterate and improve

---

**Created**: 2026-01-06
**Next**: [Fabric Philosophy](Fabric-Philosophy.md)
