#!/usr/bin/env node
/**
 * Jarvis_MCP Server
 * Jolliffe's Autonomous Resource for Vigilant Information Security
 *
 * Provides JARVIS capabilities as MCP tools:
 * - Web search
 * - Documentation writing
 * - File operations
 * - Project management
 * - Time awareness
 * - Risk register management
 *
 * @package Jarvis_MCP
 * @version 1.1.0
 */

// IMPORTANT: Import polyfills FIRST to ensure Node.js 18.x compatibility
import "./polyfills.js";

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  ListResourcesRequestSchema,
  ReadResourceRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { z } from "zod";
import { exec } from "child_process";
import { promisify } from "util";
import * as fs from "fs/promises";
import * as path from "path";
import * as utils from "./utils.js";
import {
  NEW_TOOL_DEFINITIONS,
  handleCreateCompliantDocumentation,
  handleGenerateMermaidDiagram,
  handleConvertToWord,
  handleAnalyzeDocumentation,
  handleCreateAgent,
  handleListAvailableModels,
  handlePackageMCPServers,
  handleAccessCursorDashboard,
  handleBrowsePage,
  handleExtractConfluencePage,
  handleReviewCursorSettings,
  handleAccessChatHistory,
  handleCreateAgentContext,
  handleHandoffToAgent,
  handleClassifyProjects,
  handleClassifyNewProject,
  handleManageGitHubRepos,
  handleReceiveAgentDeliverable,
  handleTrackAgentStatus,
  handleQuickBaseParseUrl,
  handleQuickBaseQueryRecords,
  handleQuickBaseGetRecord,
  handleQuickBaseCreateRecord,
  handleQuickBaseUpdateRecord,
  handleQuickBaseGetTableSchema,
  handleSuggestQuery,
  handlePAIQueryAI,
  handlePAIManageContext,
  handlePAIManageAgent,
  handlePAIListHosts,
  handleFabricExecutePattern,
  handleFabricListPatterns,
  handleFabricValidatePattern,
} from "./enhanced-tools.js";
import {
  handleAnalyzeLocalSettings,
  handleRecommendSettings,
  handleExplainSetting,
} from "./tcrei-tools.js";

const execAsync = promisify(exec);

// JARVIS workspace root (defaults to parent directory)
const JARVIS_ROOT = utils.JARVIS_ROOT;

/**
 * Get current time using JARVIS time utility
 */
async function getCurrentTime(): Promise<any> {
  try {
    const timeScript = path.join(JARVIS_ROOT, "Automation", "get_current_time.py");
    const { stdout } = await execAsync(`python3 "${timeScript}" json`);
    return JSON.parse(stdout);
  } catch (error) {
    // Fallback to system time
    const now = new Date();
    return {
      iso_date: now.toISOString().split("T")[0],
      iso_datetime: now.toISOString(),
      readable_date: now.toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" }),
      readable_datetime: now.toLocaleString("en-US"),
      year: now.getFullYear(),
      month: now.getMonth() + 1,
      day: now.getDate(),
      timestamp: now.getTime() / 1000,
      timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    };
  }
}

/**
 * Read file with error handling
 */
async function readFileSafe(filePath: string): Promise<string> {
  try {
    const fullPath = path.isAbsolute(filePath) ? filePath : path.join(JARVIS_ROOT, filePath);
    return await fs.readFile(fullPath, "utf-8");
  } catch (error) {
    throw new Error(`Failed to read file ${filePath}: ${error instanceof Error ? error.message : String(error)}`);
  }
}

/**
 * Write file with error handling
 */
async function writeFileSafe(filePath: string, content: string): Promise<void> {
  try {
    const fullPath = path.isAbsolute(filePath) ? filePath : path.join(JARVIS_ROOT, filePath);
    const dir = path.dirname(fullPath);
    await fs.mkdir(dir, { recursive: true });
    await fs.writeFile(fullPath, content, "utf-8");
  } catch (error) {
    throw new Error(`Failed to write file ${filePath}: ${error instanceof Error ? error.message : String(error)}`);
  }
}

