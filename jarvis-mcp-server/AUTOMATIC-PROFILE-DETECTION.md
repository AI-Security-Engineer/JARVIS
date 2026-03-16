# Automatic Profile Detection with Human Validation

**Date**: 2026-01-18
**Status**: ✅ **IMPLEMENTED**
**Approach**: AI-First Detection, Human-First Validation

---

## Overview

JARVIS now **automatically detects** the most appropriate tool profile based on your work context, then **presents the suggestion for your validation** before applying it. This eliminates manual profile switching while maintaining human oversight.

---

## How It Works

### Automatic Detection Flow

```
User Query/Activity
    ↓
JARVIS Analyzes Context
    ↓
Detects Most Appropriate Profile
    ↓
Presents Suggestion to User (Human Validation)
    ↓
User Validates or Overrides
    ↓
Profile Applied Automatically
    ↓
Tool Count Optimized (101 → 25-60 tools)
```

### Detection Signals

JARVIS analyzes multiple signals to detect the best profile:

1. **Keyword Analysis**: Detects keywords from queries (e.g., "security" → security profile)
2. **Tool Usage Patterns**: Analyzes recently used tools to infer profile
3. **Conversation Context**: Reviews conversation history for intent
4. **Confidence Scoring**: Calculates confidence (0-100%) for each suggestion

---

## New Tools

### 1. `jarvis_detect_profile`

**Purpose**: Intelligently detect the most appropriate profile

**Usage**:
```json
{
  "current_query": "I need to scan for vulnerabilities",
  "recent_queries": ["security audit", "contrast scan"],
  "recent_tools": ["jarvis_contrast_vulns_by_app_latest"]
}
```

**Returns**:
- Suggested profile with confidence score
- Reasoning for the suggestion
- Matched keywords
- Alternative profiles
- Validation prompt for user

### 2. `jarvis_set_profile`

**Purpose**: Set the active profile (after user validation)

**Usage**:
```json
{
  "profile": "security",
  "validated_by_user": true,
  "confidence": 85,
  "reasoning": "Detected security-related keywords and tool usage"
}
```

**Returns**:
- Confirmation of profile set
- Tool count reduction
- Status information

### 3. `jarvis_get_profile_status`

**Purpose**: Check current profile status and tool count

**Usage**: No parameters needed

**Returns**:
- Active profile
- Tool count
- Validation status
- Limit warnings

---

## Automatic Detection Triggers

### When Tool Count Exceeds 80

If tool count > 80 and no profile is set, JARVIS automatically:
1. Detects appropriate profile
2. Returns profile suggestion in tool list response
3. AI presents suggestion to user
4. User validates or overrides
5. Profile is applied

### Detection Examples

| User Activity | Detected Profile | Confidence |
|---------------|------------------|------------|
| "Create compliance documentation" | `documentation` | 90% |
| "Scan for vulnerabilities" | `security` | 85% |
| "Search GitHub repositories" | `github_work` | 80% |
| "Send Slack message" | `communication` | 75% |
| "Create Jira ticket" | `project_management` | 80% |

---

## Human Validation Workflow

### Step 1: Automatic Detection

JARVIS detects profile from your activity:
```
🎯 Profile Auto-Detection

I've detected that the documentation profile is most appropriate for your current work.

Confidence: 90%
Reasoning: Detected 5 relevant keywords (documentation, report, create, markdown, compliance) indicating documentation profile is most appropriate.
Tools: ~25 tools
Use Cases: Writing technical documentation, Creating compliance reports, Generating diagrams

This will reduce your tool count from 101 to ~25 tools, improving performance.

Options:
- ✅ Accept (default): I'll apply this profile automatically
- 🔄 Override: Tell me which profile you prefer
- ❌ Keep All Tools: I'll disable profile filtering
```

### Step 2: User Validation

You respond:
- "Yes" / "Accept" → Profile applied
- "Use security profile instead" → Override applied
- "Keep all tools" → Filtering disabled

### Step 3: Automatic Application

JARVIS applies the validated profile:
- Updates profile state
- Filters tools on next request
- Reduces tool count automatically

---

## Configuration

### Enable Auto-Detection

Auto-detection is **enabled by default**. To disable:

```json
{
  "env": {
    "JARVIS_AUTO_DETECT_PROFILE": "false"
  }
}
```

### Manual Override

You can always manually set a profile:

```json
{
  "env": {
    "JARVIS_TOOL_PROFILE": "documentation"
  }
}
```

Environment variable takes precedence over auto-detection.

---

## Profile State Management

### State Storage

Profile state is stored in:
- **File**: `jarvis-mcp-server/.profile-state.json`
- **Format**: JSON with profile, confidence, validation status
- **Persistence**: Survives Cursor restarts

### State Structure

```json
{
  "active_profile": "documentation",
  "detected_profile": "documentation",
  "confidence": 90,
  "detected_at": "2026-01-18T19:30:00Z",
  "validated_by_user": true,
  "validation_timestamp": "2026-01-18T19:30:15Z",
  "detection_reasoning": "Detected 5 relevant keywords..."
}
```

---

## Example Workflow

### Scenario: User starts writing documentation

1. **User**: "Create a compliance report for NIST CSF 2.0"
2. **JARVIS**: Detects `documentation` profile (90% confidence)
3. **JARVIS**: Presents suggestion to user
4. **User**: "Yes, that's correct"
5. **JARVIS**: Applies `documentation` profile
6. **Result**: Tool count reduced from 101 to ~25 tools

### Scenario: User switches to security work

1. **User**: "Scan application for vulnerabilities"
2. **JARVIS**: Detects `security` profile (85% confidence)
3. **JARVIS**: "I notice you're switching to security work. Should I switch to the security profile?"
4. **User**: "Yes"
5. **JARVIS**: Applies `security` profile
6. **Result**: Tool count optimized to ~35 tools

---

## Benefits

### ✅ Automatic Optimization

- No manual profile switching
- Context-aware detection
- Intelligent suggestions

### ✅ Human Oversight

- User validates every suggestion
- Can override if needed
- Maintains control

### ✅ Performance Improvement

- Reduces tool count automatically
- Eliminates "exceeds 80 limit" errors
- Improves response times

### ✅ Seamless Experience

- Works in background
- Minimal user interaction
- Smart defaults

---

## Technical Implementation

### Detection Algorithm

1. **Text Analysis**: Keyword matching against suggestion triggers
2. **Tool Pattern Analysis**: Recent tool usage patterns
3. **Confidence Calculation**: Weighted scoring based on signal strength
4. **Profile Selection**: Highest confidence profile wins

### Validation Mechanism

- **Human-First**: User must validate before application
- **AI-Second**: AI presents suggestion, user confirms
- **Override Support**: User can select different profile
- **State Persistence**: Validated profiles persist across sessions

---

## Status

✅ **Implementation Complete**
✅ **TypeScript Compilation Successful**
✅ **Ready for Testing**

---

## Next Steps

1. **Test Detection**: Try different queries and verify profile detection
2. **Validate Suggestions**: Review and validate auto-detected profiles
3. **Monitor Performance**: Check tool count reduction
4. **Refine Triggers**: Adjust keyword triggers in `tool-profiles.yaml` as needed

---

_Implementation Date: 2026-01-18_
_System of Record: JARVIS Framework_
