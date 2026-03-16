# Extract Wisdom from Daniel Miessler's Video - Step-by-Step Guide

**Video**: Building Your Own Unified AI Assistant Using Claude Code
**URL**: https://www.youtube.com/watch?v=iKwRWwabkEc
**Created**: 2026-01-06

---

## Complete Workflow (10 minutes total)

### **Step 1: Get Video Transcript (2 minutes)**

#### Manual Method (Most Reliable)
1. Open https://www.youtube.com/watch?v=iKwRWwabkEc in your browser
2. Below the video player, look for the "..." (three dots) button
3. Click "..." → Select "Show transcript"
4. A transcript panel will appear on the right
5. Click anywhere in the transcript
6. Press Ctrl+A (select all) → Ctrl+C (copy)
7. You now have the transcript!

#### Alternative: Video Description
If transcript isn't available, use the video description:
1. Scroll down below the video
2. Click "...more" to expand description
3. Copy the description text

---

### **Step 2: Extract Wisdom with Fabric + Cursor (3 minutes)**

#### Execute the Extraction

```typescript
// In Cursor, run this:
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: `
[PASTE YOUR TRANSCRIPT HERE]

Example if you don't have transcript yet:
Building Your Own Unified AI Assistant Using Claude Code

Hi everyone, Daniel Miessler here. Today I want to talk about
building your own unified AI assistant. The key insight is that
the system matters more than the intelligence. You don't need
the smartest AI, you need the right system...

[Continue with full transcript]
  `
});

// View the formatted prompt
console.log(result.formatted_prompt);
```

#### What You'll Get
The result contains a `formatted_prompt` that includes the Fabric `extract_wisdom` pattern instructions combined with your transcript.

---

### **Step 3: Execute with Cursor AI (2 minutes)**

1. **Copy** the entire `formatted_prompt` from the result above
2. **Open** Cursor Chat (Cmd/Ctrl + L)
3. **Paste** the formatted prompt
4. **Press Enter**
5. **Wait** for Cursor AI to process (30-60 seconds)

#### Expected Output Format

Cursor AI will return:

```markdown
## SUMMARY
[20-word summary of the video]

## IDEAS
1. [Key idea 1]
2. [Key idea 2]
3. [Key idea 3]
...

## INSIGHTS
1. [Deep insight 1]
2. [Deep insight 2]
...

## QUOTES
- "[Memorable quote 1]"
- "[Memorable quote 2]"
...

## HABITS
1. [Habit to adopt 1]
2. [Habit to adopt 2]
...

## FACTS
1. [Factual claim 1]
2. [Factual claim 2]
...

## REFERENCES
1. [Reference 1]
2. [Reference 2]
...

## RECOMMENDATIONS
1. [Action recommendation 1]
2. [Action recommendation 2]
...
```

---

### **Step 4: Save to PAI Context (3 minutes)**

#### Create Properly Structured Knowledge File

```typescript
// Save the extracted wisdom in Daniel Miessler's format
await jarvis_pai_manage_context({
  action: 'write',
  context_path: 'Work/knowledge/daniel-miessler-building-ai-assistant-2026-01-06.md',
  content: `# Daniel Miessler: Building Your Own Unified AI Assistant Using Claude Code

**Source**: YouTube Video
**URL**: https://www.youtube.com/watch?v=iKwRWwabkEc
**Extracted**: 2026-01-06
**Pattern Used**: extract_wisdom
**Processed By**: Fabric + Cursor AI

---

## Video Summary

