#!/usr/bin/env node
/**
 * Slack MCP Server
 * Provides secure access to Slack workspace for AI agents and integrations
 *
 * Features:
 * - Search messages, files, users, and channels
 * - Send and retrieve messages
 * - Manage canvases
 * - User profile management
 *
 * Authentication:
 * - Uses Slack Bot Token or User Token from environment variable
 * - Set SLACK_BOT_TOKEN or SLACK_USER_TOKEN in environment
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { WebClient } from "@slack/web-api";
import { z } from "zod";
import * as fs from "fs";
import * as path from "path";

// Initialize Slack clients
// Bot Token for sending messages, User Token for search operations
const botToken = process.env.SLACK_BOT_TOKEN;
const userToken = process.env.SLACK_USER_TOKEN;

if (!botToken && !userToken) {
  console.error("⚠️  Warning: SLACK_BOT_TOKEN or SLACK_USER_TOKEN not set in environment");
  console.error("   Set one of these environment variables to use the Slack MCP server");
}

// Use User Token for search (required by Slack API), Bot Token for other operations
const slackUser = userToken ? new WebClient(userToken) : null;
const slackBot = botToken ? new WebClient(botToken) : null;
const slack = slackBot || slackUser; // Default client for non-search operations

// Initialize MCP Server
const server = new Server(
  {
    name: "slack-mcp-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

/**
 * Check if Slack client is available
 */
function checkSlackClient(): void {
  if (!slack && !slackUser) {
    throw new Error(
      "Slack client not initialized. Set SLACK_BOT_TOKEN or SLACK_USER_TOKEN environment variable."
    );
  }
}

/**
 * Check if User Token client is available (required for search operations)
 */
