/**
 * Enhanced Jarvis_MCP Tools
 * All new tool definitions and handlers for enhanced Jarvis_MCP Server
 *
 * This file contains the tool definitions and handler implementations
 * that need to be added to index.ts
 *
 * @package Jarvis_MCP
 * @version 1.1.0
 */

// Import polyfills for Node.js 18.x compatibility
import "./polyfills.js";

import * as utils from "./utils.js";
import * as fs from "fs/promises";
import * as path from "path";
import { exec } from "child_process";
import { promisify } from "util";
import axios from "axios";
import * as cheerio from "cheerio";
import { formatTCREIResponse } from "./tcrei-tools.js";
import { getModelRouter } from "./model-router.js";
import { QuickBaseClient } from "./quickbase-client.js";
import {
  analyzeQuery,
  formatQuerySuggestions,
  generateExampleQueries,
  QueryAnalysis,
} from "./query-suggestions.js";
import { JARVISPAIWrapper } from "./wrappers/pai-wrapper.js";
import { JARVISFabricWrapper } from "./wrappers/fabric-wrapper.js";

const execAsync = promisify(exec);

// Helper function for getting current time
async function getCurrentTime(jarvisRoot: string): Promise<any> {
  try {
    const timeScript = path.join(jarvisRoot, "Automation", "get_current_time.py");
    const pythonCmd = utils.getPythonCommand();
    const { stdout } = await execAsync(`"${pythonCmd}" "${timeScript}" json`);
    return JSON.parse(stdout);
  } catch (error) {
    const now = new Date();
    return {
      iso_date: now.toISOString().split("T")[0],
      iso_datetime: now.toISOString(),
      readable_date: now.toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" }),
      readable_datetime: now.toLocaleString("en-US"),
    };
  }
}

/**
 * NEW TOOL DEFINITIONS
 * Add these to the tools array in ListToolsRequestSchema handler
 */
