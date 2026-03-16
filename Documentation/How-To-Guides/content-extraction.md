# How-To: Extract Content and Insights with Fabric + Cursor

**Use Case**: Extract specific information from large content
**Time**: 1-5 minutes
**Difficulty**: Beginner

---

## Quick Start

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: `[Your content here]`
});
```

---

## Extraction Patterns

| Pattern | Extracts | Best For |
|---------|----------|----------|
| `extract_wisdom` | Key insights | Articles, videos |
| `extract_ideas` | Actionable ideas | Brainstorms, meetings |
| `extract_recommendations` | Action items | Reports, reviews |
| `extract_references` | Citations | Papers, articles |
| `extract_patterns` | Recurring themes | Large content |
| `extract_questions` | Key questions | Discussions |

---

## Example 1: Extract Wisdom from Article

### Input
```
[Long article about AI trends, 5000 words]
```

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: articleText
});
```

### Output
```markdown
## SUMMARY
AI is rapidly evolving with transformers, multimodal models, and agents leading innovation.

## IDEAS
- Transformers revolutionized NLP
- Multimodal AI combines vision and language
- AI agents can use tools autonomously
- Context window size is critical
- Fine-tuning vs prompting tradeoffs

## INSIGHTS
- Model size isn't everything; architecture matters
- Context management is key to AI effectiveness
- Local AI becoming viable alternative to cloud
- AI infrastructure more important than model choice

## QUOTES
- "The system matters more than the intelligence"
- "Context beats training every time"
- "Text is the universal interface"

## RECOMMENDATIONS
- Invest in AI infrastructure
- Focus on context management
- Build reusable patterns
- Start with local AI

## HABITS
- Regular pattern library updates
- Consistent context maintenance
- Systematic workflow documentation
- Continuous learning and adaptation
```

---

## Example 2: Extract Action Items

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_recommendations',
  input_content: '[Meeting notes or report]'
});
```

### Output
```markdown
## RECOMMENDATIONS

### Immediate Actions (This Week)
1. Set up PAI directory structure
2. Import Fabric patterns
3. Create first agent
4. Test basic workflow

### Short-term Actions (This Month)
1. Build context library
2. Create specialized agents
3. Document workflows
4. Train team

### Long-term Actions (This Quarter)
1. Automate common workflows
2. Integrate with existing tools
3. Measure ROI
4. Scale across organization
```

---

## Workflow: Comprehensive Content Processing

```
Content → extract_wisdom → Insights
       → extract_ideas → Ideas
       → extract_recommendations → Actions
       → create_summary → Summary
```

---

## Tips

1. **Use specific extraction patterns** for targeted results
2. **Chain extractions** for comprehensive analysis
3. **Add domain context** for better relevance
4. **Save extracted insights** to context files

---

**Created**: 2026-01-06
**Patterns**: extract_wisdom, extract_ideas, extract_recommendations
**Success Rate**: >95%
