# Query Suggestion System for JARVIS MCP Harness

## Overview

The JARVIS MCP harness now includes an intelligent query suggestion system that analyzes failed or empty queries and provides alternative queries for **BigQuery** and **Atlassian JIRA**. The system understands query intent and suggests working alternatives based on common patterns and best practices.

## Features

- **Intent Detection**: Automatically detects what you're trying to accomplish with your query
- **Error Analysis**: Analyzes error messages to provide targeted fixes
- **Pattern Recognition**: Recognizes common query patterns and suggests improvements
- **Multiple Suggestions**: Provides up to 5 alternative queries ranked by confidence
- **BigQuery Support**: Handles SQL syntax errors, table not found, permission issues, and more
- **Atlassian JIRA Support**: Handles unbounded queries, custom field issues, text search alternatives, and more

## Usage

### Basic Usage

```typescript
// Use the jarvis_suggest_query tool
Use jarvis_suggest_query with query="YOUR_QUERY", query_type="bigquery" or "atlassian"
```

### Parameters

- **query** (required): The original query that failed or returned no results
- **query_type** (required): Either `"bigquery"` or `"atlassian"`
- **error_message** (optional): Error message from the failed query
- **result_count** (optional): Number of results returned (0 if no results)
- **intent** (optional): Specify the query intent (e.g., `"security_vulnerability_search"`, `"recent_issues"`)

## Examples

### Example 1: Atlassian Unbounded Query Error

**Original Query:**
```jql
ORDER BY created DESC
```

**Error:** "Unbounded JQL queries are not allowed here. Please add a search restriction to your query."

**Suggested Queries:**
1. `created >= -30d ORDER BY created DESC` (Confidence: 90%)
   - **Reason:** JIRA requires bounded queries. Add a date filter like "created >= -30d"

2. `project = PROJECT_KEY ORDER BY created DESC` (Confidence: 80%)
   - **Reason:** Filter by project to bound the query

3. `status != Done ORDER BY created DESC` (Confidence: 70%)
   - **Reason:** Filter by status to bound the query

### Example 2: Security Vulnerability Custom Field Not Found

**Original Query:**
```jql
status NOT IN (Done, Withdrawn, "Permanent Solution, Solution Acceptable")
AND priority = P1
AND "Security Vulnerability" = Yes
```

**Result:** 0 issues found

**Suggested Queries:**
1. `priority = P1 AND status NOT IN (Done, Withdrawn) AND (summary ~ "security" OR summary ~ "vulnerability" OR description ~ "security" OR description ~ "vulnerability")` (Confidence: 85%)
   - **Reason:** Custom field may not exist. Use text search in summary/description

2. `priority = P1 AND status NOT IN (Done, Withdrawn) AND labels = Security` (Confidence: 75%)
   - **Reason:** Try using labels instead of custom fields

3. `priority = P1 AND status NOT IN (Done, Withdrawn) AND issueType = Bug AND (summary ~ "security" OR summary ~ "vulnerability")` (Confidence: 70%)
   - **Reason:** Combine issue type filter with text search

### Example 3: BigQuery Table Not Found

**Original Query:**
```sql
SELECT * FROM mytable LIMIT 10
```

**Error:** "Table myproject:mydataset.mytable not found"

**Suggested Queries:**
1. `SELECT * FROM \`project.dataset.table\` LIMIT 10` (Confidence: 80%)
   - **Reason:** Table name may be incorrect. Use format: `project.dataset.table`

2. `SELECT * FROM mytable LIMIT 100` (Confidence: 60%)
   - **Reason:** Add LIMIT to test query with smaller result set

### Example 4: BigQuery No Results

**Original Query:**
```sql
SELECT * FROM `project.dataset.table`
WHERE date = '2025-01-01'
AND status = 'active'
```

**Result:** 0 rows

**Suggested Queries:**
1. `SELECT * FROM \`project.dataset.table\` LIMIT 100` (Confidence: 70%)
   - **Reason:** Remove WHERE clause to see all data. The WHERE conditions may be too restrictive

2. `SELECT * FROM \`project.dataset.table\` WHERE _PARTITIONTIME >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY) LIMIT 100` (Confidence: 80%)
   - **Reason:** Use partition filters for better performance on date queries

## Intent Detection

The system automatically detects query intent:

### Atlassian Intents

- **security_vulnerability_search**: Queries searching for security vulnerabilities
- **high_priority_issues**: Queries filtering by P1 priority
- **open_issues_filter**: Queries filtering out closed statuses
- **recent_issues**: Queries ordering by creation date
- **assigned_issues**: Queries filtering by assignee
- **project_filter**: Queries filtering by project
- **general_search**: General purpose queries

