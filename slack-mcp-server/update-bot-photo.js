#!/usr/bin/env node
/**
 * Update Slack Bot Profile Image
 * Direct script to update AppSecDirector_Slack_Bot profile photo
 */

import { WebClient } from "@slack/web-api";
import * as fs from "fs";
import * as path from "path";

const userToken = process.env.SLACK_USER_TOKEN;
const botToken = process.env.SLACK_BOT_TOKEN;

if (!userToken && !botToken) {
  console.error("ERROR: SLACK_USER_TOKEN or SLACK_BOT_TOKEN environment variable not set");
  process.exit(1);
}

// Use bot token if available (for identifying the bot), user token for updating (requires admin)
const slackBot = botToken ? new WebClient(botToken) : null;
const slackUser = userToken ? new WebClient(userToken) : null;
const slack = slackUser || slackBot;
const imagePath = "/home/augustine/Pictures/AppSecDirector_Avatar.png";

async function updateBotPhoto() {
  try {
    // Read the image file
    if (!fs.existsSync(imagePath)) {
      throw new Error(`Image file not found: ${imagePath}`);
    }

    const imageBuffer = fs.readFileSync(imagePath);
    console.log(`✅ Read image file: ${imagePath} (${imageBuffer.length} bytes)`);

    let botUserId = null;
    let botName = null;

    // First, identify the bot using the bot token (the one that posted)
    if (slackBot) {
      console.log("🔍 Identifying bot from SLACK_BOT_TOKEN...");
      const botAuth = await slackBot.auth.test();
      if (botAuth.user_id) {
        botUserId = botAuth.user_id;
        botName = botAuth.user;
        console.log(`✅ Found bot: ${botName} (ID: ${botUserId})`);
      }
    }

    if (!botUserId) {
      throw new Error("Could not identify bot from SLACK_BOT_TOKEN");
    }

    // Update profile photo - requires user token with users:write scope (admin)
    if (!slackUser) {
      throw new Error("SLACK_USER_TOKEN required with 'users:write' scope to update bot photos. Only workspace admins can update bot profile photos.");
    }

    console.log(`\n📤 Uploading profile photo for ${botName} (${botUserId})...`);
    const result = await slackUser.users.setPhoto({
      user: botUserId,
      image: imageBuffer,
    });

    if (result.ok) {
      console.log("✅ Profile photo updated successfully!");
    } else {
      throw new Error(`Failed to update photo: ${result.error}`);
    }
  } catch (error) {
    console.error("❌ Error:", error instanceof Error ? error.message : String(error));
    if (error instanceof Error && error.message.includes("missing_scope")) {
      console.error("\n💡 Tip: The SLACK_USER_TOKEN needs 'users:write' scope to update profile photos.");
      console.error("   This scope is typically only available to workspace admins.");
      console.error("   You may need to update the bot photo through Slack's UI or have an admin do it.");
    }
    process.exit(1);
  }
}

updateBotPhoto();
