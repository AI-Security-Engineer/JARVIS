# Training: Agent Design

**Created**: 2026-01-06
**Time**: 15 minutes

---

## What is an Agent?

**Agent** = Specialized AI personality with specific expertise.

Think of agents as:
- **Roles**: Security Analyst, Code Reviewer, Technical Writer
- **Experts**: Domain-specific knowledge
- **Consistent**: Same perspective every time

---

## Why Specialized Agents?

**Generalist Agent** (Bad):
```
User: "Review this code"
AI: [Generic review]

User: "Analyze this threat"
AI: [Generic analysis]
```

**Specialized Agents** (Good):
```
[Code Reviewer Agent]
User: "Review this code"
AI: [Expert code review with standards]

[Security Analyst Agent]
User: "Analyze this threat"
AI: [Expert security analysis with context]
```

---

## Agent Components

### 1. Role Definition
Who is this agent?

### 2. Expertise
What domains does it know?

### 3. System Prompt
How should it think?

### 4. User Instructions
How should users interact?

### 5. Auto-loaded Context
What context is always included?

---

## Creating Agents

### Step 1: Define Role
```markdown
## Role
Expert security analyst specializing in threat analysis and incident response.
```

### Step 2: List Expertise
```markdown
## Expertise
- Threat intelligence
- Incident response
- Malware analysis
- STRIDE threat modeling
```

### Step 3: Write System Prompt
```markdown
## System Prompt
You are an experienced security analyst with 10+ years in cybersecurity.

You approach security analysis systematically:
1. Assess severity first
2. Identify threat type
3. Extract IOCs
4. Recommend actions
5. Provide investigation steps
```

### Step 4: Add User Instructions
```markdown
## User Instructions
Provide security alerts or threat reports.
Expect structured analysis with severity, IOCs, and recommendations.
```

### Step 5: Specify Context
```markdown
## Context Files (Auto-loaded)
- Work/domains/security/threat-intel.md
- Work/domains/security/procedures.md
```

---

## Agent Templates

Available in: `Integrations/PAI/Agents/templates/`

- `security-analyst-agent.md`
- `code-reviewer-agent.md`
- `technical-writer-agent.md`
- `researcher-agent.md`
- `custom-agent-template.md`

---

## Using Agents

```typescript
// With PAI query
jarvis_query_pai_cursor({
  prompt: 'Your question',
  agent_name: 'security-analyst'
})

// With Fabric pattern
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'analyze_threat_report',
  input_content: 'Alert data',
  agent_name: 'security-analyst'
})

// Full workflow
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: 'Alert data',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
})
```

---

**Created**: 2026-01-06
**Next**: [Workflow Patterns](Workflow-Patterns.md)
