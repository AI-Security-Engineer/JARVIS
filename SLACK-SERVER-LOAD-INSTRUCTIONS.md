# Instructions: Load Slack MCP Server to Post Message

**Status:** ✅ Communication profile applied (includes Slack)
**Action Required:** Restart Cursor, then set Slack tokens

---

## Step 1: Communication Profile Applied ✅

The `communication` profile has been applied using JARVIS MCP Harness:
- ✅ Profile loaded: `communication` (~20 tools including all 10 Slack tools)
- ✅ Config updated: `~/.cursor/mcp.json`
- ✅ Backup created: `~/.cursor/mcp.json.backup`

**Next:** Restart Cursor, then configure Slack tokens (Step 2).

---

## Step 2: Restart Cursor

**IMPORTANT:** Close and reopen Cursor completely for the MCP configuration changes to take effect.

After restart, the Slack MCP server will be available (but will need tokens configured).

## Step 3: Set Slack Tokens

Edit `~/.cursor/mcp.json` and add your Slack tokens to the `slack` server configuration:

You need two Slack tokens:

1. **SLACK_BOT_TOKEN** - Bot User OAuth Token (starts with `xoxb-`)
2. **SLACK_USER_TOKEN** - User OAuth Token (starts with `xoxp-`)

### How to Get Tokens:

1. Go to https://api.slack.com/apps
2. Create a new app or select existing app
3. For Bot Token:
   - Go to "OAuth & Permissions"
   - Install app to workspace
   - Copy "Bot User OAuth Token" (xoxb-...)
4. For User Token:
   - Go to "User OAuth Token"
   - Generate token with required scopes
   - Copy token (xoxp-...)

### Required Scopes:

**Bot Token Scopes:**
- `channels:read`
- `channels:history`
- `chat:write`
- `files:read`
- `users:read`
- `users:read.email`
- `canvas:read`
- `canvas:write`

**User Token Scopes:**
- `channels:read`
- `channels:history`
- `chat:write`
- `search:read`

---

## Step 4: Verify Server is Loaded

After restarting, you can verify the server is loaded by:

1. Check Cursor's MCP server status
2. Try using `jarvis_slack_send_message` tool again
3. If server is loaded, the tool will work; if not, you'll get the orchestration plan again

---

## Step 5: Post the Message

Once the Slack server is loaded, use:

**Tool:** `jarvis_slack_send_message`
**Channel:** `#ext-candescent-cursor`
**Message:** (Use the plain text version from `SLACK-RESPONSE-CURSOR-2.4-READY-TO-POST.md`)

Or for Block Kit formatting, use the direct `slack_send_message` MCP tool with:
- **Channel:** `#ext-candescent-cursor`
- **Text:** (Plain text fallback)
- **Blocks:** (Block Kit JSON from ready-to-post file)

---

## Alternative: Switch Back to Different Profile

If you want to switch to a different profile later:

```bash
cd /home/augustine/Cursor_Projects/JARVIS
python3 Integrations/mcp-harness/generate-mcp-config.py <profile_name> --apply
```

Available profiles: `minimal`, `documentation`, `research`, `communication`, `project_management`, `github`, `security`, etc.

See `Integrations/mcp-harness/README.md` for full list.

---

## Troubleshooting

### Server Not Loading
- Verify tokens are correct in `~/.cursor/mcp.json`
- Check Cursor logs for errors
- Ensure tokens have required scopes

### Tool Still Returns Orchestration Plan
- Server may not have loaded properly
- Check if server appears in Cursor's MCP server list
- Try restarting Cursor again

### Token Errors
- Verify tokens are valid and not expired
- Check token scopes match requirements
- Ensure tokens are for the correct workspace

---

## Quick Reference

**Slack Server Config Location:** `Integrations/mcp-harness/mcp-master.json` (lines 15-28)
**MCP Config File:** `~/.cursor/mcp.json`
**Message File:** `SLACK-RESPONSE-CURSOR-2.4-READY-TO-POST.md`

---

_After loading the server, retry the `jarvis_slack_send_message` tool to post the Cursor 2.4 integration message._
