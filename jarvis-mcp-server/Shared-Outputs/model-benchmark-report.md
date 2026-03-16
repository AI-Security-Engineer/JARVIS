# Model Benchmark Report

**Run ID:** bench-1764841714078
**Date:** 2025-12-04T09:48:35.687Z
**Execution Time:** 1.61 seconds

## Summary

- **Total Tests:** 16
- **Models Evaluated:** claude-3-opus, claude-3-5-sonnet, gpt-4o, gpt-4o-mini
- **Categories Tested:** quick_tasks

## Recommendations

| Category | Recommended | Fallback | Confidence | Rationale |
|----------|-------------|----------|------------|------------|
| quick_tasks | gpt-4o-mini | claude-3-5-sonnet | low | gpt-4o-mini achieved 0.50 avg accuracy with 1145ms latency. 0/4 tests passed thr... |

## Category Performance

### quick_tasks

| Model | Accuracy | Latency (ms) | Tokens | Cost | Rank |
|-------|----------|--------------|--------|------|------|
| gpt-4o-mini | 0.50 | 1145 | 589 | $0.0014 | #1 |
| claude-3-5-sonnet | 0.50 | 1669 | 354 | $0.0202 | #2 |
| gpt-4o | 0.50 | 2294 | 530 | $0.0309 | #3 |
| claude-3-opus | 0.50 | 3198 | 552 | $0.1604 | #4 |

## Detailed Results

<details>
<summary>Click to expand detailed test results</summary>

| Test | Model | Accuracy | Latency | Passed |
|------|-------|----------|---------|--------|
| Date Calculation | claude-3-opus | 0/5 | 3070ms | ✗ |
| JSON Formatting | claude-3-opus | 0/5 | 3320ms | ✗ |
| Regex Pattern | claude-3-opus | 0/5 | 3365ms | ✗ |
| Unit Conversion | claude-3-opus | 2/5 | 3035ms | ✗ |
| Date Calculation | claude-3-5-sonnet | 0/5 | 1525ms | ✗ |
| JSON Formatting | claude-3-5-sonnet | 0/5 | 1561ms | ✗ |
| Regex Pattern | claude-3-5-sonnet | 0/5 | 1721ms | ✗ |
| Unit Conversion | claude-3-5-sonnet | 2/5 | 1869ms | ✗ |
| Date Calculation | gpt-4o | 0/5 | 2099ms | ✗ |
| JSON Formatting | gpt-4o | 0/5 | 2276ms | ✗ |
| Regex Pattern | gpt-4o | 0/5 | 2470ms | ✗ |
| Unit Conversion | gpt-4o | 2/5 | 2330ms | ✗ |
| Date Calculation | gpt-4o-mini | 0/5 | 1136ms | ✗ |
| JSON Formatting | gpt-4o-mini | 0/5 | 1244ms | ✗ |
| Regex Pattern | gpt-4o-mini | 0/5 | 1047ms | ✗ |
| Unit Conversion | gpt-4o-mini | 2/5 | 1152ms | ✗ |

</details>