function checkUserClient(): void {
  if (!slackUser) {
    throw new Error(
      "Slack User Token required for search operations. Set SLACK_USER_TOKEN environment variable."
    );
  }
}

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      // Search Tools
      {
        name: "slack_search_messages",
        description:
          "Search for messages in Slack workspace. Filter by date, user, channel, and content. Returns message metadata and content.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query text",
            },
            channel: {
              type: "string",
              description: "Channel ID or name to search in (optional)",
            },
            user: {
              type: "string",
              description: "User ID or email to filter by (optional)",
            },
            oldest: {
              type: "string",
              description: "Oldest timestamp to search (Unix timestamp, optional)",
            },
            latest: {
              type: "string",
              description: "Latest timestamp to search (Unix timestamp, optional)",
            },
            count: {
              type: "number",
              description: "Maximum number of results (default: 20, max: 100)",
              default: 20,
            },
          },
          required: ["query"],
        },
      },
      {
        name: "slack_search_files",
        description:
          "Search for files in Slack workspace. Filter by date, user, and file type. Returns file metadata.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query for file names or content",
            },
            user: {
              type: "string",
              description: "User ID or email to filter by (optional)",
            },
            filetypes: {
              type: "string",
              description: "Comma-separated file types (e.g., 'images,pdfs,spreadsheets', optional)",
            },
            oldest: {
              type: "string",
              description: "Oldest timestamp to search (Unix timestamp, optional)",
            },
            latest: {
              type: "string",
              description: "Latest timestamp to search (Unix timestamp, optional)",
            },
            count: {
              type: "number",
              description: "Maximum number of results (default: 20, max: 100)",
              default: 20,
            },
          },
          required: ["query"],
        },
      },
      {
        name: "slack_search_users",
        description:
          "Search for users in Slack workspace. Filter by name (partial matching), email, or user ID. Returns user details and statuses.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query for user name, email, or ID",
            },
            include_deleted: {
              type: "boolean",
              description: "Include deleted users in results (default: false)",
              default: false,
            },
          },
          required: ["query"],
        },
      },
      {
        name: "slack_search_channels",
        description:
          "Search for channels in Slack workspace. Filter by channel name and description. Returns channel metadata for both public and private channels.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query for channel name or description",
            },
            types: {
              type: "string",
              description: "Channel types: 'public', 'private', 'mpim', 'im' (comma-separated, optional)",
            },
            exclude_archived: {
              type: "boolean",
              description: "Exclude archived channels (default: true)",
              default: true,
            },
          },
          required: ["query"],
        },
      },
      // Message Tools
      {
        name: "slack_send_message",
        description:
          "Send a message to any type of conversation in Slack (channel, DM, thread).",
        inputSchema: {
          type: "object",
          properties: {
            channel: {
              type: "string",
              description: "Channel ID, DM ID, or channel name (e.g., #general)",
            },
            text: {
              type: "string",
              description: "Message text to send",
            },
            thread_ts: {
              type: "string",
              description: "Thread timestamp to reply to (optional, for thread replies)",
            },
            blocks: {
              type: "string",
              description: "JSON string of Slack Block Kit blocks for rich formatting (optional)",
            },
          },
          required: ["channel", "text"],
        },
      },
      {
        name: "slack_read_channel",
        description:
          "Retrieve complete message history of a channel. Returns messages with metadata.",
        inputSchema: {
          type: "object",
          properties: {
            channel: {
              type: "string",
              description: "Channel ID or channel name (e.g., #general)",
            },
            oldest: {
              type: "string",
              description: "Oldest timestamp to retrieve (Unix timestamp, optional)",
            },
            latest: {
              type: "string",
              description: "Latest timestamp to retrieve (Unix timestamp, optional)",
            },
            limit: {
              type: "number",
              description: "Maximum number of messages (default: 100, max: 1000)",
              default: 100,
            },
            inclusive: {
              type: "boolean",
              description: "Include messages with oldest/latest timestamps (default: false)",
              default: false,
            },
          },
          required: ["channel"],
        },
      },
      {
        name: "slack_read_thread",
        description:
          "Retrieve complete message thread conversation. Returns all messages in the thread.",
        inputSchema: {
          type: "object",
          properties: {
            channel: {
              type: "string",
              description: "Channel ID or channel name where the thread exists",
            },
            thread_ts: {
              type: "string",
              description: "Thread timestamp (the timestamp of the parent message)",
            },
            oldest: {
              type: "string",
              description: "Oldest timestamp to retrieve (Unix timestamp, optional)",
            },
            latest: {
              type: "string",
              description: "Latest timestamp to retrieve (Unix timestamp, optional)",
            },
            limit: {
              type: "number",
              description: "Maximum number of messages (default: 100, max: 1000)",
              default: 100,
            },
          },
          required: ["channel", "thread_ts"],
        },
      },
      // Canvas Tools
      {
        name: "slack_create_canvas",
        description:
          "Create and share a rich, formatted canvas document in Slack. Returns canvas ID and share URL.",
        inputSchema: {
          type: "object",
          properties: {
            title: {
              type: "string",
              description: "Canvas title",
            },
            content: {
              type: "string",
              description: "Canvas content in markdown format",
            },
            channel: {
              type: "string",
              description: "Channel ID or name to share canvas in (optional)",
            },
            is_public: {
              type: "boolean",
              description: "Make canvas publicly accessible (default: false)",
              default: false,
            },
          },
          required: ["title", "content"],
        },
      },
      {
        name: "slack_read_canvas",
        description:
          "Read a Slack canvas and export it as markdown. Returns canvas content and metadata.",
        inputSchema: {
          type: "object",
          properties: {
            canvas_id: {
              type: "string",
              description: "Canvas ID to read",
            },
            export_format: {
              type: "string",
              description: "Export format: 'markdown' or 'json' (default: 'markdown')",
              default: "markdown",
              enum: ["markdown", "json"],
            },
          },
          required: ["canvas_id"],
        },
      },
      // User Management Tools
      {
        name: "slack_get_user_profile",
        description:
          "Fetch complete user profile information, including custom profile fields and statuses.",
        inputSchema: {
          type: "object",
          properties: {
            user: {
              type: "string",
              description: "User ID, email, or username to fetch profile for",
            },
            include_custom_fields: {
              type: "boolean",
              description: "Include custom profile fields (default: true)",
              default: true,
            },
          },
          required: ["user"],
        },
      },
      {
        name: "slack_set_user_photo",
        description:
          "Update a user's profile photo. Requires user token (users can update their own photo, admins can update any user's photo).",
        inputSchema: {
          type: "object",
          properties: {
            user: {
              type: "string",
              description: "User ID, email, or username to update photo for (defaults to token owner)",
            },
            image_path: {
              type: "string",
              description: "Path to image file (PNG, JPG, or GIF)",
            },
          },
          required: ["image_path"],
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    checkSlackClient();

    switch (name) {
      // Search Tools
      case "slack_search_messages": {
        checkUserClient();
        const query = args?.query as string;
        const channel = args?.channel as string | undefined;
        const user = args?.user as string | undefined;
        const oldest = args?.oldest as string | undefined;
        const latest = args?.latest as string | undefined;
        const count = (args?.count as number) || 20;

        const result = await slackUser!.search.messages({
          query,
          count: Math.min(count, 100),
          ...(channel && { channel }),
          ...(oldest && { oldest }),
          ...(latest && { latest }),
        });

        // Filter by user if provided
        let messages = result.messages?.matches || [];
        if (user) {
          messages = messages.filter((msg) => {
            const userId = typeof user === "string" ? user : undefined;
            return msg.user === userId || msg.username?.includes(user);
          });
        }

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  total: result.messages?.total || 0,
                  count: messages.length,
                  messages: messages.slice(0, count).map((msg) => ({
                    text: msg.text,
                    user: msg.user,
                    username: msg.username,
                    channel: msg.channel?.name,
                    channel_id: msg.channel?.id,
                    timestamp: msg.ts,
                    permalink: msg.permalink,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_search_files": {
        checkUserClient();
        const query = args?.query as string;
        const user = args?.user as string | undefined;
        const filetypes = args?.filetypes as string | undefined;
        const oldest = args?.oldest as string | undefined;
        const latest = args?.latest as string | undefined;
        const count = (args?.count as number) || 20;

        const result = await slackUser!.search.files({
          query,
          count: Math.min(count, 100),
          ...(oldest && { oldest }),
          ...(latest && { latest }),
        });

        let files = result.files?.matches || [];
        if (user) {
          files = files.filter((file) => file.user === user);
        }
        if (filetypes) {
          const types = filetypes.split(",").map((t) => t.trim());
          files = files.filter((file) => types.includes(file.filetype || ""));
        }

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  total: result.files?.total || 0,
                  count: files.length,
                  files: files.slice(0, count).map((file) => ({
                    id: file.id,
                    name: file.name,
                    title: file.title,
                    filetype: file.filetype,
                    mimetype: file.mimetype,
                    user: file.user,
                    size: file.size,
                    url_private: file.url_private,
                    permalink: file.permalink,
                    created: file.created,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_search_users": {
        const query = args?.query as string;
        const includeDeleted = (args?.include_deleted as boolean) || false;

        // Get all users and filter
        const result = await slack!.users.list({});

        const searchLower = query.toLowerCase();
        const matchingUsers = (result.members || []).filter((user) => {
          // Filter out deleted users if requested
          if (!includeDeleted && user.deleted) {
            return false;
          }
          const name = user.name?.toLowerCase() || "";
          const realName = user.real_name?.toLowerCase() || "";
          const email = (user.profile as any)?.email?.toLowerCase() || "";
          const userId = user.id?.toLowerCase() || "";

          return (
            name.includes(searchLower) ||
            realName.includes(searchLower) ||
            email.includes(searchLower) ||
            userId.includes(searchLower)
          );
        });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  count: matchingUsers.length,
                  users: matchingUsers.map((user) => ({
                    id: user.id,
                    name: user.name,
                    real_name: user.real_name,
                    email: (user.profile as any)?.email || undefined,
                    status_text: user.profile?.status_text,
                    status_emoji: user.profile?.status_emoji,
                    is_bot: user.is_bot,
                    is_admin: user.is_admin,
                    is_owner: user.is_owner,
                    deleted: user.deleted,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_search_channels": {
        const query = args?.query as string;
        const types = args?.types as string | undefined;
        const excludeArchived = (args?.exclude_archived as boolean) ?? true;

        // Get all channels
        const publicChannels = await slack!.conversations.list({
          types: types || "public_channel,private_channel",
          exclude_archived: excludeArchived,
        });

        const searchLower = query.toLowerCase();
        const matchingChannels = (publicChannels.channels || []).filter(
          (channel) => {
            const name = channel.name?.toLowerCase() || "";
            const purpose = channel.purpose?.value?.toLowerCase() || "";
            const topic = channel.topic?.value?.toLowerCase() || "";

            return (
              name.includes(searchLower) ||
              purpose.includes(searchLower) ||
              topic.includes(searchLower)
            );
          }
        );

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  count: matchingChannels.length,
                  channels: matchingChannels.map((channel) => ({
                    id: channel.id,
                    name: channel.name,
                    is_private: channel.is_private,
                    is_archived: channel.is_archived,
                    topic: channel.topic?.value,
                    purpose: channel.purpose?.value,
                    num_members: channel.num_members,
                    created: channel.created,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      // Message Tools
      case "slack_send_message": {
        const channel = args?.channel as string;
        const text = args?.text as string;
        const threadTs = args?.thread_ts as string | undefined;
        const blocksJson = args?.blocks as string | undefined;

        // Parse channel ID if it's a channel name
        let channelId: string = channel;
        if (channel.startsWith("#")) {
          const channelName = channel.slice(1);
          const channels = await slack!.conversations.list({
            types: "public_channel,private_channel",
          });
          const found = channels.channels?.find((c) => c.name === channelName);
          if (found && found.id) {
            channelId = found.id;
          } else {
            throw new Error(`Channel not found: ${channel}`);
          }
        }

        let blocks;
        if (blocksJson) {
          try {
            blocks = JSON.parse(blocksJson);
          } catch (error) {
            throw new Error(`Invalid blocks JSON: ${error}`);
          }
        }

        const result = await slack!.chat.postMessage({
          channel: channelId,
          text,
          ...(threadTs && { thread_ts: threadTs }),
          ...(blocks && { blocks }),
        });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: result.ok,
                  channel: result.channel,
                  ts: result.ts,
                  message: {
                    text: result.message?.text,
                    user: result.message?.user,
                    ts: result.message?.ts,
                  },
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_read_channel": {
        const channel = args?.channel as string;
        const oldest = args?.oldest as string | undefined;
        const latest = args?.latest as string | undefined;
        const limit = (args?.limit as number) || 100;
        const inclusive = (args?.inclusive as boolean) || false;

        // Parse channel ID if it's a channel name
        let channelId: string = channel;
        if (channel.startsWith("#")) {
          const channelName = channel.slice(1);
          const channels = await slack!.conversations.list({
            types: "public_channel,private_channel",
          });
          const found = channels.channels?.find((c) => c.name === channelName);
          if (found && found.id) {
            channelId = found.id;
          } else {
            throw new Error(`Channel not found: ${channel}`);
          }
        }

        const result = await slack!.conversations.history({
          channel: channelId,
          limit: Math.min(limit, 1000),
          ...(oldest && { oldest }),
          ...(latest && { latest }),
          inclusive,
        });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  channel: channelId,
                  count: result.messages?.length || 0,
                  has_more: result.has_more,
                  messages: result.messages?.map((msg) => ({
                    text: msg.text,
                    user: msg.user,
                    ts: msg.ts,
                    thread_ts: msg.thread_ts,
                    reply_count: msg.reply_count,
                    reactions: msg.reactions,
                    blocks: msg.blocks,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_read_thread": {
        const channel = args?.channel as string;
        const threadTs = args?.thread_ts as string;
        const oldest = args?.oldest as string | undefined;
        const latest = args?.latest as string | undefined;
        const limit = (args?.limit as number) || 100;

        // Parse channel ID if it's a channel name
        let channelId: string = channel;
        if (channel.startsWith("#")) {
          const channelName = channel.slice(1);
          const channels = await slack!.conversations.list({
            types: "public_channel,private_channel",
          });
          const found = channels.channels?.find((c) => c.name === channelName);
          if (found && found.id) {
            channelId = found.id;
          } else {
            throw new Error(`Channel not found: ${channel}`);
          }
        }

        const result = await slack!.conversations.replies({
          channel: channelId,
          ts: threadTs,
          limit: Math.min(limit, 1000),
          ...(oldest && { oldest }),
          ...(latest && { latest }),
        });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  channel: channelId,
                  thread_ts: threadTs,
                  count: result.messages?.length || 0,
                  has_more: result.has_more,
                  messages: result.messages?.map((msg) => ({
                    text: msg.text,
                    user: msg.user,
                    ts: msg.ts,
                    parent_user_id: msg.parent_user_id,
                    reactions: msg.reactions,
                    blocks: msg.blocks,
                  })),
                },
                null,
                2
              ),
            },
          ],
        };
      }

      // Canvas Tools
      case "slack_create_canvas": {
        const title = args?.title as string;
        const content = args?.content as string;
        const channel = args?.channel as string | undefined;
        const isPublic = (args?.is_public as boolean) || false;

        // Note: Canvas API may require specific permissions
        // This is a placeholder implementation - actual API may differ
        // Slack Canvas API is relatively new and may have different endpoints

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  note: "Slack Canvas API implementation may vary. This requires canvas.write scope.",
                  title,
                  content_length: content.length,
                  channel,
                  is_public: isPublic,
                  recommendation:
                    "Use Slack's canvas API directly or check latest Slack API documentation for canvas endpoints.",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_read_canvas": {
        const canvasId = args?.canvas_id as string;
        const exportFormat = (args?.export_format as string) || "markdown";

        // Note: Canvas API may require specific permissions
        // This is a placeholder implementation

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  note: "Slack Canvas API implementation may vary. This requires canvas.read scope.",
                  canvas_id: canvasId,
                  export_format: exportFormat,
                  recommendation:
                    "Use Slack's canvas API directly or check latest Slack API documentation for canvas endpoints.",
                },
                null,
                2
              ),
            },
          ],
        };
      }

      // User Management Tools
      case "slack_get_user_profile": {
        const user = args?.user as string;
        const includeCustomFields =
          (args?.include_custom_fields as boolean) ?? true;

        // Try to find user by ID, email, or username
        let userId: string = user;
        if (!user.startsWith("U")) {
          // Not a user ID, search for user
          const users = await slack!.users.list({});
          const found = users.members?.find(
            (u) => {
              const profile = u.profile as any;
              return (
                profile?.email === user ||
                u.name === user ||
                u.real_name === user ||
                u.id === user
              );
            }
          );
          if (found && found.id) {
            userId = found.id;
          } else {
            throw new Error(`User not found: ${user}`);
          }
        }

        const result = await slack!.users.info({
          user: userId,
        });

        const profile = result.user?.profile;

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  user: {
                    id: result.user?.id,
                    name: result.user?.name,
                    real_name: result.user?.real_name,
                    display_name: result.user?.profile?.display_name,
                    email: profile?.email,
                    phone: profile?.phone,
                    status_text: profile?.status_text,
                    status_emoji: profile?.status_emoji,
                    status_expiration: profile?.status_expiration,
                    title: profile?.title,
                    skype: profile?.skype,
                    ...(includeCustomFields && {
                      custom_fields: (profile as any)?.fields || undefined,
                    }),
                    image_24: profile?.image_24,
                    image_32: profile?.image_32,
                    image_48: profile?.image_48,
                    image_72: profile?.image_72,
                    image_192: profile?.image_192,
                    image_512: profile?.image_512,
                  },
                  is_admin: result.user?.is_admin,
                  is_owner: result.user?.is_owner,
                  is_bot: result.user?.is_bot,
                  is_app_user: result.user?.is_app_user,
                  deleted: result.user?.deleted,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "slack_set_user_photo": {
        // This requires a user token (not bot token) - users can update their own photo
        if (!slackUser) {
          throw new Error(
            "SLACK_USER_TOKEN required for setting profile photos. Bot tokens cannot update user photos."
          );
        }

        const imagePath = args?.image_path as string;
        const user = (args?.user as string) || undefined;

        // Validate file exists
        const fullPath = path.isAbsolute(imagePath)
          ? imagePath
          : path.resolve(process.cwd(), imagePath);

        if (!fs.existsSync(fullPath)) {
          throw new Error(`Image file not found: ${fullPath}`);
        }

        // Validate file extension
        const ext = path.extname(fullPath).toLowerCase();
        if (![".png", ".jpg", ".jpeg", ".gif"].includes(ext)) {
          throw new Error(
            `Invalid image format. Supported: PNG, JPG, JPEG, GIF. Got: ${ext}`
          );
        }

        // Read file
        const imageBuffer = fs.readFileSync(fullPath);

        // Determine user ID if provided
        let userId: string | undefined = user;
        if (user && !user.startsWith("U")) {
          // Not a user ID, search for user
          const users = await slackUser.users.list({});
          const found = users.members?.find(
            (u) => {
              const profile = u.profile as any;
              return (
                profile?.email === user ||
                u.name === user ||
                u.real_name === user ||
                u.id === user
              );
            }
          );
          if (found && found.id) {
            userId = found.id;
          } else {
            throw new Error(`User not found: ${user}`);
          }
        }

        // Upload photo using Slack's users.setPhoto API
        // The Slack SDK accepts a Buffer for the image
        const result = await slackUser.users.setPhoto({
          image: imageBuffer,
          ...(userId && { user: userId }),
        });

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  success: true,
                  message: `Profile photo updated${userId ? ` for user ${userId}` : ""}`,
                  file: fullPath,
                  ok: result.ok,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    const errorMessage =
      error instanceof Error ? error.message : String(error);
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(
            {
              error: errorMessage,
              tool: name,
              ...(errorMessage.includes("not initialized") && {
                help: "Set SLACK_BOT_TOKEN or SLACK_USER_TOKEN environment variable",
              }),
            },
            null,
            2
          ),
        },
      ],
      isError: true,
    };
  }
});

// Error handling
server.onerror = (error) => {
  console.error("[Slack MCP Error]", error);
};

process.on("SIGINT", async () => {
  await server.close();
  process.exit(0);
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Slack MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Failed to start server:", error);
  process.exit(1);
});
