# Fabric Patterns Guide

**Created**: 2026-01-06
**Purpose**: Understanding and using Fabric patterns effectively

---

## What Are Fabric Patterns?

**Fabric patterns are reusable AI prompts optimized for specific tasks.**

Think of them as:
- **Recipes** for AI interactions
- **Templates** for common tasks
- **Best practices** encoded as prompts
- **Community knowledge** in prompt form

---

## Pattern Structure

### Standard Pattern Format

```markdown
# IDENTITY and PURPOSE
[Defines who the AI should be and what it should do]

# STEPS
[How to approach the task step-by-step]

# OUTPUT INSTRUCTIONS
[Format and structure of the response]

# INPUT
[What kind of input is expected]

# OUTPUT
[Specific output format]

# EXAMPLES
[Sample inputs and outputs]
```

### Example: `summarize` Pattern

```markdown
# IDENTITY and PURPOSE
You are an expert at creating concise, meaningful summaries.

# STEPS
- Read the entire input carefully
- Identify the main points
- Extract key insights
- Remove redundancy
- Organize logically

# OUTPUT
- A 16-word summary capturing the essence
- 5 bullet points of key takeaways
- One sentence about implications
```

---

## Pattern Categories

### Analysis Patterns

**Purpose**: Analyze and understand content

- `analyze_paper` - Research paper analysis
- `analyze_threat_report` - Security threat analysis
- `analyze_code` - Code analysis
- `analyze_claims` - Claim verification
- `analyze_debate` - Debate analysis
- `analyze_logs` - Log file analysis

**When to use**: Understanding complex content

### Extraction Patterns

**Purpose**: Extract specific information

- `extract_wisdom` - Extract key insights
- `extract_ideas` - Extract actionable ideas
- `extract_references` - Extract citations
- `extract_poc` - Extract proof of concept
- `extract_patterns` - Extract patterns
- `extract_recommendations` - Extract recommendations

**When to use**: Finding specific information in large content

### Creation Patterns

**Purpose**: Generate new content

- `create_summary` - Create summaries
- `create_report_finding` - Create security findings
- `create_keynote` - Create presentations
- `create_threat_model` - Create threat models
- `create_design_document` - Create design docs
- `create_mermaid_visualization` - Create diagrams

**When to use**: Generating new artifacts

### Improvement Patterns

**Purpose**: Enhance existing content

- `improve_writing` - Improve prose
- `improve_prompt` - Improve AI prompts
- `improve_report_finding` - Improve security findings
- `improve_academic_writing` - Improve academic text

**When to use**: Refining existing work

### Review Patterns

**Purpose**: Evaluate and critique

- `review_code` - Code review
- `review_design` - Design review
- `rate_content` - Rate quality
- `rate_value` - Rate value

**When to use**: Quality assurance

### Transformation Patterns

**Purpose**: Convert between formats

- `convert_to_markdown` - Convert to markdown
- `create_mermaid_visualization` - Create diagrams
- `export_data_as_csv` - Export to CSV

**When to use**: Format conversion

---

## Choosing the Right Pattern

### Decision Tree

```
What do you want to do?
│
├─ Understand something?
│  └─ Use Analysis patterns
│
├─ Find specific info?
│  └─ Use Extraction patterns
│
├─ Create something new?
│  └─ Use Creation patterns
│
├─ Make something better?
│  └─ Use Improvement patterns
│
├─ Evaluate quality?
│  └─ Use Review patterns
│
└─ Change format?
   └─ Use Transformation patterns
```

### Pattern Selection Guide

| Task | Pattern | Why |
|------|---------|-----|
| Understand a research paper | `analyze_paper` | Structured analysis |
| Get key insights from article | `extract_wisdom` | Focused extraction |
| Write security finding | `create_report_finding` | Standardized format |
| Improve documentation | `improve_writing` | Quality enhancement |
| Review code changes | `review_code` | Systematic review |
| Convert notes to markdown | `convert_to_markdown` | Format transformation |

---

## Using Patterns Effectively

### 1. Read the Pattern First

**Always review the pattern before using it**

Check:
- What input it expects
- What output it produces
- Any special requirements
- Example usage

### 2. Prepare Your Input

**Good input = good output**

Tips:
- Provide complete context
- Use clear formatting
- Include relevant details
- Remove noise

### 3. Customize When Needed

**Patterns are starting points**

You can:
- Modify instructions
- Add constraints
- Change output format
- Combine patterns

### 4. Chain Patterns

**Complex tasks = chained patterns**

Example workflow:
```
Input Document
    ↓
extract_wisdom (get key points)
    ↓
create_summary (summarize points)
    ↓
improve_writing (polish summary)
    ↓
Final Output
```

---

## Pattern Chaining Examples

### Example 1: Security Analysis

```
Threat Report
    ↓
[analyze_threat_report]
    ↓
Threat Analysis
    ↓
[extract_recommendations]
    ↓
Action Items
    ↓
[create_report_finding]
    ↓
Security Finding Document
```

### Example 2: Research Paper Processing

```
Research Paper PDF
    ↓
[analyze_paper]
    ↓
Paper Analysis
    ↓
[extract_wisdom]
    ↓
Key Insights
    ↓
[create_summary]
    ↓
Executive Summary
```

### Example 3: Code Documentation

```
Source Code
    ↓
[explain_code]
    ↓
Code Explanation
    ↓
[create_design_document]
    ↓
Design Doc Draft
    ↓
[improve_writing]
    ↓
Final Design Document
```

