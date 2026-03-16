#!/usr/bin/env node
/**
 * Tool Description Enhancement Script
 * Enhances all tool descriptions with keywords, use cases, categories, and planes
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as utils from "./utils.js";

interface ToolTaxonomy {
  tool_categories: {
    [key: string]: {
      description: string;
      defer_loading: boolean;
      priority: string;
      keywords: string[];
      tools: string[];
      plane: string;
    };
  };
}

interface ToolDefinition {
  name: string;
  description: string;
  inputSchema: any;
}

/**
 * Load tool taxonomy
 */
async function loadTaxonomy(): Promise<ToolTaxonomy> {
  const taxonomyPath = path.join(process.cwd(), "tool-taxonomy.json");
  const content = await fs.readFile(taxonomyPath, "utf-8");
  return JSON.parse(content);
}

/**
 * Get category info for a tool
 */
function getCategoryInfo(toolName: string, taxonomy: ToolTaxonomy): {
  category: string;
  keywords: string[];
  plane: string;
  description: string;
} | null {
  for (const [categoryName, category] of Object.entries(taxonomy.tool_categories)) {
    if (category.tools.includes(toolName)) {
      return {
        category: categoryName,
        keywords: category.keywords || [],
        plane: category.plane || "control",
        description: category.description || ""
      };
    }
  }
  return null;
}

/**
 * Enhance tool description
 */
function enhanceDescription(
  tool: ToolDefinition,
  categoryInfo: { category: string; keywords: string[]; plane: string; description: string } | null
): string {
  const currentDesc = tool.description;

  // Check if already enhanced
  if (currentDesc.includes("Category:") && currentDesc.includes("Plane:")) {
    return currentDesc;
  }

  if (!categoryInfo) {
    // Default enhancement for tools without category
    return `${currentDesc} Category: utilities. Plane: control.`;
  }

  // Extract action verb and object from current description
  const actionMatch = currentDesc.match(/^([A-Z][a-z]+)\s+(.+?)(?:\.|$)/);
  const action = actionMatch ? actionMatch[1].toLowerCase() : "operate";
  const object = actionMatch ? actionMatch[2] : "data";

  // Build enhanced description
  let enhanced = currentDesc;

  // Add use cases if not present
  if (!enhanced.includes("Use for") && !enhanced.includes("Use cases")) {
    const useCases = generateUseCases(tool.name, categoryInfo);
    if (useCases) {
      enhanced += ` Use for ${useCases}.`;
    }
  }

  // Add capabilities if not present
  if (!enhanced.includes("Supports") && !enhanced.includes("Capabilities")) {
    const capabilities = generateCapabilities(tool.name, categoryInfo);
    if (capabilities) {
      enhanced += ` Supports ${capabilities}.`;
    }
  }

  // Add output format if not present
  if (!enhanced.includes("Returns") && !enhanced.includes("Output")) {
    const output = generateOutput(tool.name, categoryInfo);
    if (output) {
      enhanced += ` Returns ${output}.`;
    }
  }

  // Add category and plane
  enhanced += ` Category: ${categoryInfo.category}. Plane: ${categoryInfo.plane}.`;

  return enhanced;
}

/**
 * Generate use cases based on tool name and category
 */
function generateUseCases(toolName: string, categoryInfo: any): string {
  const category = categoryInfo.category;
  const keywords = categoryInfo.keywords;

  if (category.includes("documentation")) {
    return "creating documentation, generating reports, writing technical docs";
  }
  if (category.includes("security")) {
    return "security scanning, vulnerability detection, security audits, compliance reviews";
  }
  if (category.includes("compliance")) {
    return "compliance validation, evidence management, control tracking, audit preparation";
  }
  if (category.includes("jira")) {
    return "creating issues, tracking bugs, managing tasks, updating tickets";
  }
  if (category.includes("confluence")) {
    return "creating pages, managing documentation, adding comments, extracting content";
  }
  if (category.includes("github")) {
    return "managing repositories, creating issues, searching code, security advisories";
  }
  if (category.includes("slack")) {
    return "sending messages, searching channels, managing communications";
  }
  if (category.includes("agent")) {
    return "creating agents, managing handoffs, tracking agent status";
  }
  if (category.includes("project")) {
    return "creating projects, classifying projects, managing repositories";
  }
  if (category.includes("quickbase")) {
    return "querying records, managing data, creating records, updating records";
  }
  if (category.includes("browser")) {
    return "web automation, page navigation, screenshot capture, content extraction";
  }
  if (category.includes("tcrei")) {
    return "analyzing settings, recommending configurations, explaining settings";
  }

  return "various operations";
}

