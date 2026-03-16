#!/usr/bin/env node
/**
 * Update Confluence AppSec Pages with Snyk vs Contrast Findings
 *
 * Uses AtlassianClient directly to update pages
 */
import { readFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { homedir } from 'os';
import { AtlassianClient } from '../jarvis-mcp-server/atlassian-client.ts';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const JARVIS_ROOT = join(__dirname, '..');

// Read credentials from MCP config
const mcpConfigPath = join(homedir(), '.cursor', 'mcp.json');
let mcpConfig = {};
try {
  mcpConfig = JSON.parse(readFileSync(mcpConfigPath, 'utf-8'));
} catch (e) {
  console.error('Could not read MCP config:', e.message);
  process.exit(1);
}

const atlassianConfig = mcpConfig?.mcpServers?.atlassian?.env || {};
const host = atlassianConfig.ATLASSIAN_HOST;
const email = atlassianConfig.ATLASSIAN_EMAIL;
const token = atlassianConfig.ATLASSIAN_API_TOKEN;

if (!host || !email || !token) {
  console.error('ERROR: Atlassian credentials not found in MCP config');
  console.error(`   Host: ${host || 'MISSING'}`);
  console.error(`   Email: ${email || 'MISSING'}`);
  console.error(`   Token: ${token ? '***' : 'MISSING'}`);
  process.exit(1);
}

// Set environment variables for AtlassianClient
process.env.ATLASSIAN_HOST = host;
process.env.ATLASSIAN_EMAIL = email;
process.env.ATLASSIAN_API_TOKEN = token;

// Read updated page content
const page1File = join(JARVIS_ROOT, 'data', 'confluence_pages', 'child_page_4_security_tools_and_integration_updated.json');
const page2File = join(JARVIS_ROOT, 'data', 'confluence_pages', 'child_page_2_secure_development_lifecycle_(sdlc)_updated.json');

// Page IDs
const PAGE_IDS = {
  security_tools: "546341005",
  sdlc: "546340986"
};

async function main() {
  console.log("=".repeat(80));
  console.log("Updating Confluence AppSec Pages with Snyk vs Contrast Findings");
  console.log("=".repeat(80));

  // Initialize client
  const client = new AtlassianClient();

  // Update Security Tools & Integration page
  console.log("\n" + "=".repeat(80));
  console.log("Page 1: Security Tools & Integration");
  console.log("=".repeat(80));
  try {
    const page1Data = JSON.parse(readFileSync(page1File, 'utf-8'));

    const result1 = await client.updateConfluencePage(
      PAGE_IDS.security_tools,
      page1Data.title,
      page1Data.content,
      "wiki"
    );

    if (result1.success) {
      console.log(`✅ Successfully updated: ${result1.title}`);
      console.log(`   Page ID: ${result1.page_id}`);
      console.log(`   Version: ${result1.version}`);
      console.log(`   URL: ${result1.url}`);
    } else {
      console.error(`❌ Error: ${result1.error}`);
      console.error(`   Details:`, JSON.stringify(result1.details, null, 2));
      process.exit(1);
    }
  } catch (error) {
    console.error(`❌ Error updating Security Tools & Integration page:`, error);
    process.exit(1);
  }

  // Update SDLC page
  console.log("\n" + "=".repeat(80));
  console.log("Page 2: Secure Development Lifecycle (SDLC)");
  console.log("=".repeat(80));
  try {
    const page2Data = JSON.parse(readFileSync(page2File, 'utf-8'));

    const result2 = await client.updateConfluencePage(
      PAGE_IDS.sdlc,
      page2Data.title,
      page2Data.content,
      "wiki"
    );

    if (result2.success) {
      console.log(`✅ Successfully updated: ${result2.title}`);
      console.log(`   Page ID: ${result2.page_id}`);
      console.log(`   Version: ${result2.version}`);
      console.log(`   URL: ${result2.url}`);
    } else {
      console.error(`❌ Error: ${result2.error}`);
      console.error(`   Details:`, JSON.stringify(result2.details, null, 2));
      process.exit(1);
    }
  } catch (error) {
    console.error(`❌ Error updating SDLC page:`, error);
    process.exit(1);
  }

  console.log("\n" + "=".repeat(80));
  console.log("✅ All pages updated successfully!");
  console.log("=".repeat(80));
  console.log("\nNext Step: Upload images to Security Tools Standardization Analysis page (578258793)");
}

main().catch(error => {
  console.error("Fatal error:", error);
  process.exit(1);
});
