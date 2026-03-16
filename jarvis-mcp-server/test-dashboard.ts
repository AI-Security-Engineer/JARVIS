#!/usr/bin/env node
/**
 * Test Dashboard Access Tool
 */

import { handleAccessCursorDashboard } from "./enhanced-tools.js";
import * as utils from "./utils.js";

async function main() {
  console.log("🔍 Testing jarvis_access_cursor_dashboard");
  console.log("=" .repeat(50));

  try {
    const result = await handleAccessCursorDashboard(
      {
        extract_activity: true,
        extract_stats: true,
        prompt_signin: true,
      },
      utils.JARVIS_ROOT
    );

    console.log("\n📊 Dashboard Access Result:");
    console.log(JSON.stringify(result, null, 2));

    if (result.success) {
      console.log("\n✅ Successfully accessed dashboard!");
      if (result.authentication_required) {
        console.log("\n⚠️  Authentication required - see recommendations below");
      }
    } else {
      console.log("\n❌ Dashboard access failed");
      if (result.authentication_required) {
        console.log("\n💡 Recommendation: Use Browser Use MCP for authenticated access");
      }
    }
  } catch (error) {
    console.error("\n❌ Error:", error);
  }
}

main();
