/**
 * Tool Filter Utilities
 * Profile-based tool filtering to manage tool count and stay under limits
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as yaml from "yaml";
import * as utils from "../utils.js";
import { ToolSearchLogger, getToolSearchLogger } from "./tool-search-logger.js";

const logger = getToolSearchLogger("tool-filter");

export interface ToolProfile {
  description: string;
  tool_count: number | string;
  warning?: string;
  servers: Record<string, { tools: string | string[] }>;
  recommended_for: string[];
}

export interface ToolProfilesConfig {
  version: string;
  max_tools_limit: number;
  core_tools: {
    jarvis: {
      always_loaded: string[];
      description: string;
    };
  };
  profiles: Record<string, ToolProfile>;
  default_profile: string;
  suggestion_triggers?: Record<string, {
    keywords: string[];
    suggest_profile: string;
    prompt?: string;
  }>;
}

let profilesConfig: ToolProfilesConfig | null = null;

/**
 * Load tool profiles configuration
 */
export async function loadProfilesConfig(): Promise<ToolProfilesConfig> {
  if (profilesConfig) {
    return profilesConfig;
  }

  try {
    const profilesPath = path.join(utils.JARVIS_ROOT, "Integrations", "mcp-harness", "tool-profiles.yaml");
    const content = await fs.readFile(profilesPath, "utf-8");
    profilesConfig = yaml.parse(content) as ToolProfilesConfig;

    logger.info(
      "load_profiles",
      "Tool profiles loaded successfully",
      { profiles_path: profilesPath, profiles_count: Object.keys(profilesConfig.profiles).length }
    );

    return profilesConfig;
  } catch (error) {
    logger.error(
      "load_profiles",
      "Failed to load tool profiles, using default",
      { error: error instanceof Error ? error.message : String(error) }
    );

    // Return minimal default config
    return {
      version: "1.0.0",
      max_tools_limit: 75,
      core_tools: {
        jarvis: {
          always_loaded: [
            "jarvis_read_file",
            "jarvis_write_file",
            "jarvis_get_current_time",
            "jarvis_list_directory",
            "jarvis_web_search"
          ],
          description: "Essential JARVIS operations"
        }
      },
      profiles: {
        minimal: {
          description: "Minimal toolset",
          tool_count: 15,
          servers: {
            jarvis: { tools: "core_only" }
          },
          recommended_for: ["Simple operations"]
        }
      },
      default_profile: "minimal"
    };
  }
}

/**
 * Check if a tool is a core tool (always loaded)
 */
function isCoreTool(toolName: string, config: ToolProfilesConfig): boolean {
  return config.core_tools.jarvis.always_loaded.includes(toolName);
}

/**
 * Get tools for a specific profile
 * Returns null if profile allows all tools, Set<string> if filtering should be applied
 */
function getProfileTools(profileName: string, config: ToolProfilesConfig): Set<string> | null {
  const profile = config.profiles[profileName];
  if (!profile) {
    logger.warn(
      "get_profile_tools",
      `Profile '${profileName}' not found, using minimal`,
      { profile_name: profileName }
    );
    // Return core tools only for unknown profiles
    return new Set(config.core_tools.jarvis.always_loaded);
  }

  const tools = new Set<string>();

  // Always include core tools
  for (const tool of config.core_tools.jarvis.always_loaded) {
    tools.add(tool);
  }

  // Add profile-specific tools
  if (profile.servers.jarvis) {
    const jarvisTools = profile.servers.jarvis.tools;
    if (jarvisTools === "core_only") {
      // Only core tools, already added - return the set
      return tools;
    } else if (Array.isArray(jarvisTools)) {
      // Add specific tools from the profile
      for (const tool of jarvisTools) {
        tools.add(tool);
      }
      return tools;
    } else if (jarvisTools === "all") {
      // All JARVIS tools - return null to indicate no filtering
      logger.info(
        "get_profile_tools",
        "Profile allows all tools",
        { profile: profileName }
      );
      return null; // null means "all tools"
    }
  }

  // Default: return core tools only
  return tools;
}

/**
 * Filter tools based on active profile
 */
export async function filterToolsByProfile(
  tools: any[],
  profileName?: string
): Promise<any[]> {
  const config = await loadProfilesConfig();

  // Get profile name from environment or use default
  const activeProfile = profileName ||
    process.env.JARVIS_TOOL_PROFILE ||
    config.default_profile;

  logger.info(
    "filter_tools",
    "Filtering tools by profile",
    { profile: activeProfile, total_tools: tools.length }
  );

  // Get profile-specific tools
  const profileTools = getProfileTools(activeProfile, config);

  // If profile returns null, it means "all tools" (e.g., "full" profile)
  if (profileTools === null) {
    logger.info(
      "filter_tools",
      "Profile allows all tools (no filtering)",
      { profile: activeProfile }
    );
    return tools;
  }

  // Filter tools to only include those in the profile
  const filtered = tools.filter(tool => {
    // Always include core tools
    if (isCoreTool(tool.name, config)) {
      return true;
    }

    // Include if in profile
    return profileTools.has(tool.name);
  });

  logger.info(
    "filter_tools",
    "Tools filtered successfully",
    {
      profile: activeProfile,
      before: tools.length,
      after: filtered.length,
      reduction: `${((1 - filtered.length / tools.length) * 100).toFixed(1)}%`
    }
  );

  return filtered;
}

/**
 * Get current tool count for a profile
 */
export async function getProfileToolCount(profileName?: string): Promise<number> {
  const config = await loadProfilesConfig();
  const activeProfile = profileName ||
    process.env.JARVIS_TOOL_PROFILE ||
    config.default_profile;

  const profile = config.profiles[activeProfile];
  if (!profile) {
    return config.core_tools.jarvis.always_loaded.length;
  }

  const toolCount = profile.tool_count;
  if (typeof toolCount === "number") {
    return toolCount;
  }

  // If it's a string like "~25", extract the number
  const match = toolCount.match(/\d+/);
  return match ? parseInt(match[0], 10) : config.core_tools.jarvis.always_loaded.length;
}

/**
 * Check if profile would exceed tool limit
 */
export async function checkProfileToolLimit(profileName: string): Promise<{
  canLoad: boolean;
  toolCount: number;
  limit: number;
  warning?: string;
}> {
  const config = await loadProfilesConfig();
  const toolCount = await getProfileToolCount(profileName);
  const limit = config.max_tools_limit;

  return {
    canLoad: toolCount <= limit,
    toolCount,
    limit,
    warning: toolCount > limit
      ? `Profile '${profileName}' exceeds tool limit (${toolCount}/${limit})`
      : toolCount > limit * 0.9
        ? `Profile '${profileName}' approaching tool limit (${toolCount}/${limit})`
        : undefined
  };
}
