# Atlassian Test Setup Guide

**Purpose**: Detailed guide for Atlassian (Jira/Confluence) authentication setup for JARVIS framework testing
**Last Updated**: January 08, 2026
**Status**: Production Ready

---

## Overview

This guide provides detailed instructions for setting up Atlassian authentication for testing JARVIS framework capabilities including Jira issue tracking and Confluence documentation integration.

---

## Prerequisites

- Atlassian account (Jira and/or Confluence access)
- Node.js 18+ installed
- Cursor IDE with MCP support
- JARVIS framework installed

---

## Quick Start

### 1. Get Atlassian API Token

1. Go to [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click **"Create API token"**
3. Enter label: `JARVIS-Test-Token`
4. Copy token

### 2. Gather Required Information

- **Atlassian Host**: `yourcompany.atlassian.net`
- **Email**: `your-email@example.com`
- **API Token**: Token from step 1

### 3. Configure MCP Server

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/atlassian-mcp-server/index.ts"
      ],
      "description": "Atlassian MCP Server - Jira and Confluence integration",
      "env": {
        "ATLASSIAN_HOST": "your-domain.atlassian.net",
        "ATLASSIAN_EMAIL": "your-email@example.com",
        "ATLASSIAN_API_TOKEN": "your-api-token-here"
      }
    }
  }
}
```

### 4. Restart Cursor

Close and reopen Cursor to load the MCP server.

---

## Detailed Setup

### Step 1: Get Atlassian API Token

1. Navigate to [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click **"Create API token"**
3. Enter a descriptive label: `JARVIS-Test-Token`
4. Click **"Create"**
5. **IMPORTANT**: Copy the token immediately - you won't be able to see it again

**Note**: API tokens don't expire, but you can revoke them at any time.

### Step 2: Gather Required Information

You'll need three pieces of information:

1. **Atlassian Host**: Your Atlassian instance URL
   - Format: `yourcompany.atlassian.net`
   - Example: `candescent.atlassian.net`
   - Find it in your Atlassian URL when logged in

2. **Email**: Your Atlassian account email
   - Format: `your-email@example.com`
   - Must match the account that created the API token

3. **API Token**: The token you created in Step 1
   - Format: Long alphanumeric string
   - Example: `ATATT3xFfGF0...` (truncated for security)

### Step 3: Install Dependencies

Ensure Node.js dependencies are installed:

```bash
cd /home/augustine/Cursor_Projects/JARVIS/atlassian-mcp-server
npm install
```

### Step 4: Configure MCP Server

Edit `~/.cursor/mcp.json` and add the Atlassian MCP server configuration:

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/atlassian-mcp-server/index.ts"
      ],
      "description": "Atlassian MCP Server - Jira and Confluence integration",
      "env": {
        "ATLASSIAN_HOST": "your-domain.atlassian.net",
        "ATLASSIAN_EMAIL": "your-email@example.com",
        "ATLASSIAN_API_TOKEN": "your-api-token-here"
      }
    }
  }
}
```

**Alternative Environment Variable Names**:
The server also accepts these alternative names:
- `JIRA_HOST` (instead of `ATLASSIAN_HOST`)
- `JIRA_EMAIL` (instead of `ATLASSIAN_EMAIL`)
- `JIRA_API_TOKEN` (instead of `ATLASSIAN_API_TOKEN`)

### Step 5: Restart Cursor

**CRITICAL**: You must fully restart Cursor for MCP configuration changes to take effect:

1. Close all Cursor windows
2. Wait a few seconds
3. Reopen Cursor

### Step 6: Verify Installation

1. **Check MCP Server Status**:
   - Open Cursor Settings → Tools & MCP
   - Look for "atlassian" in installed MCP servers
   - Status should show as connected

2. **Test Connection**:
   - In Cursor chat, try: "Search for open Jira issues"
   - Or: "List Confluence pages"

---

## Test Project Setup

### Jira Test Project

For testing, ensure you have access to:

1. **Test Project**: Create or request access to a test Jira project
   - Project key: `TEST` (or similar)
   - Project name: "JARVIS Test Project"
   - Project type: Software (recommended)

2. **Required Permissions**:
   - Browse projects
   - Create issues
   - Edit issues
   - View issue details

3. **Test Issue Types**: Ensure these issue types are available:
   - Task
   - Bug
   - Story

### Confluence Test Space

For testing, ensure you have access to:

1. **Test Space**: Create or request access to a test Confluence space
   - Space key: `TEST` (or similar)
   - Space name: "JARVIS Test Space"
   - Space type: Team space (recommended)

2. **Required Permissions**:
   - View space
   - Create pages
   - Edit pages

3. **Test Pages**: Create test pages for testing:
   - `Test Page 1`
   - `Test Page 2`

---

## Verification

### Test API Access

Using curl:

```bash
curl -u "your-email@example.com:your-api-token" \
  "https://your-domain.atlassian.net/rest/api/3/myself"
```

Expected response:
```json
{
  "accountId": "...",
  "accountType": "atlassian",
  "emailAddress": "your-email@example.com",
  "displayName": "Your Name",
  ...
}
```

### Test Jira Access

In Cursor chat:
- "Search for Jira issues in project TEST"
- "Get Jira issue TEST-1"
- "Create a test Jira issue"

### Test Confluence Access

In Cursor chat:
- "Search Confluence for 'test'"
- "Get Confluence page with ID 12345"
- "Create a test Confluence page"

---

## Available Tools

### Jira Tools

#### `atlassian_search_jira_issues`
Search for Jira issues using JQL (Jira Query Language).

**Example**:
```
Use atlassian_search_jira_issues with jql="project = TEST AND status = Open", max_results=10
```

#### `atlassian_get_jira_issue`
Get details of a specific Jira issue.