---

## Creating Custom Patterns

### When to Create Custom Patterns

Create a custom pattern when:
- ✅ You repeat the same prompt often
- ✅ Existing patterns don't fit your need
- ✅ You have domain-specific requirements
- ✅ You want to standardize team output

### Custom Pattern Template

```markdown
# IDENTITY and PURPOSE
You are a [role] who specializes in [domain].
Your purpose is to [specific goal].

# STEPS
- Step 1: [action]
- Step 2: [action]
- Step 3: [action]

# INPUT
Expected input format:
[describe input]

# OUTPUT INSTRUCTIONS
- [instruction 1]
- [instruction 2]
- [instruction 3]

# OUTPUT
[specific format]

# EXAMPLES
## Example 1
Input: [sample input]
Output: [sample output]

## Example 2
Input: [sample input]
Output: [sample output]
```

### Custom Pattern Example: Security Triage

```markdown
# IDENTITY and PURPOSE
You are a security analyst who specializes in triaging security alerts.
Your purpose is to quickly assess severity and recommend actions.

# STEPS
- Read the alert details
- Assess the threat level
- Identify affected systems
- Recommend immediate actions
- Suggest investigation steps

# INPUT
Security alert with:
- Alert type
- Affected systems
- Indicators of compromise
- Timestamp

# OUTPUT INSTRUCTIONS
- Assign severity (CRITICAL, HIGH, MEDIUM, LOW)
- List affected assets
- Provide 3-5 immediate actions
- Suggest investigation steps
- Estimate time to resolve

# OUTPUT
## Severity: [LEVEL]

## Affected Assets:
- [asset 1]
- [asset 2]

## Immediate Actions:
1. [action]
2. [action]
3. [action]

## Investigation Steps:
1. [step]
2. [step]

## Estimated Time: [time]
```

---

## Pattern Best Practices

### 1. Be Specific

**Vague prompts = vague results**

❌ Bad: "Analyze this"
✅ Good: "Analyze this security report for CVE references, affected systems, and recommended mitigations"

### 2. Provide Context

**Context improves quality**

Include:
- Background information
- Domain knowledge
- Constraints
- Expected format

### 3. Use Examples

**Examples guide output**

Show:
- Sample inputs
- Expected outputs
- Edge cases
- Format preferences

### 4. Iterate and Refine

**First version is rarely perfect**

Process:
1. Try pattern
2. Review output
3. Adjust pattern
4. Test again
5. Repeat

### 5. Document Usage

**Help future you**

Include:
- When to use
- What input works best
- Common issues
- Tips and tricks

---

## Common Pattern Combinations

### Security Workflow

```
analyze_threat_report → extract_recommendations → create_report_finding
```

### Research Workflow

```
analyze_paper → extract_wisdom → create_summary
```

### Code Review Workflow

```
review_code → extract_patterns → create_recommendations
```

### Documentation Workflow

```
explain_code → create_design_document → improve_writing
```

### Content Creation Workflow

```
extract_ideas → create_summary → improve_writing
```

---

## Pattern Performance Tips

### Optimize Input

- Remove unnecessary content
- Format consistently
- Provide clear structure
- Include relevant context only

### Optimize Pattern

- Clear instructions
- Specific output format
- Concrete examples
- Reasonable scope

### Optimize Workflow

- Chain efficiently
- Cache intermediate results
- Parallelize when possible
- Monitor performance

---

## Troubleshooting Patterns

### Issue: Poor Quality Output

**Solutions**:
- Improve input quality
- Add more context
- Be more specific in pattern
- Try different pattern

### Issue: Wrong Format

**Solutions**:
- Check OUTPUT section
- Provide format example
- Use transformation pattern
- Post-process output

### Issue: Incomplete Results

**Solutions**:
- Check input completeness
- Adjust pattern scope
- Increase detail level
- Chain multiple patterns

### Issue: Inconsistent Results

**Solutions**:
- Make pattern more specific
- Add constraints
- Provide more examples
- Use temperature=0 for consistency

---

## Pattern Library Management

### Organizing Patterns

```
patterns/
├── security/
│   ├── analyze-threat.md
│   ├── create-finding.md
│   └── triage-alert.md
├── code/
│   ├── review-code.md
│   ├── explain-code.md
│   └── generate-tests.md
├── documentation/
│   ├── create-design-doc.md
│   ├── improve-writing.md
│   └── generate-api-docs.md
└── research/
    ├── analyze-paper.md
    ├── extract-wisdom.md
    └── summarize.md
```

### Version Control

```bash
# Track pattern changes
git add patterns/
git commit -m "Add security triage pattern"

# Tag stable versions
git tag -a patterns-v1.0 -m "Stable pattern set"

# Branch for experiments
git checkout -b experiment/new-analysis-pattern
```

### Sharing Patterns

- Document usage
- Include examples
- Add metadata (author, date, version)
- Test thoroughly
- Get feedback

---

## Further Reading

- [PAI Philosophy](PAI-Philosophy.md)
- [Integration Best Practices](Integration-Best-Practices.md)
- [Daniel Miessler's Wisdom](daniel-miessler-pai-fabric-wisdom.md)

---

**Created**: 2026-01-06
**Status**: Comprehensive pattern guide
**Next**: Apply patterns in JARVIS + Cursor workflows
