/**
 * Tool Categorization Utilities
 * Determines which tools should be deferred based on taxonomy
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as utils from "../utils.js";
import { ToolSearchLogger, getToolSearchLogger } from "./tool-search-logger.js";
import { ToolSearchErrorHandler, ToolSearchError, ErrorCode } from "./tool-search-error-handler.js";

interface ToolTaxonomy {
  always_loaded_tools: string[];
  tool_categories: {
    [key: string]: {
      defer_loading: boolean;
      tools: string[];
    };
  };
}

let taxonomyCache: ToolTaxonomy | null = null;
let taxonomyLookupMap: Map<string, boolean> | null = null; // Map<toolName, shouldDefer>
const logger = getToolSearchLogger("tool-categorization");
const errorHandler = new ToolSearchErrorHandler(logger);

/**
 * Load tool taxonomy from JSON file
 */
async function loadTaxonomy(): Promise<ToolTaxonomy> {
  if (taxonomyCache) {
    return taxonomyCache;
  }

  return errorHandler.handleWithRecovery(
    "load_taxonomy",
    async () => {
      const taxonomyPath = path.join(utils.JARVIS_ROOT, "jarvis-mcp-server", "tool-taxonomy.json");
      const content = await fs.readFile(taxonomyPath, "utf-8");
      const parsedTaxonomy = JSON.parse(content) as ToolTaxonomy;
      taxonomyCache = parsedTaxonomy;

      // Build lookup map for O(1) access
      taxonomyLookupMap = new Map<string, boolean>();
      // Always-loaded tools should never be deferred
      for (const toolName of parsedTaxonomy.always_loaded_tools) {
        taxonomyLookupMap.set(toolName, false);
      }
      // Build map from categories
      for (const [categoryName, category] of Object.entries(parsedTaxonomy.tool_categories)) {
        for (const toolName of category.tools) {
          taxonomyLookupMap.set(toolName, category.defer_loading);
        }
      }

      logger.info(
        "load_taxonomy",
        "Tool taxonomy loaded successfully",
        { taxonomy_path: taxonomyPath, tools_count: Object.keys(parsedTaxonomy.tool_categories).length, lookup_map_size: taxonomyLookupMap.size }
      );

      return parsedTaxonomy;
    },
    ToolSearchErrorHandler.createTaxonomyLoadRecovery(),
    { operation: "load_taxonomy" }
  ).then(result => {
    if (result.fallback) {
      logger.warn(
        "load_taxonomy",
        "Using default taxonomy due to load failure",
        { original_error: result.original_error }
      );
      return result.default_taxonomy || {
        always_loaded_tools: [
          "jarvis_read_file",
          "jarvis_write_file",
          "jarvis_get_current_time",
          "jarvis_list_directory",
          "jarvis_web_search"
        ],
        tool_categories: {}
      };
    }
    return result;
  });
}

/**
 * Check if a tool should be deferred
 */
export async function shouldDeferTool(toolName: string): Promise<boolean> {
  try {
    await loadTaxonomy(); // Ensure taxonomy is loaded

    // Use lookup map for O(1) access instead of O(n) search
    if (taxonomyLookupMap && taxonomyLookupMap.has(toolName)) {
      const shouldDefer = taxonomyLookupMap.get(toolName)!;
      logger.debug(
        "should_defer_tool",
        `Tool ${toolName} found in taxonomy`,
        { tool_name: toolName, defer_loading: shouldDefer }
      );
      return shouldDefer;
    }

    // Default: defer tools not in taxonomy (new tools)
    logger.debug(
      "should_defer_tool",
      `Tool ${toolName} not in taxonomy, defaulting to deferred`,
      { tool_name: toolName }
    );
    return true;
  } catch (error) {
    errorHandler.handleError(
      error instanceof Error ? error : new Error(String(error)),
      "should_defer_tool",
      { tool_name: toolName }
    );
    // Default to deferring on error (safer)
    return true;
  }
}

/**
 * Get always-loaded tools list
 */
export async function getAlwaysLoadedTools(): Promise<string[]> {
  const taxonomy = await loadTaxonomy();
  return taxonomy.always_loaded_tools;
}

/**
 * Apply defer_loading to tool definition
 */
export function applyDeferLoading(tool: any, shouldDefer: boolean): any {
  if (shouldDefer) {
    return {
      ...tool,
      defer_loading: true
    };
  }
  // Don't add defer_loading property if false (cleaner)
  return tool;
}