**Example**:
```
Use atlassian_get_jira_issue with issue_key="TEST-123"
```

#### `atlassian_create_jira_issue`
Create a new Jira issue.

**Example**:
```
Use atlassian_create_jira_issue with project_key="TEST", summary="Test Issue", description="This is a test", issue_type="Task"
```

#### `atlassian_update_jira_issue`
Update an existing Jira issue.

**Example**:
```
Use atlassian_update_jira_issue with issue_key="TEST-123", status="In Progress"
```

### Confluence Tools

#### `atlassian_search_confluence`
Search Confluence pages using CQL (Confluence Query Language).

**Example**:
```
Use atlassian_search_confluence with query="text ~ 'test'", space_key="TEST", limit=25
```

#### `atlassian_get_confluence_page`
Get content of a Confluence page.

**Example**:
```
Use atlassian_get_confluence_page with page_id="12345", export_format="storage"
```

#### `atlassian_create_confluence_page`
Create a new Confluence page.

**Example**:
```
Use atlassian_create_confluence_page with space_key="TEST", title="Test Page", content="# Test Page\n\nThis is a test page."
```

---

## Troubleshooting

### "Atlassian credentials not configured"

**Causes**:
- Environment variables not set in `mcp.json`
- Variable names don't match
- Cursor not restarted after configuration

**Solutions**:
1. Verify environment variables are set in `mcp.json`:
   - `ATLASSIAN_HOST`
   - `ATLASSIAN_EMAIL`
   - `ATLASSIAN_API_TOKEN`
2. Check variable names match exactly (case-sensitive)
3. Fully restart Cursor after configuration changes
4. Check for typos in host/email/token

### "Authentication failed"

**Causes**:
- API token incorrect
- Email doesn't match account
- Token revoked or expired

**Solutions**:
1. Verify API token is correct (copy-paste to avoid typos)
2. Check email matches Atlassian account exactly
3. Ensure token hasn't been revoked (check in Atlassian settings)
4. Try regenerating API token

### "Project not found"

**Causes**:
- Project key incorrect
- User doesn't have access
- Project doesn't exist

**Solutions**:
1. Verify project key is correct (case-sensitive)
2. Check user has access to project
3. Ensure project exists in instance
4. Verify permissions for project access

### "Space not found"

**Causes**:
- Space key incorrect
- User doesn't have access
- Space doesn't exist

**Solutions**:
1. Verify space key is correct (case-sensitive)
2. Check user has access to space
3. Ensure space exists in instance
4. Verify permissions for space access

### MCP Server Not Connecting

**Causes**:
- Configuration syntax error
- Cursor not restarted
- Path to server incorrect
- Node.js not installed

**Solutions**:
1. Verify `mcp.json` syntax is valid JSON
2. Fully close and reopen Cursor
3. Check path to `atlassian-mcp-server/index.ts` is correct
4. Verify Node.js 18+ is installed: `node --version`
5. Install dependencies: `cd atlassian-mcp-server && npm install`
6. Review Cursor developer console for errors

---

## Security Best Practices

### API Token Security

1. **Never Share Tokens**: Keep tokens private and secure
2. **Use Descriptive Labels**: Label tokens clearly for easy identification
3. **Revoke Unused Tokens**: Delete tokens that are no longer needed
4. **Monitor Usage**: Review token usage in Atlassian settings
5. **Rotate Regularly**: Consider regenerating tokens periodically

### Access Control

1. **Minimal Permissions**: Grant only required permissions
2. **Test Project Isolation**: Use separate test projects/spaces
3. **Access Logging**: Log all credential access for auditing
4. **Regular Review**: Review access permissions regularly

### Credential Storage

1. **Environment Variables**: Store in `mcp.json` environment variables
2. **Never Commit**: Never commit tokens to version control
3. **Encrypted Storage**: Use encrypted credential storage when available
4. **Access Control**: Limit access to credential files

---

## Quick Reference

### Required Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `ATLASSIAN_HOST` | Atlassian instance URL | `yourcompany.atlassian.net` |
| `ATLASSIAN_EMAIL` | Atlassian account email | `user@example.com` |
| `ATLASSIAN_API_TOKEN` | API token | `ATATT3xFfGF0...` |

### Alternative Variable Names

- `JIRA_HOST` (instead of `ATLASSIAN_HOST`)
- `JIRA_EMAIL` (instead of `ATLASSIAN_EMAIL`)
- `JIRA_API_TOKEN` (instead of `ATLASSIAN_API_TOKEN`)

### Required Permissions

**Jira**:
- Browse projects
- Create issues
- Edit issues
- View issue details

**Confluence**:
- View space
- Create pages
- Edit pages

### Configuration Files

- **MCP Config**: `~/.cursor/mcp.json`
- **Server Code**: `atlassian-mcp-server/index.ts`

---

## Test Account Recommendations

### Dedicated Test Account

For comprehensive testing:

1. **Request Test Account**: Request dedicated test account from administrator
2. **Test Project**: Create or request test Jira project
3. **Test Space**: Create or request test Confluence space
4. **Document Access**: Document project keys and space keys for reference

### Test Data Structure

**Jira Test Project**:
- Project key: `TEST`
- Issue types: Task, Bug, Story
- Test issues: `TEST-1`, `TEST-2`, etc.

**Confluence Test Space**:
- Space key: `TEST`
- Test pages: `Test Page 1`, `Test Page 2`, etc.

---

**Related Documentation**:
- [Test Authentication Setup Guide](TEST-AUTHENTICATION-SETUP.md)
- [GitHub Test Setup Guide](GITHUB-TEST-SETUP.md)
- [Atlassian MCP Server README](../atlassian-mcp-server/README.md)

---

**Last Updated**: January 08, 2026
**Maintained By**: JARVIS Framework Team
