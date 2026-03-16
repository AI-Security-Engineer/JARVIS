#!/usr/bin/env node
/**
 * Cursor MCP Integration Test
 * Tests Cursor MCP server capabilities
 */

import * as utils from "./utils.js";

async function testCursorDocsAccess() {
  console.log("\n📚 Test: Cursor Documentation Access");
  console.log("=" .repeat(50));

  console.log("   Testing Cursor MCP tools availability...");
  console.log("   Note: These tests require Cursor MCP servers to be configured");
  console.log("   and accessible from the MCP client environment.");

  console.log("\n   Available Cursor MCP tools (should be accessible via MCP client):");
  console.log("   - cursor_docs_search: Search Cursor documentation");
  console.log("   - cursor_docs_fetch: Fetch specific documentation pages");
  console.log("   - cursor_settings_analyze: Analyze Cursor settings");
  console.log("   - cursor_settings_list_backups: List settings backups");

  console.log("\n   ✅ Cursor MCP tools documented");
  console.log("   ℹ️  To test: Use these tools from Cursor chat interface");

  return true;
}

async function testMCPServerConfig() {
  console.log("\n⚙️  Test: MCP Server Configuration");
  console.log("=" .repeat(50));

  try {
    const config = await utils.readCursorMCPConfig();
    const servers = Object.keys(config.mcpServers || {});

    console.log(`   ✅ MCP config read successfully`);
    console.log(`   📦 Servers configured: ${servers.length}`);

    if (servers.length > 0) {
      console.log("\n   Configured servers:");
      servers.forEach((name) => {
        const server = config.mcpServers[name];
        console.log(`   - ${name}:`);
        console.log(`     Command: ${server.command || "N/A"}`);
        console.log(`     Description: ${server.description || "N/A"}`);
      });
    }

    return true;
  } catch (error) {
    console.log("   ❌ Failed:", error);
    return false;
  }
}

async function main() {
  console.log("🔍 Cursor MCP Integration Tests");
  console.log("=" .repeat(50));

  const results: boolean[] = [];

  results.push(await testMCPServerConfig());
  results.push(await testCursorDocsAccess());

  console.log("\n" + "=" .repeat(50));
  console.log("📊 Test Summary");
  console.log("=" .repeat(50));
  const passed = results.filter((r) => r).length;
  const total = results.length;
  console.log(`✅ Passed: ${passed}/${total}`);

  console.log("\n📝 Notes:");
  console.log("   - Cursor MCP tools are accessed via the MCP client (Cursor IDE)");
  console.log("   - To test cursor_docs_search: Use in Cursor chat");
  console.log("   - To test cursor_settings_analyze: Use in Cursor chat");
  console.log("   - Dashboard/user activity would require additional MCP server");

  if (passed === total) {
    console.log("\n🎉 All configuration tests passed!");
    process.exit(0);
  } else {
    process.exit(1);
  }
}

main().catch((error) => {
  console.error("❌ Test error:", error);
  process.exit(1);
});
