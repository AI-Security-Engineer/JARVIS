# Automatic Profile Detection - Workflow Guide

**Date**: 2026-01-18
**Status**: ✅ **IMPLEMENTED**

---

## How Automatic Profile Detection Works

### Initial State (No Profile Set)

1. **User starts working** in Cursor
2. **JARVIS detects** tool count > 80
3. **Auto-detection triggers** (if enabled)
4. **JARVIS analyzes** recent activity, queries, tool usage
5. **Profile suggestion** is generated
6. **AI presents** suggestion to user with validation prompt
7. **User validates** or overrides
8. **Profile is applied** automatically

### Ongoing State (Profile Set)

1. **Profile is active** from previous validation
2. **Tools are filtered** automatically on each request
3. **Tool count stays** under 80 limit
4. **User can change** profile anytime via `jarvis_set_profile`

---

## AI Workflow for Profile Management

### When Tool Count > 80

The AI should:

1. **Call `jarvis_detect_profile`** to analyze context
2. **Present suggestion** to user using the `validation_prompt`
3. **Wait for user response**:
   - "Yes" / "Accept" → Call `jarvis_set_profile` with `validated_by_user: true`
   - "Use [profile]" → Call `jarvis_set_profile` with override profile
   - "Keep all tools" → Don't set profile (filtering disabled)
4. **Confirm application** to user

### Example AI Interaction

```
AI: I notice you have 101 tools enabled, which exceeds the recommended 80 tool limit.
    Let me detect the best profile for your current work...

[AI calls jarvis_detect_profile]

AI: 🎯 Profile Auto-Detection

    I've detected that the documentation profile is most appropriate for your current work.

    Confidence: 90%
    Reasoning: Detected 5 relevant keywords (documentation, report, create, markdown, compliance)
    Tools: ~25 tools
    Use Cases: Writing technical documentation, Creating compliance reports

    This will reduce your tool count from 101 to ~25 tools, improving performance.

    Should I proceed with the documentation profile?

User: Yes

[AI calls jarvis_set_profile with validated_by_user: true]

AI: ✅ Profile 'documentation' has been set. Your tool count will be optimized to ~25 tools.
    Please restart Cursor or wait for the next tool list refresh to apply the changes.
```

---

## Profile Detection Triggers

### Automatic Triggers (from tool-profiles.yaml)

| Trigger | Keywords | Suggests Profile |
|---------|-----------|------------------|
| `slack` | slack, message, channel, dm | `communication` |
| `jira` | jira, ticket, issue, sprint | `project_management` |
| `security` | vulnerability, security, contrast, cve | `security` |
| `github` | github, repository, pull request | `github_work` |
| `browser` | browse, screenshot, navigate | `browser_automation` |
| `azure` | azure, microsoft, entra, 365 | `research` |

### Detection Confidence Levels

- **70%+**: Strong match - Auto-suggest with high confidence
- **50-69%**: Moderate match - Suggest with explanation
- **<50%**: Weak match - Use default profile

---

## User Validation Options

### Option 1: Accept Suggestion (Default)

**User says**: "Yes", "Accept", "That's correct", "Proceed"

**AI action**:
```typescript
jarvis_set_profile({
  profile: "documentation",
  validated_by_user: true,
  confidence: 90,
  reasoning: "User accepted auto-detected profile"
})
```

### Option 2: Override Profile

**User says**: "Use security profile instead", "Switch to github_work"

**AI action**:
```typescript
jarvis_set_profile({
  profile: "security", // or user-specified profile
  validated_by_user: true,
  confidence: 100, // User explicitly selected
  reasoning: "User overrode auto-detection"
})
```

### Option 3: Disable Filtering

**User says**: "Keep all tools", "Don't filter", "I need everything"

**AI action**: Don't call `jarvis_set_profile` (filtering remains disabled)

---

## Profile State Lifecycle

### 1. No Profile (Initial State)
- Tool count: 101
- Status: Unoptimized
- Action: Auto-detect or manual selection

### 2. Profile Detected (Pending Validation)
- Tool count: 101 (not yet applied)
- Status: Suggestion presented
- Action: User validates

### 3. Profile Validated (Active)
- Tool count: 25-60 (depending on profile)
- Status: Optimized
- Action: Profile persists across sessions

### 4. Profile Override (User Changes)
- Tool count: Updates to new profile's count
- Status: Re-optimized
- Action: New profile persists

---

## Best Practices for AI

### When to Detect Profile

1. **On session start** if tool count > 80
2. **When user switches** to different type of work
3. **Periodically** if no profile is set and tool count is high
4. **On user request** ("optimize my tools", "reduce tool count")

### How to Present Suggestions

1. **Show confidence** - Higher confidence = more assertive suggestion
2. **Explain reasoning** - Help user understand why this profile
3. **Show alternatives** - Present other options if confidence is moderate
4. **Make it easy** - Default to "accept" for high-confidence suggestions

### Validation Handling

1. **Always validate** - Never auto-apply without user confirmation
2. **Respect overrides** - User knows their work better than detection
3. **Confirm changes** - Tell user when profile is applied
4. **Monitor status** - Check `jarvis_get_profile_status` periodically

---

## Troubleshooting

### Issue: Profile not being detected

**Cause**: Insufficient context or keywords

**Solution**:
- Provide more context in queries
- Use `jarvis_detect_profile` with explicit parameters
- Manually set profile via `jarvis_set_profile`

### Issue: Wrong profile detected

**Cause**: Ambiguous context or multiple profile matches

**Solution**:
- Override with correct profile
- Provide more specific context
- Review and adjust keyword triggers in `tool-profiles.yaml`

### Issue: Profile not applying

**Cause**: Profile set but Cursor not restarted

**Solution**:
- Restart Cursor to reload MCP servers
- Or wait for next tool list request (profile applies automatically)

---

## Status

✅ **Automatic Detection**: Implemented
✅ **Human Validation**: Implemented
✅ **State Persistence**: Implemented
✅ **Profile Tools**: Implemented
✅ **TypeScript Compilation**: Successful

---

_Implementation Date: 2026-01-18_
_System of Record: JARVIS Framework_
