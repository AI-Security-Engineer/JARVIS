/**
 * Tool Description Enhancer
 * Enhances tool descriptions with keywords, use cases, and domain-specific terms
 * for improved BM25 search discoverability
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import { ToolTaxonomy } from "./tool-categorization.js";

interface EnhancedDescription {
  original: string;
  enhanced: string;
  keywords: string[];
  useCases: string[];
  category: string;
  plane: string;
}

/**
 * Enhance tool description with keywords and use cases
 */
export function enhanceToolDescription(
  toolName: string,
  originalDescription: string,
  taxonomy: any
): EnhancedDescription {
  // Find tool category
  let category = "utilities";
  let plane = "control";
  let keywords: string[] = [];
  let useCases: string[] = [];

  // Extract category and keywords from taxonomy
  for (const [catName, catData] of Object.entries(taxonomy.tool_categories || {})) {
    if (catData.tools && catData.tools.includes(toolName)) {
      category = catName;
      keywords = catData.keywords || [];
      // Extract plane from category name or use default
      if (catName.includes("security")) plane = "execution";
      if (catName.includes("compliance")) plane = "control";
      if (catName.includes("documentation") || catName.includes("knowledge")) plane = "knowledge";
      if (catName.includes("integration") && catName.includes("jira")) plane = "remediation";
      break;
    }
  }

  // Build enhanced description
  let enhanced = originalDescription;

  // Add category and plane if not present
  if (!enhanced.includes("Category:") && !enhanced.includes("Plane:")) {
    enhanced += ` Category: ${category}. Plane: ${plane}.`;
  }

  // Add keywords if not already in description
  for (const keyword of keywords) {
    if (!enhanced.toLowerCase().includes(keyword.toLowerCase())) {
      // Add keyword contextually
      enhanced = enhanced.replace(/\.$/, ` ${keyword}.`);
    }
  }

  // Add use cases based on tool name patterns
  if (toolName.includes("create")) {
    useCases.push("creating", "generating", "building");
  }
  if (toolName.includes("search") || toolName.includes("query")) {
    useCases.push("searching", "finding", "querying", "discovering");
  }
  if (toolName.includes("update") || toolName.includes("modify")) {
    useCases.push("updating", "modifying", "editing");
  }
  if (toolName.includes("security") || toolName.includes("vulnerability")) {
    useCases.push("security assessment", "vulnerability scanning", "security review");
  }
  if (toolName.includes("compliance") || toolName.includes("ecr") || toolName.includes("control")) {
    useCases.push("compliance validation", "audit preparation", "control verification");
  }

  // Add use case examples if not present
  if (useCases.length > 0 && !enhanced.includes("Use for") && !enhanced.includes("Use cases")) {
    const useCaseText = ` Use for: ${useCases.slice(0, 3).join(", ")}.`;
    enhanced = enhanced.replace(/\.$/, useCaseText);
  }

  return {
    original: originalDescription,
    enhanced,
    keywords,
    useCases,
    category,
    plane
  };
}

/**
 * Apply description enhancement to a tool definition
 */
export function applyDescriptionEnhancement(tool: any, taxonomy: any): any {
  const enhancement = enhanceToolDescription(tool.name, tool.description, taxonomy);

  return {
    ...tool,
    description: enhancement.enhanced
  };
}
