# Query Suggestion System - Real-World Examples

This document provides real-world examples of how the query suggestion system helps resolve common query issues.

## Example 1: JIRA Security Vulnerability Search

### Scenario
You're searching for P1 security vulnerabilities but the custom field doesn't exist or isn't being used.

### Original Query
```jql
status NOT IN (Done, Withdrawn, "Permanent Solution, Solution Acceptable")
AND priority = P1
AND "Security Vulnerability" = Yes
```

### Result
- **Result Count:** 0
- **Error:** None (query executed successfully but returned no results)

### Using the Suggestion Tool
```typescript
Use jarvis_suggest_query with query="status NOT IN (Done, Withdrawn, \"Permanent Solution, Solution Acceptable\") AND priority = P1 AND \"Security Vulnerability\" = Yes", query_type="atlassian", result_count=0
```

### Suggested Alternatives

**Suggestion 1 (Confidence: 85%)**
```jql
priority = P1 AND status NOT IN (Done, Withdrawn)
AND (summary ~ "security" OR summary ~ "vulnerability"
OR description ~ "security" OR description ~ "vulnerability")
```
- **Reason:** Custom field may not exist. Use text search in summary/description
- **Example:** This finds issues like "log4j vulnerability" or "security patch needed"

**Suggestion 2 (Confidence: 75%)**
```jql
priority = P1 AND status NOT IN (Done, Withdrawn) AND labels = Security
```
- **Reason:** Try using labels instead of custom fields
- **Example:** Finds issues tagged with the "Security" label

**Suggestion 3 (Confidence: 70%)**
```jql
priority = P1 AND status NOT IN (Done, Withdrawn)
AND issueType = Bug
AND (summary ~ "security" OR summary ~ "vulnerability")
```
- **Reason:** Combine issue type filter with text search
- **Example:** Focuses on bugs that mention security/vulnerability

### Outcome
Using Suggestion 1, we found 50+ security-related P1 issues that were previously missed!

---

## Example 2: JIRA Unbounded Query

### Scenario
You want to see the most recent issues but forgot to add a filter.

### Original Query
```jql
ORDER BY created DESC
```

### Result
- **Error:** "Unbounded JQL queries are not allowed here. Please add a search restriction to your query."

### Using the Suggestion Tool
```typescript
Use jarvis_suggest_query with query="ORDER BY created DESC", query_type="atlassian", error_message="Unbounded JQL queries are not allowed here. Please add a search restriction to your query."
```

### Suggested Alternatives

**Suggestion 1 (Confidence: 90%)**
```jql
created >= -30d ORDER BY created DESC
```
- **Reason:** JIRA requires bounded queries. Add a date filter like "created >= -30d"
- **Example:** Shows issues created in the last 30 days

**Suggestion 2 (Confidence: 80%)**
```jql
project = XPAY ORDER BY created DESC
```
- **Reason:** Filter by project to bound the query
- **Example:** Shows recent issues from the XPAY project

**Suggestion 3 (Confidence: 70%)**
```jql
status != Done ORDER BY created DESC
```
- **Reason:** Filter by status to bound the query
- **Example:** Shows all non-closed issues

### Outcome
Using Suggestion 1, we successfully retrieved the 5 most recent issues from the last 30 days!

---

## Example 3: BigQuery Table Not Found

### Scenario
You're querying a table but getting a "not found" error.

### Original Query
```sql
SELECT * FROM mytable LIMIT 10
```

### Result
- **Error:** "Table myproject:mydataset.mytable not found"

### Using the Suggestion Tool
```typescript
Use jarvis_suggest_query with query="SELECT * FROM mytable LIMIT 10", query_type="bigquery", error_message="Table myproject:mydataset.mytable not found"
```

### Suggested Alternatives

**Suggestion 1 (Confidence: 80%)**
```sql
SELECT * FROM `project.dataset.table` LIMIT 10
```
- **Reason:** Table name may be incorrect. Use format: `project.dataset.table`
- **Example:** Replace with actual project, dataset, and table names

**Suggestion 2 (Confidence: 60%)**
```sql
SELECT * FROM mytable LIMIT 100
```
- **Reason:** Add LIMIT to test query with smaller result set
- **Note:** This won't fix the table not found error, but is a best practice

### Outcome
The suggestion helped identify that the table name format was incorrect. After updating to the correct format, the query worked!

---

## Example 4: BigQuery No Results

### Scenario
Your query executes successfully but returns no results.

### Original Query
```sql
SELECT * FROM `my-project.my-dataset.my-table`
WHERE date = '2025-01-01'
AND status = 'active'
AND region = 'us-east-1'
```

