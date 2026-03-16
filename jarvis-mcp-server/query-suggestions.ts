/**
 * Query Suggestion Engine for JARVIS MCP Harness
 *
 * Provides intelligent query suggestions for BigQuery and Atlassian JIRA
 * when queries return no results or errors. Analyzes query intent and
 * suggests alternative queries based on common patterns and best practices.
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

export interface QueryAnalysis {
  intent: string;
  queryType: 'bigquery' | 'atlassian' | 'unknown';
  originalQuery: string;
  errorMessage?: string;
  resultCount?: number;
  suggestions: QuerySuggestion[];
  confidence: number;
}

export interface QuerySuggestion {
  query: string;
  description: string;
  reason: string;
  confidence: number;
  example?: string;
}

/**
 * Analyze a query to understand its intent and suggest alternatives
 */
export function analyzeQuery(
  query: string,
  queryType: 'bigquery' | 'atlassian',
  errorMessage?: string,
  resultCount?: number
): QueryAnalysis {
  const analysis: QueryAnalysis = {
    intent: extractIntent(query, queryType),
    queryType,
    originalQuery: query,
    errorMessage,
    resultCount,
    suggestions: [],
    confidence: 0.5,
  };

  if (queryType === 'bigquery') {
    analysis.suggestions = suggestBigQueryQueries(query, errorMessage, resultCount);
  } else if (queryType === 'atlassian') {
    analysis.suggestions = suggestAtlassianQueries(query, errorMessage, resultCount);
  }

  // Calculate overall confidence based on suggestions
  if (analysis.suggestions.length > 0) {
    analysis.confidence = Math.max(...analysis.suggestions.map(s => s.confidence));
  }

  return analysis;
}

/**
 * Extract intent from query text
 */
function extractIntent(query: string, queryType: 'bigquery' | 'atlassian'): string {
  const lowerQuery = query.toLowerCase();

  if (queryType === 'atlassian') {
    // JIRA intent detection
    if (lowerQuery.includes('security') || lowerQuery.includes('vulnerability')) {
      return 'security_vulnerability_search';
    }
    if (lowerQuery.includes('priority') && lowerQuery.includes('p1')) {
      return 'high_priority_issues';
    }
    if (lowerQuery.includes('status') && lowerQuery.includes('not in')) {
      return 'open_issues_filter';
    }
    if (lowerQuery.includes('order by') && lowerQuery.includes('created')) {
      return 'recent_issues';
    }
    if (lowerQuery.includes('assignee')) {
      return 'assigned_issues';
    }
    if (lowerQuery.includes('project')) {
      return 'project_filter';
    }
    return 'general_search';
  } else if (queryType === 'bigquery') {
    // BigQuery intent detection
    if (lowerQuery.includes('select') && lowerQuery.includes('from')) {
      if (lowerQuery.includes('where')) {
        return 'filtered_query';
      }
      if (lowerQuery.includes('group by')) {
        return 'aggregation_query';
      }
      if (lowerQuery.includes('join')) {
        return 'join_query';
      }
      return 'simple_select';
    }
    if (lowerQuery.includes('count') || lowerQuery.includes('sum') || lowerQuery.includes('avg')) {
      return 'aggregation_query';
    }
    return 'general_query';
  }

  return 'unknown';
}

/**
 * Suggest alternative BigQuery queries
 */
