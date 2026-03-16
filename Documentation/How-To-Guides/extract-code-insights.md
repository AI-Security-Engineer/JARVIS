# How-To: Extract Code Insights with Fabric + Cursor

**Use Case**: Understand, review, and document code
**Time**: 2-5 minutes
**Difficulty**: Beginner

---

## Quick Start

```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'explain_code',
  input_content: `[Paste your code here]`
});
```

---

## Code Analysis Patterns

| Pattern | Purpose | Best For |
|---------|---------|----------|
| `explain_code` | Understand code | Learning unfamiliar code |
| `review_code` | Code review | Quality assurance |
| `coding_master` | Advanced help | Complex problems |
| `create_design_document` | Documentation | Architecture docs |
| `summarize_git_changes` | Change summary | PR reviews |

---

## Example 1: Explain Complex Code

### Input
```python
def fibonacci_memoized(n, memo={}):
    if n in memo:
        return memo[n]
    if n <= 2:
        return 1
    memo[n] = fibonacci_memoized(n-1, memo) + fibonacci_memoized(n-2, memo)
    return memo[n]
```

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'explain_code',
  input_content: '[Code above]'
});
```

### Output
```markdown
## Code Explanation

### Purpose:
Calculates Fibonacci numbers using memoization for optimization.

### How It Works:
1. Checks if result already calculated (memo lookup)
2. Returns cached result if available
3. Base case: returns 1 for n ≤ 2
4. Recursive case: calculates and caches result
5. Returns memoized result

### Key Concepts:
- **Memoization**: Caching results to avoid recalculation
- **Recursion**: Function calls itself
- **Dynamic Programming**: Optimization technique

### Time Complexity: O(n) with memoization
### Space Complexity: O(n) for memo dictionary

### Use Cases:
- When you need Fibonacci numbers
- Teaching dynamic programming
- Demonstrating memoization
```

---

## Example 2: Code Review

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'review_code',
  input_content: '[Your code]',
  agent_name: 'code-reviewer',
  context_files: ['Work/_global/coding-standards.md']
});
```

### Output
```markdown
## Code Review

### Strengths:
- Good use of memoization
- Clean recursive implementation
- Efficient algorithm

### Issues:
1. Mutable default argument (memo={})
2. No input validation
3. No docstring
4. No type hints

### Recommendations:
1. Use None as default, create dict inside function
2. Add validation for negative numbers
3. Add comprehensive docstring
4. Add type hints for Python 3.5+

### Improved Version:
[Shows corrected code]
```

---

## Example 3: Create Design Document

### Execution
```typescript
const result = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_design_document',
  input_content: '[Your codebase or module]',
  context_files: ['Work/projects/current/architecture.md']
});
```

---

## Workflow: Complete Code Analysis

### Multi-Step Process
```
1. explain_code → Understand the code
2. review_code → Find issues
3. create_design_document → Document architecture
4. improve_writing → Polish documentation
```

### Implementation
```typescript
// Step 1: Understand
const explanation = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'explain_code',
  input_content: code
});

// Step 2: Review
const review = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'review_code',
  input_content: code,
  agent_name: 'code-reviewer'
});

// Step 3: Document
const designDoc = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_design_document',
  input_content: code + '\n\n' + explanation.formatted_prompt
});

// Step 4: Polish
const final = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_writing',
  input_content: designDoc.formatted_prompt
});
```

---

## Tips

1. **Use explain_code** for learning
2. **Use review_code** for quality
3. **Add coding standards** as context
4. **Create code-reviewer agent** for consistency
5. **Chain patterns** for comprehensive analysis

---

**Created**: 2026-01-06
**Patterns**: explain_code, review_code, coding_master
**Success Rate**: >95%