export const NEW_TOOL_DEFINITIONS = [
  {
    name: "jarvis_create_compliant_documentation",
    description:
      "Create documentation with NIST CSF 2.0 and GRCM mandate alignment. Automatically includes timestamps, compliance mapping, and framework-specific sections.",
    inputSchema: {
      type: "object",
      properties: {
        file_path: { type: "string", description: "Path to documentation file" },
        title: { type: "string", description: "Document title" },
        content: { type: "string", description: "Main content (markdown)" },
        project_type: {
          type: "string",
          description: "Project type (security, fintech, ai-product, etc.)",
          default: "security",
        },
        compliance_frameworks: {
          type: "array",
          items: { type: "string" },
          description: "Specific frameworks to include (optional, auto-detected if not provided)",
        },
        include_mermaid: {
          type: "boolean",
          description: "Include Mermaid diagram section template",
          default: false,
        },
      },
      required: ["file_path", "title", "content"],
    },
  },
  {
    name: "jarvis_generate_mermaid_diagram",
    description:
      "Generate Mermaid diagram from description using AI model (preferred) or render existing Mermaid code to high-resolution PNG (1920x1080). Creates separate PNG files for PowerPoint inclusion.",
    inputSchema: {
      type: "object",
      properties: {
        diagram_type: {
          type: "string",
          enum: ["flowchart", "sequence", "class", "state", "gantt", "pie", "git", "er"],
          description: "Diagram type",
        },
        diagram_code: {
          type: "string",
          description: "Mermaid diagram code (if provided, will render directly; if not, will ask model to generate)",
        },
        description: {
          type: "string",
          description: "Description of diagram to generate (if diagram_code not provided)",
        },
        output_directory: {
          type: "string",
          description: "Output directory for PNG files",
          default: "mermaid_images",
        },
        diagram_name: { type: "string", description: "Name for diagram file" },
        high_res: {
          type: "boolean",
          description: "Render at high resolution (1920x1080)",
          default: true,
        },
      },
      required: ["diagram_type"],
    },
  },
  {
    name: "jarvis_convert_to_word",
    description:
      "Convert Markdown file to Word document with embedded Mermaid diagrams. Uses JARVIS Python conversion script (cross-platform with Node.js fallback).",
    inputSchema: {
      type: "object",
      properties: {
        markdown_file: { type: "string", description: "Path to Markdown file" },
        output_file: {
          type: "string",
          description: "Output Word file path (optional, defaults to same directory)",
        },
      },
      required: ["markdown_file"],
    },
  },
  {
    name: "jarvis_analyze_documentation",
    description:
      "Analyze all documentation in workspace. Identifies compliance gaps, missing frameworks, timestamp issues, and generates comprehensive gap analysis report.",
    inputSchema: {
      type: "object",
      properties: {
        directory: {
          type: "string",
          description: "Directory to analyze (default: Projects/)",
          default: "Projects",
        },
        output_report: {
          type: "string",
          description: "Path for gap analysis report",
          default: "Shared-Outputs/documentation-gap-analysis.md",
        },
      },
    },
  },
  {
    name: "jarvis_create_agent",
    description:
      "Create new JARVIS agent with intelligent model selection. Sets up workspace, configuration, environment variables, and .cursorrules file.",
    inputSchema: {
      type: "object",
      properties: {
        agent_name: { type: "string", description: "Agent name" },
        agent_type: {
          type: "string",
          description: "Agent type (working, qa, etc.)",
          enum: ["working", "qa", "specialized"],
        },
        model: {
          type: "string",
          description: "Model to use (or 'auto' for automatic selection based on task_type)",
          default: "auto",
        },
        task_type: {
          type: "string",
          description:
            "Task type for model selection (complex-reasoning, executive-communication, data-processing, technical-work, problem-solving, documentation, qa-validation)",
        },
        workspace_path: { type: "string", description: "Workspace directory path" },
        project_name: {
          type: "string",
          description: "Project name (for project-based agents)",
        },
      },
      required: ["agent_name", "agent_type", "workspace_path"],
    },
  },
  {
    name: "jarvis_list_available_models",
    description:
      "List all available AI models from Cursor. Queries dynamically and caches results locally for portability. Returns cached list if available and fresh (<24 hours).",
    inputSchema: {
      type: "object",
      properties: {
        force_refresh: {
          type: "boolean",
          description: "Force refresh of model list (ignore cache)",
          default: false,
        },
      },
    },
  },
  {
    name: "jarvis_package_mcp_servers",
    description:
      "Package all MCP servers for migration between systems. Creates portable package with configurations, source code, dependencies, and installation scripts.",
    inputSchema: {
      type: "object",
      properties: {
        output_directory: {
          type: "string",
          description: "Output directory for package (default: mcp-servers-package)",
          default: "mcp-servers-package",
        },
      },
    },
  },
  {
    name: "jarvis_access_cursor_dashboard",
    description:
      "Access the Cursor dashboard at https://cursor.com/dashboard. Fetches dashboard content, extracts user activity, statistics, and other dashboard information. For authenticated access, returns a browser-automation orchestration plan compatible with Cursor's built-in browser tools (or another configured browser MCP).",
    inputSchema: {
      type: "object",
      properties: {
        extract_activity: {
          type: "boolean",
          description: "Extract user activity information",
          default: true,
        },
        extract_stats: {
          type: "boolean",
          description: "Extract statistics and metrics",
          default: true,
        },
        use_browser_session: {
          type: "boolean",
          description:
            "Use browser automation for authenticated access. Returns an orchestration plan the MCP client/agent can execute in the interactive browser.",
          default: false,
        },
        browser_tool_prefix: {
          type: "string",
          description:
            "Prefix used to build browser tool names in the orchestration plan. Default matches Cursor's built-in browser tooling in this environment. Example: 'mcp_cursor-ide-browser_'.",
          default: "mcp_cursor-ide-browser_",
        },
        prompt_signin: {
          type: "boolean",
          description: "Prompt user to sign in if authentication required",
          default: true,
        },
      },
    },
  },
  // TCREI Tools
  {
    name: "jarvis_analyze_local_settings",
    description:
      "Analyze local Cursor application settings including mcpSettings.json, workspace settings, user settings, .cursor metadata, and installed MCP servers. Returns structured analysis with TCREI-formatted response.",
    inputSchema: {
      type: "object",
      properties: {
        files: {
          type: "array",
          items: { type: "string" },
          description: "Specific files or directories to analyze (optional, defaults to JARVIS workspace)",
        },
        include_workspace: {
          type: "boolean",
          description: "Include workspace-level settings (default: true)",
          default: true,
        },
        include_user: {
          type: "boolean",
          description: "Include user-level settings (default: true)",
          default: true,
        },
      },
    },
  },
  {
    name: "jarvis_recommend_settings",
    description:
      "Provide tailored, validated configuration recommendations based on role (company administrator), workflows (AI automation, SOC, engineering, multi-agent orchestration), and current settings. Returns TCREI-formatted recommendations with confidence levels and sources.",
    inputSchema: {
      type: "object",
      properties: {
        role: {
          type: "string",
          description: "User role (e.g., 'company_administrator', 'developer', 'security_engineer')",
          default: "company_administrator",
        },
        workflows: {
          type: "array",
          items: { type: "string" },
          description: "Workflows (e.g., 'browser_automation', 'slack_integration', 'multi_agent_orchestration')",
          default: [],
        },
        current_settings: {
          type: "object",
          description: "Current settings to analyze (optional, will read from config if not provided)",
        },
      },
    },
  },
  {
    name: "jarvis_explain_setting",
    description:
      "Explain what a Cursor or MCP setting does. Returns description, default value, impact, source citation, and confidence level. Uses accurate, source-verified information only.",
    inputSchema: {
      type: "object",
      properties: {
        setting_name: {
          type: "string",
          description: "Name of the setting to explain (e.g., 'mcpServers', 'mcpServers.jarvis.command')",
        },
      },
      required: ["setting_name"],
    },
  },
  {
    name: "jarvis_suggest_query",
    description:
      "Analyze a failed or empty query and suggest alternative queries for BigQuery or Atlassian JIRA. Intelligently detects query intent and provides working alternatives based on common patterns and best practices.",
    inputSchema: {
      type: "object",
      properties: {
        query: {
          type: "string",
          description: "The original query that failed or returned no results",
        },
        query_type: {
          type: "string",
          enum: ["bigquery", "atlassian"],
          description: "Type of query: 'bigquery' for BigQuery SQL or 'atlassian' for JIRA JQL",
        },
        error_message: {
          type: "string",
          description: "Error message from the failed query (optional)",
        },
        result_count: {
          type: "number",
          description: "Number of results returned (0 if no results, optional)",
        },
        intent: {
          type: "string",
          description: "Optional: Specify the query intent (e.g., 'security_vulnerability_search', 'recent_issues', 'aggregation_query')",
        },
      },
      required: ["query", "query_type"],
    },
  },
  {
    name: "jarvis_extract_confluence_page",
    description:
      "Extract content from a Confluence page using browser automation. Navigates to the page, authenticates if needed, extracts the content, and saves it to a project archive directory. Uses cursor-ide-browser MCP tools for automation.",
    inputSchema: {
      type: "object",
      properties: {
        url: {
          type: "string",
          description: "Full URL of the Confluence page to extract",
        },
        page_id: {
          type: "string",
          description: "Confluence page ID (extracted from URL if not provided)",
        },
        space_key: {
          type: "string",
          description: "Confluence space key (extracted from URL if not provided)",
        },
        output_path: {
          type: "string",
          description: "Path to save extracted content (relative to JARVIS root or absolute)",
        },
        focus_areas: {
          type: "array",
          items: { type: "string" },
          description: "Specific areas to focus on (e.g., ['CI/CD', 'Playwright', 'SecDevOps'])",
        },
        require_auth: {
          type: "boolean",
          description: "Whether authentication is required (default: true for Confluence)",
          default: true,
        },
      },
      required: ["url"],
    },
  },
  {
    name: "jarvis_browse_page",
    description:
      "Browse a web page using browser automation tools. Returns an orchestration plan the client/agent can execute (navigate/snapshot/click/type). Defaults to Cursor's built-in browser tools in this environment.",
    inputSchema: {
      type: "object",
      properties: {
        url: {
          type: "string",
          description: "URL to browse",
        },
        browser_tool_prefix: {
          type: "string",
          description:
            "Prefix used to build browser tool names in the orchestration plan. Default matches Cursor's built-in browser tooling in this environment. Example: 'mcp_cursor-ide-browser_'.",
          default: "mcp_cursor-ide-browser_",
        },
        action: {
          type: "string",
          enum: ["navigate", "extract", "click", "type", "screenshot"],
          description: "Primary action to perform (default: navigate)",
          default: "navigate",
        },
        extract_selector: {
          type: "string",
          description: "CSS selector or element description to extract (for extract action)",
        },
        click_element: {
          type: "string",
          description: "Element description to click (for click action)",
        },
        type_text: {
          type: "string",
          description: "Text to type (for type action)",
        },
        require_auth: {
          type: "boolean",
          description: "Whether authentication may be required (will request user takeover)",
          default: false,
        },
      },
      required: ["url"],
    },
  },
  {
    name: "jarvis_review_cursor_settings",
    description:
      "Review Cursor settings comprehensively, including both local configuration and cloud dashboard settings. Executes analyzeLocalSettings and synthesizes with optional cloud dashboard content. Validates alignment between local config (mcp.json) and enterprise requirements.",
    inputSchema: {
      type: "object",
      properties: {
        include_cloud: {
          type: "boolean",
          description: "Include cloud dashboard settings analysis (requires dashboard access)",
          default: false,
        },
        cloud_dashboard_data: {
          type: "object",
          description: "Optional pre-fetched cloud dashboard data (from jarvis_access_cursor_dashboard)",
        },
        validate_alignment: {
          type: "boolean",
          description: "Validate alignment between local and cloud settings",
          default: true,
        },
      },
    },
  },
  {
    name: "jarvis_access_chat_history",
    description:
      "Access Cursor chat history by chat ID. Searches Cursor's local storage (SQLite database and JSON files) to retrieve conversation history. Returns full conversation including messages, timestamps, and metadata.",
    inputSchema: {
      type: "object",
      properties: {
        chat_id: {
          type: "string",
          description: "The chat ID (UUID) to retrieve history for",
        },
        include_metadata: {
          type: "boolean",
          description: "Include metadata (timestamps, model used, etc.)",
          default: true,
        },
        format: {
          type: "string",
          enum: ["json", "markdown", "text"],
          description: "Output format for the conversation",
          default: "json",
        },
      },
      required: ["chat_id"],
    },
  },
  // Handoff Tools
  {
    name: "jarvis_create_agent_context",
    description:
      "Create structured context package for agent handoff. Maintains file-based isolation while adding structure. Includes task specifications, file references, compliance requirements, and model selection guidance.",
    inputSchema: {
      type: "object",
      properties: {
        agent_id: {
          type: "string",
          description: "Unique identifier for the agent receiving the context",
        },
        task: {
          type: "string",
          description: "Task description and requirements",
        },
        model: {
          type: "string",
          description: "Selected model for the agent (or 'auto' for automatic selection)",
          default: "auto",
        },
        context_files: {
          type: "array",
          items: { type: "string" },
          description: "Relevant file paths to include in context",
        },
        compliance_frameworks: {
          type: "array",
          items: { type: "string" },
          description: "Required compliance frameworks (e.g., 'NIST CSF 2.0', 'FFIEC')",
        },
        deliverable_spec: {
          type: "string",
          description: "Detailed specification of expected deliverable",
        },
        qa_model: {
          type: "string",
          description: "Model to use for QA validation (must differ from agent model)",
        },
        deadline: {
          type: "string",
          description: "Task deadline (ISO date format)",
        },
        project_name: {
          type: "string",
          description: "Project name for context",
        },
        handoff_reason: {
          type: "string",
          description: "Reason for handoff (context_window_exhausted, task_complete, role_transition, manual)",
          enum: ["context_window_exhausted", "task_complete", "role_transition", "manual"],
        },
        current_status: {
          type: "string",
          description: "Current status of the task being handed off",
        },
      },
      required: ["agent_id", "task"],
    },
  },
  {
    name: "jarvis_handoff_to_agent",
    description:
      "Transfer structured context to another agent. AUTOMATICALLY executes handoff when context window exhaustion or task completion is detected. Creates agent workspace with context, sets up configuration, and initializes agent with task. Supports handoff to QA AI, PM AI, or other agent roles. No user prompt required - handoff happens automatically.",
    inputSchema: {
      type: "object",
      properties: {
        context_package_path: {
          type: "string",
          description: "Path to context package JSON file (created by jarvis_create_agent_context)",
        },
        target_agent_type: {
          type: "string",
          description: "Target agent type (working, qa, pm, specialized)",
          enum: ["working", "qa", "pm", "specialized"],
        },
        target_agent_name: {
          type: "string",
          description: "Name for the target agent (optional, auto-generated if not provided)",
        },
        workspace_path: {
          type: "string",
          description: "Workspace path for the target agent",
        },
        auto_detect_handoff: {
          type: "boolean",
          description: "Automatically detect if handoff is needed (context window, task completion)",
          default: true,
        },
        estimated_tokens_used: {
          type: "number",
          description: "Estimated tokens used in current context (for automatic detection)",
        },
        context_window_size: {
          type: "number",
          description: "Context window size in tokens (default: 200000)",
          default: 200000,
        },
        task_completion_status: {
          type: "string",
          description: "Task completion status (in_progress, complete, blocked)",
          enum: ["in_progress", "complete", "blocked"],
        },
      },
      required: ["context_package_path", "target_agent_type"],
    },
  },
  {
    name: "jarvis_receive_agent_deliverable",
    description:
      "Receive structured deliverable from agent. AUTOMATICALLY validates deliverable format, extracts key information, and automatically hands off to QA agent if deliverable is valid. No user prompt required - QA handoff happens automatically when trigger_qa is true.",
    inputSchema: {
      type: "object",
      properties: {
        deliverable_path: {
          type: "string",
          description: "Path to deliverable file",
        },
        agent_id: {
          type: "string",
          description: "ID of agent that created the deliverable",
        },
        validate_format: {
          type: "boolean",
          description: "Validate deliverable format against specification",
          default: true,
        },
        trigger_qa: {
          type: "boolean",
          description: "Automatically trigger QA assignment if deliverable is valid",
          default: true,
        },
        update_project_status: {
          type: "boolean",
          description: "Update project status based on deliverable",
          default: true,
        },
      },
      required: ["deliverable_path", "agent_id"],
    },
  },
  {
    name: "jarvis_track_agent_status",
    description:
      "Track agent status and deliverables. AUTOMATICALLY monitors agent progress, context window usage, and task completion. AUTOMATICALLY executes handoffs when context window is exhausted (80%+ usage) or task is complete. No user prompt required - handoffs happen automatically when conditions are met.",
    inputSchema: {
      type: "object",
      properties: {
        agent_id: {
          type: "string",
          description: "Agent ID to track",
        },
        status: {
          type: "string",
          description: "Current status (active, completed, blocked, handoff_needed)",
          enum: ["active", "completed", "blocked", "handoff_needed"],
        },
        estimated_tokens: {
          type: "number",
          description: "Estimated tokens used",
        },
        context_window_size: {
          type: "number",
          description: "Context window size in tokens",
          default: 200000,
        },
        task_progress: {
          type: "number",
          description: "Task progress percentage (0-100)",
        },
        deliverable_path: {
          type: "string",
          description: "Path to deliverable if completed",
        },
      },
      required: ["agent_id"],
    },
  },
  {
    name: "jarvis_classify_projects",
    description:
      "Classify existing projects as work or personal. Scans Projects/ directory for unclassified projects and prompts user to classify each one. Creates project-classification.yaml files.",
    inputSchema: {
      type: "object",
      properties: {
        interactive: {
          type: "boolean",
          description: "Run in interactive mode (prompts for each project)",
          default: true,
        },
        project_path: {
          type: "string",
          description: "Specific project path to classify (optional, if not provided scans all projects)",
        },
      },
    },
  },
  {
    name: "jarvis_classify_new_project",
    description:
      "Classify a newly created project as work or personal. Called during project creation workflow. Prompts user, creates classification file, and suggests GitHub repository name.",
    inputSchema: {
      type: "object",
      properties: {
        project_name: {
          type: "string",
          description: "Name of the project to classify",
        },
        project_path: {
          type: "string",
          description: "Path to the project directory",
        },
      },
      required: ["project_name", "project_path"],
    },
  },
  {
    name: "jarvis_manage_github_repos",
    description:
      "Manage GitHub repositories for JARVIS projects. Creates repositories in appropriate GitHub org/account based on project classification. Suggests repository names and requests approval. Applies branch protection rules for work projects.",
    inputSchema: {
      type: "object",
      properties: {
        project_name: {
          type: "string",
          description: "Name of the project",
        },
        project_path: {
          type: "string",
          description: "Path to the project directory",
        },
        repository_name: {
          type: "string",
          description: "Suggested repository name (will request approval if not provided)",
        },
        auto_create: {
          type: "boolean",
          description: "Automatically create repository without approval (default: false)",
          default: false,
        },
      },
      required: ["project_name", "project_path"],
    },
  },
  // QuickBase Tools
  {
    name: "jarvis_quickbase_parse_url",
    description:
      "Parse a QuickBase URL to extract application ID, table ID, and record ID. Useful for understanding QuickBase URL structure.",
    inputSchema: {
      type: "object",
      properties: {
        url: {
          type: "string",
          description: "QuickBase URL to parse",
        },
      },
      required: ["url"],
    },
  },
  {
    name: "jarvis_quickbase_query_records",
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
    name: "jarvis_quickbase_get_record",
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
    name: "jarvis_quickbase_create_record",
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
    name: "jarvis_quickbase_update_record",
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
  // PAI Wrapper Tools
  {
    name: "jarvis_pai_query_ai",
    description:
      "Query AI using PAI (Personal AI Infrastructure) with optional agent context and context files. Routes to Cursor AI, local AI, or NetBird hosts based on preferences. Uses JARVIS wrapper layer for error handling and logging.",
    inputSchema: {
      type: "object",
      properties: {
        prompt: {
          type: "string",
          description: "User prompt to send to AI",
        },
        agent_name: {
          type: "string",
          description: "Optional PAI agent name to use for context",
        },
        context_files: {
          type: "array",
          items: { type: "string" },
          description: "Optional context files to load (relative to PAI Context directory)",
        },
        model: {
          type: "string",
          description: "Model name (defaults to configured model)",
        },
        prefer_cursor: {
          type: "boolean",
          description: "Prefer Cursor AI if available",
        },
        prefer_local: {
          type: "boolean",
          description: "Prefer local AI hosts",
        },
        prefer_netbird: {
          type: "boolean",
          description: "Prefer NetBird mesh hosts",
        },
      },
      required: ["prompt"],
    },
  },
  {
    name: "jarvis_pai_manage_context",
    description:
      "Manage PAI context files (read, write, list, switch). Uses JARVIS wrapper layer for error handling and logging.",
    inputSchema: {
      type: "object",
      properties: {
        action: {
          type: "string",
          enum: ["read", "write", "list", "switch"],
          description: "Action to perform",
        },
        context_path: {
          type: "string",
          description: "Path to context file (for read/write)",
        },
        content: {
          type: "string",
          description: "Content to write (for write action)",
        },
        context_type: {
          type: "string",
          enum: ["work", "personal", "custom"],
          description: "Context type (for list/switch)",
        },
      },
      required: ["action"],
    },
  },
  {
    name: "jarvis_pai_manage_agent",
    description:
      "Manage PAI agents (list, load, create). Uses JARVIS wrapper layer for error handling and logging.",
    inputSchema: {
      type: "object",
      properties: {
        action: {
          type: "string",
          enum: ["list", "load", "create"],
          description: "Action to perform",
        },
        agent_name: {
          type: "string",
          description: "Agent name (for load/create)",
        },
        agent_content: {
          type: "string",
          description: "Agent definition content (for create)",
        },
      },
      required: ["action"],
    },
  },
  {
    name: "jarvis_pai_list_hosts",
    description:
      "List available AI hosts and their status. Uses JARVIS wrapper layer for error handling and logging.",
    inputSchema: {
      type: "object",
      properties: {},
    },
  },
  // Fabric Wrapper Tools
  {
    name: "jarvis_fabric_execute_pattern",
    description:
      "Execute a Fabric pattern on a target path. Uses JARVIS wrapper layer for error handling, logging, and timeout management.",
    inputSchema: {
      type: "object",
      properties: {
        pattern_name: {
          type: "string",
          description: "Name of the Fabric pattern to execute",
        },
        target_path: {
          type: "string",
          description: "Target path for pattern execution",
        },
        options: {
          type: "object",
          description: "Additional options for pattern execution",
        },
        timeout: {
          type: "number",
          description: "Timeout in milliseconds (default: 300000 = 5 minutes)",
          default: 300000,
        },
      },
      required: ["pattern_name", "target_path"],
    },
  },
  {
    name: "jarvis_fabric_list_patterns",
    description:
      "List available Fabric patterns. Uses JARVIS wrapper layer for error handling and logging.",
    inputSchema: {
      type: "object",
      properties: {
        patterns_path: {
          type: "string",
          description: "Custom patterns directory path (optional)",
        },
      },
    },
  },
  {
    name: "jarvis_fabric_validate_pattern",
    description:
      "Validate a Fabric pattern structure. Uses JARVIS wrapper layer for error handling and logging.",
    inputSchema: {
      type: "object",
      properties: {
        pattern_name: {
          type: "string",
          description: "Name of the pattern to validate",
        },
        patterns_path: {
          type: "string",
          description: "Custom patterns directory path (optional)",
        },
      },
      required: ["pattern_name"],
    },
  },
  {
    name: "jarvis_quickbase_get_table_schema",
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
];

/**
 * TOOL HANDLERS
 * Add these case statements to the CallToolRequestSchema handler
 */
export async function handleCreateCompliantDocumentation(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const filePath = args.file_path as string;
  const title = args.title as string;
  let content = args.content as string;
  const projectType = (args.project_type as string) || "security";
  const complianceFrameworks =
    (args.compliance_frameworks as string[]) || utils.getComplianceFrameworks(projectType);
  const includeMermaid = (args.include_mermaid as boolean) || false;

  // Get current time
  const timeInfo = await getCurrentTime(jarvisRoot);

  // Build compliance header
  let complianceSection = `## Compliance Framework Alignment\n\n`;
  complianceSection += `**Primary Frameworks:**\n`;
  complianceSection += `- NIST CSF 2.0 (Primary)\n`;
  complianceSection += `- FFIEC\n`;
  complianceSection += `- PMP/PRINCE2\n\n`;

  if (complianceFrameworks.length > 3) {
    complianceSection += `**Additional Frameworks:**\n`;
    complianceFrameworks.slice(3).forEach((fw) => {
      complianceSection += `- ${fw}\n`;
    });
    complianceSection += `\n`;
  }

  // Build document
  let document = `# ${title}\n\n`;
  document += `**Date:** ${timeInfo.iso_date}\n`;
  document += `**Created:** ${timeInfo.readable_datetime}\n`;
  document += `**Framework:** NIST CSF 2.0\n`;
  document += `**Classification:** INTERNAL - PROJECT MANAGEMENT\n\n`;
  document += `---\n\n`;
  document += complianceSection;
  document += `---\n\n`;
  document += content;

  if (includeMermaid) {
    document += `\n\n## Process Flow Diagram\n\n`;
    document += `\`\`\`mermaid\n`;
    document += `flowchart TD\n`;
    document += `    A[Start] --> B[Process Step 1]\n`;
    document += `    B --> C[Process Step 2]\n`;
    document += `    C --> D[End]\n`;
    document += `\`\`\`\n`;
  }

  // Write file
  const fullPath = path.isAbsolute(filePath) ? filePath : path.join(jarvisRoot, filePath);
  const dir = path.dirname(fullPath);
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(fullPath, document, "utf-8");

  return {
    success: true,
    file_path: filePath,
    title,
    compliance_frameworks: complianceFrameworks,
    date_added: timeInfo.iso_date,
  };
}

export async function handleGenerateMermaidDiagram(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const diagramType = args.diagram_type as string;
  const diagramCode = args.diagram_code as string;
  const description = args.description as string;
  const outputDir = (args.output_directory as string) || "mermaid_images";
  const diagramName = (args.diagram_name as string) || `diagram_${Date.now()}`;
  const highRes = (args.high_res as boolean) !== false;

  // If diagram code provided, render directly
  // If not, note that model should generate it (this would be handled by the MCP client)
  if (!diagramCode && !description) {
    throw new Error("Either diagram_code or description must be provided");
  }

  let mermaidCode = diagramCode;
  if (!mermaidCode && description) {
    // Note: In practice, the MCP client would ask the model to generate this
    // For now, return a message indicating model generation is preferred
    return {
      message:
        "Mermaid diagram generation requested. The MCP client should use the AI model to generate Mermaid code from the description, then call this tool again with the generated code.",
      diagram_type: diagramType,
      description,
      note: "After model generates code, provide it via diagram_code parameter for rendering.",
    };
  }

  // Render diagram using mermaid-cli
  const outputPath = path.join(jarvisRoot, outputDir, `${diagramName}.png`);
  const outputDirFull = path.dirname(outputPath);
  await fs.mkdir(outputDirFull, { recursive: true });

  const width = highRes ? 1920 : 800;
  const height = highRes ? 1080 : 600;

  try {
    // Use spawn for input
    const { spawn } = await import("child_process");
    const mermaidProcess = spawn("npx", [
      "--yes",
      "@mermaid-js/mermaid-cli",
      "-i",
      "-",
      "-o",
      outputPath,
      "-w",
      width.toString(),
      "-H",
      height.toString(),
      "-b",
      "white",
    ]);

    return await new Promise<any>((resolve, reject) => {
      mermaidProcess.stdin?.write(mermaidCode);
      mermaidProcess.stdin?.end();

      let stdout = "";
      let stderr = "";

      mermaidProcess.stdout?.on("data", (data) => {
        stdout += data.toString();
      });

      mermaidProcess.stderr?.on("data", (data) => {
        stderr += data.toString();
      });

      mermaidProcess.on("close", (code) => {
        if (code === 0) {
          resolve({
            success: true,
            diagram_type: diagramType,
            diagram_file: outputPath,
            resolution: `${width}x${height}`,
            message: "Mermaid diagram rendered successfully",
          });
        } else {
          reject(new Error(`mermaid-cli failed: ${stderr}`));
        }
      });

      mermaidProcess.on("error", (error) => {
        reject(error);
      });
    });

    return {
      success: true,
      diagram_type: diagramType,
      diagram_file: outputPath,
      resolution: `${width}x${height}`,
      message: "Mermaid diagram rendered successfully",
    };
  } catch (error) {
    // Fallback: return the Mermaid code for manual rendering
    return {
      success: false,
      error: "mermaid-cli not available. Please install: npm install -g @mermaid-js/mermaid-cli",
      diagram_code: mermaidCode,
      note: "Diagram code generated but not rendered. Install mermaid-cli and re-run.",
    };
  }
}

export async function handleConvertToWord(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const markdownFile = args.markdown_file as string;
  const outputFile = args.output_file as string;

  const mdPath = path.isAbsolute(markdownFile)
    ? markdownFile
    : path.join(jarvisRoot, markdownFile);

  // Use fast single-file converter (optimized for performance)
  const convertScript = path.join(jarvisRoot, "Automation", "convert_single_md_to_word.py");

  try {
    // Build command arguments
    const scriptArgs = [mdPath];
    if (outputFile) {
      const outPath = path.isAbsolute(outputFile)
        ? outputFile
        : path.join(jarvisRoot, outputFile);
      scriptArgs.push(outPath);
    }

    // Execute fast single-file converter
    const result = await utils.execPythonScript(convertScript, scriptArgs);

    // Determine output file path
    const wordFilePath = outputFile
      ? (path.isAbsolute(outputFile) ? outputFile : path.join(jarvisRoot, outputFile))
      : mdPath.replace(/\.md$/, ".docx");

    return {
      success: true,
      markdown_file: markdownFile,
      word_file: wordFilePath,
      method: "python-fast",
    };
  } catch (error: any) {
    return {
      success: false,
      error: `Python conversion script failed: ${error.message || error}`,
      note: "Ensure Python 3 and required packages are installed: pip install python-docx",
    };
  }
}

export async function handleAnalyzeDocumentation(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const directory = (args.directory as string) || "Projects";
  const outputReport = (args.output_report as string) || "Shared-Outputs/documentation-gap-analysis.md";

  const dirPath = path.isAbsolute(directory) ? directory : path.join(jarvisRoot, directory);

  // Analyze all markdown files
  const gaps: string[] = [];
  const files: any[] = [];

  try {
    const entries = await fs.readdir(dirPath, { recursive: true, withFileTypes: true });
    for (const entry of entries) {
      if (entry.isFile() && entry.name.endsWith(".md")) {
        const filePath = path.join(entry.path || dirPath, entry.name);
        const content = await fs.readFile(filePath, "utf-8");

        // Check for timestamps
        if (!content.includes("**Date:**") && !content.includes("**Created:**")) {
          gaps.push(`Missing timestamp in: ${filePath}`);
        }

        // Check for compliance frameworks
        const hasNIST = content.includes("NIST") || content.includes("CSF");
        if (!hasNIST) {
          gaps.push(`Missing NIST CSF 2.0 reference in: ${filePath}`);
        }

        files.push({
          path: filePath,
          has_timestamp: content.includes("**Date:**") || content.includes("**Created:**"),
          has_nist: hasNIST,
          size: content.length,
        });
      }
    }
  } catch (error) {
    throw new Error(`Failed to analyze directory: ${error instanceof Error ? error.message : String(error)}`);
  }

  // Generate report
  const timeInfo = await getCurrentTime(jarvisRoot);
  let report = `# Documentation Gap Analysis Report\n\n`;
  report += `**Generated:** ${timeInfo.iso_date}\n`;
  report += `**Directory Analyzed:** ${directory}\n`;
  report += `**Files Analyzed:** ${files.length}\n\n`;
  report += `---\n\n`;
  report += `## Summary\n\n`;
  report += `- Total files: ${files.length}\n`;
  report += `- Files with timestamps: ${files.filter((f) => f.has_timestamp).length}\n`;
  report += `- Files with NIST references: ${files.filter((f) => f.has_nist).length}\n`;
  report += `- Gaps identified: ${gaps.length}\n\n`;
  report += `## Identified Gaps\n\n`;
  if (gaps.length === 0) {
    report += `✅ No gaps identified!\n\n`;
  } else {
    gaps.forEach((gap) => {
      report += `- ${gap}\n`;
    });
  }
  report += `\n## File Details\n\n`;
  report += `| File | Has Timestamp | Has NIST | Size |\n`;
  report += `|------|---------------|----------|------|\n`;
  files.forEach((file) => {
    report += `| ${file.path} | ${file.has_timestamp ? "✅" : "❌"} | ${file.has_nist ? "✅" : "❌"} | ${file.size} bytes |\n`;
  });

  // Write report
  const reportPath = path.isAbsolute(outputReport) ? outputReport : path.join(jarvisRoot, outputReport);
  const reportDir = path.dirname(reportPath);
  await fs.mkdir(reportDir, { recursive: true });
  await fs.writeFile(reportPath, report, "utf-8");

  return {
    success: true,
    directory,
    files_analyzed: files.length,
    gaps_identified: gaps.length,
    report_path: outputReport,
  };
}

export async function handleCreateAgent(args: any, jarvisRoot: string): Promise<any> {
  const agentName = args.agent_name as string;
  const agentType = args.agent_type as string;
  const model = (args.model as string) || "auto";
  const taskType = args.task_type as string;
  const workspacePath = args.workspace_path as string;
  const projectName = args.project_name as string;

  // Select model using ModelRouter
  let selectedModel = model;
  if (model === "auto") {
    const router = getModelRouter();
    if (taskType) {
      // Map task_type to router category if needed
      const categoryMap: { [key: string]: string } = {
        "complex-reasoning": "complex_reasoning",
        "executive-communication": "creative_writing",
        "data-processing": "code_generation",
        "technical-work": "code_generation",
        "problem-solving": "complex_reasoning",
        "documentation": "creative_writing",
        "qa-validation": "complex_reasoning",
      };
      const category = categoryMap[taskType] || taskType;
      selectedModel = router.getModelForTask(category, undefined, projectName);
    } else {
      selectedModel = router.getModelForTask("code_generation"); // Default to coding
    }
  }

  // Create workspace
  const fullWorkspacePath = path.isAbsolute(workspacePath)
    ? workspacePath
    : path.join(jarvisRoot, workspacePath);
  await fs.mkdir(fullWorkspacePath, { recursive: true });

  // Create .cursorrules file
  const cursorRules = `# ${agentName} Configuration

## Agent Identity
**Agent Name:** ${agentName}
**Agent Type:** ${agentType}
**Model:** ${selectedModel}
${projectName ? `**Project:** ${projectName}` : ""}

## Model Configuration
AGENT_MODEL="${selectedModel}"

## Workspace Configuration
WORKSPACE_PATH="${workspacePath}"
CONTEXT_ISOLATION="STRICT"

## Responsibilities
[Add agent responsibilities here]
`;

  const rulesPath = path.join(fullWorkspacePath, ".cursorrules");
  await fs.writeFile(rulesPath, cursorRules, "utf-8");

  return {
    success: true,
    agent_name: agentName,
    agent_type: agentType,
    model: selectedModel,
    workspace_path: workspacePath,
    cursorrules_created: rulesPath,
  };
}

export async function handleListAvailableModels(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const forceRefresh = (args.force_refresh as boolean) || false;

  // Try to load from cache first
  if (!forceRefresh) {
    const cached = await utils.loadCachedModels();
    if (cached) {
      return {
        models: cached,
        source: "cache",
        cached: true,
        count: cached.length,
      };
    }
  }

  // Query Cursor for available models
  // Note: This would need to use Cursor's MCP tools or API
  // For now, return a predefined list with note about dynamic querying
  const defaultModels = [
    "Claude Opus",
    "Claude Sonnet 4.5",
    "GPT-4o",
    "GPT-4",
    "Gemini 2.0 Flash",
    "Gemini Pro",
    "o1",
    "o1-preview",
    // Add more as available
  ];

  // Cache the result
  await utils.saveCachedModels(defaultModels);

  return {
    models: defaultModels,
    source: "default_list",
    cached: false,
    count: defaultModels.length,
    note: "Dynamic model querying from Cursor API not yet implemented. Using default list. Cache will be used for subsequent calls.",
  };
}

export async function handlePackageMCPServers(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const outputDir = (args.output_directory as string) || "mcp-servers-package";

  // Execute the packaging script
  const packageScript = path.join(__dirname, "package-mcp-servers.ts");
  const fullOutputDir = path.isAbsolute(outputDir) ? outputDir : path.join(jarvisRoot, outputDir);

  try {
    const result = await execAsync(`tsx "${packageScript}" "${fullOutputDir}"`);
    return {
      success: true,
      output_directory: fullOutputDir,
      message: "MCP servers packaged successfully",
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : String(error),
      note: "Ensure package-mcp-servers.ts is executable and dependencies are installed",
    };
  }
}

export async function handleAccessCursorDashboard(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const extractActivity = (args?.extract_activity as boolean) !== false;
  const extractStats = (args?.extract_stats as boolean) !== false;
  const useBrowserSession = (args?.use_browser_session as boolean) || false;
  const promptSignin = (args?.prompt_signin as boolean) !== false;
  const browserToolPrefix = (args?.browser_tool_prefix as string) || "mcp_cursor-ide-browser_";
  const dashboardUrl = "https://cursor.com/dashboard";

  // If browser session requested, return structured orchestration plan
  if (useBrowserSession) {
    const navigateTool = `${browserToolPrefix}browser_navigate`;
    const snapshotTool = `${browserToolPrefix}browser_snapshot`;

    return {
      success: true,
      message: "Browser automation orchestration plan generated",
      browser_tool_prefix: browserToolPrefix,
      orchestration_plan: {
        steps: [
          {
            step: 1,
            action: "browser_navigate",
            tool: navigateTool,
            params: { url: dashboardUrl },
            description: "Navigate to Cursor dashboard",
          },
          {
            step: 2,
            action: "browser_snapshot",
            tool: snapshotTool,
            params: {},
            description: "Capture current page state to check authentication status",
            conditional: "If authentication required, proceed to step 3",
          },
          {
            step: 3,
            action: "user_takeover",
            tool: "USER_TAKEOVER_REQUIRED",
            params: {
              instruction: "Please sign in to Cursor dashboard using your Microsoft Edge SSO session. The browser window will open for you to complete authentication.",
            },
            description: "User handles login/MFA manually",
            required: true,
          },
          {
            step: 4,
            action: "browser_snapshot",
            tool: snapshotTool,
            params: {},
            description: "Capture authenticated dashboard state",
          },
          {
            step: 5,
            action: "extract_data",
            tool: snapshotTool,
            params: {},
            description: "Extract activity, stats, and settings from snapshot",
            extract_activity: extractActivity,
            extract_stats: extractStats,
          },
        ],
        browser_tool_prefix: browserToolPrefix,
        note:
          "This plan should be executed by the agent using browser MCP tools. The agent will pause at step 3 for user authentication if required.",
      },
      recommendation: "Execute orchestration_plan using browser MCP tools",
    };
  }

  try {
    // Try to get cookies from Edge browser (if available)
    // Note: This would require additional setup to read Edge cookies
    // For now, attempt standard fetch first

    // Fetch the dashboard page
    const response = await axios.get(dashboardUrl, {
      headers: {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Referer": "https://cursor.com/",
        "Origin": "https://cursor.com",
      },
      timeout: 15000,
      maxRedirects: 5,
      validateStatus: (status) => status < 500, // Accept redirects and auth errors
    });

    const $ = cheerio.load(response.data);

    // Extract information from the page
    const dashboardInfo: any = {
      url: dashboardUrl,
      status: response.status,
      title: $("title").text().trim() || "Cursor Dashboard",
      fetched_at: new Date().toISOString(),
    };

    // Extract user email if visible
    const userEmail = $('text*:contains("@")').first().text().trim() ||
                      $('[class*="email"], [id*="email"]').first().text().trim();
    if (userEmail) {
      dashboardInfo.user_email = userEmail;
    }

    // Extract page content structure
    const headings: string[] = [];
    $("h1, h2, h3, h4, h5, h6").each((_, el) => {
      const text = $(el).text().trim();
      if (text) headings.push(text);
    });
    dashboardInfo.headings = headings.slice(0, 20); // Limit to first 20

    // Extract any visible text content
    const mainContent = $("main, [role='main'], .content, #content, body").first().text().trim();
    dashboardInfo.content_preview = mainContent.substring(0, 1000); // First 1000 chars

    // Look for activity indicators
    if (extractActivity) {
      const activityElements: string[] = [];
      $('[class*="activity"], [id*="activity"], [class*="recent"], [id*="recent"]').each((_, el) => {
        const text = $(el).text().trim();
        if (text && text.length > 10) {
          activityElements.push(text.substring(0, 200));
        }
      });
      dashboardInfo.activity_elements = activityElements.slice(0, 10);
    }

    // Look for statistics/metrics
    if (extractStats) {
      const stats: any = {};
      // Look for numbers that might be stats
      $('[class*="stat"], [id*="stat"], [class*="metric"], [id*="metric"], [class*="count"], [id*="count"]').each((_, el) => {
        const text = $(el).text().trim();
        const numbers = text.match(/\d+/g);
        if (numbers && numbers.length > 0) {
          const label = $(el).prev().text().trim() || $(el).parent().find('label, span').first().text().trim();
          if (label) {
            stats[label] = numbers[0];
          }
        }
      });
      dashboardInfo.statistics = stats;
    }

    // Check if page requires authentication
    const requiresAuth = response.status === 401 ||
                        response.status === 403 ||
                        mainContent.includes("Loading Dashboard") ||
                        mainContent.includes("Sign in") ||
                        mainContent.includes("Login") ||
                        mainContent.includes("Sign In") ||
                        response.data.includes("Loading Dashboard") ||
                        response.data.includes("sign-in") ||
                        $('a[href*="sign-in"], a[href*="login"]').length > 0;

    if (requiresAuth) {
      dashboardInfo.authentication_required = true;
      dashboardInfo.status_code = response.status;

      if (promptSignin) {
        const navigateTool = `${browserToolPrefix}browser_navigate`;
        const snapshotTool = `${browserToolPrefix}browser_snapshot`;

        // Return structured orchestration plan for browser automation
        dashboardInfo.orchestration_plan = {
          steps: [
            {
              step: 1,
              action: "browser_navigate",
              tool: navigateTool,
              params: { url: dashboardUrl },
              description: "Navigate to Cursor dashboard",
            },
            {
              step: 2,
              action: "browser_snapshot",
              tool: snapshotTool,
              params: {},
              description: "Capture current page state",
            },
            {
              step: 3,
              action: "user_takeover",
              tool: "USER_TAKEOVER_REQUIRED",
              params: {
                instruction: "Please sign in to Cursor dashboard. The browser will use your Microsoft Edge SSO session. Complete authentication when prompted.",
              },
              description: "User handles login/MFA manually",
              required: true,
            },
            {
              step: 4,
              action: "browser_snapshot",
              tool: snapshotTool,
              params: {},
              description: "Capture authenticated dashboard state after login",
            },
            {
              step: 5,
              action: "extract_data",
              description: "Extract activity, stats, and settings from authenticated snapshot",
              params: {
                extract_activity: extractActivity,
                extract_stats: extractStats,
              },
            },
          ],
          browser_tool_prefix: browserToolPrefix,
          note: "Agent should execute these steps using browser MCP tools. Pause at step 3 for user authentication.",
        };

        dashboardInfo.note =
          "Dashboard requires authentication. Use the orchestration_plan to access via browser automation (reuses your signed-in interactive browser session).";
        dashboardInfo.recommendation = "Execute orchestration_plan using browser MCP tools";
      } else {
        dashboardInfo.note = "Dashboard requires authentication. Content may be limited. Enable browser_session or provide authentication.";
      }
    }

    // Extract any links
    const links: string[] = [];
    $("a[href]").each((_, el) => {
      const href = $(el).attr("href");
      const text = $(el).text().trim();
      if (href && text) {
        links.push(`${text}: ${href}`);
      }
    });
    dashboardInfo.links = links.slice(0, 20);

    // Enhanced structured analysis for authenticated dashboard
    if (!requiresAuth) {
      const structuredAnalysis: any = {
        org_settings: {},
        feature_flags: [],
        ai_model_settings: {},
        access_control: {},
        team_settings: {},
        administrative_toggles: [],
        security_controls: [],
      };

      // Extract org-wide settings (look for common patterns)
      $('[class*="setting"], [id*="setting"], [data-setting]').each((_, el) => {
        const settingName = $(el).attr('data-setting') || $(el).attr('id') || $(el).attr('class');
        const settingValue = $(el).text().trim() || $(el).attr('value') || $(el).is(':checked');
        if (settingName && settingValue) {
          structuredAnalysis.org_settings[settingName] = settingValue;
        }
      });

      // Extract feature flags (look for toggle switches, checkboxes)
      $('input[type="checkbox"], input[type="radio"], [role="switch"], [class*="toggle"], [class*="flag"]').each((_, el) => {
        const flagName = $(el).attr('name') || $(el).attr('id') || $(el).attr('data-flag');
        const flagValue = $(el).is(':checked') || $(el).attr('checked') !== undefined;
        if (flagName) {
          structuredAnalysis.feature_flags.push({
            name: flagName,
            enabled: flagValue,
          });
        }
      });

      // Extract AI model settings (look for model-related content)
      $('[class*="model"], [id*="model"], [data-model]').each((_, el) => {
        const modelInfo = $(el).text().trim();
        if (modelInfo && modelInfo.length < 100) {
          structuredAnalysis.ai_model_settings[$(el).attr('id') || 'unknown'] = modelInfo;
        }
      });

      // Extract team/user information
      $('[class*="team"], [class*="member"], [class*="user"]').each((_, el) => {
        const teamInfo = $(el).text().trim();
        if (teamInfo && teamInfo.length < 200) {
          structuredAnalysis.team_settings[$(el).attr('class') || 'unknown'] = teamInfo;
        }
      });

      // Add structured analysis to dashboard info
      dashboardInfo.structured_analysis = structuredAnalysis;

      // Create TCREI-formatted response
      dashboardInfo.formatted_analysis = formatTCREIResponse({
        recommendationSummary: `Analyzed Cursor dashboard configuration. Found ${Object.keys(structuredAnalysis.org_settings).length} org settings, ${structuredAnalysis.feature_flags.length} feature flags, and team configuration.`,
        validatedSources: [
          {
            url: dashboardUrl,
            date: new Date().toISOString().split("T")[0],
            section: "Dashboard Configuration",
          },
        ],
        confidenceLevel: "Medium",
        confidenceReason: "Analysis based on HTML structure parsing. Some settings may require authenticated API access for complete accuracy.",
        configurationAnalysis: structuredAnalysis,
        limitations: [
          "HTML parsing may miss dynamically loaded settings",
          "Some settings may require API access for full details",
          "Feature flags may be stored in separate configuration",
        ],
        assumptions: [
          {
            assumption: "Dashboard HTML structure contains setting information",
            impact: "May miss settings loaded via JavaScript",
          },
        ],
        verificationRequired: [
          "Verify settings accuracy in Cursor dashboard UI",
          "Check for additional settings in Cursor API if available",
        ],
      });
    }

    return {
      success: true,
      ...dashboardInfo,
      content_length: response.data.length,
      note: requiresAuth
        ? "Dashboard requires authentication. Some content may not be accessible without login."
        : "Dashboard content fetched successfully",
    };
  } catch (error: any) {
    if (axios.isAxiosError(error)) {
      const status = error.response?.status;
      const isAuthError = status === 401 || status === 403;

      return {
        success: false,
        error: `Failed to fetch dashboard: ${error.message}`,
        status_code: status,
        authentication_required: isAuthError,
        orchestration_plan: isAuthError && promptSignin ? {
          steps: [
            {
              step: 1,
              action: "browser_navigate",
              tool: "browser_use__browser_navigate",
              params: { url: dashboardUrl },
              description: "Navigate to Cursor dashboard",
            },
            {
              step: 2,
              action: "user_takeover",
              tool: "USER_TAKEOVER_REQUIRED",
              params: {
                instruction: "Please sign in to Cursor dashboard using your Microsoft Edge SSO session.",
              },
              description: "User handles login/MFA manually",
              required: true,
            },
            {
              step: 3,
              action: "browser_snapshot",
              tool: "browser_use__browser_snapshot",
              params: {},
              description: "Capture authenticated dashboard state",
            },
          ],
          mcp_server: "browser_use",
        } : undefined,
        note: isAuthError && promptSignin
          ? "Authentication required. Use the orchestration_plan to access via Browser Use MCP with user takeover for login."
          : isAuthError
          ? "Authentication required. Enable browser_session or sign in manually."
          : "Check network connection and URL accessibility.",
        recommendation: isAuthError
          ? "Execute orchestration_plan using Browser Use MCP tools with user takeover for authentication"
          : "Check network and try again",
      };
    }
    return {
      success: false,
      error: error instanceof Error ? error.message : String(error),
      note:
        "Failed to access Cursor dashboard. If authentication is required, run with use_browser_session=true to get a browser-automation orchestration plan.",
    };
  }
}

export async function handleBrowsePage(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const url = args.url as string;
  const browserToolPrefix = (args?.browser_tool_prefix as string) || "mcp_cursor-ide-browser_";
  const action = (args.action as string) || "navigate";
  const extractSelector = args.extract_selector as string | undefined;
  const clickElement = args.click_element as string | undefined;
  const typeText = args.type_text as string | undefined;
  const requireAuth = (args.require_auth as boolean) || false;

  if (!url) {
    throw new Error("url is required");
  }

  const navigateTool = `${browserToolPrefix}browser_navigate`;
  const snapshotTool = `${browserToolPrefix}browser_snapshot`;
  const clickTool = `${browserToolPrefix}browser_click`;
  const typeTool = `${browserToolPrefix}browser_type`;

  // Return orchestration plan for browser automation
  const plan: any = {
    url,
    action,
    browser_tool_prefix: browserToolPrefix,
    steps: [],
  };

  // Step 1: Navigate
  plan.steps.push({
    step: 1,
    action: "browser_navigate",
    tool: navigateTool,
    params: { url },
    description: `Navigate to ${url}`,
  });

  // Step 2: Handle authentication if needed
  if (requireAuth) {
    plan.steps.push({
      step: 2,
      action: "user_takeover",
      tool: "USER_TAKEOVER_REQUIRED",
      params: {
        instruction: "Please complete any required authentication or login steps in the browser window.",
      },
      description: "User handles authentication manually",
      required: true,
    });
  }

  // Step 3: Perform requested action
  let currentStep = requireAuth ? 3 : 2;
  switch (action) {
    case "extract":
      if (!extractSelector) {
        throw new Error("extract_selector is required for extract action");
      }
      plan.steps.push({
        step: currentStep++,
        action: "browser_snapshot",
        tool: snapshotTool,
        params: {},
        description: "Capture page state; extract content from snapshot output",
      });
      break;

    case "click":
      if (!clickElement) {
        throw new Error("click_element is required for click action");
      }
      plan.steps.push({
        step: currentStep++,
        action: "browser_snapshot",
        tool: snapshotTool,
        params: {},
        description: "Capture page state to locate element",
      });
      plan.steps.push({
        step: currentStep++,
        action: "browser_click",
        tool: clickTool,
        params: {
          element: clickElement,
          ref: clickElement, // Simplified - actual ref comes from snapshot
        },
        description: `Click element: ${clickElement}`,
        note: "Use the element ref from snapshot to perform click",
      });
      break;

    case "type":
      if (!typeText) {
        throw new Error("type_text is required for type action");
      }
      plan.steps.push({
        step: currentStep++,
        action: "browser_snapshot",
        tool: snapshotTool,
        params: {},
        description: "Capture page state to locate input field",
      });
      plan.steps.push({
        step: currentStep++,
        action: "browser_type",
        tool: typeTool,
        params: {
          element: "input field or textarea",
          ref: "input", // Simplified - actual ref comes from snapshot
          text: typeText,
        },
        description: `Type text: ${typeText}`,
        note: "Use the element ref from snapshot to perform typing",
      });
      break;

    case "screenshot":
      plan.steps.push({
        step: currentStep++,
        action: "browser_snapshot",
        tool: snapshotTool,
        params: {},
        description: "Capture page snapshot (use snapshot output as evidence)",
      });
      break;

    case "navigate":
    default:
      // Just navigation, already handled in step 1
      plan.steps.push({
        step: currentStep++,
        action: "browser_snapshot",
        tool: snapshotTool,
        params: {},
        description: "Capture page state after navigation",
      });
      break;
  }

  return {
    success: true,
    message: "Browser automation orchestration plan generated",
    orchestration_plan: plan,
    note: "Execute these steps using browser MCP tools. The agent will pause for user takeover if authentication is required.",
    recommendation: "Use browser MCP tools to execute the orchestration plan",
  };
}

/**
 * Handle extract Confluence page using browser automation
 * Uses cursor-ide-browser MCP tools to navigate, authenticate, and extract content
 */
export async function handleExtractConfluencePage(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const url = args.url as string;
  const pageId = args.page_id as string | undefined;
  const spaceKey = args.space_key as string | undefined;
  const outputPath = args.output_path as string | undefined;
  const focusAreas = (args.focus_areas as string[]) || [];
  const requireAuth = (args.require_auth as boolean) !== false; // Default true

  if (!url) {
    throw new Error("url is required");
  }

  // Extract page ID and space from URL if not provided
  let extractedPageId = pageId;
  let extractedSpaceKey = spaceKey;

  if (!extractedPageId || !extractedSpaceKey) {
    // Parse URL: https://domain.atlassian.net/wiki/spaces/SPACE/pages/PAGE_ID/Title
    const urlMatch = url.match(/\/spaces\/([^\/]+)\/pages\/(\d+)/);
    if (urlMatch) {
      extractedSpaceKey = extractedSpaceKey || urlMatch[1];
      extractedPageId = extractedPageId || urlMatch[2];
    }
  }

  // Determine output path
  const defaultOutputPath = path.join(
    jarvisRoot,
    "Projects",
    "DI-Quality-Archive",
    "docs",
    "archive",
    "DI-Quality-Home-raw.md"
  );
  const finalOutputPath = outputPath
    ? path.isAbsolute(outputPath)
      ? outputPath
      : path.join(jarvisRoot, outputPath)
    : defaultOutputPath;

  // Create orchestration plan for browser automation
  const plan: any = {
    tool: "jarvis_extract_confluence_page",
    url,
    page_id: extractedPageId,
    space_key: extractedSpaceKey,
    output_path: finalOutputPath,
    focus_areas: focusAreas,
    require_auth: requireAuth,
    mcp_server: "cursor-ide-browser",
    steps: [],
    instructions: [],
  };

  // Step 1: Navigate to page
  plan.steps.push({
    step: 1,
    action: "browser_navigate",
    tool: "mcp_cursor-ide-browser_browser_navigate",
    params: { url },
    description: `Navigate to Confluence page: ${url}`,
    note: requireAuth
      ? "User may need to authenticate manually if not already logged in"
      : undefined,
  });

  // Step 2: Wait for page load
  plan.steps.push({
    step: 2,
    action: "browser_wait_for",
    tool: "mcp_cursor-ide-browser_browser_wait_for",
    params: { text: "DI Quality" },
    description: "Wait for page content to load",
  });

  // Step 3: Take snapshot to see page structure
  plan.steps.push({
    step: 3,
    action: "browser_snapshot",
    tool: "mcp_cursor-ide-browser_browser_snapshot",
    params: {},
    description: "Capture page structure for content extraction",
  });

  // Step 4: Extract main content
  plan.steps.push({
    step: 4,
    action: "extract_content",
    tool: "mcp_cursor-ide-browser_browser_snapshot",
    params: {},
    description: "Extract page content from accessibility snapshot",
    note: "Content will be extracted from the snapshot structure",
  });

  // Step 5: Save to file
  plan.steps.push({
    step: 5,
    action: "save_content",
    tool: "jarvis_write_file",
    params: {
      file_path: path.relative(jarvisRoot, finalOutputPath),
      content: "[Content will be extracted and saved here]",
    },
    description: `Save extracted content to ${path.relative(jarvisRoot, finalOutputPath)}`,
  });

  // Instructions for the agent
  plan.instructions = [
    "1. Use cursor-ide-browser MCP tools to navigate to the Confluence page",
    "2. If authentication is required, wait for user to authenticate manually",
    "3. Use browser_snapshot to capture the page structure",
    "4. Extract text content from the snapshot (look for main content area)",
    "5. Save the extracted content to the specified output path",
    "6. If focus_areas are specified, highlight those sections in the output",
  ];

  if (focusAreas.length > 0) {
    plan.instructions.push(
      `7. Pay special attention to sections related to: ${focusAreas.join(", ")}`
    );
  }

  // Return plan with metadata
  return {
    success: true,
    plan,
    metadata: {
      url,
      page_id: extractedPageId,
      space_key: extractedSpaceKey,
      output_path: finalOutputPath,
      focus_areas: focusAreas,
      extraction_method: "browser_automation",
      mcp_tools_required: [
        "mcp_cursor-ide-browser_browser_navigate",
        "mcp_cursor-ide-browser_browser_wait_for",
        "mcp_cursor-ide-browser_browser_snapshot",
      ],
      next_steps: [
        "Execute the browser automation steps using cursor-ide-browser MCP tools",
        "Extract content from the page snapshot",
        "Save content to the output file",
        "Run extraction script to categorize content",
      ],
    },
  };
}

export async function handleReviewCursorSettings(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const includeCloud = (args.include_cloud as boolean) || false;
  const cloudDashboardData = args.cloud_dashboard_data as any | undefined;
  const validateAlignment = (args.validate_alignment as boolean) !== false;

  // Import handleAnalyzeLocalSettings from tcrei-tools
  const { handleAnalyzeLocalSettings } = await import("./tcrei-tools.js");

  // Step 1: Analyze local settings
  const localAnalysis = await handleAnalyzeLocalSettings(
    {
      include_workspace: true,
      include_user: true,
    },
    jarvisRoot
  );

  const review: any = {
    success: true,
    local_settings: localAnalysis,
    reviewed_at: new Date().toISOString(),
  };

  // Step 2: Include cloud dashboard data if requested
  if (includeCloud || cloudDashboardData) {
    let cloudData = cloudDashboardData;

    if (!cloudData && includeCloud) {
      // Attempt to fetch dashboard data
      try {
        const dashboardResult = await handleAccessCursorDashboard(
          {
            extract_activity: true,
            extract_stats: true,
            use_browser_session: false,
            prompt_signin: false,
          },
          jarvisRoot
        );
        if (dashboardResult.success && !dashboardResult.authentication_required) {
          cloudData = dashboardResult;
        } else {
          review.cloud_note = "Cloud dashboard access requires authentication. Use jarvis_access_cursor_dashboard with use_browser_session=true to fetch cloud data.";
        }
      } catch (error) {
        review.cloud_error = error instanceof Error ? error.message : String(error);
        review.cloud_note = "Failed to fetch cloud dashboard data. Provide cloud_dashboard_data parameter or use jarvis_access_cursor_dashboard separately.";
      }
    }

    if (cloudData) {
      review.cloud_settings = {
        org_settings: cloudData.structured_analysis?.org_settings || {},
        feature_flags: cloudData.structured_analysis?.feature_flags || [],
        ai_model_settings: cloudData.structured_analysis?.ai_model_settings || {},
        team_settings: cloudData.structured_analysis?.team_settings || {},
      };
    }
  }

  // Step 3: Validate alignment if requested
  if (validateAlignment && review.cloud_settings) {
    const alignment: any = {
      aligned: true,
      discrepancies: [],
      recommendations: [],
    };

    // Check MCP server configuration alignment
    const localMcpServers = localAnalysis.findings?.find((f: any) => f.category === "mcp")?.servers || [];
    const cloudIntegrations = review.cloud_settings.feature_flags || [];

    // Example alignment checks (can be expanded)
    if (localMcpServers.length > 0) {
      alignment.checks = {
        mcp_servers_configured: localMcpServers.length,
        cloud_integrations_enabled: cloudIntegrations.length,
      };

      // Check if all local MCP servers should have corresponding cloud settings
      // This is a simplified check - can be expanded based on actual requirements
      if (localMcpServers.length > 0 && cloudIntegrations.length === 0) {
        alignment.discrepancies.push({
          type: "missing_cloud_integration",
          message: "Local MCP servers configured but no cloud integrations found in dashboard",
          severity: "medium",
        });
        alignment.aligned = false;
      }
    }

    review.alignment_validation = alignment;
  }

  // Format as TCREI response
  const { formatTCREIResponse } = await import("./tcrei-tools.js");
  review.formatted_review = formatTCREIResponse({
    recommendationSummary: `Reviewed Cursor settings. Found ${localAnalysis.findings?.length || 0} local configuration items${review.cloud_settings ? ` and ${Object.keys(review.cloud_settings.org_settings || {}).length} cloud settings` : ""}.${review.alignment_validation && !review.alignment_validation.aligned ? ` ${review.alignment_validation.discrepancies.length} alignment discrepancies found.` : " Settings appear aligned."}`,
    validatedSources: [
      {
        url: "Local Cursor configuration files",
        date: new Date().toISOString().split("T")[0],
        section: "MCP and workspace settings",
      },
    ],
    confidenceLevel: review.cloud_settings ? "High" : "Medium",
    confidenceReason: review.cloud_settings
      ? "Analysis includes both local and cloud settings"
      : "Analysis based on local settings only. Cloud dashboard data not included.",
    configurationAnalysis: {
      local: localAnalysis,
      cloud: review.cloud_settings,
      alignment: review.alignment_validation,
    },
    limitations: [
      "Cloud settings analysis requires authenticated dashboard access",
      "Some settings may be dynamically loaded via JavaScript",
    ],
  });

  return review;
}

/**
 * Handle chat history access by chat ID
 * Searches Cursor's local storage for conversation history
 */
export async function handleAccessChatHistory(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const chatId = args.chat_id as string;
  const includeMetadata = (args?.include_metadata as boolean) !== false;
  const format = (args?.format as string) || "json";

  if (!chatId) {
    return {
      success: false,
      error: "chat_id is required",
    };
  }

  // Validate chat ID format (UUID)
  const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  if (!uuidRegex.test(chatId)) {
    return {
      success: false,
      error: `Invalid chat ID format: ${chatId}. Expected UUID format (e.g., 8aa5668d-f2f6-4c0e-85d4-09efe9a88c42)`,
    };
  }

  // Determine Cursor storage paths based on OS
  const os = process.platform;
  let cursorStoragePath: string;
  let stateDbPath: string;
  let storageJsonPath: string;

  if (os === "linux") {
    cursorStoragePath = path.join(process.env.HOME || "", ".config", "Cursor", "User", "globalStorage");
    stateDbPath = path.join(cursorStoragePath, "state.vscdb");
    storageJsonPath = path.join(cursorStoragePath, "storage.json");
  } else if (os === "darwin") {
    cursorStoragePath = path.join(process.env.HOME || "", "Library", "Application Support", "Cursor", "User", "globalStorage");
    stateDbPath = path.join(cursorStoragePath, "state.vscdb");
    storageJsonPath = path.join(cursorStoragePath, "storage.json");
  } else if (os === "win32") {
    const appData = process.env.APPDATA || "";
    cursorStoragePath = path.join(appData, "Cursor", "User", "globalStorage");
    stateDbPath = path.join(cursorStoragePath, "state.vscdb");
    storageJsonPath = path.join(cursorStoragePath, "storage.json");
  } else {
    return {
      success: false,
      error: `Unsupported operating system: ${os}`,
    };
  }

  const result: any = {
    success: false,
    chat_id: chatId,
    searched_paths: {
      state_db: stateDbPath,
      storage_json: storageJsonPath,
    },
  };

  try {
    // Method 1: Try to read from storage.json (if chat history is stored there)
    try {
      const storageContent = await fs.readFile(storageJsonPath, "utf-8");
      const storage = JSON.parse(storageContent);

      // Search for chat ID in storage object
      const chatHistory = findChatInStorage(storage, chatId);
      if (chatHistory) {
        result.success = true;
        result.source = "storage.json";
        result.conversation = formatConversation(chatHistory, format, includeMetadata);
        return result;
      }
    } catch (error) {
      // storage.json might not exist or be readable - continue to next method
      result.storage_json_error = error instanceof Error ? error.message : String(error);
    }

    // Method 2: Try to query SQLite database (state.vscdb)
    try {
      // Check if database exists
      await fs.access(stateDbPath);

      // Try to use sqlite3 via child process (better compatibility)
      const sqlite3Cmd = await execAsync(`which sqlite3`).catch(() => ({ stdout: "" }));
      if (sqlite3Cmd.stdout.trim()) {
        // Use sqlite3 command-line tool
        const query = `SELECT key, value FROM ItemTable WHERE key LIKE '%${chatId}%' OR value LIKE '%${chatId}%' LIMIT 100;`;
        const { stdout } = await execAsync(`sqlite3 "${stateDbPath}" "${query}"`);

        if (stdout.trim()) {
          const lines = stdout.trim().split("\n");
          const chatData: any = {};

          for (const line of lines) {
            const [key, ...valueParts] = line.split("|");
            const value = valueParts.join("|");
            try {
              chatData[key] = JSON.parse(value);
            } catch {
              chatData[key] = value;
            }
          }

          result.success = true;
          result.source = "state.vscdb";
          result.raw_data = chatData;
          result.conversation = formatConversation(chatData, format, includeMetadata);
          return result;
        }
      } else {
        // Try using better-sqlite3 if available (would need to be added as dependency)
        result.sqlite_note = "sqlite3 command not found. Install sqlite3 package or use Node.js sqlite3 library.";
      }
    } catch (error) {
      result.state_db_error = error instanceof Error ? error.message : String(error);
    }

    // Method 3: Search in workspace-specific storage
    try {
      const workspaceStoragePath = path.join(process.cwd(), ".cursor", "chat-history");
      const chatFile = path.join(workspaceStoragePath, `${chatId}.json`);

      const chatContent = await fs.readFile(chatFile, "utf-8");
      const chatData = JSON.parse(chatContent);

      result.success = true;
      result.source = "workspace_storage";
      result.conversation = formatConversation(chatData, format, includeMetadata);
      return result;
    } catch (error) {
      result.workspace_storage_error = error instanceof Error ? error.message : String(error);
    }

    // If we get here, chat was not found
    result.error = `Chat history not found for chat ID: ${chatId}`;
    result.suggestions = [
      "Verify the chat ID is correct",
      "Check if the chat exists in Cursor's storage",
      "Try accessing the chat directly in Cursor to verify it exists",
      "Chat history may be stored in a different location or format",
    ];

    return result;
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : String(error),
      chat_id: chatId,
    };
  }
}

/**
 * Helper function to search for chat ID in storage object
 */
function findChatInStorage(storage: any, chatId: string): any {
  // Recursively search for chat ID in storage object
  const search = (obj: any, targetId: string, path: string[] = []): any => {
    if (typeof obj !== "object" || obj === null) {
      return null;
    }

    // Check if this object contains the chat ID
    const objStr = JSON.stringify(obj);
    if (objStr.includes(targetId)) {
      // Found potential match - check if it's actually the chat ID
      if (obj.id === targetId || obj.chatId === targetId || obj.chat_id === targetId) {
        return obj;
      }

      // Search nested objects
      for (const [key, value] of Object.entries(obj)) {
        if (typeof value === "object" && value !== null) {
          const found = search(value, targetId, [...path, key]);
          if (found) return found;
        }
      }
    }

    return null;
  };

  return search(storage, chatId);
}

/**
 * Format conversation data into requested format
 */
function formatConversation(data: any, format: string, includeMetadata: boolean): any {
  if (format === "json") {
    return {
      messages: extractMessages(data),
      metadata: includeMetadata ? extractMetadata(data) : undefined,
      raw_data: includeMetadata ? data : undefined,
    };
  } else if (format === "markdown") {
    return formatAsMarkdown(data, includeMetadata);
  } else if (format === "text") {
    return formatAsText(data, includeMetadata);
  }

  return data;
}

/**
 * Extract messages from conversation data
 */
function extractMessages(data: any): any[] {
  const messages: any[] = [];

  if (Array.isArray(data.messages)) {
    return data.messages;
  }

  if (data.conversation && Array.isArray(data.conversation)) {
    return data.conversation;
  }

  if (data.messages && typeof data.messages === "object") {
    return Object.values(data.messages);
  }

  // Try to find messages in nested structure
  const findMessages = (obj: any): any[] => {
    if (Array.isArray(obj) && obj.length > 0 && obj[0].role) {
      return obj;
    }

    if (typeof obj === "object" && obj !== null) {
      for (const value of Object.values(obj)) {
        if (Array.isArray(value) && value.length > 0) {
          const found = findMessages(value);
          if (found.length > 0) return found;
        }
      }
    }

    return [];
  };

  return findMessages(data);
}

/**
 * Extract metadata from conversation data
 */
function extractMetadata(data: any): any {
  return {
    chat_id: data.id || data.chatId || data.chat_id,
    created_at: data.createdAt || data.created_at || data.timestamp,
    updated_at: data.updatedAt || data.updated_at,
    model: data.model || data.model_name,
    title: data.title || data.name,
    message_count: extractMessages(data).length,
  };
}

/**
 * Format conversation as markdown
 */
function formatAsMarkdown(data: any, includeMetadata: boolean): string {
  const messages = extractMessages(data);
  const metadata = includeMetadata ? extractMetadata(data) : null;

  let markdown = "";

  if (metadata) {
    markdown += `# Chat History\n\n`;
    markdown += `**Chat ID:** ${metadata.chat_id}\n`;
    if (metadata.title) markdown += `**Title:** ${metadata.title}\n`;
    if (metadata.created_at) markdown += `**Created:** ${metadata.created_at}\n`;
    if (metadata.model) markdown += `**Model:** ${metadata.model}\n`;
    markdown += `\n---\n\n`;
  }

  messages.forEach((msg: any, index: number) => {
    const role = msg.role || msg.type || "unknown";
    const content = msg.content || msg.text || msg.message || "";
    const timestamp = msg.timestamp || msg.created_at || "";

    markdown += `## ${role.charAt(0).toUpperCase() + role.slice(1)} ${index + 1}\n\n`;
    if (timestamp && includeMetadata) {
      markdown += `*${timestamp}*\n\n`;
    }
    markdown += `${content}\n\n`;
    markdown += `---\n\n`;
  });

  return markdown;
}

/**
 * Format conversation as plain text
 */
function formatAsText(data: any, includeMetadata: boolean): string {
  const messages = extractMessages(data);
  const metadata = includeMetadata ? extractMetadata(data) : null;

  let text = "";

  if (metadata) {
    text += `Chat History - ${metadata.chat_id}\n`;
    if (metadata.title) text += `Title: ${metadata.title}\n`;
    if (metadata.created_at) text += `Created: ${metadata.created_at}\n`;
    if (metadata.model) text += `Model: ${metadata.model}\n`;
    text += `\n`;
  }

  messages.forEach((msg: any, index: number) => {
    const role = msg.role || msg.type || "unknown";
    const content = msg.content || msg.text || msg.message || "";
    const timestamp = msg.timestamp || msg.created_at || "";

    text += `[${role.toUpperCase()}]`;
    if (timestamp && includeMetadata) {
      text += ` [${timestamp}]`;
    }
    text += `\n${content}\n\n`;
  });

  return text;
}

/**
 * HANDOFF TOOL HANDLERS
 */

/**
 * Create structured context package for agent handoff
 */
export async function handleCreateAgentContext(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const agentId = args.agent_id as string;
  const task = args.task as string;
  const model = (args.model as string) || "auto";
  const contextFiles = (args.context_files as string[]) || [];
  const complianceFrameworks = (args.compliance_frameworks as string[]) || [];
  const deliverableSpec = args.deliverable_spec as string | undefined;
  const qaModel = args.qa_model as string | undefined;
  const deadline = args.deadline as string | undefined;
  const projectName = args.project_name as string | undefined;
  const handoffReason = (args.handoff_reason as string) || "manual";
  const currentStatus = args.current_status as string | undefined;

  if (!agentId || !task) {
    throw new Error("agent_id and task are required");
  }

  // Get current time
  const timeInfo = await getCurrentTime(jarvisRoot);

  // Select model if auto
  let selectedModel = model;
  if (model === "auto") {
    const router = getModelRouter();
    // Determine task type from task description
    const taskType = task.toLowerCase().includes("documentation")
      ? "creative_writing"
      : task.toLowerCase().includes("code") || task.toLowerCase().includes("implement")
      ? "code_generation"
      : task.toLowerCase().includes("analyze") || task.toLowerCase().includes("review")
      ? "complex_reasoning"
      : "code_generation";
    selectedModel = router.getModelForTask(taskType, undefined, projectName);
  }

  // Select QA model if not provided
  let selectedQaModel = qaModel;
  if (!selectedQaModel) {
    const router = getModelRouter();
    // QA should use different model - prefer GPT-4o or Claude Opus for validation
    const qaModels = ["gpt-4o", "claude-3-opus", "claude-3-5-sonnet"];
    selectedQaModel = qaModels.find((m) => m !== selectedModel) || qaModels[0];
  }

  // Create context package structure
  const contextPackage = {
    agent_id: agentId,
    task: task,
    model: selectedModel,
    qa_model: selectedQaModel,
    context_files: contextFiles,
    compliance_frameworks: complianceFrameworks.length > 0
      ? complianceFrameworks
      : utils.getComplianceFrameworks(projectName || "security"),
    deliverable_spec: deliverableSpec || "See task description",
    deadline: deadline || undefined,
    project_name: projectName || undefined,
    handoff_reason: handoffReason,
    current_status: currentStatus || "in_progress",
    created_at: timeInfo.iso_datetime,
    created_date: timeInfo.iso_date,
    version: "1.0",
  };

  // Save context package to Shared-Outputs
  const handoffDir = path.join(jarvisRoot, "Shared-Outputs", "handoffs");
  await fs.mkdir(handoffDir, { recursive: true });

  const packageFileName = `context-${agentId}-${Date.now()}.json`;
  const packagePath = path.join(handoffDir, packageFileName);
  await fs.writeFile(packagePath, JSON.stringify(contextPackage, null, 2), "utf-8");

  // Create handoff document (markdown format for readability)
  const handoffDoc = `# Agent Handoff Context Package

**Agent ID:** ${agentId}
**Created:** ${timeInfo.readable_datetime}
**Handoff Reason:** ${handoffReason}
**Model:** ${selectedModel}
**QA Model:** ${selectedQaModel}

---

## Task Description

${task}

---

## Current Status

${currentStatus || "In Progress"}

---

## Context Files

${contextFiles.length > 0
    ? contextFiles.map((f) => `- ${f}`).join("\n")
    : "No specific context files provided"}

---

## Compliance Frameworks

${contextPackage.compliance_frameworks.map((f) => `- ${f}`).join("\n")}

---

## Deliverable Specification

${deliverableSpec || "See task description above"}

---

## Next Steps

1. Review this handoff document
2. Load context files listed above
3. Begin task execution
4. Create deliverable according to specification
5. Use \`jarvis_receive_agent_deliverable\` when complete

---

**Context Package JSON:** \`${packagePath}\`
`;

  const handoffDocPath = path.join(handoffDir, `handoff-${agentId}-${Date.now()}.md`);
  await fs.writeFile(handoffDocPath, handoffDoc, "utf-8");

  return {
    success: true,
    agent_id: agentId,
    context_package_path: packagePath,
    handoff_document_path: handoffDocPath,
    model: selectedModel,
    qa_model: selectedQaModel,
    created_at: timeInfo.iso_datetime,
    message: "Context package created successfully",
  };
}

/**
 * Handoff context to another agent with automatic detection
 */
export async function handleHandoffToAgent(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const contextPackagePath = args.context_package_path as string;
  const targetAgentType = args.target_agent_type as string;
  const targetAgentName = args.target_agent_name as string | undefined;
  const workspacePath = args.workspace_path as string | undefined;
  const autoDetectHandoff = (args.auto_detect_handoff as boolean) !== false;
  const estimatedTokensUsed = args.estimated_tokens_used as number | undefined;
  const contextWindowSize = (args.context_window_size as number) || 200000;
  const taskCompletionStatus = (args.task_completion_status as string) || "in_progress";

  if (!contextPackagePath || !targetAgentType) {
    throw new Error("context_package_path and target_agent_type are required");
  }

  // Read context package
  const fullPackagePath = path.isAbsolute(contextPackagePath)
    ? contextPackagePath
    : path.join(jarvisRoot, contextPackagePath);
  const contextPackageContent = await fs.readFile(fullPackagePath, "utf-8");
  const contextPackage = JSON.parse(contextPackageContent);

  // Auto-detect handoff if requested
  let handoffNeeded = false;
  let handoffReason = contextPackage.handoff_reason || "manual";
  let detectedIssues: string[] = [];

  if (autoDetectHandoff) {
    // Check context window exhaustion
    if (estimatedTokensUsed !== undefined) {
      const usagePercent = (estimatedTokensUsed / contextWindowSize) * 100;
      if (usagePercent >= 85) {
        handoffNeeded = true;
        handoffReason = "context_window_exhausted";
        detectedIssues.push(
          `Context window usage at ${usagePercent.toFixed(1)}% (${estimatedTokensUsed}/${contextWindowSize} tokens)`
        );
      }
    }

    // Check task completion
    if (taskCompletionStatus === "complete") {
      handoffNeeded = true;
      if (handoffReason === "manual") {
        handoffReason = "task_complete";
      }
      detectedIssues.push("Task marked as complete");
    }

    // Determine target agent type based on handoff reason
    if (handoffReason === "task_complete" && targetAgentType === "working") {
      // Task complete from working agent -> handoff to QA
      const suggestedType: string = "qa";
      if (targetAgentType !== suggestedType) {
        detectedIssues.push(
          `Task complete - suggesting handoff to QA agent instead of ${targetAgentType}`
        );
      }
    }
  }

  // Generate agent name if not provided
  const agentName =
    targetAgentName ||
    `${targetAgentType}-agent-${contextPackage.agent_id}-${Date.now()}`;

  // Determine workspace path
  const agentWorkspacePath =
    workspacePath ||
    path.join(
      jarvisRoot,
      "Projects",
      contextPackage.project_name || "handoff-agents",
      agentName
    );

  // Create agent workspace
  await fs.mkdir(agentWorkspacePath, { recursive: true });

  // Copy context files to workspace
  const copiedFiles: string[] = [];
  for (const filePath of contextPackage.context_files || []) {
    try {
      const fullFilePath = path.isAbsolute(filePath)
        ? filePath
        : path.join(jarvisRoot, filePath);
      const fileName = path.basename(fullFilePath);
      const destPath = path.join(agentWorkspacePath, fileName);
      await fs.copyFile(fullFilePath, destPath);
      copiedFiles.push(destPath);
    } catch (error) {
      // File might not exist or be inaccessible - continue
      console.error(`Failed to copy context file ${filePath}: ${error}`);
    }
  }

  // Create .cursorrules file for agent
  const cursorRules = `# ${agentName} Configuration

## Agent Identity
**Agent Name:** ${agentName}
**Agent Type:** ${targetAgentType}
**Model:** ${contextPackage.model}
**Project:** ${contextPackage.project_name || "N/A"}
**Handoff Reason:** ${handoffReason}

## Model Configuration
AGENT_MODEL="${contextPackage.model}"

## Workspace Configuration
WORKSPACE_PATH="${agentWorkspacePath}"
CONTEXT_ISOLATION="STRICT"

## Task
${contextPackage.task}

## Deliverable Specification
${contextPackage.deliverable_spec}

## Compliance Frameworks
${contextPackage.compliance_frameworks.join(", ")}

## Context Files
${copiedFiles.map((f) => `- ${f}`).join("\n")}

## Handoff Information
**Source Agent ID:** ${contextPackage.agent_id}
**Handoff Date:** ${contextPackage.created_at}
**Handoff Reason:** ${handoffReason}
${detectedIssues.length > 0 ? `**Detected Issues:**\n${detectedIssues.map((i) => `- ${i}`).join("\n")}` : ""}

## Responsibilities
- Complete the assigned task
- Follow deliverable specification
- Ensure compliance with required frameworks
- Use \`jarvis_receive_agent_deliverable\` when task is complete
`;

  const rulesPath = path.join(agentWorkspacePath, ".cursorrules");
  await fs.writeFile(rulesPath, cursorRules, "utf-8");

  // Copy context package to workspace
  const workspacePackagePath = path.join(agentWorkspacePath, "context-package.json");
  await fs.writeFile(workspacePackagePath, contextPackageContent, "utf-8");

  // Create handoff status file
  const statusFile = {
    agent_id: agentName,
    agent_type: targetAgentType,
    status: "initialized",
    handoff_reason: handoffReason,
    workspace_path: agentWorkspacePath,
    context_package_path: workspacePackagePath,
    created_at: new Date().toISOString(),
    detected_issues: detectedIssues,
    model: contextPackage.model,
    qa_model: contextPackage.qa_model,
  };

  const statusPath = path.join(agentWorkspacePath, "handoff-status.json");
  await fs.writeFile(statusPath, JSON.stringify(statusFile, null, 2), "utf-8");

  // Update main handoff tracking
  const handoffTrackingPath = path.join(jarvisRoot, "Shared-Outputs", "handoffs", "handoff-tracking.json");
  let tracking: any = { handoffs: [] };
  try {
    const trackingContent = await fs.readFile(handoffTrackingPath, "utf-8");
    tracking = JSON.parse(trackingContent);
  } catch {
    // File doesn't exist - create new
  }

  tracking.handoffs.push({
    from_agent: contextPackage.agent_id,
    to_agent: agentName,
    handoff_reason: handoffReason,
    timestamp: new Date().toISOString(),
    workspace_path: agentWorkspacePath,
  });

  await fs.mkdir(path.dirname(handoffTrackingPath), { recursive: true });
  await fs.writeFile(handoffTrackingPath, JSON.stringify(tracking, null, 2), "utf-8");

  return {
    success: true,
    agent_name: agentName,
    agent_type: targetAgentType,
    workspace_path: agentWorkspacePath,
    context_package_path: workspacePackagePath,
    handoff_status_path: statusPath,
    handoff_reason: handoffReason,
    detected_issues: detectedIssues,
    handoff_needed: handoffNeeded,
    model: contextPackage.model,
    qa_model: contextPackage.qa_model,
    copied_files: copiedFiles,
    message: `Agent ${agentName} initialized and ready for handoff`,
  };
}

/**
 * Receive structured deliverable from agent
 */
export async function handleReceiveAgentDeliverable(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const deliverablePath = args.deliverable_path as string;
  const agentId = args.agent_id as string;
  const validateFormat = (args.validate_format as boolean) !== false;
  const triggerQa = (args.trigger_qa as boolean) !== false;
  const updateProjectStatus = (args.update_project_status as boolean) !== false;

  if (!deliverablePath || !agentId) {
    throw new Error("deliverable_path and agent_id are required");
  }

  const fullDeliverablePath = path.isAbsolute(deliverablePath)
    ? deliverablePath
    : path.join(jarvisRoot, deliverablePath);

  // Read deliverable
  let deliverableContent: string;
  let deliverableStats: any;
  try {
    deliverableContent = await fs.readFile(fullDeliverablePath, "utf-8");
    const stats = await fs.stat(fullDeliverablePath);
    deliverableStats = {
      size: stats.size,
      modified: stats.mtime.toISOString(),
      path: fullDeliverablePath,
    };
  } catch (error) {
    throw new Error(
      `Failed to read deliverable: ${error instanceof Error ? error.message : String(error)}`
    );
  }

  // Validate format if requested
  const validation: any = {
    valid: true,
    issues: [],
  };

  if (validateFormat) {
    // Basic validation checks
    if (deliverableContent.length === 0) {
      validation.valid = false;
      validation.issues.push("Deliverable is empty");
    }

    // Check for markdown structure if .md file
    if (fullDeliverablePath.endsWith(".md")) {
      if (!deliverableContent.includes("#")) {
        validation.issues.push("Markdown file missing headers");
      }
    }

    // Check for required sections (if deliverable spec exists)
    // This would be enhanced based on actual deliverable specifications
  }

  // Get agent status
  const agentStatusPath = path.join(
    path.dirname(fullDeliverablePath),
    "handoff-status.json"
  );
  let agentStatus: any = {};
  try {
    const statusContent = await fs.readFile(agentStatusPath, "utf-8");
    agentStatus = JSON.parse(statusContent);
  } catch {
    // Status file might not exist
  }

  // Update agent status
  agentStatus.status = "deliverable_received";
  agentStatus.deliverable_path = fullDeliverablePath;
  agentStatus.deliverable_received_at = new Date().toISOString();
  agentStatus.validation = validation;

  await fs.writeFile(agentStatusPath, JSON.stringify(agentStatus, null, 2), "utf-8");

  // Automatically trigger QA handoff if requested and deliverable is valid
  let qaHandoff: any = null;
  if (triggerQa && validation.valid) {
    // Get QA model from agent status or use default
    const qaModel = agentStatus.qa_model || (() => {
      const router = getModelRouter();
      // QA should use different model - prefer GPT-4o or Claude Opus for validation
      const qaModels = ["gpt-4o", "claude-3-opus", "claude-3-5-sonnet"];
      return qaModels[0];
    })();

    // Create QA context package
    const qaContextResult = await handleCreateAgentContext(
      {
        agent_id: `qa-${agentId}-${Date.now()}`,
        task: `QA validation of deliverable from ${agentId}. Review and validate the deliverable according to the original specification. Check for completeness, accuracy, compliance with frameworks, and adherence to deliverable requirements.`,
        model: qaModel,
        context_files: [fullDeliverablePath],
        deliverable_spec: `Validate deliverable from ${agentId} according to original specification. Check for: 1) Completeness, 2) Accuracy, 3) Compliance with required frameworks, 4) Adherence to deliverable requirements.`,
        handoff_reason: "task_complete",
        current_status: "deliverable_received",
        project_name: agentStatus.project_name,
        compliance_frameworks: agentStatus.compliance_frameworks || [],
      },
      jarvisRoot
    );

    // Automatically execute handoff to QA agent
    const qaHandoffResult = await handleHandoffToAgent(
      {
        context_package_path: qaContextResult.context_package_path,
        target_agent_type: "qa",
        auto_detect_handoff: false, // Already detected
        task_completion_status: "complete",
      },
      jarvisRoot
    );

    qaHandoff = {
      success: true,
      executed: true,
      qa_agent_name: qaHandoffResult.agent_name,
      qa_workspace_path: qaHandoffResult.workspace_path,
      model: qaModel,
      message: "QA agent automatically initialized and ready for validation",
    };
  }

  // Update project status if requested
  let projectStatusUpdate: any = null;
  if (updateProjectStatus && agentStatus.project_name) {
    // This would update project status files
    // For now, just note that update is needed
    projectStatusUpdate = {
      project_name: agentStatus.project_name,
      status: "deliverable_received",
      message: "Project status update needed - check project status files",
    };
  }

  return {
    success: true,
    agent_id: agentId,
    deliverable_path: fullDeliverablePath,
    deliverable_stats: deliverableStats,
    validation: validation,
    agent_status_updated: true,
    qa_handoff: qaHandoff,
    project_status_update: projectStatusUpdate,
    message: qaHandoff?.executed
      ? `Deliverable received and QA agent automatically initialized: ${qaHandoff.qa_agent_name}`
      : validation.valid
      ? "Deliverable received and validated successfully"
      : "Deliverable received but validation issues found",
  };
}

/**
 * Track agent status and monitor for automatic handoffs
 */
export async function handleTrackAgentStatus(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const agentId = args.agent_id as string;
  const status = args.status as string | undefined;
  const estimatedTokens = args.estimated_tokens as number | undefined;
  const contextWindowSize = (args.context_window_size as number) || 200000;
  const taskProgress = args.task_progress as number | undefined;
  const deliverablePath = args.deliverable_path as string | undefined;

  if (!agentId) {
    throw new Error("agent_id is required");
  }

  // Find agent status file
  const handoffDir = path.join(jarvisRoot, "Shared-Outputs", "handoffs");
  const statusFiles = await fs.readdir(handoffDir).catch(() => []);
  let agentStatusPath: string | null = null;

  for (const file of statusFiles) {
    if (file.includes(agentId) && file.endsWith("status.json")) {
      agentStatusPath = path.join(handoffDir, file);
      break;
    }
  }

  // If status file not found, check workspace
  if (!agentStatusPath) {
    // Try to find in Projects directories
    const projectsDir = path.join(jarvisRoot, "Projects");
    try {
      const projects = await fs.readdir(projectsDir);
      for (const project of projects) {
        const projectPath = path.join(projectsDir, project);
        const statusFile = path.join(projectPath, agentId, "handoff-status.json");
        try {
          await fs.access(statusFile);
          agentStatusPath = statusFile;
          break;
        } catch {
          // Continue searching
        }
      }
    } catch {
      // Projects dir might not exist
    }
  }

  let agentStatus: any = {
    agent_id: agentId,
    status: status || "active",
    last_updated: new Date().toISOString(),
  };

  // Load existing status if found
  if (agentStatusPath) {
    try {
      const existingStatus = await fs.readFile(agentStatusPath, "utf-8");
      agentStatus = { ...JSON.parse(existingStatus), ...agentStatus };
    } catch {
      // Use new status
    }
  }

  // Update status fields
  if (estimatedTokens !== undefined) {
    agentStatus.estimated_tokens = estimatedTokens;
    agentStatus.context_window_size = contextWindowSize;
    agentStatus.context_window_usage_percent = (estimatedTokens / contextWindowSize) * 100;
  }

  if (taskProgress !== undefined) {
    agentStatus.task_progress = taskProgress;
  }

  if (deliverablePath) {
    agentStatus.deliverable_path = deliverablePath;
  }

  // Determine if handoff is needed
  const handoffRecommendation: any = {
    needed: false,
    reason: null,
    urgency: "low",
    recommendations: [],
  };

  // Check context window exhaustion
  if (estimatedTokens !== undefined) {
    const usagePercent = (estimatedTokens / contextWindowSize) * 100;
    if (usagePercent >= 90) {
      handoffRecommendation.needed = true;
      handoffRecommendation.reason = "context_window_exhausted";
      handoffRecommendation.urgency = "critical";
      handoffRecommendation.recommendations.push(
        `Immediate handoff recommended - context window at ${usagePercent.toFixed(1)}%`
      );
    } else if (usagePercent >= 80) {
      handoffRecommendation.needed = true;
      handoffRecommendation.reason = "context_window_exhausted";
      handoffRecommendation.urgency = "high";
      handoffRecommendation.recommendations.push(
        `Handoff recommended soon - context window at ${usagePercent.toFixed(1)}%`
      );
    }
  }

  // Check task completion
  if (status === "completed" || (taskProgress !== undefined && taskProgress >= 100)) {
    handoffRecommendation.needed = true;
    handoffRecommendation.reason = "task_complete";
    handoffRecommendation.urgency = "medium";
    handoffRecommendation.recommendations.push("Task complete - handoff to QA agent recommended");
  }

  // Save updated status
  if (!agentStatusPath) {
    agentStatusPath = path.join(handoffDir, `${agentId}-status.json`);
    await fs.mkdir(handoffDir, { recursive: true });
  }

  agentStatus.handoff_recommendation = handoffRecommendation;
  await fs.writeFile(agentStatusPath, JSON.stringify(agentStatus, null, 2), "utf-8");

  // AUTOMATIC HANDOFF EXECUTION - No user prompt required
  let automaticHandoff: any = null;
  if (handoffRecommendation.needed && handoffRecommendation.urgency === "critical") {
    // Critical handoff (context window exhausted) - execute immediately
    try {
      // Determine target agent type based on reason
      let targetAgentType = "working";
      if (handoffRecommendation.reason === "task_complete") {
        targetAgentType = "qa";
      }

      // Get context files from agent status
      const contextFiles = agentStatus.context_files || [];
      if (agentStatus.deliverable_path) {
        contextFiles.push(agentStatus.deliverable_path);
      }

      // Create context package automatically
      const contextResult = await handleCreateAgentContext(
        {
          agent_id: `${agentId}-continuation-${Date.now()}`,
          task: agentStatus.task || "Continue previous task",
          model: "auto",
          context_files: contextFiles,
          handoff_reason: handoffRecommendation.reason,
          current_status: agentStatus.status || "in_progress",
          project_name: agentStatus.project_name,
          compliance_frameworks: agentStatus.compliance_frameworks || [],
          deliverable_spec: agentStatus.deliverable_spec || "Continue task from previous agent",
        },
        jarvisRoot
      );

      // Execute handoff automatically
      const handoffResult = await handleHandoffToAgent(
        {
          context_package_path: contextResult.context_package_path,
          target_agent_type: targetAgentType,
          auto_detect_handoff: false, // Already detected
          estimated_tokens_used: estimatedTokens,
          context_window_size: contextWindowSize,
          task_completion_status: handoffRecommendation.reason === "task_complete" ? "complete" : "in_progress",
        },
        jarvisRoot
      );

      automaticHandoff = {
        executed: true,
        reason: handoffRecommendation.reason,
        new_agent_name: handoffResult.agent_name,
        new_agent_workspace: handoffResult.workspace_path,
        message: `Automatic handoff executed: ${handoffResult.agent_name} initialized and ready to continue task`,
      };
    } catch (error) {
      automaticHandoff = {
        executed: false,
        error: error instanceof Error ? error.message : String(error),
        message: "Automatic handoff attempted but failed - manual intervention may be required",
      };
    }
  } else if (handoffRecommendation.needed && handoffRecommendation.urgency === "high") {
    // High urgency (80-90% usage) - execute handoff proactively
    try {
      const contextFiles = agentStatus.context_files || [];
      if (agentStatus.deliverable_path) {
        contextFiles.push(agentStatus.deliverable_path);
      }

      const contextResult = await handleCreateAgentContext(
        {
          agent_id: `${agentId}-continuation-${Date.now()}`,
          task: agentStatus.task || "Continue previous task",
          model: "auto",
          context_files: contextFiles,
          handoff_reason: handoffRecommendation.reason,
          current_status: agentStatus.status || "in_progress",
          project_name: agentStatus.project_name,
          compliance_frameworks: agentStatus.compliance_frameworks || [],
          deliverable_spec: agentStatus.deliverable_spec || "Continue task from previous agent",
        },
        jarvisRoot
      );

      const handoffResult = await handleHandoffToAgent(
        {
          context_package_path: contextResult.context_package_path,
          target_agent_type: "working",
          auto_detect_handoff: false,
          estimated_tokens_used: estimatedTokens,
          context_window_size: contextWindowSize,
          task_completion_status: "in_progress",
        },
        jarvisRoot
      );

      automaticHandoff = {
        executed: true,
        reason: handoffRecommendation.reason,
        new_agent_name: handoffResult.agent_name,
        new_agent_workspace: handoffResult.workspace_path,
        message: `Proactive handoff executed: ${handoffResult.agent_name} initialized to prevent context window exhaustion`,
      };
    } catch (error) {
      automaticHandoff = {
        executed: false,
        error: error instanceof Error ? error.message : String(error),
        message: "Proactive handoff attempted but failed",
      };
    }
  } else if (handoffRecommendation.needed && handoffRecommendation.reason === "task_complete") {
    // Task complete - automatically handoff to QA
    try {
      const contextFiles = agentStatus.context_files || [];
      if (agentStatus.deliverable_path) {
        contextFiles.push(agentStatus.deliverable_path);
      }

      // Get QA model
      const router = getModelRouter();
      const qaModels = ["gpt-4o", "claude-3-opus", "claude-3-5-sonnet"];
      const qaModel = qaModels[0];

      const contextResult = await handleCreateAgentContext(
        {
          agent_id: `qa-${agentId}-${Date.now()}`,
          task: `QA validation of completed task from ${agentId}. Review and validate the deliverable according to the original specification.`,
          model: qaModel,
          context_files: contextFiles,
          handoff_reason: "task_complete",
          current_status: "task_complete",
          project_name: agentStatus.project_name,
          compliance_frameworks: agentStatus.compliance_frameworks || [],
          deliverable_spec: `Validate deliverable from ${agentId} according to original specification`,
        },
        jarvisRoot
      );

      const handoffResult = await handleHandoffToAgent(
        {
          context_package_path: contextResult.context_package_path,
          target_agent_type: "qa",
          auto_detect_handoff: false,
          task_completion_status: "complete",
        },
        jarvisRoot
      );

      automaticHandoff = {
        executed: true,
        reason: "task_complete",
        new_agent_name: handoffResult.agent_name,
        new_agent_workspace: handoffResult.workspace_path,
        message: `Automatic QA handoff executed: ${handoffResult.agent_name} initialized for validation`,
      };
    } catch (error) {
      automaticHandoff = {
        executed: false,
        error: error instanceof Error ? error.message : String(error),
        message: "Automatic QA handoff attempted but failed",
      };
    }
  }

  return {
    success: true,
    agent_id: agentId,
    status: agentStatus.status,
    estimated_tokens: agentStatus.estimated_tokens,
    context_window_usage_percent: agentStatus.context_window_usage_percent,
    task_progress: agentStatus.task_progress,
    handoff_recommendation: handoffRecommendation,
    automatic_handoff: automaticHandoff,
    status_file_path: agentStatusPath,
    message: automaticHandoff?.executed
      ? automaticHandoff.message
      : handoffRecommendation.needed
      ? `Handoff recommended: ${handoffRecommendation.reason} (${handoffRecommendation.urgency} urgency)`
      : "Agent status tracked - no handoff needed at this time",
  };
}

/**
 * Project Classification Handlers
 */

export async function handleClassifyProjects(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const interactive = (args.interactive as boolean) !== false;
  const specificProjectPath = args.project_path as string | undefined;

  const projectsDir = path.join(jarvisRoot, "Projects");
  const projects: Array<{ name: string; path: string; classified: boolean }> = [];

  try {
    // If specific project path provided, classify just that one
    if (specificProjectPath) {
      const projectPath = path.isAbsolute(specificProjectPath)
        ? specificProjectPath
        : path.join(jarvisRoot, specificProjectPath);
      const projectName = path.basename(projectPath);
      const classificationFile = path.join(projectPath, "project-classification.yaml");

      projects.push({
        name: projectName,
        path: projectPath,
        classified: await fs
          .access(classificationFile)
          .then(() => true)
          .catch(() => false),
      });
    } else {
      // Scan all projects
      const entries = await fs.readdir(projectsDir, { withFileTypes: true });
      for (const entry of entries) {
        if (entry.isDirectory()) {
          const projectPath = path.join(projectsDir, entry.name);
          const classificationFile = path.join(projectPath, "project-classification.yaml");
          const classified = await fs
            .access(classificationFile)
            .then(() => true)
            .catch(() => false);

          projects.push({
            name: entry.name,
            path: projectPath,
            classified,
          });
        }
      }
    }

    const unclassifiedProjects = projects.filter((p) => !p.classified);

    if (unclassifiedProjects.length === 0) {
      return {
        success: true,
        message: "All projects are already classified",
        total_projects: projects.length,
        classified: projects.filter((p) => p.classified).length,
        unclassified: 0,
      };
    }

    return {
      success: true,
      message: interactive
        ? `Found ${unclassifiedProjects.length} unclassified project(s). Please use jarvis_classify_new_project for each project, or run the classification scan script.`
        : `Found ${unclassifiedProjects.length} unclassified project(s)`,
      total_projects: projects.length,
      classified: projects.filter((p) => p.classified).length,
      unclassified: unclassifiedProjects.length,
      unclassified_projects: unclassifiedProjects.map((p) => ({
        name: p.name,
        path: p.path,
      })),
      note: "Use Automation/classify-existing-projects.py for interactive classification",
    };
  } catch (error: any) {
    return {
      success: false,
      error: error.message || "Failed to scan projects",
    };
  }
}

export async function handleClassifyNewProject(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const projectName = args.project_name as string;
  const projectPath = args.project_path as string;

  const fullProjectPath = path.isAbsolute(projectPath)
    ? projectPath
    : path.join(jarvisRoot, projectPath);

  // Ensure project directory exists
  await fs.mkdir(fullProjectPath, { recursive: true });

  const classificationFile = path.join(fullProjectPath, "project-classification.yaml");
  const templateFile = path.join(
    jarvisRoot,
    "Integrations",
    "project-classification-template.yaml"
  );

  // Get current time
  const timeInfo = await getCurrentTime(jarvisRoot);

  // Read template
  let templateContent = "";
  try {
    templateContent = await fs.readFile(templateFile, "utf-8");
  } catch (error) {
    // If template doesn't exist, create default
    templateContent = `# Project Classification Schema
classification:
  type: ""  # Will be set by user
  classified_date: "${timeInfo.iso_date}"
  classified_by: "jarvis"

github:
  organization: "IT-Infrastructure-and-InfoSec"
  account: "ai-business-consulting@proton.me"
  repository_name: "${projectName.toLowerCase().replace(/[^a-z0-9-]/g, "-")}"
  repository_created: false

compliance:
  frameworks: []
  sdlc_methodology: "Scrum"
  grc_alignment: true
  secdevops_enabled: true

branch_protection:
  enabled: true
  require_pr: true
  require_approvals: 1
  require_status_checks: true
  enforce_admins: true
`;
  }

  // Create classification file (user will need to set type via prompt)
  await fs.writeFile(classificationFile, templateContent, "utf-8");

  // Suggest repository name
  const suggestedRepoName = projectName.toLowerCase().replace(/[^a-z0-9-]/g, "-");

  return {
    success: true,
    project_name: projectName,
    project_path: fullProjectPath,
    classification_file: classificationFile,
    suggested_repository_name: suggestedRepoName,
    message:
      "Project classification file created. Please specify if this is a 'work' or 'personal' project. The classification file needs to be updated with the correct type.",
    next_step:
      "Update project-classification.yaml with type: 'work' or 'personal' based on your choice.",
  };
}

export async function handleManageGitHubRepos(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const projectName = args.project_name as string;
  const projectPath = args.project_path as string;
  const suggestedRepoName = (args.repository_name as string) || projectName.toLowerCase().replace(/[^a-z0-9-]/g, "-");
  const autoCreate = (args.auto_create as boolean) || false;

  const fullProjectPath = path.isAbsolute(projectPath)
    ? projectPath
    : path.join(jarvisRoot, projectPath);

  // Read project classification
  const classificationFile = path.join(fullProjectPath, "project-classification.yaml");
  let classification: any = null;

  try {
    const classificationContent = await fs.readFile(classificationFile, "utf-8");
    // Simple YAML parsing (basic)
    const typeMatch = classificationContent.match(/type:\s*["']?(\w+)["']?/);
    if (typeMatch) {
      classification = {
        type: typeMatch[1],
      };
    }
  } catch (error) {
    return {
      success: false,
      error: "Project classification file not found. Please classify the project first using jarvis_classify_new_project",
      project_path: fullProjectPath,
    };
  }

  if (!classification || !classification.type) {
    return {
      success: false,
      error: "Project classification type not found. Please ensure project-classification.yaml contains 'type: work' or 'type: personal'",
      project_path: fullProjectPath,
    };
  }

  const isWork = classification.type === "work";
  const githubOrg = isWork ? "IT-Infrastructure-and-InfoSec" : null;
  const githubAccount = isWork ? "augustine.jolliffe@candescent.com" : "ai-business-consulting@proton.me";
  const accountType = isWork ? "work" : "personal";
  const hostnameAlias = isWork ? "github-work" : "github-personal";

  // Suggest repository name
  const repoName = suggestedRepoName;

  // Check if repository already exists in classification file
  let repoCreated = false;
  try {
    const classificationContent = await fs.readFile(classificationFile, "utf-8");
    if (classificationContent.includes("repository_created: true")) {
      repoCreated = true;
    }
  } catch (error) {
    // File read error, continue
  }

  if (repoCreated && !autoCreate) {
    return {
      success: true,
      message: "Repository already marked as created in classification file",
      project_name: projectName,
      repository_name: repoName,
      github_org: githubOrg,
      github_account: githubAccount,
      classification: classification.type,
    };
  }

  // Check GitHub CLI authentication for the correct account
  let authStatus = "";
  let currentAccount = "";
  let githubToken = "";
  let needsAuth = true;

  try {
    // Method 1: Try to get token from hostname alias
    try {
      const tokenResult = await execAsync(`gh auth token --hostname ${hostnameAlias} 2>&1 || echo ""`);
      githubToken = tokenResult.stdout.trim();
      if (githubToken && !githubToken.includes("error") && !githubToken.includes("not found")) {
        // Token retrieved from hostname alias
        needsAuth = false;
      }
    } catch (error) {
      // Hostname alias not configured, continue to Method 2
    }

    // Method 2: Use gh auth switch if hostname alias not available
    if (needsAuth || !githubToken) {
      try {
        // Get current user
        const currentUserResult = await execAsync(`gh api user --jq .login 2>&1 || echo ""`);
        currentAccount = currentUserResult.stdout.trim();

        // Check if we need to switch accounts
        const expectedWorkPattern = /aj518745|DFH|augustine/i;
        const isCurrentWork = isWork && expectedWorkPattern.test(currentAccount);
        const isCurrentPersonal = !isWork && currentAccount === "AI-Business-Consulting";

        if (isWork && !isCurrentWork) {
          // Need to switch to work account
          // First, list all authenticated users
          try {
            const authStatusResult = await execAsync(`gh auth status 2>&1`);
            const authStatusText = authStatusResult.stdout + authStatusResult.stderr;

            // Try to find work account username in auth status
            const workUserMatch = authStatusText.match(/(aj518745|DFH|augustine[^\s]*)/i);
            if (workUserMatch) {
              const workUser = workUserMatch[1];
              // Switch to work account
              await execAsync(`gh auth switch --hostname github.com --user "${workUser}" 2>&1 || true`);
              // Get token after switch
              const tokenResult = await execAsync(`gh auth token 2>&1 || echo ""`);
              githubToken = tokenResult.stdout.trim();
              currentAccount = workUser;
              needsAuth = false;
            }
          } catch (error) {
            // Switch failed, will try to authenticate
          }
        } else if (!isWork && !isCurrentPersonal) {
          // Need to switch to personal account
          try {
            await execAsync(`gh auth switch --hostname github.com --user "AI-Business-Consulting" 2>&1 || true`);
            const tokenResult = await execAsync(`gh auth token 2>&1 || echo ""`);
            githubToken = tokenResult.stdout.trim();
            currentAccount = "AI-Business-Consulting";
            needsAuth = false;
          } catch (error) {
            // Switch failed
          }
        } else {
          // Current account is correct
          const tokenResult = await execAsync(`gh auth token 2>&1 || echo ""`);
          githubToken = tokenResult.stdout.trim();
          needsAuth = false;
        }
      } catch (error) {
        // Error checking/switching accounts
        needsAuth = true;
      }
    }

    // Verify token works
    if (githubToken && !needsAuth) {
      try {
        const verifyResult = await execAsync(`GITHUB_TOKEN="${githubToken}" gh api user --jq .login 2>&1`);
        const verifiedUser = verifyResult.stdout.trim();
        if (!verifiedUser || verifiedUser.includes("error") || verifiedUser.includes("Bad credentials")) {
          needsAuth = true;
          githubToken = "";
        } else {
          currentAccount = verifiedUser;
        }
      } catch (error) {
        needsAuth = true;
        githubToken = "";
      }
    }
  } catch (error) {
    needsAuth = true;
  }

  if (needsAuth && autoCreate) {
    // Guide user to authenticate
    const determineScript = path.join(jarvisRoot, "Integrations", "mcp-harness", "determine-github-account.sh");
    return {
      success: false,
      error: `GitHub ${accountType} account not authenticated. Please authenticate first.`,
      project_name: projectName,
      repository_name: repoName,
      github_org: githubOrg,
      github_account: githubAccount,
      classification: classification.type,
      authentication_required: true,
      authentication_steps: [
        `1. Authenticate GitHub ${accountType} account:`,
        `   gh auth login --hostname github.com --hostname-alias ${hostnameAlias} --web`,
        `2. When prompted, select your ${isWork ? "work" : "personal"} GitHub account`,
        `3. Grant required permissions (repo, read:org, admin:org for work projects)`,
        `4. Retry repository creation`,
      ],
      alternative: "You can also create the repository manually via GitHub web interface and then update the classification file.",
    };
  }

  // If autoCreate is true and authenticated, create the repository
  if (autoCreate && !needsAuth && githubToken) {
    try {
      // Ensure git is initialized
      try {
        await execAsync(`cd "${fullProjectPath}" && git status 2>&1`, { maxBuffer: 1024 * 1024 });
      } catch (error) {
        // Git not initialized, initialize it
        await execAsync(`cd "${fullProjectPath}" && git init`, { maxBuffer: 1024 * 1024 });
        // Add initial files
        await execAsync(`cd "${fullProjectPath}" && git add project-classification.yaml 2>&1 || true`, { maxBuffer: 1024 * 1024 });
        await execAsync(`cd "${fullProjectPath}" && git commit -m "Initial commit: Project classification" 2>&1 || true`, { maxBuffer: 1024 * 1024 });
      }

      // Create repository using GitHub API directly
      const repoPath = isWork ? `${githubOrg}/${repoName}` : repoName;
      const apiUrl = isWork
        ? `https://api.github.com/orgs/${githubOrg}/repos`
        : `https://api.github.com/user/repos`;

      const repoData: any = {
        name: repoName,
        private: isWork,
        description: `Monthly security vulnerability reporting system for JIRA with multi-agent workflow`,
        auto_init: false,
      };

      const apiResponse = await axios.post(apiUrl, repoData, {
        headers: {
          Authorization: `token ${githubToken}`,
          Accept: "application/vnd.github.v3+json",
        },
        timeout: 30000,
      });

      const repoUrl = apiResponse.data.html_url || `https://github.com/${repoPath}`;
      const cloneUrl = apiResponse.data.clone_url;

      // Add remote and push if git repo exists
      try {
        await execAsync(`cd "${fullProjectPath}" && git remote add origin ${cloneUrl} 2>&1 || git remote set-url origin ${cloneUrl} 2>&1`, { maxBuffer: 1024 * 1024 });
        await execAsync(`cd "${fullProjectPath}" && git branch -M main 2>&1 || true`, { maxBuffer: 1024 * 1024 });
        await execAsync(`cd "${fullProjectPath}" && git push -u origin main 2>&1 || git push -u origin master 2>&1 || echo "Push will be done manually"`, {
          maxBuffer: 10 * 1024 * 1024,
          env: { ...process.env, GIT_TERMINAL_PROMPT: "0" }
        });
      } catch (error) {
        // Push failed, but repo was created - non-critical
      }

      // Update classification file to mark repository as created
      try {
        let classificationContent = await fs.readFile(classificationFile, "utf-8");
        // Update repository_created flag
        classificationContent = classificationContent.replace(
          /repository_created:\s*(true|false)/,
          "repository_created: true"
        );
        if (!classificationContent.includes("repository_created:")) {
          // Add it if it doesn't exist
          classificationContent += `\n  repository_created: true\n  repository_url: "${repoUrl}"\n`;
        }
        await fs.writeFile(classificationFile, classificationContent, "utf-8");
      } catch (error) {
        // Non-critical error, continue
      }

      // Apply branch protection for work projects
      if (isWork) {
        try {
          let branchProtectionCommand = "";
          if (githubToken) {
            branchProtectionCommand = `GITHUB_TOKEN="${githubToken}" `;
          }
          branchProtectionCommand += `gh api repos/${repoPath}/branches/main/protection -X PUT -f required_status_checks=null -f enforce_admins=true -f required_pull_request_reviews='{"required_approving_review_count":1}' -f restrictions=null 2>&1 || echo "Branch protection will be applied manually"`;

          await execAsync(branchProtectionCommand, {
            maxBuffer: 1024 * 1024,
            env: { ...process.env, GITHUB_TOKEN: githubToken || process.env.GITHUB_TOKEN || "" }
          });
        } catch (error) {
          // Branch protection is optional, continue
        }
      }

      return {
        success: true,
        message: `Repository ${repoName} created successfully in ${isWork ? `organization: ${githubOrg}` : `account: ${githubAccount}`}`,
        project_name: projectName,
        repository_name: repoName,
        repository_url: repoUrl,
        github_org: githubOrg,
        github_account: githubAccount,
        classification: classification.type,
        branch_protection: isWork ? "Applied" : "Optional",
        created: true,
      };
    } catch (error: any) {
      return {
        success: false,
        error: `Failed to create repository: ${error.message}`,
        project_name: projectName,
        repository_name: repoName,
        github_org: githubOrg,
        github_account: githubAccount,
        classification: classification.type,
        details: error.stdout || error.stderr || String(error),
        fallback: `You can create the repository manually: gh repo create ${isWork ? `${githubOrg}/` : ""}${repoName} --${isWork ? "private" : "public"} --source=.`,
      };
    }
  }

  // Return suggestion if autoCreate is false
  return {
    success: true,
    project_name: projectName,
    suggested_repository_name: repoName,
    github_org: githubOrg,
    github_account: githubAccount,
    classification: classification.type,
    branch_protection: isWork ? "Will be applied" : "Optional",
    authentication_status: needsAuth ? "Not authenticated" : "Authenticated",
    message: autoCreate
      ? `Repository creation requested for ${repoName}. Use GitHub CLI to create: gh repo create ${isWork ? `${githubOrg}/` : ""}${repoName} --${isWork ? "private" : "public"} --source=.`
      : `Suggested repository name: ${repoName}. Please approve to create repository in ${isWork ? `organization: ${githubOrg}` : `account: ${githubAccount}`}`,
    next_steps: needsAuth
      ? [
          `1. Authenticate GitHub ${accountType} account:`,
          `   gh auth login --hostname github.com --hostname-alias ${hostnameAlias} --web`,
          `2. Set auto_create=true to automatically create the repository`,
        ]
      : [
          `1. Review suggested repository name: ${repoName}`,
          `2. Set auto_create=true to create repository automatically`,
          `3. Repository will be created in ${isWork ? `GitHub organization: ${githubOrg}` : `GitHub account: ${githubAccount}`}`,
          isWork ? "4. Branch protection rules will be applied automatically" : "4. Branch protection can be configured if needed",
        ],
    github_cli_command: `gh repo create ${isWork ? `${githubOrg}/` : ""}${repoName} --${isWork ? "private" : "public"} --source=.`,
  };
}

/**
 * QuickBase Tool Handlers
 */

export async function handleQuickBaseParseUrl(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const url = args.url as string;
  if (!url) {
    throw new Error("url is required");
  }

  const parsed = QuickBaseClient.parseUrl(url);

  return {
    success: true,
    url,
    parsed,
    message: "QuickBase URL parsed successfully",
  };
}

export async function handleQuickBaseQueryRecords(
  args: any,
  jarvisRoot: string
): Promise<any> {
  let appId = args.app_id as string;
  let tableId = args.table_id as string;
  const query = args.query as string;
  const url = args.url as string;

  // Extract from URL if provided
  if (url) {
    const parsed = QuickBaseClient.parseUrl(url);
    appId = appId || parsed.appId;
    tableId = tableId || parsed.tableId;
  }

  if (!appId || !tableId) {
    throw new Error("app_id and table_id are required (or provide url)");
  }

  const client = new QuickBaseClient();
  const result = await client.queryRecords(appId, tableId, query);

  return result;
}

export async function handleQuickBaseGetRecord(
  args: any,
  jarvisRoot: string
): Promise<any> {
  let appId = args.app_id as string;
  let tableId = args.table_id as string;
  let recordId = args.record_id as string;
  const url = args.url as string;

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

  const client = new QuickBaseClient();
  const result = await client.getRecord(appId, tableId, recordId);

  return result;
}

export async function handleQuickBaseCreateRecord(
  args: any,
  jarvisRoot: string
): Promise<any> {
  let appId = args.app_id as string;
  let tableId = args.table_id as string;
  const fields = args.fields as Record<string, any>;
  const url = args.url as string;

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

  const client = new QuickBaseClient();
  const result = await client.createRecord(appId, tableId, fields);

  return result;
}

export async function handleQuickBaseUpdateRecord(
  args: any,
  jarvisRoot: string
): Promise<any> {
  let appId = args.app_id as string;
  let tableId = args.table_id as string;
  let recordId = args.record_id as string;
  const fields = args.fields as Record<string, any>;
  const url = args.url as string;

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

  const client = new QuickBaseClient();
  const result = await client.updateRecord(appId, tableId, recordId, fields);

  return result;
}

export async function handleQuickBaseGetTableSchema(
  args: any,
  jarvisRoot: string
): Promise<any> {
  let appId = args.app_id as string;
  let tableId = args.table_id as string;
  const url = args.url as string;

  // Extract from URL if provided
  if (url) {
    const parsed = QuickBaseClient.parseUrl(url);
    appId = appId || parsed.appId;
    tableId = tableId || parsed.tableId;
  }

  if (!appId || !tableId) {
    throw new Error("app_id and table_id are required (or provide url)");
  }

  const client = new QuickBaseClient();
  const result = await client.getTableSchema(appId, tableId);

  return result;
}

/**
 * Handle query suggestion requests
 */
export async function handleSuggestQuery(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const query = args.query as string;
  const queryType = args.query_type as 'bigquery' | 'atlassian';
  const errorMessage = args.error_message as string | undefined;
  const resultCount = args.result_count as number | undefined;
  const intent = args.intent as string | undefined;

  if (!query || !queryType) {
    throw new Error("query and query_type are required");
  }

  // Analyze the query
  const analysis = analyzeQuery(query, queryType, errorMessage, resultCount);

  // Override intent if provided
  if (intent) {
    analysis.intent = intent;
    // Generate additional examples for the specified intent
    const examples = generateExampleQueries(intent, queryType);
    analysis.suggestions = [...examples, ...analysis.suggestions].slice(0, 5);
  }

  // Format the response
  const formattedSuggestions = formatQuerySuggestions(analysis);

  return {
    analysis: {
      intent: analysis.intent,
      queryType: analysis.queryType,
      originalQuery: analysis.originalQuery,
      errorMessage: analysis.errorMessage,
      resultCount: analysis.resultCount,
      confidence: analysis.confidence,
    },
    suggestions: analysis.suggestions.map(s => ({
      query: s.query,
      description: s.description,
      reason: s.reason,
      confidence: s.confidence,
      example: s.example,
    })),
    formatted: formattedSuggestions,
  };
}

/**
 * PAI Wrapper Handlers
 */

/**
 * Handle PAI query AI requests
 */
export async function handlePAIQueryAI(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISPAIWrapper();
  const result = await wrapper.queryAI({
    prompt: args.prompt as string,
    agent_name: args.agent_name as string | undefined,
    context_files: args.context_files as string[] | undefined,
    model: args.model as string | undefined,
    prefer_cursor: args.prefer_cursor as boolean | undefined,
    prefer_local: args.prefer_local as boolean | undefined,
    prefer_netbird: args.prefer_netbird as boolean | undefined,
  });

  if (!result.success) {
    throw new Error(result.error?.message || 'PAI query failed');
  }

  return result.data;
}

/**
 * Handle PAI context management requests
 */
export async function handlePAIManageContext(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISPAIWrapper();
  const result = await wrapper.manageContext({
    action: args.action as 'read' | 'write' | 'list' | 'switch',
    context_path: args.context_path as string | undefined,
    content: args.content as string | undefined,
    context_type: args.context_type as 'work' | 'personal' | 'custom' | undefined,
  });

  if (!result.success) {
    throw new Error(result.error?.message || 'PAI context management failed');
  }

  return result.data;
}

/**
 * Handle PAI agent management requests
 */
export async function handlePAIManageAgent(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISPAIWrapper();
  const result = await wrapper.manageAgent({
    action: args.action as 'list' | 'load' | 'create',
    agent_name: args.agent_name as string | undefined,
    agent_content: args.agent_content as string | undefined,
  });

  if (!result.success) {
    throw new Error(result.error?.message || 'PAI agent management failed');
  }

  return result.data;
}

/**
 * Handle PAI list hosts requests
 */
export async function handlePAIListHosts(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISPAIWrapper();
  const result = await wrapper.listHosts();

  if (!result.success) {
    throw new Error(result.error?.message || 'Failed to list PAI hosts');
  }

  return result.data;
}

/**
 * Fabric Wrapper Handlers
 */

/**
 * Handle Fabric pattern execution requests
 */
export async function handleFabricExecutePattern(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISFabricWrapper();
  const result = await wrapper.executePattern({
    pattern_name: args.pattern_name as string,
    target_path: args.target_path as string,
    options: args.options as Record<string, any> | undefined,
    timeout: args.timeout as number | undefined,
  });

  if (!result.success) {
    throw new Error(result.error?.message || 'Fabric pattern execution failed');
  }

  return result.data;
}

/**
 * Handle Fabric list patterns requests
 */
export async function handleFabricListPatterns(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISFabricWrapper();
  const result = await wrapper.listPatterns({
    patterns_path: args.patterns_path as string | undefined,
  });

  if (!result.success) {
    throw new Error(result.error?.message || 'Failed to list Fabric patterns');
  }

  return result.data;
}

/**
 * Handle Fabric validate pattern requests
 */
export async function handleFabricValidatePattern(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const wrapper = new JARVISFabricWrapper();
  const result = await wrapper.validatePattern({
    pattern_name: args.pattern_name as string,
    patterns_path: args.patterns_path as string | undefined,
  });

  if (!result.success) {
    throw new Error(result.error?.message || 'Fabric pattern validation failed');
  }

  return result.data;
}
