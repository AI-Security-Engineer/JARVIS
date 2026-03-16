# Slack MCP Server

**Version:** 1.0.0
**Status:** Production Ready
**Author:** Augustine Jolliffe

---

## Overview

The Slack MCP Server provides secure access to your Slack workspace, allowing AI agents and integrations to interact with your team's data through the Model Context Protocol (MCP).

**Features:**
- ✅ Search messages, files, users, and channels
- ✅ Send and retrieve messages
- ✅ Read channel history and threads
- ✅ Manage canvases (create and read)
- ✅ User profile management

---

## Prerequisites

- **Node.js 18+** and npm
- **Slack Bot Token** or **User Token**
- **Cursor IDE** (or other MCP-compatible client)

---

## Installation

### 1. Install Dependencies

```bash
cd slack-mcp-server
npm install
```

### 2. Get Slack Token

You need either a **Bot Token** or **User Token** from Slack:

#### Option A: Bot Token (Recommended)

1. Go to [api.slack.com/apps](https://api.slack.com/apps)
2. Create a new app or select existing app
3. Go to **OAuth & Permissions**
4. Add the following **Bot Token Scopes**:
   - `channels:history` - Read channel messages
   - `channels:read` - View basic channel information
   - `chat:write` - Send messages
   - `files:read` - View file information
   - `search:read` - Search messages and files
   - `users:read` - View user information
   - `users:read.email` - View user email addresses
   - `canvas:read` - Read canvases (if using canvas features)
   - `canvas:write` - Create canvases (if using canvas features)
5. Install app to workspace
6. Copy the **Bot User OAuth Token** (starts with `xoxb-`)

#### Option B: User Token

1. Go to [api.slack.com/apps](https://api.slack.com/apps)
2. Create a new app or select existing app
3. Go to **OAuth & Permissions**
4. Add **User Token Scopes** (same as above)
5. Install app to workspace
6. Copy the **User OAuth Token** (starts with `xoxp-`)

### 3. Configure Cursor

Add to `~/.cursor/mcp.json` (Linux/Mac) or `%USERPROFILE%\.cursor\mcp.json` (Windows):

```json
{
  "mcpServers": {
    "slack": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/path/to/JARVIS/slack-mcp-server/index.ts"
      ],
      "env": {
        "SLACK_BOT_TOKEN": "xoxb-your-bot-token-here"
      }
    }
  }
}
```

**Or use User Token:**

```json
{
  "mcpServers": {
    "slack": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/path/to/JARVIS/slack-mcp-server/index.ts"
      ],
      "env": {
        "SLACK_USER_TOKEN": "xoxp-your-user-token-here"
      }
    }
  }
}
```

### 4. Restart Cursor

Close and reopen Cursor to load the MCP server.

---

## Available Tools

### Search Tools

#### `slack_search_messages`
Search for messages in Slack workspace.

**Parameters:**
- `query` (required): Search query text
- `channel` (optional): Channel ID or name to search in
- `user` (optional): User ID or email to filter by
- `oldest` (optional): Oldest timestamp (Unix timestamp)
- `latest` (optional): Latest timestamp (Unix timestamp)
- `count` (optional): Maximum results (default: 20, max: 100)

**Example:**
```
Use slack_search_messages with query="project update", channel="#engineering", count=10
```

#### `slack_search_files`
Search for files in Slack workspace.

**Parameters:**
- `query` (required): Search query for file names or content
- `user` (optional): User ID or email to filter by
- `filetypes` (optional): Comma-separated file types (e.g., "images,pdfs")
- `oldest` (optional): Oldest timestamp
- `latest` (optional): Latest timestamp
- `count` (optional): Maximum results (default: 20)

#### `slack_search_users`
Search for users in Slack workspace.

**Parameters:**
- `query` (required): Search query for user name, email, or ID
- `include_deleted` (optional): Include deleted users (default: false)

#### `slack_search_channels`
Search for channels in Slack workspace.

**Parameters:**
- `query` (required): Search query for channel name or description
- `types` (optional): Channel types: "public", "private", "mpim", "im"
- `exclude_archived` (optional): Exclude archived channels (default: true)

### Message Tools

#### `slack_send_message`
Send a message to any conversation in Slack.

**Parameters:**
- `channel` (required): Channel ID, DM ID, or channel name (e.g., #general)
- `text` (required): Message text to send
- `thread_ts` (optional): Thread timestamp to reply to
- `blocks` (optional): JSON string of Slack Block Kit blocks

**Example:**
```
Use slack_send_message with channel="#general", text="Hello from JARVIS!"
```

#### `slack_read_channel`
Retrieve complete message history of a channel.

**Parameters:**
- `channel` (required): Channel ID or channel name
- `oldest` (optional): Oldest timestamp
- `latest` (optional): Latest timestamp
- `limit` (optional): Maximum messages (default: 100, max: 1000)
- `inclusive` (optional): Include messages with oldest/latest timestamps

#### `slack_read_thread`
Retrieve complete message thread conversation.

**Parameters:**
- `channel` (required): Channel ID or channel name
- `thread_ts` (required): Thread timestamp (parent message timestamp)
- `oldest` (optional): Oldest timestamp
- `latest` (optional): Latest timestamp
- `limit` (optional): Maximum messages (default: 100)

### Canvas Tools

#### `slack_create_canvas`
Create and share a rich, formatted canvas document.

**Parameters:**
- `title` (required): Canvas title
- `content` (required): Canvas content in markdown format
- `channel` (optional): Channel ID or name to share canvas in
- `is_public` (optional): Make canvas publicly accessible (default: false)

**Note:** Canvas API may require specific permissions and endpoints. Check latest Slack API documentation.

#### `slack_read_canvas`
Read a Slack canvas and export as markdown.

**Parameters:**
- `canvas_id` (required): Canvas ID to read
- `export_format` (optional): Export format: "markdown" or "json" (default: "markdown")

### User Management Tools

#### `slack_get_user_profile`
Fetch complete user profile information.

**Parameters:**
- `user` (required): User ID, email, or username
- `include_custom_fields` (optional): Include custom profile fields (default: true)

---

## Example Use Cases

### 1. AI Assistant in Slack

Search through Slack history to answer questions:

```
Use slack_search_messages with query="project deadline", count=5
Use slack_read_channel with channel="#engineering", limit=50
```

### 2. Bring External Content to Slack

Send messages and create canvases from external sources:

```
Use slack_send_message with channel="#general", text="New security update available"
Use slack_create_canvas with title="Security Report", content="# Security Report\n\n..."
```

### 3. Provide Context to AI Agents

Retrieve Slack context for AI agents:

```
Use slack_read_thread with channel="#project-alpha", thread_ts="1234567890.123456"
Use slack_get_user_profile with user="john@example.com"
```

---

## Security & Permissions

### Workspace Admin Controls

- Workspace admins can approve and manage all MCP client integrations
- All API calls respect Slack workspace permissions
- Bot tokens are scoped to specific permissions

### Token Security

- **Never commit tokens to version control**
- Store tokens in environment variables
- Use Bot Tokens instead of User Tokens when possible
- Rotate tokens regularly

### Rate Limits

- Slack API has rate limits
- The server respects Slack's rate limiting
- Large queries may be paginated

---

## Troubleshooting

### "Slack client not initialized"

**Solution:** Set `SLACK_BOT_TOKEN` or `SLACK_USER_TOKEN` environment variable in your MCP config.

### "missing_scope" Error

**Solution:** Add the required scope to your Slack app's OAuth & Permissions settings.

### Messages Not Appearing

**Solution:**
- Verify bot is added to the channel
- Check bot has `chat:write` scope
- Verify channel ID is correct

### Canvas Tools Not Working

**Solution:**
- Canvas API may require different endpoints
- Check latest Slack API documentation
- Verify `canvas:read` and `canvas:write` scopes are added

---

## Development

### Build

```bash
npm run build
```

### Test

```bash
npm test
```

### Development Mode

```bash
npm run dev
```

---

## License

MIT

---

**For Support:** See JARVIS documentation or open an issue in the repository.
