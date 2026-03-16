/**
 * Atlassian API Client
 * Provides direct Jira and Confluence API access for JARVIS MCP Server
 *
 * Similar to QuickBaseClient - works independently without MCP server
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import axios from "axios";
import * as fs from "fs";
import * as path from "path";
import { readFileSync } from "fs";

// Atlassian API configuration from environment
const ATLASSIAN_HOST = process.env.ATLASSIAN_HOST || "";
const ATLASSIAN_EMAIL = process.env.ATLASSIAN_EMAIL || "";
const ATLASSIAN_API_TOKEN = process.env.ATLASSIAN_API_TOKEN || "";

/**
 * Atlassian API Client
 */
export class AtlassianClient {
  private host: string;
  private email: string;
  private apiToken: string;
  private baseUrl: string;
  private confluenceBaseUrl: string;

  constructor(host?: string, email?: string, apiToken?: string) {
    this.host = host || ATLASSIAN_HOST;
    this.email = email || ATLASSIAN_EMAIL;
    this.apiToken = apiToken || ATLASSIAN_API_TOKEN;
    this.baseUrl = `https://${this.host}/rest/api/3`;
    this.confluenceBaseUrl = `https://${this.host}/wiki/rest/api`;
  }

  /**
   * Check if credentials are configured
   */
  private checkCredentials(): void {
    if (!this.host || !this.email || !this.apiToken) {
      throw new Error(
        "Atlassian credentials not configured. Set ATLASSIAN_HOST, ATLASSIAN_EMAIL, and ATLASSIAN_API_TOKEN environment variables."
      );
    }
  }

  /**
   * Get authentication header
   */
  private getAuthHeader(): string {
    const credentials = Buffer.from(`${this.email}:${this.apiToken}`).toString("base64");
    return `Basic ${credentials}`;
  }

  /**
   * Get common headers
   */
  private getHeaders(): Record<string, string> {
    return {
      Authorization: this.getAuthHeader(),
      Accept: "application/json",
      "Content-Type": "application/json",
    };
  }

