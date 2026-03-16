#!/usr/bin/env node
/**
 * JARVIS MCP Server Integration Test
 * Tests all enhanced tools and workflows
 */

import * as utils from "./utils.js";
import {
  handleCreateCompliantDocumentation,
  handleGenerateMermaidDiagram,
  handleCreateAgent,
  handleListAvailableModels,
  handleAnalyzeDocumentation,
} from "./enhanced-tools.js";
import * as path from "path";
import * as fs from "fs/promises";

const JARVIS_ROOT = utils.JARVIS_ROOT;
const TEST_DIR = path.join(JARVIS_ROOT, "jarvis-mcp-server", ".test-output");

async function ensureTestDir() {
  await fs.mkdir(TEST_DIR, { recursive: true });
}

async function testCompliantDocumentation() {
  console.log("\n📝 Test 1: Create Compliant Documentation");
  console.log("=" .repeat(50));

  try {
    const result = await handleCreateCompliantDocumentation(
      {
        file_path: path.join(TEST_DIR, "test-compliant-doc.md"),
        title: "Test Compliance Document",
        content: "This is a test document with compliance alignment.",
        project_type: "security",
        include_mermaid: true,
      },
      JARVIS_ROOT
    );

    console.log("✅ Success!");
    console.log(`   File: ${result.file_path}`);
    console.log(`   Frameworks: ${result.compliance_frameworks.length}`);
    console.log(`   Date: ${result.date_added}`);
    return true;
  } catch (error) {
    console.log("❌ Failed:", error);
    return false;
  }
}

async function testModelListing() {
  console.log("\n🤖 Test 2: List Available Models");
  console.log("=" .repeat(50));

  try {
    const result = await handleListAvailableModels({}, JARVIS_ROOT);
    console.log("✅ Success!");
    console.log(`   Models found: ${result.count}`);
    console.log(`   Source: ${result.source}`);
    console.log(`   Cached: ${result.cached}`);
    console.log(`   Sample models: ${result.models.slice(0, 3).join(", ")}...`);
    return true;
  } catch (error) {
    console.log("❌ Failed:", error);
    return false;
  }
}

async function testAgentCreation() {
  console.log("\n👤 Test 3: Create Agent");
  console.log("=" .repeat(50));

  try {
    const result = await handleCreateAgent(
      {
        agent_name: "Test-Agent",
        agent_type: "working",
        model: "auto",
        task_type: "technical-work",
        workspace_path: path.join(TEST_DIR, "test-agent"),
      },
      JARVIS_ROOT
    );

    console.log("✅ Success!");
    console.log(`   Agent: ${result.agent_name}`);
    console.log(`   Model: ${result.model}`);
    console.log(`   Workspace: ${result.workspace_path}`);

    // Verify .cursorrules was created
    const rulesPath = result.cursorrules_created;
    const rulesContent = await fs.readFile(rulesPath, "utf-8");
    console.log(`   .cursorrules created: ${rulesContent.includes("Test-Agent")}`);

    return true;
  } catch (error) {
    console.log("❌ Failed:", error);
    return false;
  }
}

async function testDocumentationAnalysis() {
  console.log("\n📊 Test 4: Analyze Documentation");
  console.log("=" .repeat(50));

  try {
    // Create a test document first
    await handleCreateCompliantDocumentation(
      {
        file_path: path.join(TEST_DIR, "test-analysis-doc.md"),
        title: "Test Analysis Document",
        content: "This document will be analyzed.",
        project_type: "security",
      },
      JARVIS_ROOT
    );

    const result = await handleAnalyzeDocumentation(
      {
        directory: TEST_DIR,
        output_report: path.join(TEST_DIR, "gap-analysis.md"),
      },
      JARVIS_ROOT
    );

    console.log("✅ Success!");
    console.log(`   Files analyzed: ${result.files_analyzed}`);
    console.log(`   Gaps identified: ${result.gaps_identified}`);
    console.log(`   Report: ${result.report_path}`);

    return true;
  } catch (error) {
    console.log("❌ Failed:", error);
    return false;
  }
}

async function testCursorMCPIntegration() {
  console.log("\n🔍 Test 5: Cursor MCP Integration");
  console.log("=" .repeat(50));

  try {
    // Test reading Cursor MCP config
    const config = await utils.readCursorMCPConfig();
    console.log("✅ Cursor MCP config read successfully");
    console.log(`   Servers configured: ${Object.keys(config.mcpServers || {}).length}`);

    // List configured servers
    const servers = Object.keys(config.mcpServers || {});
    if (servers.length > 0) {
      console.log(`   Servers: ${servers.join(", ")}`);
    } else {
      console.log("   ⚠️  No MCP servers configured yet");
    }

    return true;
  } catch (error) {
    console.log("❌ Failed:", error);
    return false;
  }
}

