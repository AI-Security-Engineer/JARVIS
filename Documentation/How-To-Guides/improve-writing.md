# How-To: Improve Writing with Fabric + Cursor

**Use Case**: Enhance technical writing, reports, documentation
**Time**: 1-3 minutes
**Difficulty**: Beginner

---

## Quick Start

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_writing',
  input_content: `[Your text here]`
});
```

---

## Writing Improvement Patterns

| Pattern | Purpose | Best For |
|---------|---------|----------|
| `improve_writing` | General improvement | Any text |
| `improve_academic_writing` | Academic style | Research papers |
| `improve_report_finding` | Security findings | Security reports |
| `improve_prompt` | AI prompts | Prompt engineering |
| `humanize` | Natural tone | AI-generated text |

---

## Example: Improve Technical Report

### Before (Original Text)
```
The system experienced a security incident. Bad actors got in through
the login page. They used SQL injection. We need to fix this ASAP.
The database was compromised and some data might have been stolen.
```

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_writing',
  input_content: '[Text above]',
  agent_name: 'technical-writer'
});
```

### After (Improved Text)
```markdown
# Security Incident Report

## Executive Summary
A security breach occurred via SQL injection vulnerability in the
authentication system, resulting in unauthorized database access and
potential data exfiltration.

## Incident Details
- **Attack Vector**: SQL injection in login form
- **Entry Point**: User authentication endpoint
- **Impact**: Database compromise
- **Data at Risk**: User credentials, personal information
- **Severity**: CRITICAL

## Immediate Actions Required
1. Patch SQL injection vulnerability
2. Reset all user credentials
3. Audit database access logs
4. Notify affected users
5. Implement prepared statements

## Timeline
- Detection: 2026-01-06 10:30 UTC
- Containment: 2026-01-06 11:00 UTC
- Investigation: Ongoing
```

---

## Workflow: Polish Security Findings

```typescript
// Step 1: Create initial finding
const finding = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_report_finding',
  input_content: '[Vulnerability details]'
});

// Step 2: Improve the finding
const polished = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_report_finding',
  input_content: finding.formatted_prompt
});

// Step 3: Final polish
const final = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_writing',
  input_content: polished.formatted_prompt
});
```

---

## Tips

1. **Be specific** about what to improve
2. **Add context** for domain-specific improvements
3. **Use appropriate pattern** for content type
4. **Chain patterns** for best results
5. **Review and iterate** as needed

---

**Created**: 2026-01-06
**Pattern**: improve_writing, improve_report_finding
**Success Rate**: >90%