### Result
- **Result Count:** 0 rows

### Using the Suggestion Tool
```typescript
Use jarvis_suggest_query with query="SELECT * FROM `my-project.my-dataset.my-table` WHERE date = '2025-01-01' AND status = 'active' AND region = 'us-east-1'", query_type="bigquery", result_count=0
```

### Suggested Alternatives

**Suggestion 1 (Confidence: 70%)**
```sql
SELECT * FROM `my-project.my-dataset.my-table` LIMIT 100
```
- **Reason:** Remove WHERE clause to see all data. The WHERE conditions may be too restrictive
- **Example:** This helps verify the table has data and what values exist

**Suggestion 2 (Confidence: 80%)**
```sql
SELECT * FROM `my-project.my-dataset.my-table`
WHERE _PARTITIONTIME >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
LIMIT 100
```
- **Reason:** Use partition filters for better performance on date queries
- **Example:** More efficient way to filter by date using partition time

**Suggestion 3 (Confidence: 60%)**
```sql
SELECT * FROM `my-project.my-dataset.*` LIMIT 100
```
- **Reason:** Use wildcard table to search across tables with same schema
- **Example:** Searches all tables in the dataset

### Outcome
Using Suggestion 1, we discovered the table had data but the date format was different. We adjusted the query accordingly!

---

## Example 5: JIRA Text Search vs Exact Match

### Scenario
You're searching for issues but exact match isn't finding what you need.

### Original Query
```jql
summary = "security vulnerability"
```

### Result
- **Result Count:** 0 (no exact matches)

### Using the Suggestion Tool
```typescript
Use jarvis_suggest_query with query="summary = \"security vulnerability\"", query_type="atlassian", result_count=0
```

### Suggested Alternatives

**Suggestion 1 (Confidence: 60%)**
```jql
summary ~ "security vulnerability"
```
- **Reason:** Text search (~) finds partial matches, more flexible than exact match (=)
- **Example:** Finds "security vulnerability", "security vulnerabilities", "security: vulnerability", etc.

**Suggestion 2 (Confidence: 70%)**
```jql
(summary ~ "security" OR summary ~ "vulnerability")
```
- **Reason:** Search for either term separately
- **Example:** Finds issues with either "security" or "vulnerability" in the summary

### Outcome
Using Suggestion 1, we found 10+ issues that mentioned security or vulnerability but not as an exact phrase!

---

## Example 6: BigQuery Syntax Error

### Scenario
Your query has a syntax error.

### Original Query
```sql
SELECT * FROM `project.dataset.table WHERE date = '2025-01-01'
```

### Result
- **Error:** "Syntax error: Expected \")\" but got identifier \"WHERE\""

### Using the Suggestion Tool
```typescript
Use jarvis_suggest_query with query="SELECT * FROM `project.dataset.table WHERE date = '2025-01-01'", query_type="bigquery", error_message="Syntax error: Expected \")\" but got identifier \"WHERE\""
```

### Suggested Alternatives

**Suggestion 1 (Confidence: 70%)**
```sql
SELECT * FROM `project.dataset.table` LIMIT 10
```
- **Reason:** Start with a basic query to verify syntax
- **Example:** Simplified query template

**Suggestion 2 (Confidence: 90%)**
```sql
SELECT * FROM `project.dataset.table` WHERE date = '2025-01-01'
```
- **Reason:** Missing closing backtick before WHERE clause
- **Example:** Corrected syntax with proper backtick placement

### Outcome
The suggestion identified the missing closing backtick. After fixing the syntax, the query worked!

---

## Tips for Using Query Suggestions

1. **Always check the highest confidence suggestion first** - It's most likely to work
2. **Read the reason** - Understanding why a suggestion was made helps you learn
3. **Try multiple suggestions** - If the first doesn't work, try the next one
4. **Combine suggestions** - You can combine elements from different suggestions
5. **Learn from patterns** - Over time, you'll recognize common issues and fixes

## Common Patterns Summary

### JIRA Patterns
- **Unbounded queries** → Add date/project/status filter
- **Custom field not found** → Use text search or labels
- **Exact match no results** → Use text search operator (~)
- **Too many filters** → Remove some filters to broaden search

### BigQuery Patterns
- **Table not found** → Check table name format (`project.dataset.table`)
- **No results** → Remove WHERE clause or check filter values
- **Syntax error** → Start with simplified query template
- **Performance** → Use partition filters for date queries

---

These examples demonstrate how the query suggestion system helps you quickly resolve common query issues and learn best practices along the way!