function suggestBigQueryQueries(
  query: string,
  errorMessage?: string,
  resultCount?: number
): QuerySuggestion[] {
  const suggestions: QuerySuggestion[] = [];
  const lowerQuery = query.toLowerCase();

  // Common BigQuery errors and fixes
  if (errorMessage) {
    const lowerError = errorMessage.toLowerCase();

    // Table not found
    if (lowerError.includes('not found') || lowerError.includes('does not exist')) {
      suggestions.push({
        query: query.replace(/(?:FROM|from)\s+([^\s]+)/, 'FROM `project.dataset.table`'),
        description: 'Verify table name format',
        reason: 'Table name may be incorrect. Use format: `project.dataset.table`',
        confidence: 0.8,
        example: 'SELECT * FROM `my-project.my-dataset.my-table` LIMIT 10',
      });

      suggestions.push({
        query: query + ' LIMIT 100',
        description: 'Add LIMIT clause',
        reason: 'Add LIMIT to test query with smaller result set',
        confidence: 0.6,
      });
    }

    // Syntax errors
    if (lowerError.includes('syntax') || lowerError.includes('invalid')) {
      suggestions.push({
        query: 'SELECT * FROM `project.dataset.table` LIMIT 10',
        description: 'Simplified query template',
        reason: 'Start with a basic query to verify syntax',
        confidence: 0.7,
      });
    }

    // Permission errors
    if (lowerError.includes('permission') || lowerError.includes('access denied')) {
      suggestions.push({
        query: query,
        description: 'Check BigQuery permissions',
        reason: 'Verify you have access to the dataset and table',
        confidence: 0.9,
      });
    }
  }

  // No results - suggest broader queries
  if (resultCount === 0) {
    // Remove WHERE clause restrictions
    if (lowerQuery.includes('where')) {
      const withoutWhere = query.replace(/WHERE.*$/i, '').trim();
      suggestions.push({
        query: withoutWhere + ' LIMIT 100',
        description: 'Remove WHERE clause to see all data',
        reason: 'The WHERE conditions may be too restrictive',
        confidence: 0.7,
      });
    }

    // Suggest date range queries
    if (lowerQuery.includes('date') || lowerQuery.includes('timestamp')) {
      suggestions.push({
        query: query.replace(
          /(?:WHERE|where).*?(date|timestamp).*?/i,
          'WHERE _PARTITIONTIME >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)'
        ),
        description: 'Use partition filter for date range',
        reason: 'Use partition filters for better performance on date queries',
        confidence: 0.8,
        example: 'SELECT * FROM `project.dataset.table` WHERE _PARTITIONTIME >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY) LIMIT 100',
      });
    }

    // Suggest wildcard table queries
    if (!lowerQuery.includes('wildcard')) {
      const tableMatch = query.match(/FROM\s+`?([^`\s]+)`?/i);
      if (tableMatch) {
        const tablePath = tableMatch[1];
        const parts = tablePath.split('.');
        if (parts.length >= 2) {
          suggestions.push({
            query: query.replace(
              /FROM\s+`?[^`\s]+`?/i,
              `FROM \`${parts[0]}.${parts[1]}.*\``
            ),
            description: 'Use wildcard table to search across tables',
            reason: 'Search across multiple tables with same schema',
            confidence: 0.6,
          });
        }
      }
    }
  }

  // General BigQuery best practices
  suggestions.push({
    query: query + (query.includes('LIMIT') ? '' : ' LIMIT 100'),
    description: 'Add LIMIT clause',
    reason: 'Always use LIMIT to control result size and costs',
    confidence: 0.5,
  });

  // Suggest using standard SQL
  if (lowerQuery.includes('legacy') || lowerQuery.includes('sql')) {
    suggestions.push({
      query: query.replace(/^#legacySql/i, '#standardSQL'),
      description: 'Use Standard SQL',
      reason: 'Standard SQL is recommended for new queries',
      confidence: 0.6,
    });
  }

  return suggestions.slice(0, 5); // Return top 5 suggestions
}

/**
 * Suggest alternative Atlassian JIRA queries
 */