### BigQuery Intents

- **simple_select**: Basic SELECT queries
- **filtered_query**: Queries with WHERE clauses
- **aggregation_query**: Queries with GROUP BY or aggregation functions
- **join_query**: Queries with JOINs
- **general_query**: General purpose queries

## Common Patterns

### Atlassian JIRA Patterns

#### Unbounded Query Fix
```jql
# Original (fails)
ORDER BY created DESC

# Suggested
created >= -30d ORDER BY created DESC
```

#### Custom Field Alternative
```jql
# Original (no results)
"Security Vulnerability" = Yes

# Suggested
(summary ~ "security" OR summary ~ "vulnerability" OR description ~ "security")
```

#### Text Search Instead of Exact Match
```jql
# Original
summary = "security"

# Suggested
summary ~ "security"
```

### BigQuery Patterns

#### Table Name Format
```sql
# Original (fails)
SELECT * FROM mytable

# Suggested
SELECT * FROM `project.dataset.table`
```

#### Add LIMIT Clause
```sql
# Original
SELECT * FROM `project.dataset.table`

# Suggested
SELECT * FROM `project.dataset.table` LIMIT 100
```

#### Partition Filter
```sql
# Original
SELECT * FROM `project.dataset.table` WHERE date = '2025-01-01'

# Suggested
SELECT * FROM `project.dataset.table`
WHERE _PARTITIONTIME >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
```

## Integration with MCP Tools

The query suggestion system can be used in conjunction with other MCP tools:

### With Atlassian MCP

```typescript
// Try query
const result = await atlassian_search_jira_issues({
  jql: "ORDER BY created DESC",
  max_results: 5
});

// If it fails, get suggestions
if (result.error) {
  const suggestions = await jarvis_suggest_query({
    query: "ORDER BY created DESC",
    query_type: "atlassian",
    error_message: result.error
  });

  // Try first suggestion
  const newResult = await atlassian_search_jira_issues({
    jql: suggestions.suggestions[0].query,
    max_results: 5
  });
}
```

### With BigQuery

```typescript
// Try query
try {
  const result = await bigquery_query({
    query: "SELECT * FROM mytable"
  });
} catch (error) {
  // Get suggestions
  const suggestions = await jarvis_suggest_query({
    query: "SELECT * FROM mytable",
    query_type: "bigquery",
    error_message: error.message
  });

  // Try first suggestion
  const newResult = await bigquery_query({
    query: suggestions.suggestions[0].query
  });
}
```

## Response Format

The tool returns a structured response:

```json
{
  "analysis": {
    "intent": "security_vulnerability_search",
    "queryType": "atlassian",
    "originalQuery": "priority = P1 AND \"Security Vulnerability\" = Yes",
    "errorMessage": null,
    "resultCount": 0,
    "confidence": 0.85
  },
  "suggestions": [
    {
      "query": "priority = P1 AND (summary ~ \"security\" OR summary ~ \"vulnerability\")",
      "description": "Use text search instead of custom field",
      "reason": "Custom field may not exist. Use text search in summary/description",
      "confidence": 0.85,
      "example": "priority = P1 AND status NOT IN (Done, Withdrawn) AND (summary ~ \"security\" OR summary ~ \"vulnerability\")"
    }
  ],
  "formatted": "## Query Analysis\n..."
}
```

## Best Practices

1. **Always provide error messages**: Include the error message when available for better suggestions
2. **Specify intent when known**: If you know the intent, specify it for more targeted suggestions
3. **Try suggestions in order**: Suggestions are ranked by confidence - try the highest confidence first
4. **Combine with other tools**: Use suggestions in conjunction with actual query execution tools
5. **Learn from patterns**: Review suggestions to understand common query patterns and best practices

## Future Enhancements

- Support for additional query types (PostgreSQL, MongoDB, etc.)
- Machine learning-based intent detection
- Query performance optimization suggestions
- Cost estimation for BigQuery queries
- Query history and learning from successful queries

## Troubleshooting

### No Suggestions Returned

If no suggestions are returned:
1. Check that the query_type is correct (`"bigquery"` or `"atlassian"`)
2. Verify the query syntax is parseable
3. Try providing an error_message or result_count

### Low Confidence Suggestions

If suggestions have low confidence:
1. Provide more context (error_message, result_count)
2. Specify the intent explicitly
3. Review the original query for syntax issues

## Support

For issues or feature requests, please refer to the JARVIS MCP documentation or contact the development team.
