#!/usr/bin/env node
/**
 * Atlassian MCP Server
 * Provides access to Jira and Confluence through MCP
 *
 * This is a wrapper/implementation for Atlassian MCP integration
 * Supports both Jira and Confluence operations
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import axios from "axios";

// Initialize MCP Server
const server = new Server(
  {
    name: "atlassian-mcp-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Get Atlassian credentials from environment
const ATLASSIAN_HOST = process.env.ATLASSIAN_HOST || process.env.JIRA_HOST;
const ATLASSIAN_EMAIL = process.env.ATLASSIAN_EMAIL || process.env.JIRA_EMAIL;
const ATLASSIAN_API_TOKEN = process.env.ATLASSIAN_API_TOKEN || process.env.JIRA_API_TOKEN;

/**
 * Check if Atlassian credentials are available
 */
function checkCredentials(): void {
  if (!ATLASSIAN_HOST || !ATLASSIAN_EMAIL || !ATLASSIAN_API_TOKEN) {
    throw new Error(
      "Atlassian credentials not configured. Set ATLASSIAN_HOST, ATLASSIAN_EMAIL, and ATLASSIAN_API_TOKEN environment variables."
    );
  }
}

/**
 * Create basic auth header for Atlassian API
 */
function getAuthHeader(): string {
  const credentials = Buffer.from(`${ATLASSIAN_EMAIL}:${ATLASSIAN_API_TOKEN}`).toString("base64");
  return `Basic ${credentials}`;
}

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      // Jira Tools
      {
        name: "atlassian_search_jira_issues",
        description:
          "Search for Jira issues. Filter by project, assignee, status, and more. Returns issue details.",
        inputSchema: {
          type: "object",
          properties: {
            jql: {
              type: "string",
              description: "JQL (Jira Query Language) query string",
            },
            project: {
              type: "string",
              description: "Project key (e.g., 'PROJ')",
            },
            assignee: {
              type: "string",
              description: "Assignee email or username",
            },
            status: {
              type: "string",
              description: "Issue status (e.g., 'Open', 'In Progress', 'Done')",
            },
            max_results: {
              type: "number",
              description: "Maximum number of results (default: 50, max: 100)",
              default: 50,
            },
          },
          required: ["jql"],
        },
      },
      {
        name: "atlassian_get_jira_issue",
        description: "Get details of a specific Jira issue by key (e.g., 'PROJ-123').",
        inputSchema: {
          type: "object",
          properties: {
            issue_key: {
              type: "string",
              description: "Jira issue key (e.g., 'PROJ-123')",
            },
          },
          required: ["issue_key"],
        },
      },
      {
        name: "atlassian_create_jira_issue",
        description: "Create a new Jira issue. Returns the created issue key.",
        inputSchema: {
          type: "object",
          properties: {
            project_key: {
              type: "string",
              description: "Project key (e.g., 'PROJ')",
            },
            summary: {
              type: "string",
              description: "Issue summary/title",
            },
            description: {
              type: "string",
              description: "Issue description",
            },
            issue_type: {
              type: "string",
              description: "Issue type (e.g., 'Task', 'Bug', 'Story')",
              default: "Task",
            },
            assignee: {
              type: "string",
              description: "Assignee email (optional)",
            },
            priority: {
              type: "string",
              description: "Priority (e.g., 'Highest', 'High', 'Medium', 'Low')",
            },
          },
          required: ["project_key", "summary"],
        },
      },
      {
        name: "atlassian_update_jira_issue",
        description: "Update an existing Jira issue. Can update summary, description, status, assignee, etc.",
        inputSchema: {
          type: "object",
          properties: {
            issue_key: {
              type: "string",
              description: "Jira issue key to update",
            },
            summary: {
              type: "string",
              description: "New summary (optional)",
            },
            description: {
              type: "string",
              description: "New description (optional)",
            },
            status: {
              type: "string",
              description: "New status (optional)",
            },
            assignee: {
              type: "string",
              description: "New assignee email (optional)",
            },
          },
          required: ["issue_key"],
        },
      },
      // Confluence Tools
      {
        name: "atlassian_search_confluence",
        description:
          "Search Confluence pages. Filter by space, title, content, and more. Returns page details.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query (CQL - Confluence Query Language)",
            },
            space_key: {
              type: "string",
              description: "Space key to search in (optional)",
            },
            limit: {
              type: "number",
              description: "Maximum number of results (default: 25, max: 100)",
              default: 25,
            },
          },
          required: ["query"],
        },
      },
      {
        name: "atlassian_get_confluence_page",
        description: "Get content of a specific Confluence page by ID.",
        inputSchema: {
          type: "object",
          properties: {
            page_id: {
              type: "string",
              description: "Confluence page ID",
            },
            export_format: {
              type: "string",
              description: "Export format: 'wiki', 'storage', or 'view' (default: 'storage')",
              default: "storage",
              enum: ["wiki", "storage", "view"],
            },
          },
          required: ["page_id"],
        },
      },
      {
        name: "atlassian_create_confluence_page",
        description: "Create a new Confluence page. Returns the created page ID.",
        inputSchema: {
          type: "object",
          properties: {
            space_key: {
              type: "string",
              description: "Space key where page will be created",
            },
            title: {
              type: "string",
              description: "Page title",
            },
            content: {
              type: "string",
              description: "Page content in Confluence storage format or markdown",
            },
            parent_id: {
              type: "string",
              description: "Parent page ID (optional, for child pages)",
            },
          },
          required: ["space_key", "title", "content"],
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    checkCredentials();

    const baseUrl = `https://${ATLASSIAN_HOST}/rest/api/3`;
    const headers = {
      Authorization: getAuthHeader(),
      Accept: "application/json",
      "Content-Type": "application/json",
    };

    switch (name) {
      // Jira Tools
      case "atlassian_search_jira_issues": {
        const jql = args?.jql as string;
        const maxResults = Math.min((args?.max_results as number) || 50, 100);

        // Build JQL query
        let query = jql;
        if (args?.project) {
          query = `project = ${args.project} AND ${query}`;
        }
        if (args?.assignee) {
          query = `assignee = "${args.assignee}" AND ${query}`;
        }
        if (args?.status) {
          query = `status = "${args.status}" AND ${query}`;
        }

        // Check if query is bounded (has project, date, or other restrictions)
        // If not, add a date restriction to make it bounded
        const isBounded =
          query.toLowerCase().includes('project') ||
          query.toLowerCase().includes('created') ||
          query.toLowerCase().includes('updated') ||
          query.toLowerCase().includes('assignee') ||
          query.toLowerCase().includes('reporter') ||
          query.toLowerCase().includes('status');

        if (!isBounded) {
          // Add a date restriction to make the query bounded
          query = `created >= -30d AND ${query}`;
        }

        // Use the new /search/jql endpoint
        const response = await axios.get(`${baseUrl}/search/jql`, {
          headers,
          params: {
            jql: query,
            maxResults,
          },
        });

        // The new API returns issue IDs, so we need to fetch full issue details
        const issueIds = response.data.issues?.map((issue: any) => issue.id) || [];

        // Fetch full issue details individually (bulk API has different format)
        const issues = [];
        for (const issueId of issueIds.slice(0, maxResults)) {
          try {
            const issueResponse = await axios.get(
              `${baseUrl}/issue/${issueId}`,
              {
                headers,
                params: {
                  fields: "summary,status,assignee,created,updated,description,project,key",
                },
              }
            );

            const issue = issueResponse.data;
            issues.push({
              key: issue.key,
              summary: issue.fields.summary,
              status: issue.fields.status?.name,
              assignee: issue.fields.assignee?.displayName || "Unassigned",
              project: issue.fields.project?.key,
              project_name: issue.fields.project?.name,
              created: issue.fields.created,
              updated: issue.fields.updated,
              url: `https://${ATLASSIAN_HOST}/browse/${issue.key}`,
            });
          } catch (err) {
            // Skip issues that fail to fetch
            console.error(`Failed to fetch issue ${issueId}:`, err);
          }
        }

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query: jql,
                  actual_query: query,
                  count: issues.length,
                  next_page_token: response.data.nextPageToken,
                  is_last: response.data.isLast,
                  issues: issues,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "atlassian_get_jira_issue": {
        const issueKey = args?.issue_key as string;

        const response = await axios.get(`${baseUrl}/issue/${issueKey}`, {
          headers,
          params: {
            fields: "summary,description,status,assignee,reporter,created,updated,priority,project",
          },
        });

        const issue = response.data;

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  key: issue.key,
                  summary: issue.fields.summary,
                  description: issue.fields.description,
                  status: issue.fields.status?.name,
                  assignee: issue.fields.assignee?.displayName,
                  reporter: issue.fields.reporter?.displayName,
                  priority: issue.fields.priority?.name,
                  project: issue.fields.project?.name,
                  created: issue.fields.created,
                  updated: issue.fields.updated,
                  url: `https://${ATLASSIAN_HOST}/browse/${issue.key}`,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "atlassian_create_jira_issue": {
        const projectKey = args?.project_key as string;
        const summary = args?.summary as string;
        const description = (args?.description as string) || "";
        const issueType = (args?.issue_type as string) || "Task";
        const assignee = args?.assignee as string | undefined;
        const priority = args?.priority as string | undefined;

        // Get project details to find issue type ID
        const projectResponse = await axios.get(`${baseUrl}/project/${projectKey}`, { headers });
        const issueTypes = projectResponse.data.issueTypes;
        const type = issueTypes.find((t: any) => t.name === issueType) || issueTypes[0];

        const issueData: any = {
          fields: {
            project: { key: projectKey },
            summary,
            description: {
              type: "doc",
              version: 1,
              content: [
                {
                  type: "paragraph",
                  content: [
                    {
                      type: "text",
                      text: description,
                    },
                  ],
                },
              ],
            },
            issuetype: { id: type.id },
          },
        };

        if (assignee) {
          issueData.fields.assignee = { accountId: assignee };
        }

        if (priority) {
          // Get priority ID
          const prioritiesResponse = await axios.get(`${baseUrl}/priority`, { headers });
          const priorityObj = prioritiesResponse.data.find((p: any) => p.name === priority);
          if (priorityObj) {
            issueData.fields.priority = { id: priorityObj.id };
          }
        }

        const response = await axios.post(`${baseUrl}/issue`, issueData, { headers });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  issue_key: response.data.key,
                  issue_id: response.data.id,
                  url: `https://${ATLASSIAN_HOST}/browse/${response.data.key}`,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "atlassian_update_jira_issue": {
        const issueKey = args?.issue_key as string;
        const updateData: any = { fields: {} };

        if (args?.summary) updateData.fields.summary = args.summary;
        if (args?.description) {
          updateData.fields.description = {
            type: "doc",
            version: 1,
            content: [
              {
                type: "paragraph",
                content: [{ type: "text", text: args.description }],
              },
            ],
          };
        }
        if (args?.assignee) updateData.fields.assignee = { accountId: args.assignee };
        if (args?.status) {
          // Get available transitions
          const transitionsResponse = await axios.get(
            `${baseUrl}/issue/${issueKey}/transitions`,
            { headers }
          );
          const transition = transitionsResponse.data.transitions.find(
            (t: any) => t.to.name === args.status
          );
          if (transition) {
            // Use transition API for status change
            await axios.post(
              `${baseUrl}/issue/${issueKey}/transitions`,
              { transition: { id: transition.id } },
              { headers }
            );
          }
        }

        const response = await axios.put(`${baseUrl}/issue/${issueKey}`, updateData, { headers });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  issue_key: issueKey,
                  message: "Issue updated successfully",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      // Confluence Tools
      case "atlassian_search_confluence": {
        const query = args?.query as string;
        const spaceKey = args?.space_key as string | undefined;
        const limit = Math.min((args?.limit as number) || 25, 100);

        const cql = spaceKey ? `space = ${spaceKey} AND ${query}` : query;

        const response = await axios.get(
          `https://${ATLASSIAN_HOST}/wiki/rest/api/content/search`,
          {
            headers,
            params: {
              cql,
              limit,
            },
          }
        );

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  total: response.data.size,
                  count: response.data.results?.length || 0,
                  pages: response.data.results?.map((page: any) => ({
                    id: page.id,
                    title: page.title,
                    space: page.space?.name,
                    url: `https://${ATLASSIAN_HOST}/wiki${page._links.webui}`,
                    type: page.type,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "atlassian_get_confluence_page": {
        const pageId = args?.page_id as string;
        const exportFormat = (args?.export_format as string) || "storage";

        const response = await axios.get(
          `https://${ATLASSIAN_HOST}/wiki/rest/api/content/${pageId}`,
          {
            headers,
            params: {
              expand: `body.${exportFormat},version,space`,
            },
          }
        );

        const page = response.data;

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  id: page.id,
                  title: page.title,
                  space: page.space?.name,
                  version: page.version?.number,
                  body: page.body?.[exportFormat]?.value || "",
                  url: `https://${ATLASSIAN_HOST}/wiki${page._links.webui}`,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "atlassian_create_confluence_page": {
        const spaceKey = args?.space_key as string;
        const title = args?.title as string;
        const content = args?.content as string;
        const parentId = args?.parent_id as string | undefined;

        const pageData: any = {
          type: "page",
          title,
          space: { key: spaceKey },
          body: {
            storage: {
              value: content,
              representation: "storage",
            },
          },
        };

        if (parentId) {
          pageData.ancestors = [{ id: parentId }];
        }

        const response = await axios.post(
          `https://${ATLASSIAN_HOST}/wiki/rest/api/content`,
          pageData,
          { headers }
        );

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  page_id: response.data.id,
                  title: response.data.title,
                  url: `https://${ATLASSIAN_HOST}/wiki${response.data._links.webui}`,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error: any) {
    let errorMessage = error instanceof Error ? error.message : String(error);
    let statusCode: number | undefined;
    let responseData: any = null;

    // Extract detailed error information from axios errors
    if (error?.response) {
      statusCode = error.response.status;
      responseData = error.response.data;
      errorMessage = `Request failed with status code ${statusCode}`;
      if (responseData?.errorMessage) {
        errorMessage += `: ${responseData.errorMessage}`;
      } else if (responseData?.message) {
        errorMessage += `: ${responseData.message}`;
      } else if (typeof responseData === 'string') {
        errorMessage += `: ${responseData}`;
      }
    } else if (error?.request) {
      errorMessage = "No response received from Atlassian API. Check network connectivity and VPN.";
    }

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(
            {
              error: errorMessage,
              tool: name,
              ...(statusCode && { status_code: statusCode }),
              ...(responseData && { api_response: responseData }),
              ...(errorMessage.includes("not configured") && {
                help: "Set ATLASSIAN_HOST, ATLASSIAN_EMAIL, and ATLASSIAN_API_TOKEN environment variables",
              }),
              ...((statusCode === 503 || errorMessage.includes("temporarily unavailable")) && {
                troubleshooting: [
                  "The Atlassian instance may be temporarily unavailable",
                  "Check if VPN connection is required",
                  "Verify the instance is accessible in your browser: https://candescentco.atlassian.net",
                  "Wait a few minutes and try again",
                ],
              }),
            },
            null,
            2
          ),
        },
      ],
      isError: true,
    };
  }
});

// Error handling
server.onerror = (error) => {
  console.error("[Atlassian MCP Error]", error);
};

process.on("SIGINT", async () => {
  await server.close();
  process.exit(0);
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Atlassian MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Failed to start server:", error);
  process.exit(1);
});
