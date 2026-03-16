#!/usr/bin/env node
/**
 * Tool Search Verification Script
 * Verifies tool search integration is working correctly
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from "fs/promises";
import * as path from "path";
import {
  detectModelCompatibility,
  getToolSearchConfig,
  getFeatureFlagFromEnv,
  supportsToolSearch,
} from "./utils/model-compatibility.js";
import {
  shouldDeferTool,
  getAlwaysLoadedTools,
} from "./utils/tool-categorization.js";
import { getToolSearchLogger } from "./utils/tool-search-logger.js";

interface VerificationResult {
  step: string;
  status: "pass" | "fail" | "warning";
  message: string;
  details?: any;
}

const results: VerificationResult[] = [];
const logger = getToolSearchLogger("verification");

function addResult(step: string, status: "pass" | "fail" | "warning", message: string, details?: any) {
  results.push({ step, status, message, details });
  const icon = status === "pass" ? "✅" : status === "fail" ? "❌" : "⚠️";
  console.log(`${icon} ${step}: ${message}`);
  if (details) {
    console.log(`   Details:`, JSON.stringify(details, null, 2));
  }
}

async function verifyTaxonomyFile(): Promise<boolean> {
  try {
    const taxonomyPath = path.join(process.cwd(), "tool-taxonomy.json");
    const content = await fs.readFile(taxonomyPath, "utf-8");
    const taxonomy = JSON.parse(content);

    if (!taxonomy.always_loaded_tools || !Array.isArray(taxonomy.always_loaded_tools)) {
      addResult("Taxonomy File", "fail", "Taxonomy missing always_loaded_tools array");
      return false;
    }

    if (!taxonomy.tool_categories || typeof taxonomy.tool_categories !== "object") {
      addResult("Taxonomy File", "fail", "Taxonomy missing tool_categories object");
      return false;
    }

    const alwaysLoadedCount = taxonomy.always_loaded_tools.length;
    const categoryCount = Object.keys(taxonomy.tool_categories).length;

    addResult("Taxonomy File", "pass", `Taxonomy loaded: ${alwaysLoadedCount} always-loaded tools, ${categoryCount} categories`, {
      always_loaded: alwaysLoadedCount,
      categories: categoryCount
    });

    return true;
  } catch (error) {
    addResult("Taxonomy File", "fail", `Failed to load taxonomy: ${error instanceof Error ? error.message : String(error)}`);
    return false;
  }
}

async function verifyModelCompatibility(): Promise<boolean> {
  try {
    // Test with supported model
    const supportedModel = "claude-sonnet-4-5";
    const compatibility = detectModelCompatibility(supportedModel);

    if (!compatibility.supportsToolSearch) {
      addResult("Model Compatibility", "fail", "Supported model not detected as compatible");
      return false;
    }

    if (compatibility.toolSearchVariant !== "bm25") {
      addResult("Model Compatibility", "fail", "Expected BM25 variant for supported model");
      return false;
    }

    // Test with unsupported model
    const unsupportedModel = "claude-haiku-3";
    const unsupportedCompatibility = detectModelCompatibility(unsupportedModel);

    if (unsupportedCompatibility.supportsToolSearch) {
      addResult("Model Compatibility", "fail", "Unsupported model incorrectly detected as compatible");
      return false;
    }

    addResult("Model Compatibility", "pass", "Model compatibility detection working correctly", {
      supported: compatibility,
      unsupported: unsupportedCompatibility
    });

    return true;
  } catch (error) {
    addResult("Model Compatibility", "fail", `Model compatibility check failed: ${error instanceof Error ? error.message : String(error)}`);
    return false;
  }
}

async function verifyToolCategorization(): Promise<boolean> {
  try {
    const alwaysLoadedTools = await getAlwaysLoadedTools();

    if (!Array.isArray(alwaysLoadedTools) || alwaysLoadedTools.length === 0) {
      addResult("Tool Categorization", "fail", "No always-loaded tools found");
      return false;
    }

    // Verify core tools are not deferred
    const coreTool = "jarvis_read_file";
    const shouldDeferCore = await shouldDeferTool(coreTool);

    if (shouldDeferCore) {
      addResult("Tool Categorization", "fail", `Core tool ${coreTool} should not be deferred`);
      return false;
    }

    // Verify a tool that should be deferred
    const deferredTool = "jarvis_create_compliant_documentation";
    const shouldDeferDoc = await shouldDeferTool(deferredTool);

    if (!shouldDeferDoc) {
      addResult("Tool Categorization", "warning", `Documentation tool ${deferredTool} may not be deferred (check taxonomy)`);
    }

    addResult("Tool Categorization", "pass", `Tool categorization working: ${alwaysLoadedTools.length} always-loaded tools`, {
      always_loaded_count: alwaysLoadedTools.length,
      core_tool_deferred: shouldDeferCore,
      doc_tool_deferred: shouldDeferDoc
    });

    return true;
  } catch (error) {
    addResult("Tool Categorization", "fail", `Tool categorization check failed: ${error instanceof Error ? error.message : String(error)}`);
    return false;
  }
}

function verifyConfiguration(): boolean {
  try {
    const featureFlag = getFeatureFlagFromEnv();
    const modelName = process.env.CURSOR_MODEL || process.env.ANTHROPIC_MODEL || null;
    const config = getToolSearchConfig(modelName, featureFlag);

    addResult("Configuration", "pass", "Configuration loaded successfully", {
      feature_flag: featureFlag,
      model: modelName || "not detected",
      tool_search_enabled: config.enabled,
      variant: config.variant
    });

    return true;
  } catch (error) {
    addResult("Configuration", "fail", `Configuration check failed: ${error instanceof Error ? error.message : String(error)}`);
    return false;
  }
}

async function verifyLogging(): Promise<boolean> {
  try {
    const logDir = path.join(process.cwd(), "..", "data", "tool-search-logs");

    try {
      await fs.access(logDir);
      addResult("Logging", "pass", "Log directory exists", { log_dir: logDir });
    } catch {
      addResult("Logging", "warning", "Log directory does not exist (will be created on first use)", { log_dir: logDir });
    }

    // Test logger
    logger.info("verification", "Test log message", { test: true });

    return true;
  } catch (error) {
    addResult("Logging", "fail", `Logging check failed: ${error instanceof Error ? error.message : String(error)}`);
    return false;
  }
}

async function main() {
  console.log("🔍 Tool Search Integration Verification\n");
  console.log("=" .repeat(50));

  const checks = [
    { name: "Taxonomy File", fn: verifyTaxonomyFile },
    { name: "Model Compatibility", fn: verifyModelCompatibility },
    { name: "Tool Categorization", fn: verifyToolCategorization },
    { name: "Configuration", fn: verifyConfiguration },
    { name: "Logging", fn: verifyLogging },
  ];

  let allPassed = true;

  for (const check of checks) {
    try {
      const result = await check.fn();
      if (!result) {
        allPassed = false;
      }
    } catch (error) {
      addResult(check.name, "fail", `Check threw error: ${error instanceof Error ? error.message : String(error)}`);
      allPassed = false;
    }
  }

  console.log("\n" + "=".repeat(50));
  console.log("\n📊 Verification Summary:\n");

  const passed = results.filter(r => r.status === "pass").length;
  const failed = results.filter(r => r.status === "fail").length;
  const warnings = results.filter(r => r.status === "warning").length;

  console.log(`✅ Passed: ${passed}`);
  console.log(`❌ Failed: ${failed}`);
  console.log(`⚠️  Warnings: ${warnings}`);

  if (allPassed && failed === 0) {
    console.log("\n✅ All verification checks passed!");
    process.exit(0);
  } else {
    console.log("\n❌ Some verification checks failed. Review the output above.");
    process.exit(1);
  }
}

main().catch(error => {
  console.error("Fatal error during verification:", error);
  process.exit(1);
});
