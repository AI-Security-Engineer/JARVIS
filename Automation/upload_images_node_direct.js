#!/usr/bin/env node
/**
 * Upload images to Confluence page using AtlassianClient directly
 */
import { readFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { AtlassianClient } from '../jarvis-mcp-server/atlassian-client.ts';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const JARVIS_ROOT = join(__dirname, '..');

const PAGE_ID = "578258793"; // Security Tools Standardization Analysis

const images = [
  {
    path: join(JARVIS_ROOT, 'mermaid_images', 'security-tools-standardization-decision-flow.png'),
    comment: 'Security Tools Standardization Decision Flow diagram'
  },
  {
    path: join(JARVIS_ROOT, 'mermaid_images', 'security-methodology-coverage-comparison.png'),
    comment: 'Security Methodology Coverage Comparison diagram'
  }
];

async function main() {
  console.log("=".repeat(80));
  console.log("Uploading Images to Confluence Page");
  console.log("=".repeat(80));

  const client = new AtlassianClient();

  let successCount = 0;
  for (const image of images) {
    console.log(`\n${"=".repeat(80)}`);
    console.log(`📎 Uploading: ${image.path.split('/').pop()}`);
    try {
      const result = await client.attachFileToConfluencePage(PAGE_ID, image.path, image.comment);
      if (result.success) {
        console.log(`✅ Successfully uploaded: ${result.filename}`);
        console.log(`   Attachment ID: ${result.attachment_id}`);
        console.log(`   URL: ${result.url}`);
        successCount++;
      } else {
        console.error(`❌ Error: ${result.error}`);
        if (result.details) {
          console.error(`   Details:`, JSON.stringify(result.details, null, 2));
        }
      }
    } catch (error) {
      console.error(`❌ Error uploading ${image.path}:`, error);
    }
    console.log(`${"=".repeat(80)}`);
  }

  console.log(`\n${"=".repeat(80)}`);
  console.log(`✅ Upload complete: ${successCount}/${images.length} files uploaded`);
  console.log(`${"=".repeat(80)}`);

  process.exit(successCount === images.length ? 0 : 1);
}

main().catch(error => {
  console.error("Fatal error:", error);
  process.exit(1);
});
