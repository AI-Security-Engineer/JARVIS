# Atlassian MCP Server

**Version:** 1.0.0
**Status:** Production Ready
**Author:** Augustine Jolliffe

---

## Overview

The Atlassian MCP Server provides secure access to your Jira and Confluence workspace, allowing AI agents and integrations to interact with your team's project management and documentation data.

**Features:**
- ✅ Search and retrieve Jira issues
- ✅ Create and update Jira issues
- ✅ Search Confluence pages
- ✅ Read and create Confluence pages

---

## Prerequisites

- **Node.js 18+** and npm
- **Atlassian API Token** (Jira/Confluence)
- **Cursor IDE** (or other MCP-compatible client)

---

## Installation

### 1. Install Dependencies

```bash
cd atlassian-mcp-server
npm install
```

### 2. Get Atlassian API Token

1. Go to [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click **Create API token**
3. Copy the token (you'll need it for configuration)

### 3. Configure Cursor

Add to `~/.cursor/mcp.json` (Linux/Mac) or `%USERPROFILE%\.cursor\mcp.json` (Windows):

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/path/to/JARVIS/atlassian-mcp-server/index.ts"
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

**Note:** You can also use `JIRA_HOST`, `JIRA_EMAIL`, and `JIRA_API_TOKEN` as alternative environment variable names.

### 4. Restart Cursor

Close and reopen Cursor to load the MCP server.

---

## Available Tools

### Jira Tools

#### `atlassian_search_jira_issues`
Search for Jira issues using JQL (Jira Query Language).

**Parameters:**
- `jql` (required): JQL query string
- `project` (optional): Project key filter
- `assignee` (optional): Assignee filter
- `status` (optional): Status filter
- `max_results` (optional): Maximum results (default: 50)

**Example:**
```
Use atlassian_search_jira_issues with jql="project = PROJ AND status = Open", max_results=10
```

#### `atlassian_get_jira_issue`
Get details of a specific Jira issue.

**Parameters:**
- `issue_key` (required): Issue key (e.g., "PROJ-123")

#### `atlassian_create_jira_issue`
Create a new Jira issue.

**Parameters:**
- `project_key` (required): Project key
- `summary` (required): Issue summary
- `description` (optional): Issue description
- `issue_type` (optional): Issue type (default: "Task")
- `assignee` (optional): Assignee email
- `priority` (optional): Priority level

#### `atlassian_update_jira_issue`
Update an existing Jira issue.

**Parameters:**
- `issue_key` (required): Issue key to update
- `summary` (optional): New summary
- `description` (optional): New description
- `status` (optional): New status
- `assignee` (optional): New assignee

### Confluence Tools

#### `atlassian_search_confluence`
Search Confluence pages using CQL (Confluence Query Language).

**Parameters:**
- `query` (required): CQL search query
- `space_key` (optional): Space key to search in
- `limit` (optional): Maximum results (default: 25)

#### `atlassian_get_confluence_page`
Get content of a Confluence page.

**Parameters:**
- `page_id` (required): Page ID
- `export_format` (optional): Format: "wiki", "storage", or "view" (default: "storage")

#### `atlassian_create_confluence_page`
Create a new Confluence page.

**Parameters:**
- `space_key` (required): Space key
- `title` (required): Page title
- `content` (required): Page content
- `parent_id` (optional): Parent page ID for child pages

---

## Example Use Cases

### Search Jira Issues
```
Use atlassian_search_jira_issues with jql="assignee = currentUser() AND status != Done"
```

### Create Jira Issue
```
Use atlassian_create_jira_issue with project_key="PROJ", summary="Fix bug in authentication", description="User cannot log in", issue_type="Bug"
```

### Search Confluence
```
Use atlassian_search_confluence with query="text ~ 'project documentation'", space_key="ENG"
```

### Create Confluence Page
```
Use atlassian_create_confluence_page with space_key="ENG", title="Project Status", content="# Project Status\n\nCurrent status: In progress"
```

---

## Security & Permissions

### API Token Security

- **Never commit tokens to version control**
- Store tokens in environment variables
- Rotate tokens regularly
- Use project-specific tokens when possible

### Required Permissions

**Jira:**
- Browse projects
- Create issues
- Edit issues
- View issue details

**Confluence:**
- View space
- Create pages
- Edit pages

---

## Troubleshooting

### "Atlassian credentials not configured"

**Solution:** Set `ATLASSIAN_HOST`, `ATLASSIAN_EMAIL`, and `ATLASSIAN_API_TOKEN` in your MCP config.

### "Authentication failed"

**Solution:**
- Verify API token is correct
- Check email matches Atlassian account
- Ensure token hasn't expired

### Issues Not Appearing

**Solution:**
- Verify JQL syntax is correct
- Check project key exists
- Ensure user has access to project

---

## License

MIT

---

**For Support:** See JARVIS documentation or open an issue in the repository.