  /**
   * Search Jira issues using JQL
   */
  async searchJiraIssues(
    jql: string,
    options?: {
      project?: string;
      assignee?: string;
      status?: string;
      maxResults?: number;
    }
  ): Promise<any> {
    this.checkCredentials();

    let query = jql;
    if (options?.project) {
      query = `project = ${options.project} AND ${query}`;
    }
    if (options?.assignee) {
      query = `assignee = "${options.assignee}" AND ${query}`;
    }
    if (options?.status) {
      query = `status = "${options.status}" AND ${query}`;
    }

    // Ensure query is bounded
    const isBounded =
      query.toLowerCase().includes("project") ||
      query.toLowerCase().includes("created") ||
      query.toLowerCase().includes("updated") ||
      query.toLowerCase().includes("assignee") ||
      query.toLowerCase().includes("reporter") ||
      query.toLowerCase().includes("status");

    if (!isBounded) {
      query = `created >= -30d AND ${query}`;
    }

    const maxResults = Math.min(options?.maxResults || 50, 100);

    try {
      const response = await axios.get(`${this.baseUrl}/search/jql`, {
        headers: this.getHeaders(),
        params: {
          jql: query,
          maxResults,
        },
      });

      const issueIds = response.data.issues?.map((issue: any) => issue.id) || [];
      const issues = [];

      // Fetch full issue details
      for (const issueId of issueIds.slice(0, maxResults)) {
        try {
          const issueResponse = await axios.get(`${this.baseUrl}/issue/${issueId}`, {
            headers: this.getHeaders(),
          });
          issues.push(issueResponse.data);
        } catch (error) {
          // Skip individual issues that fail
          continue;
        }
      }

      return {
        success: true,
        total: response.data.total || issues.length,
        count: issues.length,
        issues: issues.map((issue: any) => ({
          key: issue.key,
          summary: issue.fields?.summary,
          description: issue.fields?.description,
          status: issue.fields?.status?.name,
          assignee: issue.fields?.assignee?.emailAddress,
          reporter: issue.fields?.reporter?.emailAddress,
          created: issue.fields?.created,
          updated: issue.fields?.updated,
          url: `https://${this.host}/browse/${issue.key}`,
        })),
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to search Jira issues",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Get a specific Jira issue
   */
  async getJiraIssue(issueKey: string): Promise<any> {
    this.checkCredentials();

    try {
      const response = await axios.get(`${this.baseUrl}/issue/${issueKey}`, {
        headers: this.getHeaders(),
      });

      return {
        success: true,
        issue: {
          key: response.data.key,
          summary: response.data.fields?.summary,
          description: response.data.fields?.description,
          status: response.data.fields?.status?.name,
          assignee: response.data.fields?.assignee?.emailAddress,
          reporter: response.data.fields?.reporter?.emailAddress,
          created: response.data.fields?.created,
          updated: response.data.fields?.updated,
          url: `https://${this.host}/browse/${response.data.key}`,
        },
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to get Jira issue",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Create a Jira issue
   */
  async createJiraIssue(
    projectKey: string,
    summary: string,
    options?: {
      description?: string;
      issueType?: string;
      assignee?: string;
      priority?: string;
      labels?: string[];
    }
  ): Promise<any> {
    this.checkCredentials();

    const issueData: any = {
      fields: {
        project: { key: projectKey },
        summary,
        issuetype: { name: options?.issueType || "Task" },
      },
    };

    if (options?.description) {
      issueData.fields.description = {
        type: "doc",
        version: 1,
        content: [
          {
            type: "paragraph",
            content: [{ type: "text", text: options.description }],
          },
        ],
      };
    }

    if (options?.assignee) {
      issueData.fields.assignee = { emailAddress: options.assignee };
    }

    if (options?.priority) {
      issueData.fields.priority = { name: options.priority };
    }

    if (options?.labels && options.labels.length > 0) {
      issueData.fields.labels = options.labels;
    }

    try {
      const response = await axios.post(`${this.baseUrl}/issue`, issueData, {
        headers: this.getHeaders(),
      });

      return {
        success: true,
        issue_key: response.data.key,
        issue_id: response.data.id,
        url: `https://${this.host}/browse/${response.data.key}`,
        message: "Issue created successfully",
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to create Jira issue",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Update a Jira issue
   */
  async updateJiraIssue(
    issueKey: string,
    updates: {
      summary?: string;
      description?: string;
      status?: string;
      assignee?: string;
      priority?: string;
      labels?: string[];
    }
  ): Promise<any> {
    this.checkCredentials();

    const updateData: any = {
      fields: {},
    };

    if (updates.summary) updateData.fields.summary = updates.summary;
    if (updates.description) {
      updateData.fields.description = {
        type: "doc",
        version: 1,
        content: [
          {
            type: "paragraph",
            content: [{ type: "text", text: updates.description }],
          },
        ],
      };
    }
    if (updates.assignee) {
      updateData.fields.assignee = { emailAddress: updates.assignee };
    }
    if (updates.priority) {
      updateData.fields.priority = { name: updates.priority };
    }
    if (updates.labels) {
      updateData.fields.labels = updates.labels;
    }

    // Handle status transition separately if needed
    if (updates.status) {
      // First get available transitions
      try {
        const transitionsResponse = await axios.get(
          `${this.baseUrl}/issue/${issueKey}/transitions`,
          { headers: this.getHeaders() }
        );
        const transition = transitionsResponse.data.transitions.find(
          (t: any) => t.to.name === updates.status
        );
        if (transition) {
          await axios.post(
            `${this.baseUrl}/issue/${issueKey}/transitions`,
            { transition: { id: transition.id } },
            { headers: this.getHeaders() }
          );
        }
      } catch (error) {
        // Status transition failed, continue with other updates
      }
    }

    try {
      if (Object.keys(updateData.fields).length > 0) {
        await axios.put(`${this.baseUrl}/issue/${issueKey}`, updateData, {
          headers: this.getHeaders(),
        });
      }

      return {
        success: true,
        issue_key: issueKey,
        message: "Issue updated successfully",
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to update Jira issue",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Search Confluence pages
   */
  async searchConfluencePages(
    query: string,
    options?: {
      spaceKey?: string;
      limit?: number;
    }
  ): Promise<any> {
    this.checkCredentials();

    const cql = options?.spaceKey ? `space = ${options.spaceKey} AND ${query}` : query;
    const limit = Math.min(options?.limit || 25, 100);

    try {
      const response = await axios.get(`${this.confluenceBaseUrl}/content/search`, {
        headers: this.getHeaders(),
        params: {
          cql,
          limit,
        },
      });

      return {
        success: true,
        query,
        total: response.data.size,
        count: response.data.results?.length || 0,
        pages: response.data.results?.map((page: any) => ({
          id: page.id,
          title: page.title,
          space: page.space?.name,
          url: `https://${this.host}/wiki${page._links.webui}`,
          type: page.type,
        })),
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to search Confluence pages",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Get Confluence page content
   */
  async getConfluencePage(
    pageId: string,
    exportFormat: "wiki" | "storage" | "view" = "storage"
  ): Promise<any> {
    this.checkCredentials();

    try {
      const response = await axios.get(
        `${this.confluenceBaseUrl}/content/${pageId}?expand=body.${exportFormat}`,
        {
          headers: this.getHeaders(),
        }
      );

      return {
        success: true,
        page: {
          id: response.data.id,
          title: response.data.title,
          space: response.data.space?.name,
          content: response.data.body?.[exportFormat]?.value || "",
          url: `https://${this.host}/wiki${response.data._links.webui}`,
        },
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to get Confluence page",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Create Confluence page
   */
  async createConfluencePage(
    spaceKey: string,
    title: string,
    content: string,
    parentId?: string
  ): Promise<any> {
    this.checkCredentials();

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

    try {
      const response = await axios.post(
        `${this.confluenceBaseUrl}/content`,
        pageData,
        {
          headers: this.getHeaders(),
        }
      );

      return {
        success: true,
        page_id: response.data.id,
        title: response.data.title,
        url: `https://${this.host}/wiki${response.data._links.webui}`,
        message: "Page created successfully",
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to create Confluence page",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Update Confluence page
   */
  async updateConfluencePage(
    pageId: string,
    title: string,
    content: string,
    contentFormat: "wiki" | "storage" = "wiki"
  ): Promise<any> {
    this.checkCredentials();

    // First get current page to get version number
    const getResponse = await axios.get(
      `${this.confluenceBaseUrl}/content/${pageId}?expand=version`,
      {
        headers: this.getHeaders(),
      }
    );

    const currentVersion = getResponse.data.version.number;
    let contentStorage = content;

    // Convert wiki markup to storage format if needed
    if (contentFormat === "wiki") {
      try {
        const convertResponse = await axios.post(
          `https://${this.host}/wiki/rest/api/contentbody/convert/storage`,
          {
            value: content,
            representation: "wiki",
          },
          { headers: this.getHeaders() }
        );
        contentStorage = convertResponse.data.value;
      } catch (convertError: any) {
        // If conversion fails, use content as-is (Confluence may auto-convert)
        console.error("Wiki to storage conversion failed, using as-is:", convertError?.message);
      }
    }

    const pageData: any = {
      version: { number: currentVersion + 1 },
      type: "page",
      title,
      body: {
        storage: {
          value: contentStorage,
          representation: "storage",
        },
      },
    };

    try {
      const response = await axios.put(
        `${this.confluenceBaseUrl}/content/${pageId}`,
        pageData,
        {
          headers: this.getHeaders(),
        }
      );

      return {
        success: true,
        page_id: response.data.id,
        title: response.data.title,
        version: response.data.version.number,
        url: `https://${this.host}/wiki${response.data._links.webui}`,
        message: "Page updated successfully",
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to update Confluence page",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Attach file to Confluence page
   */
  async attachFileToConfluencePage(
    pageId: string,
    filePath: string,
    comment?: string
  ): Promise<any> {
    this.checkCredentials();

    // Read file
    const fileBuffer = readFileSync(filePath);
    const fileName = path.basename(filePath);

    // Create FormData for multipart upload
    // form-data is available through axios dependency
    const FormData = (await import("form-data")).default;
    const formData = new FormData();
    formData.append("file", fileBuffer, fileName);
    if (comment) {
      formData.append("comment", comment);
    }

    try {
      const response = await axios.post(
        `https://${this.host}/wiki/rest/api/content/${pageId}/child/attachment`,
        formData,
        {
          headers: {
            ...this.getHeaders(),
            ...formData.getHeaders(),
            "X-Atlassian-Token": "no-check",
          },
        }
      );

      return {
        success: true,
        attachment_id: response.data.results?.[0]?.id,
        filename: fileName,
        page_id: pageId,
        url: `https://${this.host}/wiki${response.data.results?.[0]?._links?.download || ""}`,
        message: "File attached successfully",
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to attach file to Confluence page",
        details: error.response?.data || error,
      };
    }
  }

  /**
   * Add comment to Confluence page
   * Uses Confluence REST API v2 for footer comments
   */
  async addConfluenceComment(
    pageId: string,
    commentBody: string,
    parentCommentId?: string
  ): Promise<any> {
    this.checkCredentials();

    // Convert markdown/plain text to Confluence storage format (HTML-like)
    // Simple conversion: wrap in <p> tags if not already HTML
    let htmlBody = commentBody;
    if (!commentBody.trim().startsWith("<")) {
      // Convert markdown-style line breaks to HTML
      htmlBody = commentBody
        .split("\n\n")
        .map((para) => `<p>${para.replace(/\n/g, "<br/>")}</p>`)
        .join("");
    }

    const commentData: any = {
      pageId,
      body: {
        representation: "storage",
        value: htmlBody,
      },
    };

    if (parentCommentId) {
      commentData.parentCommentId = parentCommentId;
    }

    try {
      // Use Confluence REST API v2 for footer comments
      const response = await axios.post(
        `https://${this.host}/wiki/api/v2/footer-comments`,
        commentData,
        {
          headers: this.getHeaders(),
        }
      );

      return {
        success: true,
        comment_id: response.data.id,
        page_id: pageId,
        url: `https://${this.host}/wiki${response.data._links?.webui || ""}`,
        message: "Comment added successfully",
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message || "Failed to add Confluence comment",
        details: error.response?.data || error,
      };
    }
  }
}

// Export singleton instance
export const atlassianClient = new AtlassianClient();