[Paste the SUMMARY section from Cursor AI's response]

---

## Key Ideas

[Paste the IDEAS section from Cursor AI's response]

---

## Deep Insights

[Paste the INSIGHTS section from Cursor AI's response]

---

## Memorable Quotes

[Paste the QUOTES section from Cursor AI's response]

---

## Habits to Adopt

[Paste the HABITS section from Cursor AI's response]

---

## Key Facts

[Paste the FACTS section from Cursor AI's response]

---

## References Mentioned

[Paste the REFERENCES section from Cursor AI's response]

---

## Action Recommendations

[Paste the RECOMMENDATIONS section from Cursor AI's response]

---

## Application to JARVIS

### How This Applies to Our Integration

[Add your notes on how to apply these insights to JARVIS]

### Next Steps Based on This Knowledge

1. [Action item 1]
2. [Action item 2]
3. [Action item 3]

---

**Extracted**: 2026-01-06
**Status**: Knowledge captured and ready for use
**Next Review**: [Date to review/update]
`
});
```

---

### **Step 5: Verify and Use (1 minute)**

```typescript
// Verify the file was saved
const saved = await jarvis_pai_manage_context({
  action: 'list',
  context_type: 'work'
});

// Should show: Work/knowledge/daniel-miessler-building-ai-assistant-2026-01-06.md

// Now you can use this context in future queries!
const result = await jarvis_query_pai_cursor({
  prompt: 'How should I structure my AI infrastructure based on Daniel Miessler\'s approach?',
  context_files: ['Work/knowledge/daniel-miessler-building-ai-assistant-2026-01-06.md']
});
```

---

## **Daniel Miessler's File Organization Approach**

### **Recommended Directory Structure**

```
Integrations/PAI/Context/Work/
├── knowledge/                    # Extracted knowledge
│   ├── daniel-miessler-building-ai-assistant-2026-01-06.md
│   ├── daniel-miessler-fabric-intro-2026-01-06.md
│   └── daniel-miessler-pai-architecture-2026-01-06.md
├── domains/                      # Domain-specific context
│   ├── security/
│   ├── infrastructure/
│   └── ai-systems/
└── _global/                      # Always-loaded context
    └── core-principles.md
```

### **File Naming Convention**

Following Daniel Miessler's text-as-primitives philosophy:

```
[source]-[topic]-[date].md

Examples:
- daniel-miessler-building-ai-assistant-2026-01-06.md
- daniel-miessler-fabric-patterns-2026-01-06.md
- daniel-miessler-pai-philosophy-2026-01-06.md
```

**Why this format?**
- ✅ Sortable by date
- ✅ Searchable by source
- ✅ Searchable by topic
- ✅ Clear provenance
- ✅ Version control friendly

---

## **Alternative Patterns for Different Needs**

### **For Quick Summary**
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: transcript
})
// Best for: Quick overview
```

### **For Actionable Ideas**
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_ideas',
  input_content: transcript
})
// Best for: What to do next
```

### **For Recommendations**
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_recommendations',
  input_content: transcript
})
// Best for: Action items
```

### **For Comprehensive Extraction**
```typescript
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: transcript
})
// Best for: Complete knowledge capture (RECOMMENDED)
```

---

## **Pro Workflow: Multi-Pattern Extraction**

For maximum value from the video:

### **Pattern 1: Extract Wisdom (Core Knowledge)**
```typescript
const wisdom = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: transcript
});
// → Paste in Cursor → Get comprehensive extraction
```

### **Pattern 2: Extract Specific Ideas**
```typescript
const ideas = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_ideas',
  input_content: transcript
});
// → Paste in Cursor → Get actionable ideas
```

### **Pattern 3: Create Summary**
```typescript
const summary = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_summary',
  input_content: `
    Video Wisdom:
    [Paste Cursor AI's wisdom extraction]

    Actionable Ideas:
    [Paste Cursor AI's ideas extraction]
  `
});
// → Paste in Cursor → Get master summary
```

### **Save All Results**
```typescript
await jarvis_pai_manage_context({
  action: 'write',
  context_path: 'Work/knowledge/daniel-miessler-building-ai-assistant-complete-2026-01-06.md',
  content: `# Daniel Miessler: Building Your Own Unified AI Assistant

**Source**: YouTube
**URL**: https://www.youtube.com/watch?v=iKwRWwabkEc
**Extracted**: 2026-01-06
**Patterns Used**: extract_wisdom, extract_ideas, create_summary

---

## Executive Summary

[Paste summary from Pattern 3]

---

## Complete Wisdom Extraction

[Paste wisdom from Pattern 1]

---

## Actionable Ideas

[Paste ideas from Pattern 2]

---

## Application to JARVIS

### Principles to Implement
1. [How to apply principle 1]
2. [How to apply principle 2]

### Immediate Actions
1. [Action based on video]
2. [Action based on video]

---

**Status**: Knowledge captured and integrated
**Next Review**: Monthly
`
});
```

---

## **Git Version Control (Daniel Miessler's Way)**

After saving, version control it:

```bash
cd /home/augustine/Cursor_Projects/JARVIS

# Add the new knowledge
git add Integrations/PAI/Context/Work/knowledge/

# Commit with meaningful message
git commit -m "Add Daniel Miessler video wisdom: Building AI Assistant"

# Tag if this is significant knowledge
git tag -a knowledge-v1.0 -m "Initial Daniel Miessler knowledge base"
```

**Why version control?**
- ✅ Track knowledge evolution
- ✅ Rollback if needed
- ✅ Share with team
- ✅ Audit trail
- ✅ Backup

---

## **Ready to Execute?**

I'll help you through each step. Here's what we'll do:

1. **I'll help you get the transcript** (you copy from YouTube)
2. **I'll execute the extraction** (using Fabric + Cursor)
3. **I'll format the results** (Daniel Miessler's way)
4. **I'll save to PAI context** (proper structure)
5. **I'll show you how to use it** (in future queries)

**Let's start! Go to the video and copy the transcript, then paste it here and I'll process it for you.**

---

**Created**: 2026-01-06
**Purpose**: Step-by-step guide for extracting Daniel Miessler's video wisdom
**Status**: Ready to execute