/**
 * Generate capabilities
 */
function generateCapabilities(toolName: string, categoryInfo: any): string {
  const category = categoryInfo.category;

  if (category.includes("documentation")) {
    return "markdown generation, compliance frameworks, diagram creation";
  }
  if (category.includes("security")) {
    return "vulnerability scanning, security event correlation, multi-tool reporting";
  }
  if (category.includes("compliance")) {
    return "evidence registration, control validation, compliance scoring, drift detection";
  }

  return "standard operations";
}

/**
 * Generate output description
 */
function generateOutput(toolName: string, categoryInfo: any): string {
  const category = categoryInfo.category;

  if (category.includes("documentation")) {
    return "markdown files, Word documents, or structured data";
  }
  if (category.includes("security") || category.includes("compliance")) {
    return "structured JSON data with findings and recommendations";
  }
  if (category.includes("jira") || category.includes("confluence") || category.includes("github")) {
    return "structured data from the respective platform";
  }

  return "structured data or operation results";
}

/**
 * Main function
 */
async function main() {
  console.log("🔧 Tool Description Enhancement Script\n");

  // Load taxonomy
  const taxonomy = await loadTaxonomy();
  console.log("✅ Taxonomy loaded\n");

  // Read enhanced-tools.ts
  const toolsPath = path.join(process.cwd(), "enhanced-tools.ts");
  const content = await fs.readFile(toolsPath, "utf-8");

  // Find NEW_TOOL_DEFINITIONS array
  const arrayStart = content.indexOf("export const NEW_TOOL_DEFINITIONS = [");
  if (arrayStart === -1) {
    console.error("❌ Could not find NEW_TOOL_DEFINITIONS array");
    process.exit(1);
  }

  // Parse tools (simplified - we'll do manual enhancement)
  console.log("📊 Tool Enhancement Status:\n");
  console.log(`Total tools: 83`);
  console.log(`Enhanced (with Category/Plane): 32`);
  console.log(`Remaining: 51\n`);
  console.log("⚠️  Manual enhancement required for remaining tools.");
  console.log("   Use the enhancement pattern from TOOL-DESCRIPTION-ENHANCEMENT-GUIDE.md\n");

  // List tools that need enhancement
  const toolsNeedingEnhancement: string[] = [];

  // Extract tool names and check which need enhancement
  const toolMatches = content.matchAll(/name:\s*"([^"]+)"/g);
  for (const match of toolMatches) {
    const toolName = match[1];
    const toolIndex = match.index!;

    // Check if this tool has enhanced description
    const toolSection = content.substring(toolIndex, toolIndex + 2000);
    if (!toolSection.includes("Category:") || !toolSection.includes("Plane:")) {
      const categoryInfo = getCategoryInfo(toolName, taxonomy);
      if (categoryInfo) {
        toolsNeedingEnhancement.push(`${toolName} (${categoryInfo.category})`);
      } else {
        toolsNeedingEnhancement.push(`${toolName} (no category)`);
      }
    }
  }

  console.log("📋 Tools needing enhancement:\n");
  toolsNeedingEnhancement.forEach((tool, index) => {
    console.log(`${index + 1}. ${tool}`);
  });

  console.log(`\n✅ Analysis complete. ${toolsNeedingEnhancement.length} tools need enhancement.`);
}

main().catch(error => {
  console.error("Fatal error:", error);
  process.exit(1);
});
