#!/usr/bin/env node
/**
 * Test Cursor Dashboard Access
 */

import { handleAccessCursorDashboard } from "./enhanced-tools.js";
import * as utils from "./utils.js";

const JARVIS_ROOT = utils.JARVIS_ROOT;

async function testDashboardAccess() {
  console.log("🔍 Testing Cursor Dashboard Access");
  console.log("=" .repeat(50));

  try {
    const result = await handleAccessCursorDashboard(
      {
        extract_activity: true,
        extract_stats: true,
      },
      JARVIS_ROOT
    );

    console.log("\n✅ Dashboard Access Test Results:");
    console.log(JSON.stringify(result, null, 2));

    if (result.success) {
      console.log("\n✅ Successfully accessed Cursor dashboard!");
      console.log(`   URL: ${result.url}`);
      console.log(`   Status: ${result.status}`);
      console.log(`   Title: ${result.title}`);
      if (result.authentication_required) {
        console.log(`   ⚠️  Authentication required`);
      }
      if (result.user_email) {
        console.log(`   User: ${result.user_email}`);
      }
      if (result.headings && result.headings.length > 0) {
        console.log(`   Headings found: ${result.headings.length}`);
      }
      if (result.activity_elements && result.activity_elements.length > 0) {
        console.log(`   Activity elements: ${result.activity_elements.length}`);
      }
      if (result.statistics && Object.keys(result.statistics).length > 0) {
        console.log(`   Statistics found: ${Object.keys(result.statistics).length}`);
      }
    } else {
      console.log("\n❌ Failed to access dashboard");
      console.log(`   Error: ${result.error}`);
      if (result.status_code) {
        console.log(`   Status Code: ${result.status_code}`);
      }
    }

    return result.success;
  } catch (error) {
    console.log("\n❌ Test error:", error);
    return false;
  }
}

testDashboardAccess().then((success) => {
  process.exit(success ? 0 : 1);
}).catch((error) => {
  console.error("Fatal error:", error);
  process.exit(1);
});