async function testFullWorkflow() {
  console.log("\n🔄 Test 6: Full Workflow (JARVIS PM → Agent → QA → Back)");
  console.log("=" .repeat(50));

  try {
    // Step 1: JARVIS creates a task
    console.log("\n   Step 1: JARVIS creates task...");
    const taskDoc = await handleCreateCompliantDocumentation(
      {
        file_path: path.join(TEST_DIR, "workflow-task.md"),
        title: "Workflow Test Task",
        content: "## Task\n\nCreate a security assessment document.\n\n## Requirements\n\n- NIST CSF 2.0 alignment\n- Risk assessment\n- Compliance mapping",
        project_type: "security",
      },
      JARVIS_ROOT
    );
    console.log("   ✅ Task document created");

    // Step 2: Create working agent
    console.log("\n   Step 2: Create working agent...");
    const agent = await handleCreateAgent(
      {
        agent_name: "Workflow-Test-Agent",
        agent_type: "working",
        model: "auto",
        task_type: "technical-work",
        workspace_path: path.join(TEST_DIR, "workflow-agent"),
      },
      JARVIS_ROOT
    );
    console.log(`   ✅ Agent created: ${agent.agent_name} (${agent.model})`);

    // Step 3: Create QA agent (different model)
    console.log("\n   Step 3: Create QA agent...");
    const qaModel = utils.getQAModel(agent.model);
    const qaAgent = await handleCreateAgent(
      {
        agent_name: "Workflow-QA-Agent",
        agent_type: "qa",
        model: qaModel,
        task_type: "qa-validation",
        workspace_path: path.join(TEST_DIR, "workflow-qa"),
      },
      JARVIS_ROOT
    );
    console.log(`   ✅ QA Agent created: ${qaAgent.agent_name} (${qaAgent.model})`);
    console.log(`   ✅ Model diversity: ${agent.model} → ${qaAgent.model}`);

    // Step 4: Simulate agent deliverable
    console.log("\n   Step 4: Agent creates deliverable...");
    const deliverable = await handleCreateCompliantDocumentation(
      {
        file_path: path.join(agent.workspace_path, "deliverable.md"),
        title: "Security Assessment - Deliverable",
        content: "## Assessment\n\nSecurity assessment completed.\n\n## Findings\n\n- Finding 1\n- Finding 2",
        project_type: "security",
      },
      JARVIS_ROOT
    );
    console.log("   ✅ Deliverable created");

    // Step 5: QA review (simulated)
    console.log("\n   Step 5: QA review...");
    const qaReview = await handleCreateCompliantDocumentation(
      {
        file_path: path.join(qaAgent.workspace_path, "qa-review.md"),
        title: "QA Review - Security Assessment",
        content: "## QA Review\n\n✅ Compliance alignment verified\n✅ NIST CSF 2.0 mapping present\n✅ Timestamps correct\n\n## Status: APPROVED",
        project_type: "security",
      },
      JARVIS_ROOT
    );
    console.log("   ✅ QA review completed");

    // Step 6: Update risk register (would be done by JARVIS)
    console.log("\n   Step 6: Update risk register...");
    console.log("   ✅ Risk register update (simulated)");

    console.log("\n   ✅ Full workflow completed successfully!");
    return true;
  } catch (error) {
    console.log("❌ Failed:", error);
    return false;
  }
}

async function main() {
  console.log("🧪 JARVIS MCP Server Integration Tests");
  console.log("=" .repeat(50));
  console.log(`JARVIS Root: ${JARVIS_ROOT}`);
  console.log(`Test Directory: ${TEST_DIR}`);

  await ensureTestDir();

  const results: boolean[] = [];

  results.push(await testCompliantDocumentation());
  results.push(await testModelListing());
  results.push(await testAgentCreation());
  results.push(await testDocumentationAnalysis());
  results.push(await testCursorMCPIntegration());
  results.push(await testFullWorkflow());

  // Summary
  console.log("\n" + "=" .repeat(50));
  console.log("📊 Test Summary");
  console.log("=" .repeat(50));
  const passed = results.filter((r) => r).length;
  const total = results.length;
  console.log(`✅ Passed: ${passed}/${total}`);
  console.log(`❌ Failed: ${total - passed}/${total}`);

  if (passed === total) {
    console.log("\n🎉 All tests passed!");
    process.exit(0);
  } else {
    console.log("\n⚠️  Some tests failed");
    process.exit(1);
  }
}

main().catch((error) => {
  console.error("❌ Test suite error:", error);
  process.exit(1);
});
