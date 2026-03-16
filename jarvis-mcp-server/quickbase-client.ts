/**
 * QuickBase API Client
 * Provides QuickBase API v1 functionality for JARVIS MCP Server
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import axios from "axios";

// QuickBase API configuration from environment
const QUICKBASE_REALM = process.env.QUICKBASE_REALM || "candescent";
const QUICKBASE_USER_TOKEN = process.env.QUICKBASE_USER_TOKEN || "";
const QUICKBASE_APP_TOKEN = process.env.QUICKBASE_APP_TOKEN || "";

/**
 * QuickBase API Client
 */
export class QuickBaseClient {
  private realm: string;
  private userToken: string;
  private appToken: string;
  private baseUrl: string;

  constructor(realm?: string, userToken?: string, appToken?: string) {
    this.realm = realm || QUICKBASE_REALM;
    this.userToken = userToken || QUICKBASE_USER_TOKEN;
    this.appToken = appToken || QUICKBASE_APP_TOKEN;
    // QuickBase REST API v1 uses api.quickbase.com, not {realm}.quickbase.com
    this.baseUrl = `https://api.quickbase.com/v1`;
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
        from: tableId, // QuickBase API requires just table ID, not appId.tableId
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
   * Note: Uses queryRecords as workaround since direct GET endpoint has format issues
   */
  async getRecord(appId: string, tableId: string, recordId: string): Promise<any> {
    try {
      // Use queryRecords as workaround - field 3 is typically the record ID field
      // Query for the specific record ID
      const query = `{3.EX.${recordId}}`;
      const queryResult = await this.queryRecords(appId, tableId, query);

      if (!queryResult.success) {
        return queryResult;
      }

      // Extract the first record from query results
      const records = queryResult.records || [];
      if (records.length === 0) {
        return {
          success: false,
          error: "Record not found",
          details: { recordId, message: "No record found with the specified ID" },
        };
      }

      return {
        success: true,
        data: records[0],
        record: records[0],
        metadata: {
          recordId,
          totalFound: records.length,
        },
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to retrieve record",
        details: error,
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

// Export singleton instance
export const quickBaseClient = new QuickBaseClient();
