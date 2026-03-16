/**
 * Lazy MCP Server Loader
 *
 * Provides utilities for checking if MCP servers are loaded and generating
 * orchestration plans for loading servers when needed.
 *
 * Since MCP servers cannot directly call other MCP servers, this module
 * provides guidance and orchestration plans for the user to load servers.
 */

import * as fs from "fs/promises";
import * as path from "path";
import { exec } from "child_process";
import { promisify } from "util";

const execAsync = promisify(exec);

interface MCPServerConfig {
  command?: string;
  args?: string[];
  url?: string;
  description?: string;
  lazy_load?: boolean;
  env?: Record<string, string>;
}

interface MCPConfig {
  mcpServers: Record<string, MCPServerConfig>;
}

interface OrchestrationStep {
  step: number;
  action: string;
  details?: string;
}

interface ServerLoadPlan {
  requires_server_load: boolean;
  server_name: string;
  server_display_name: string;
  orchestration_plan: OrchestrationStep[];
  alternative?: string;
  note?: string;
}

/**
 * Check if an MCP server is loaded in Cursor's configuration
 */
export async function isServerLoaded(serverName: string): Promise<boolean> {
  try {
    const mcpConfigPath = path.join(process.env.HOME || "", ".cursor", "mcp.json");
    const configContent = await fs.readFile(mcpConfigPath, "utf-8");
    const config: MCPConfig = JSON.parse(configContent);

    return serverName in (config.mcpServers || {});
  } catch (error) {
    // If config doesn't exist or can't be read, assume server is not loaded
    return false;
  }
}

/**
 * Get server configuration from master config
 */
export async function getServerConfig(
  serverName: string,
  jarvisRoot: string
): Promise<MCPServerConfig | null> {
  try {
    const masterConfigPath = path.join(
      jarvisRoot,
      "Integrations",
      "mcp-harness",
      "mcp-master.json"
    );
    const configContent = await fs.readFile(masterConfigPath, "utf-8");
    const config: MCPConfig = JSON.parse(configContent);

    return config.mcpServers[serverName] || null;
  } catch (error) {
    return null;
  }
}

/**
 * Generate orchestration plan for loading an MCP server
 */
export async function generateServerLoadPlan(
  serverName: string,
  jarvisRoot: string
): Promise<ServerLoadPlan> {
  const serverConfig = await getServerConfig(serverName, jarvisRoot);
  const serverDisplayName = serverConfig?.description?.split(" - ")[0] || serverName;

  const orchestrationPlan: OrchestrationStep[] = [
    {
      step: 1,
      action: `Add ${serverName} MCP server to ~/.cursor/mcp.json`,
      details: `Edit ~/.cursor/mcp.json and add the ${serverName} server configuration from Integrations/mcp-harness/mcp-master.json`,
    },
    {
      step: 2,
      action: "Restart Cursor",
      details: "Close and reopen Cursor to load the new MCP server",
    },
    {
      step: 3,
      action: "Retry the tool",
      details: "Once Cursor restarts, the underlying MCP server will be available",
    },
  ];

  return {
    requires_server_load: true,
    server_name: serverName,
    server_display_name: serverDisplayName,
    orchestration_plan: orchestrationPlan,
    alternative: `Use direct ${serverName} MCP tools if ${serverName} MCP server is already loaded`,
    note: `The ${serverName} MCP server needs to be loaded in Cursor's configuration before this tool can be used.`,
  };
}

/**
 * Check server load status and return appropriate response
 */
export async function checkServerLoadStatus(
  serverName: string,
  jarvisRoot: string
): Promise<ServerLoadPlan | { loaded: true }> {
  const loaded = await isServerLoaded(serverName);

  if (loaded) {
    return { loaded: true };
  }

  return await generateServerLoadPlan(serverName, jarvisRoot);
}

/**
 * Server name mappings for common aliases
 */
const SERVER_NAME_MAP: Record<string, string> = {
  slack: "slack",
  atlassian: "atlassian",
  jira: "atlassian",
  confluence: "atlassian",
  github: "github-work",
  "github-work": "github-work",
  "github-personal": "github-personal",
  "github-enterprise-admin": "github-enterprise-admin",
  quickbase: "quickbase",
  contrast: "contrast",
  playwright: "Playwright",
  "ms-learn": "MS Learn Docs",
  "cursor-docs": "cursor-docs-mcp-server",
  browser: "cursor-ide-browser",
  "cursor-ide-browser": "cursor-ide-browser",
};

/**
 * Normalize server name (handle aliases)
 */
export function normalizeServerName(serverName: string): string {
  return SERVER_NAME_MAP[serverName.toLowerCase()] || serverName;
}
