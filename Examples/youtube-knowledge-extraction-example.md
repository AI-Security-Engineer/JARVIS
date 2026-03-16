# Example: Extract Knowledge from Daniel Miessler's YouTube Videos

**Purpose**: Extract wisdom from Daniel Miessler's videos and integrate into PAI context
**Created**: 2026-01-06

---

## Method 1: Using Fabric CLI (Requires API Key)

### Setup Fabric with AI Provider

```bash
# Run Fabric setup
fabric --setup

# Select provider (e.g., OpenAI, Anthropic)
# Enter API key
# Set default model
```

### Extract from YouTube Video

```bash
# Extract wisdom from video
fabric --youtube "https://www.youtube.com/watch?v=iKwRWwabkEc" \
       --pattern extract_wisdom \
       --output Knowledge-Base/video-wisdom-$(date +%Y%m%d).md

# Extract specific insights
fabric --youtube "https://www.youtube.com/watch?v=VIDEO_ID" \
       --pattern extract_ideas \
       --output Knowledge-Base/video-ideas.md

# Create summary
fabric --youtube "https://www.youtube.com/watch?v=VIDEO_ID" \
       --pattern summarize \
       --output Knowledge-Base/video-summary.md
```

### Integrate into PAI Context

```bash
# Copy extracted knowledge to PAI context
cp Knowledge-Base/video-wisdom-*.md \
   Integrations/PAI/Context/Work/knowledge/

# Now available to all agents!
```

---

## Method 2: Using JARVIS + Cursor AI (No API Key Needed)

### Step 1: Get Video Transcript

**Option A: Manual** (if YouTube has captions)
1. Open video in browser
2. Click "..." → "Show transcript"
3. Copy transcript text

**Option B: Using yt-dlp** (if installed)
```bash
yt-dlp --skip-download --write-auto-sub --sub-lang en \
       --output "/tmp/transcript" \
       "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Step 2: Extract Wisdom with Fabric + Cursor

```typescript
// Use Fabric pattern with Cursor AI
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: `[Paste video transcript here]`
});

// Copy formatted_prompt
// Paste into Cursor Chat
// Get extracted wisdom
```

### Step 3: Save to PAI Context

```typescript
// Save extracted wisdom
await jarvis_pai_manage_context({
  action: 'write',
  context_path: 'Work/knowledge/daniel-miessler-video-wisdom.md',
  content: `[Cursor AI's extracted wisdom]`
});
```

---

## Method 3: Automated Workflow (Recommended)

### Create YouTube Extraction Workflow

```yaml
# Examples/Workflows/youtube-knowledge-extraction.yaml
name: youtube-knowledge-extraction
version: 1.0
description: Extract knowledge from YouTube videos

inputs:
  - name: video_url
    type: string
    required: true

  - name: video_transcript
    type: text
    required: true
    description: Video transcript (manual or yt-dlp)

steps:
  - name: extract_wisdom
    action: execute_fabric_pattern
    pattern: extract_wisdom
    input: ${inputs.video_transcript}
    tool: jarvis_execute_fabric_pattern_cursor

  - name: extract_ideas
    action: execute_fabric_pattern
    pattern: extract_ideas
    input: ${inputs.video_transcript}
    tool: jarvis_execute_fabric_pattern_cursor

  - name: extract_recommendations
    action: execute_fabric_pattern
    pattern: extract_recommendations
    input: ${inputs.video_transcript}
    tool: jarvis_execute_fabric_pattern_cursor

  - name: create_summary
    action: execute_fabric_pattern
    pattern: create_summary
    input: ${steps.extract_wisdom.output}
    tool: jarvis_execute_fabric_pattern_cursor

  - name: save_to_context
    action: save_pai_context
    path: Work/knowledge/video-${timestamp}.md
    content: |
      # Video Knowledge: ${inputs.video_url}

      ## Summary
      ${steps.create_summary.output}

      ## Wisdom
      ${steps.extract_wisdom.output}

      ## Ideas
      ${steps.extract_ideas.output}

      ## Recommendations
      ${steps.extract_recommendations.output}

outputs:
  - name: knowledge_file
    source: ${steps.save_to_context.path}
```

---

## Daniel Miessler's Key Videos

### Recommended Videos to Extract

1. **Building Your Own Unified AI Assistant**
   - URL: https://www.youtube.com/watch?v=iKwRWwabkEc
   - Topics: PAI, Fabric, Claude Code
   - Extract: PAI philosophy, Fabric usage

2. **Fabric Introduction**
   - Search: "Daniel Miessler Fabric introduction"
   - Topics: Pattern usage, workflow design
   - Extract: Pattern best practices

3. **PAI Architecture**
   - Search: "Daniel Miessler PAI architecture"
   - Topics: File system as context, agent design
   - Extract: Architecture principles

### Extraction Patterns to Use

| Pattern | Best For | Output |
|---------|----------|--------|
| `extract_wisdom` | Key insights | Ideas, quotes, recommendations |
| `extract_ideas` | Actionable ideas | Specific actions |
| `extract_recommendations` | Action items | Prioritized recommendations |
| `summarize` | Overview | Concise summary |
| `extract_patterns` | Recurring themes | Common patterns |

---

## Integration with PAI

### Auto-Update Context from Videos

```bash
#!/bin/bash
# scripts/update-context-from-youtube.sh

VIDEO_URL="$1"
PATTERN="${2:-extract_wisdom}"

# Get transcript (manual or yt-dlp)
TRANSCRIPT="[transcript text]"

# Extract knowledge using Fabric + Cursor
# (Execute via JARVIS MCP tools)

# Save to PAI context
# Integrations/PAI/Context/Work/knowledge/video-YYYYMMDD.md

# Commit to git
git add Integrations/PAI/Context/
git commit -m "Update context from Daniel Miessler video"
```

---

## Creating Agents from Video Content

### Example: Create Agent from Video Wisdom

```markdown
# Daniel Miessler AI Assistant Agent

## Role
AI assistant following Daniel Miessler's PAI and Fabric philosophy.

## Expertise
- Personal AI Infrastructure (PAI)
- Fabric pattern usage
- Context management
- Agent design
- Workflow automation

## System Prompt
You are an AI assistant who follows Daniel Miessler's philosophy:
- System over intelligence
- Context over training
- Text as primitives
- Solve once, reuse forever
- Local first, cloud optional

[Include extracted wisdom from videos]

## User Instructions
Ask about PAI, Fabric, or AI workflow design.
Expect responses grounded in Daniel Miessler's principles.

## Context Files (Auto-loaded)
- Work/knowledge/daniel-miessler-video-wisdom.md
- Work/knowledge/pai-philosophy.md
```

---

## Automated Knowledge Pipeline

```
Daniel Miessler YouTube Video
        ↓
[Get Transcript] (manual or yt-dlp)
        ↓
[Extract Wisdom] (Fabric pattern + Cursor AI)
        ↓
[Save to PAI Context] (JARVIS tool)
        ↓
[Update Agents] (Auto-load new context)
        ↓
[Commit to Git] (Version control)
        ↓
Knowledge Available to All Workflows
```

---

## Next Steps

1. **Choose extraction method** (Fabric CLI or JARVIS + Cursor)
2. **Extract from key videos** (start with 3-5 videos)
3. **Build knowledge base** (organize by topic)
4. **Create specialized agents** (using extracted knowledge)
5. **Automate updates** (regular knowledge refresh)

---

**Created**: 2026-01-06
**Status**: Example workflow for YouTube knowledge extraction
**Next**: Implement Proxmox + Docker/LXC orchestration
