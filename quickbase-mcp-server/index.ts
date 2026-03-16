#!/usr/bin/env node
/**
 * QuickBase MCP Server
 *
 * Provides QuickBase capabilities as MCP tools:
 * - Query QuickBase tables and records
 * - Navigate QuickBase applications
 * - Update QuickBase records
 * - Respond to QuickBase data
 *
 * @package QuickBase_MCP
 * @version 1.0.0
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import axios from "axios";
import * as cheerio from "cheerio";

// QuickBase API configuration
const QUICKBASE_REALM = process.env.QUICKBASE_REALM || "candescent";
const QUICKBASE_USER_TOKEN = process.env.QUICKBASE_USER_TOKEN || "";
const QUICKBASE_APP_TOKEN = process.env.QUICKBASE_APP_TOKEN || "";

// Initialize MCP Server
const server = new Server(
  {
    name: "quickbase_mcp",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

/**
 * QuickBase API Client
 */
class QuickBaseClient {
  private realm: string;
  private userToken: string;
  private appToken: string;
  private baseUrl: string;

  constructor(realm: string, userToken: string, appToken: string) {
    this.realm = realm;
    this.userToken = userToken;
    this.appToken = appToken;
    this.baseUrl = `https://${realm}.quickbase.com/v1`;
  }

  /**
   * Get authentication headers
   */
  private getHeaders(): Record<string, string> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      "QB-Realm-Hostname": `${this.realm}.quickbase.com`,
    };

    if (this.userToken) {
      headers["Authorization"] = `QB-USER-TOKEN ${this.userToken}`;
    }

    if (this.appToken) {
      headers["QB-App-Token"] = this.appToken;
    }

    return headers;
  }

  /**
   * Query records from a QuickBase table
   */
  async queryRecords(appId: string, tableId: string, query?: string): Promise<any> {
    try {
      const url = `${this.baseUrl}/records/query`;
      const payload = {
        from: `${appId}.${tableId}`,
        where: query || "",
        select: [],
      };

      const response = await axios.post(url, payload, {
        headers: this.getHeaders(),
      });

      return {
        success: true,
        data: response.data,
        records: response.data.data || [],
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.message || error.message,
        details: error.response?.data,
      };
    }
  }

  /**
   * Get a specific record by ID
   */
  async getRecord(appId: string, tableId: string, recordId: string): Promise<any> {
    try {
      const url = `${this.baseUrl}/records/${recordId}`;
      const params = {
        tableId: `${appId}.${tableId}`,
      };

      const response = await axios.get(url, {
        headers: this.getHeaders(),
        params,
      });

      return {
        success: true,
        data: response.data,
        record: response.data.data || {},
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.message || error.message,
        details: error.response?.data,
      };
    }
  }

  /**
   * Create a new record
   */
  async createRecord(appId: string, tableId: string, fields: Record<string, any>): Promise<any> {
    try {
      const url = `${this.baseUrl}/records`;
      const payload = {
        to: `${appId}.${tableId}`,
        data: [fields],
      };

      const response = await axios.post(url, payload, {
        headers: this.getHeaders(),
      });

      return {
        success: true,
        data: response.data,
        recordId: response.data.data?.[0]?.id,
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.message || error.message,
        details: error.response?.data,
      };
    }
  }

  /**
   * Update a record
   */
  async updateRecord(
    appId: string,
    tableId: string,
    recordId: string,
    fields: Record<string, any>
  ): Promise<any> {
    try {
      const url = `${this.baseUrl}/records`;
      const payload = {
        to: `${appId}.${tableId}`,
        data: [
          {
            id: recordId,
            ...fields,
          },
        ],
      };

      const response = await axios.post(url, payload, {
        headers: this.getHeaders(),
      });

      return {
        success: true,
        data: response.data,
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.message || error.message,
        details: error.response?.data,
      };
    }
  }

  /**
   * Get table schema/metadata
   */
  async getTableSchema(appId: string, tableId: string): Promise<any> {
    try {
      const url = `${this.baseUrl}/tables/${tableId}`;
      const params = {
        appId,
      };

      const response = await axios.get(url, {
        headers: this.getHeaders(),
        params,
      });

      return {
        success: true,
        data: response.data,
        schema: response.data,
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.response?.data?.message || error.message,
        details: error.response?.data,
      };
    }
  }

  /**
   * Parse QuickBase URL to extract app/table IDs
   */
  static parseUrl(url: string): { appId?: string; tableId?: string; recordId?: string } {
    try {
      const urlObj = new URL(url);
      const pathParts = urlObj.pathname.split("/").filter(Boolean);

      const result: { appId?: string; tableId?: string; recordId?: string } = {};

      // Pattern: /nav/app/{appId}/table/{tableId}/...
      const appIndex = pathParts.indexOf("app");
      const tableIndex = pathParts.indexOf("table");

      if (appIndex !== -1 && appIndex + 1 < pathParts.length) {
        result.appId = pathParts[appIndex + 1];
      }

      if (tableIndex !== -1 && tableIndex + 1 < pathParts.length) {
        result.tableId = pathParts[tableIndex + 1];
      }

      // Check for record ID in query params
      const rid = urlObj.searchParams.get("rid");
      if (rid) {
        result.recordId = rid;
      }

      return result;
    } catch (error) {
      return {};
    }
  }
}