function suggestAtlassianQueries(
  query: string,
  errorMessage?: string,
  resultCount?: number
): QuerySuggestion[] {
  const suggestions: QuerySuggestion[] = [];
  const lowerQuery = query.toLowerCase();

  // Handle unbounded query errors
  if (errorMessage && errorMessage.includes('Unbounded')) {
    suggestions.push({
      query: 'created >= -30d ORDER BY created DESC',
      description: 'Add date restriction',
      reason: 'JIRA requires bounded queries. Add a date filter like "created >= -30d"',
      confidence: 0.9,
      example: 'created >= -30d ORDER BY created DESC',
    });

    suggestions.push({
      query: 'project = PROJECT_KEY ORDER BY created DESC',
      description: 'Add project restriction',
      reason: 'Filter by project to bound the query',
      confidence: 0.8,
      example: 'project = XPAY ORDER BY created DESC',
    });

    suggestions.push({
      query: 'status != Done ORDER BY created DESC',
      description: 'Add status restriction',
      reason: 'Filter by status to bound the query',
      confidence: 0.7,
      example: 'status != Done ORDER BY created DESC',
    });
  }

  // Handle custom field not found (like "Security Vulnerability")
  if (resultCount === 0 && lowerQuery.includes('security') && lowerQuery.includes('vulnerability')) {
    // Try alternative approaches
    suggestions.push({
      query: query.replace(
        /"Security Vulnerability"\s*=\s*"Yes"/i,
        '(summary ~ "security" OR summary ~ "vulnerability" OR description ~ "security" OR description ~ "vulnerability")'
      ),
      description: 'Use text search instead of custom field',
      reason: 'Custom field may not exist. Use text search in summary/description',
      confidence: 0.85,
      example: 'priority = P1 AND status NOT IN (Done, Withdrawn) AND (summary ~ "security" OR summary ~ "vulnerability")',
    });

    suggestions.push({
      query: query.replace(
        /"Security Vulnerability"\s*=\s*"Yes"/i,
        'labels = Security'
      ),
      description: 'Use Security label',
      reason: 'Try using labels instead of custom fields',
      confidence: 0.75,
      example: 'priority = P1 AND status NOT IN (Done, Withdrawn) AND labels = Security',
    });

    suggestions.push({
      query: query.replace(
        /AND\s*"Security Vulnerability"\s*=\s*"Yes"/i,
        'AND issueType = Bug AND (summary ~ "security" OR summary ~ "vulnerability")'
      ),
      description: 'Filter by issue type and text search',
      reason: 'Combine issue type filter with text search',
      confidence: 0.7,
      example: 'priority = P1 AND status NOT IN (Done, Withdrawn) AND issueType = Bug AND (summary ~ "security" OR summary ~ "vulnerability")',
    });
  }

  // No results - suggest broader queries
  if (resultCount === 0) {
    // Remove restrictive filters
    if (lowerQuery.includes('and') && lowerQuery.split('and').length > 3) {
      const parts = query.split(/\s+AND\s+/i);
      suggestions.push({
        query: parts.slice(0, 2).join(' AND '),
        description: 'Remove some filters',
        reason: 'Too many filters may be excluding all results',
        confidence: 0.6,
      });
    }

    // Suggest checking field names
    if (lowerQuery.includes('"')) {
      suggestions.push({
        query: query.replace(/"[^"]+"/g, (match) => {
          // Try without quotes or with different casing
          return match.toLowerCase();
        }),
        description: 'Check field name casing',
        reason: 'Field names may be case-sensitive or have different spelling',
        confidence: 0.5,
      });
    }

    // Suggest using IN instead of = for multiple values
    if (lowerQuery.includes('status') && lowerQuery.includes('not in')) {
      // Already using IN, good
    } else if (lowerQuery.includes('status') && lowerQuery.includes('=')) {
      suggestions.push({
        query: query.replace(/status\s*=\s*"([^"]+)"/i, 'status IN ("$1")'),
        description: 'Use IN clause for multiple statuses',
        reason: 'IN clause is more flexible for multiple values',
        confidence: 0.4,
      });
    }
  }

  // Common JIRA query patterns
  if (!lowerQuery.includes('order by') && !lowerQuery.includes('ORDER BY')) {
    suggestions.push({
      query: query + ' ORDER BY created DESC',
      description: 'Add sorting',
      reason: 'Sort results by creation date (newest first)',
      confidence: 0.4,
    });
  }

  // Suggest date-based queries
  if (!lowerQuery.includes('created') && !lowerQuery.includes('updated')) {
    suggestions.push({
      query: 'created >= -30d AND ' + query,
      description: 'Add date filter',
      reason: 'Filter by date range to get recent issues',
      confidence: 0.5,
      example: 'created >= -30d AND priority = P1',
    });
  }

  // Suggest using text search (~) instead of exact match (=)
  if (lowerQuery.includes('summary') && lowerQuery.includes('=') && !lowerQuery.includes('~')) {
    suggestions.push({
      query: query.replace(/summary\s*=\s*"([^"]+)"/i, 'summary ~ "$1"'),
      description: 'Use text search operator',
      reason: 'Text search (~) finds partial matches, more flexible than exact match (=)',
      confidence: 0.6,
      example: 'summary ~ "security" instead of summary = "security"',
    });
  }

  return suggestions.slice(0, 5); // Return top 5 suggestions
}