/**
 * Check if file is protected (JARVIS rules)
 */
function isProtectedFile(filePath: string): boolean {
  const protectedPatterns = [
    /\.cursorrules$/,
    /project-config\.yaml$/,
    /synchronizations\/.*\.yaml$/,
    /Integrations\/synchronization-engine\/.*/,
    /Automation\/.*\.py$/,
    /Shared-Outputs\/framework\/(multi-agent-prd|qa-validation-framework|jarvis-identity-update)\.md$/,
    /RiskRegister\/risk-register\.md$/,
  ];

  return protectedPatterns.some((pattern) => pattern.test(filePath));
}

// Initialize MCP Server
const server = new Server(
  {
    name: "Jarvis_MCP",
    version: "1.1.0",
  },
  {
    capabilities: {
      tools: {},
      resources: {},
    },
  }
);

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "jarvis_web_search",
        description:
          "Search the web for information. Returns search results with snippets and URLs. Use this for research, finding documentation, or gathering current information.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "The search query to execute",
            },
          },
          required: ["query"],
        },
      },
      {
        name: "jarvis_write_documentation",
        description:
          "Write or update documentation files. Creates markdown files with proper JARVIS formatting. Automatically includes current date from JARVIS time utility.",
        inputSchema: {
          type: "object",
          properties: {
            file_path: {
              type: "string",
              description: "Path to the documentation file (relative to JARVIS root or absolute)",
            },
            content: {
              type: "string",
              description: "The markdown content to write",
            },
            append: {
              type: "boolean",
              description: "If true, append to existing file. If false, overwrite (default: false)",
              default: false,
            },
          },
          required: ["file_path", "content"],
        },
      },
      {
        name: "jarvis_read_file",
        description: "Read a file from the JARVIS workspace. Returns file contents as text.",
        inputSchema: {
          type: "object",
          properties: {
            file_path: {
              type: "string",
              description: "Path to the file (relative to JARVIS root or absolute)",
            },
          },
          required: ["file_path"],
        },
      },
      {
        name: "jarvis_write_file",
        description:
          "Write or update any file in the JARVIS workspace. WARNING: Protected files require approval workflow.",
        inputSchema: {
          type: "object",
          properties: {
            file_path: {
              type: "string",
              description: "Path to the file (relative to JARVIS root or absolute)",
            },
            content: {
              type: "string",
              description: "The content to write",
            },
            append: {
              type: "boolean",
              description: "If true, append to existing file. If false, overwrite (default: false)",
              default: false,
            },
          },
          required: ["file_path", "content"],
        },
      },
      {
        name: "jarvis_get_current_time",
        description:
          "Get the current date and time using JARVIS time awareness utility. Returns ISO date, readable format, and timezone information.",
        inputSchema: {
          type: "object",
          properties: {},
        },
      },
      {
        name: "jarvis_list_directory",
        description: "List files and directories in a path. Useful for exploring the JARVIS workspace structure.",
        inputSchema: {
          type: "object",
          properties: {
            directory_path: {
              type: "string",
              description: "Path to directory (relative to JARVIS root or absolute). Defaults to JARVIS root.",
              default: ".",
            },
          },
        },
      },
      {
        name: "jarvis_create_project",
        description:
          "Create a new JARVIS project using the project template. Follows JARVIS project structure guidelines.",
        inputSchema: {
          type: "object",
          properties: {
            project_name: {
              type: "string",
              description: "Name of the project (will be created in Projects/<project_name>/)",
            },
            domain: {
              type: "string",
              description: "Project domain (e.g., 'security', 'data-governance', 'development', 'research')",
            },
            description: {
              type: "string",
              description: "Project description",
            },
          },
          required: ["project_name", "domain", "description"],
        },
      },
      {
        name: "jarvis_update_risk_register",
        description:
          "Update the JARVIS risk register with a new risk entry. Automatically includes current date and follows JARVIS risk format.",
        inputSchema: {
          type: "object",
          properties: {
            risk_description: {
              type: "string",
              description: "Description of the risk",
            },
            severity: {
              type: "string",
              description: "Risk severity (CRITICAL, HIGH, MEDIUM, LOW)",
              enum: ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            },
            category: {
              type: "string",
              description: "Risk category (e.g., 'Security', 'Compliance', 'Technical', 'Operational')",
            },
            mitigation: {
              type: "string",
              description: "Mitigation strategy or actions",
            },
          },
          required: ["risk_description", "severity", "category"],
        },
      },
      {
        name: "jarvis_search_cursor_docs",
        description:
          "Search Cursor documentation using Cursor's MCP server. Returns relevant documentation pages and content.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query for Cursor documentation",
            },
            max_results: {
              type: "number",
              description: "Maximum number of results to return (default: 10)",
              default: 10,
            },
          },
          required: ["query"],
        },
      },
      {
        name: "jarvis_get_cursor_settings",
        description:
          "Get current Cursor settings and configuration using Cursor's MCP server. Returns settings as JSON.",
        inputSchema: {
          type: "object",
          properties: {},
        },
      },
      // Enhanced tools from enhanced-tools.ts
      ...NEW_TOOL_DEFINITIONS,
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "jarvis_web_search": {
        const query = args?.query as string;
        if (!query) {
          throw new Error("Search query is required");
        }

        // Note: In a real implementation, this would call a web search API
        // For now, we return a structured response indicating the search was requested
        // The actual web search should be handled by the MCP client or a web search service
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  message:
                    "Web search requested. In production, this would execute a web search and return results. The MCP client should handle web_search tool calls directly.",
                  note: "To enable web search, configure a web search API or use the web_search tool available in the Cursor environment.",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_write_documentation": {
        const filePath = args?.file_path as string;
        let content = args?.content as string;
        const append = (args?.append as boolean) || false;

        if (!filePath || !content) {
          throw new Error("file_path and content are required");
        }

        // Check if protected
        if (isProtectedFile(filePath)) {
          throw new Error(
            `File ${filePath} is protected. Changes require approval workflow. See JARVIS .cursorrules for details.`
          );
        }

        // Get current time and add to documentation header if not present
        const timeInfo = await getCurrentTime();
        if (!content.includes("**Date:**") && !content.includes("**Created:**")) {
          const header = `**Date:** ${timeInfo.iso_date}\n**Created:** ${timeInfo.readable_datetime}\n\n---\n\n`;
          content = header + content;
        }

        if (append) {
          const existing = await readFileSafe(filePath).catch(() => "");
          content = existing + "\n\n" + content;
        }

        await writeFileSafe(filePath, content);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  file_path: filePath,
                  message: append ? "Content appended to file" : "Documentation file created/updated",
                  date_added: timeInfo.iso_date,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_read_file": {
        const filePath = args?.file_path as string;
        if (!filePath) {
          throw new Error("file_path is required");
        }

        const content = await readFileSafe(filePath);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  file_path: filePath,
                  content,
                  length: content.length,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_write_file": {
        const filePath = args?.file_path as string;
        const content = args?.content as string;
        const append = (args?.append as boolean) || false;

        if (!filePath || content === undefined) {
          throw new Error("file_path and content are required");
        }

        // Check if protected
        if (isProtectedFile(filePath)) {
          throw new Error(
            `File ${filePath} is protected. Changes require approval workflow. See JARVIS .cursorrules for details.`
          );
        }

        if (append) {
          const existing = await readFileSafe(filePath).catch(() => "");
          const newContent = existing + (existing ? "\n" : "") + content;
          await writeFileSafe(filePath, newContent);
        } else {
          await writeFileSafe(filePath, content);
        }

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  file_path: filePath,
                  message: append ? "Content appended to file" : "File created/updated",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_get_current_time": {
        const timeInfo = await getCurrentTime();

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(timeInfo, null, 2),
            },
          ],
        };
      }

      case "jarvis_list_directory": {
        const dirPath = (args?.directory_path as string) || ".";
        const fullPath = path.isAbsolute(dirPath) ? dirPath : path.join(JARVIS_ROOT, dirPath);

        try {
          const entries = await fs.readdir(fullPath, { withFileTypes: true });
          const items = await Promise.all(
            entries.map(async (entry) => {
              const entryPath = path.join(fullPath, entry.name);
              const stats = await fs.stat(entryPath);
              return {
                name: entry.name,
                type: entry.isDirectory() ? "directory" : "file",
                size: stats.size,
                modified: stats.mtime.toISOString(),
              };
            })
          );

          return {
            content: [
              {
                type: "text",
                text: JSON.stringify(
                  {
                    directory: dirPath,
                    items,
                    total: items.length,
                  },
                  null,
                  2
                ),
              },
            ],
          };
        } catch (error) {
          throw new Error(`Failed to list directory ${dirPath}: ${error instanceof Error ? error.message : String(error)}`);
        }
      }

      case "jarvis_create_project": {
        const projectName = args?.project_name as string;
        const domain = args?.domain as string;
        const description = args?.description as string;

        if (!projectName || !domain || !description) {
          throw new Error("project_name, domain, and description are required");
        }

        const projectDir = path.join(JARVIS_ROOT, "Projects", projectName);
        const templatePath = path.join(JARVIS_ROOT, "Integrations", "project-template.yaml");

        // Read template
        let templateContent = "";
        try {
          templateContent = await readFileSafe(templatePath);
        } catch (error) {
          templateContent = `# ${projectName} Project Configuration
project:
  name: "${projectName}"
  domain: "${domain}"
  description: "${description}"
  owner: "Augustine Jolliffe"
  organization: "Candescent Financial Services"
  created: "${(await getCurrentTime()).iso_date}"
  status: "planning"
  priority: "P2"
`;
        }

        // Create project directory
        await fs.mkdir(projectDir, { recursive: true });

        // Write project config
        const configPath = path.join(projectDir, "project-config.yaml");
        await writeFileSafe(configPath, templateContent);

        // Create standard directories
        await fs.mkdir(path.join(projectDir, "agents"), { recursive: true });
        await fs.mkdir(path.join(projectDir, "deliverables"), { recursive: true });
        await fs.mkdir(path.join(projectDir, "workspace"), { recursive: true });

        // Integrate new workflows:
        // 1. Classify project (work or personal)
        const classificationResult = await handleClassifyNewProject(
          {
            project_name: projectName,
            project_path: projectDir,
          },
          JARVIS_ROOT
        );

        // 2. Create Agile configuration
        const agileTemplatePath = path.join(
          JARVIS_ROOT,
          "Integrations",
          "agile-project-template.yaml"
        );
        let agileContent = "";
        try {
          agileContent = await readFileSafe(agileTemplatePath);
        } catch (error) {
          agileContent = `# Agile Project Configuration
agile:
  methodology: "Scrum"  # Default: Scrum (fintech standard)
  sprint_duration_days: 14
  backlog:
    epics: []
    user_stories: []
    tasks: []
  current_sprint:
    number: 1
    start_date: null
    end_date: null
    goals: []
    committed_items: []
    burndown:
      total_story_points: 0
      completed_story_points: 0
      remaining_story_points: 0
`;
        }
        const agileConfigPath = path.join(projectDir, "agile-config.yaml");
        await writeFileSafe(agileConfigPath, agileContent);

        // 3. Suggest GitHub repository (user will approve)
        const githubResult = await handleManageGitHubRepos(
          {
            project_name: projectName,
            project_path: projectDir,
          },
          JARVIS_ROOT
        );

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  project_name: projectName,
                  project_path: projectDir,
                  config_file: configPath,
                  classification: classificationResult,
                  agile_config: agileConfigPath,
                  github_suggestion: githubResult,
                  message: "Project created successfully with classification, Agile, and GitHub workflows integrated",
                  next_steps: [
                    "1. Review project classification (work or personal) in project-classification.yaml",
                    "2. Review Agile configuration in agile-config.yaml",
                    "3. Approve or modify suggested GitHub repository name",
                    "4. Create GitHub repository if approved",
                  ],
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_update_risk_register": {
        const riskDescription = args?.risk_description as string;
        const severity = args?.severity as string;
        const category = args?.category as string;
        const mitigation = (args?.mitigation as string) || "To be determined";

        if (!riskDescription || !severity || !category) {
          throw new Error("risk_description, severity, and category are required");
        }

        const timeInfo = await getCurrentTime();
        const riskRegisterPath = path.join(JARVIS_ROOT, "RiskRegister", "risk-register.md");

        // Read existing risk register
        let existingContent = "";
        try {
          existingContent = await readFileSafe(riskRegisterPath);
        } catch (error) {
          // Create new risk register if it doesn't exist
          existingContent = `# JARVIS Risk Register
**Last Updated:** ${timeInfo.iso_date}
**Maintained By:** JARVIS (J.A.R.V.I.S.)

---

## Active Risks

`;
        }

        // Add new risk entry
        const newRisk = `### Risk: ${riskDescription}
**Severity:** ${severity}
**Category:** ${category}
**Date Identified:** ${timeInfo.iso_date}
**Mitigation:** ${mitigation}
**Status:** OPEN

---

`;

        // Append to existing content (before any "## Resolved Risks" section)
        const resolvedIndex = existingContent.indexOf("## Resolved Risks");
        if (resolvedIndex > -1) {
          existingContent = existingContent.slice(0, resolvedIndex) + newRisk + existingContent.slice(resolvedIndex);
        } else {
          existingContent = existingContent + newRisk;
        }

        // Update last updated date
        existingContent = existingContent.replace(
          /\*\*Last Updated:\*\* .*/,
          `**Last Updated:** ${timeInfo.iso_date}`
        );

        await writeFileSafe(riskRegisterPath, existingContent);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  risk_added: riskDescription,
                  severity,
                  category,
                  date: timeInfo.iso_date,
                  message: "Risk added to risk register",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_search_cursor_docs": {
        const query = args?.query as string;
        const maxResults = (args?.max_results as number) || 10;

        if (!query) {
          throw new Error("query is required");
        }

        // Note: This would need to call Cursor's MCP server
        // In practice, the MCP client should handle routing to other MCP servers
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  message:
                    "Cursor documentation search requested. The MCP client should route this to the cursor-docs-mcp-server or use cursor_docs_search tool directly.",
                  note: "To search Cursor docs, use the cursor_docs_search tool available in the Cursor environment, or configure cursor-docs-mcp-server.",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "jarvis_get_cursor_settings": {
        // Note: This would need to call Cursor's MCP server
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  message:
                    "Cursor settings requested. The MCP client should route this to Cursor's MCP server or use cursor_settings_analyze tool directly.",
                  note: "To get Cursor settings, use the cursor_settings_analyze tool available in the Cursor environment.",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      // Enhanced tool handlers
      case "jarvis_create_compliant_documentation": {
        const result = await handleCreateCompliantDocumentation(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_generate_mermaid_diagram": {
        const result = await handleGenerateMermaidDiagram(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_convert_to_word": {
        const result = await handleConvertToWord(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_analyze_documentation": {
        const result = await handleAnalyzeDocumentation(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_create_agent": {
        const result = await handleCreateAgent(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_list_available_models": {
        const result = await handleListAvailableModels(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_package_mcp_servers": {
        const result = await handlePackageMCPServers(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_access_cursor_dashboard": {
        const result = await handleAccessCursorDashboard(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      // TCREI Tools
      case "jarvis_analyze_local_settings": {
        const result = await handleAnalyzeLocalSettings(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: result.formatted || JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_recommend_settings": {
        const result = await handleRecommendSettings(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: result.formatted || JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_explain_setting": {
        const result = await handleExplainSetting(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: result.formatted || JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_suggest_query": {
        const result = await handleSuggestQuery(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: result.formatted || JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_browse_page": {
        const result = await handleBrowsePage(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_extract_confluence_page": {
        const result = await handleExtractConfluencePage(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_review_cursor_settings": {
        const result = await handleReviewCursorSettings(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: result.formatted_review || JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_access_chat_history": {
        const result = await handleAccessChatHistory(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      // Handoff Tools
      case "jarvis_create_agent_context": {
        const result = await handleCreateAgentContext(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_handoff_to_agent": {
        const result = await handleHandoffToAgent(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_receive_agent_deliverable": {
        const result = await handleReceiveAgentDeliverable(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_track_agent_status": {
        const result = await handleTrackAgentStatus(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_classify_projects": {
        const result = await handleClassifyProjects(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_classify_new_project": {
        const result = await handleClassifyNewProject(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_manage_github_repos": {
        const result = await handleManageGitHubRepos(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      // QuickBase Tools
      case "jarvis_quickbase_parse_url": {
        const result = await handleQuickBaseParseUrl(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_quickbase_query_records": {
        const result = await handleQuickBaseQueryRecords(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_quickbase_get_record": {
        const result = await handleQuickBaseGetRecord(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_quickbase_create_record": {
        const result = await handleQuickBaseCreateRecord(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_quickbase_update_record": {
        const result = await handleQuickBaseUpdateRecord(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_quickbase_get_table_schema": {
        const result = await handleQuickBaseGetTableSchema(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      // PAI Wrapper Tools
      case "jarvis_pai_query_ai": {
        const result = await handlePAIQueryAI(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_pai_manage_context": {
        const result = await handlePAIManageContext(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_pai_manage_agent": {
        const result = await handlePAIManageAgent(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_pai_list_hosts": {
        const result = await handlePAIListHosts(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      // Fabric Wrapper Tools
      case "jarvis_fabric_execute_pattern": {
        const result = await handleFabricExecutePattern(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_fabric_list_patterns": {
        const result = await handleFabricListPatterns(args, JARVIS_ROOT);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      }

      case "jarvis_fabric_validate_pattern": {
        const result = await handleFabricValidatePattern(args, JARVIS_ROOT);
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

// List available resources
server.setRequestHandler(ListResourcesRequestSchema, async () => {
  return {
    resources: [
      {
        uri: "jarvis://risk-register",
        name: "JARVIS Risk Register",
        description: "The current JARVIS risk register",
        mimeType: "text/markdown",
      },
      {
        uri: "jarvis://time",
        name: "Current Time",
        description: "Current date and time from JARVIS time utility",
        mimeType: "application/json",
      },
    ],
  };
});

// Handle resource reads
server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
  const { uri } = request.params;

  if (uri === "jarvis://risk-register") {
    try {
      const riskRegisterPath = path.join(JARVIS_ROOT, "RiskRegister", "risk-register.md");
      const content = await readFileSafe(riskRegisterPath);
      return {
        contents: [
          {
            uri,
            mimeType: "text/markdown",
            text: content,
          },
        ],
      };
    } catch (error) {
      throw new Error(`Failed to read risk register: ${error instanceof Error ? error.message : String(error)}`);
    }
  }

  if (uri === "jarvis://time") {
    const timeInfo = await getCurrentTime();
    return {
      contents: [
        {
          uri,
          mimeType: "application/json",
          text: JSON.stringify(timeInfo, null, 2),
        },
      ],
    };
  }

  throw new Error(`Unknown resource: ${uri}`);
});

// Error handling
server.onerror = (error) => {
  console.error("[JARVIS MCP Error]", error);
};

process.on("SIGINT", async () => {
  await server.close();
  process.exit(0);
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Jarvis_MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Failed to start Jarvis_MCP server:", error);
  process.exit(1);
});