// Initialize QuickBase client
const qbClient = new QuickBaseClient(QUICKBASE_REALM, QUICKBASE_USER_TOKEN, QUICKBASE_APP_TOKEN);

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "quickbase_query_records",
        description:
          "Query records from a QuickBase table. Supports QuickBase query syntax. Returns matching records with field values.",
        inputSchema: {
          type: "object",
          properties: {
            app_id: {
              type: "string",
              description: "QuickBase application ID (e.g., 'bfd7gf8wa')",
            },
            table_id: {
              type: "string",
              description: "QuickBase table ID (e.g., 'bfd7g2jar')",
            },
            query: {
              type: "string",
              description: "QuickBase query string (e.g., '{3.EX.123}' for field 3 equals 123)",
            },
            url: {
              type: "string",
              description: "QuickBase URL (will extract app_id and table_id from URL)",
            },
          },
          required: [],
        },
      },
      {
        name: "quickbase_get_record",
        description:
          "Get a specific record by ID from a QuickBase table. Returns all field values for the record.",
        inputSchema: {
          type: "object",
          properties: {
            app_id: {
              type: "string",
              description: "QuickBase application ID",
            },
            table_id: {
              type: "string",
              description: "QuickBase table ID",
            },
            record_id: {
              type: "string",
              description: "Record ID to retrieve",
            },
            url: {
              type: "string",
              description: "QuickBase URL (will extract app_id, table_id, and record_id from URL)",
            },
          },
          required: [],
        },
      },
      {
        name: "quickbase_create_record",
        description:
          "Create a new record in a QuickBase table. Provide field values as a JSON object.",
        inputSchema: {
          type: "object",
          properties: {
            app_id: {
              type: "string",
              description: "QuickBase application ID",
            },
            table_id: {
              type: "string",
              description: "QuickBase table ID",
            },
            fields: {
              type: "object",
              description: "Field values as object (e.g., {'3': 'value', '6': 123})",
            },
            url: {
              type: "string",
              description: "QuickBase URL (will extract app_id and table_id from URL)",
            },
          },
          required: ["fields"],
        },
      },
      {
        name: "quickbase_update_record",
        description:
          "Update an existing record in a QuickBase table. Provide record ID and field values to update.",
        inputSchema: {
          type: "object",
          properties: {
            app_id: {
              type: "string",
              description: "QuickBase application ID",
            },
            table_id: {
              type: "string",
              description: "QuickBase table ID",
            },
            record_id: {
              type: "string",
              description: "Record ID to update",
            },
            fields: {
              type: "object",
              description: "Field values to update as object (e.g., {'3': 'new value'})",
            },
            url: {
              type: "string",
              description: "QuickBase URL (will extract app_id, table_id, and record_id from URL)",
            },
          },
          required: ["fields"],
        },
      },
      {
        name: "quickbase_get_table_schema",
        description:
          "Get table schema/metadata including field definitions, types, and properties.",
        inputSchema: {
          type: "object",
          properties: {
            app_id: {
              type: "string",
              description: "QuickBase application ID",
            },
            table_id: {
              type: "string",
              description: "QuickBase table ID",
            },
            url: {
              type: "string",
              description: "QuickBase URL (will extract app_id and table_id from URL)",
            },
          },
          required: [],
        },
      },
      {
        name: "quickbase_parse_url",
        description:
          "Parse a QuickBase URL to extract application ID, table ID, and record ID. Useful for understanding QuickBase URL structure.",
        inputSchema: {
          type: "object",
          properties: {
            url: {
              type: "string",
              description: "QuickBase URL to parse",
              required: true,
            },
          },
          required: ["url"],
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "quickbase_parse_url": {
        const url = args?.url as string;
        if (!url) {
          throw new Error("url is required");
        }

        const parsed = QuickBaseClient.parseUrl(url);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  url,
                  parsed,
                  message: "QuickBase URL parsed successfully",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "quickbase_query_records": {
        let appId = args?.app_id as string;
        let tableId = args?.table_id as string;
        const query = args?.query as string;
        const url = args?.url as string;

        // Extract from URL if provided
        if (url) {
          const parsed = QuickBaseClient.parseUrl(url);
          appId = appId || parsed.appId;
          tableId = tableId || parsed.tableId;
        }

        if (!appId || !tableId) {
          throw new Error("app_id and table_id are required (or provide url)");
        }

        const result = await qbClient.queryRecords(appId, tableId, query);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "quickbase_get_record": {
        let appId = args?.app_id as string;
        let tableId = args?.table_id as string;
        let recordId = args?.record_id as string;
        const url = args?.url as string;

        // Extract from URL if provided
        if (url) {
          const parsed = QuickBaseClient.parseUrl(url);
          appId = appId || parsed.appId;
          tableId = tableId || parsed.tableId;
          recordId = recordId || parsed.recordId;
        }

        if (!appId || !tableId || !recordId) {
          throw new Error("app_id, table_id, and record_id are required (or provide url with rid parameter)");
        }

        const result = await qbClient.getRecord(appId, tableId, recordId);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "quickbase_create_record": {
        let appId = args?.app_id as string;
        let tableId = args?.table_id as string;
        const fields = args?.fields as Record<string, any>;
        const url = args?.url as string;

        if (!fields) {
          throw new Error("fields are required");
        }

        // Extract from URL if provided
        if (url) {
          const parsed = QuickBaseClient.parseUrl(url);
          appId = appId || parsed.appId;
          tableId = tableId || parsed.tableId;
        }

        if (!appId || !tableId) {
          throw new Error("app_id and table_id are required (or provide url)");
        }

        const result = await qbClient.createRecord(appId, tableId, fields);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "quickbase_update_record": {
        let appId = args?.app_id as string;
        let tableId = args?.table_id as string;
        let recordId = args?.record_id as string;
        const fields = args?.fields as Record<string, any>;
        const url = args?.url as string;

        if (!fields) {
          throw new Error("fields are required");
        }

        // Extract from URL if provided
        if (url) {
          const parsed = QuickBaseClient.parseUrl(url);
          appId = appId || parsed.appId;
          tableId = tableId || parsed.tableId;
          recordId = recordId || parsed.recordId;
        }

        if (!appId || !tableId || !recordId) {
          throw new Error("app_id, table_id, and record_id are required (or provide url with rid parameter)");
        }

        const result = await qbClient.updateRecord(appId, tableId, recordId, fields);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "quickbase_get_table_schema": {
        let appId = args?.app_id as string;
        let tableId = args?.table_id as string;
        const url = args?.url as string;

        // Extract from URL if provided
        if (url) {
          const parsed = QuickBaseClient.parseUrl(url);
          appId = appId || parsed.appId;
          tableId = tableId || parsed.tableId;
        }

        if (!appId || !tableId) {
          throw new Error("app_id and table_id are required (or provide url)");
        }

        const result = await qbClient.getTableSchema(appId, tableId);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : String(error);
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(
            {
              error: errorMessage,
              tool: name,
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
  console.error("[QuickBase MCP Error]", error);
};

process.on("SIGINT", async () => {
  await server.close();
  process.exit(0);
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("QuickBase MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Failed to start QuickBase MCP server:", error);
  process.exit(1);
});