/**
 * Format query suggestions for display
 */
export function formatQuerySuggestions(analysis: QueryAnalysis): string {
  const lines: string[] = [];

  lines.push('## Query Analysis');
  lines.push(`**Intent:** ${analysis.intent}`);
  lines.push(`**Query Type:** ${analysis.queryType}`);
  lines.push(`**Original Query:** \`${analysis.originalQuery}\``);

  if (analysis.errorMessage) {
    lines.push(`**Error:** ${analysis.errorMessage}`);
  }

  if (analysis.resultCount !== undefined) {
    lines.push(`**Results:** ${analysis.resultCount} issues found`);
  }

  lines.push('');
  lines.push('## Suggested Alternative Queries');
  lines.push('');

  if (analysis.suggestions.length === 0) {
    lines.push('No suggestions available. Please review the query syntax.');
  } else {
    analysis.suggestions.forEach((suggestion, index) => {
      lines.push(`### Suggestion ${index + 1} (Confidence: ${Math.round(suggestion.confidence * 100)}%)`);
      lines.push(`**Query:** \`${suggestion.query}\``);
      lines.push(`**Description:** ${suggestion.description}`);
      lines.push(`**Reason:** ${suggestion.reason}`);
      if (suggestion.example) {
        lines.push(`**Example:** \`${suggestion.example}\``);
      }
      lines.push('');
    });
  }

  return lines.join('\n');
}

/**
 * Generate example queries for a given intent
 */
export function generateExampleQueries(
  intent: string,
  queryType: 'bigquery' | 'atlassian'
): QuerySuggestion[] {
  const examples: QuerySuggestion[] = [];

  if (queryType === 'atlassian') {
    switch (intent) {
      case 'security_vulnerability_search':
        examples.push({
          query: 'priority = P1 AND status NOT IN (Done, Withdrawn) AND (summary ~ "security" OR summary ~ "vulnerability")',
          description: 'P1 security issues using text search',
          reason: 'Searches for security-related issues in summary field',
          confidence: 0.9,
        });
        examples.push({
          query: 'priority = P1 AND labels = Security AND status != Done',
          description: 'P1 issues with Security label',
          reason: 'Uses label-based filtering for security issues',
          confidence: 0.8,
        });
        break;

      case 'high_priority_issues':
        examples.push({
          query: 'priority = P1 AND status NOT IN (Done, Withdrawn) ORDER BY created DESC',
          description: 'All open P1 issues',
          reason: 'Finds all high-priority issues that are not closed',
          confidence: 0.9,
        });
        break;

      case 'recent_issues':
        examples.push({
          query: 'created >= -7d ORDER BY created DESC',
          description: 'Issues created in last 7 days',
          reason: 'Shows most recent issues',
          confidence: 0.9,
        });
        break;
    }
  } else if (queryType === 'bigquery') {
    switch (intent) {
      case 'simple_select':
        examples.push({
          query: 'SELECT * FROM `project.dataset.table` LIMIT 100',
          description: 'Basic table query',
          reason: 'Simple query to explore table structure',
          confidence: 0.9,
        });
        break;

      case 'filtered_query':
        examples.push({
          query: 'SELECT * FROM `project.dataset.table` WHERE date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY) LIMIT 100',
          description: 'Date-filtered query',
          reason: 'Query with date range filter',
          confidence: 0.9,
        });
        break;
    }
  }

  return examples;
}
