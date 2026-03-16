# JARVIS Configuration Checklist

**Purpose**: Quick reference for what requires configuration
**Last Updated**: 2026-01-07

---

## ✅ Ready to Use (No Configuration)

These capabilities work immediately:

- ✅ **JARVIS Core** (21 tools)
- ✅ **Fabric Patterns** (233 patterns)
- ✅ **PAI Infrastructure** (4 agents, 5 templates)
- ✅ **Microsoft Learn Docs** (3 tools)
- ✅ **Browser Use** (15 tools)
- ✅ **Cursor MCP** (20 tools)

**Total**: 80+ tools ready immediately

---

## ⚠️ Requires Configuration

### Communication & Collaboration

#### Slack (10 tools)
- **Status**: ⚠️ Needs credentials
- **Required**:
  - `SLACK_BOT_TOKEN`
  - `SLACK_USER_TOKEN`
- **Get From**: [Slack API](https://api.slack.com/apps)
- **Config File**: `~/.cursor/mcp.json`
- **Use Case**: Team communication, project updates, documentation sharing

#### Microsoft 365
- **Status**: ⚠️ Needs credentials
- **Required**:
  - Azure AD app registration
  - `MICROSOFT_CLIENT_ID`
  - `MICROSOFT_CLIENT_SECRET`
  - `MICROSOFT_TENANT_ID`
- **Get From**: [Azure Portal](https://portal.azure.com)
- **Use Case**: SharePoint, Teams, Office 365 integration

---

### Project Management & Issue Tracking

#### Atlassian (7 tools)
- **Status**: ⚠️ Needs verification
- **Required**:
  - `ATLASSIAN_HOST` (e.g., `yourcompany.atlassian.net`)
  - `ATLASSIAN_EMAIL`
  - `ATLASSIAN_API_TOKEN`
- **Get From**: [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
- **Use Case**: Jira issue tracking, Confluence documentation

#### GitHub
- **Status**: ⚠️ Needs credentials
- **Required**:
  - GitHub Personal Access Token
- **Get From**: [GitHub Settings → Developer settings](https://github.com/settings/tokens)
- **Scopes**: `repo`, `read:org`
- **Use Case**: Repository management, issue tracking, code search

---

### Business Data & Integration

#### QuickBase (5 tools)
- **Status**: ⚠️ Needs credentials
- **Required**:
  - `QUICKBASE_REALM`
  - `QUICKBASE_USER_TOKEN`
- **Get From**: QuickBase Account Settings → Security
- **Use Case**: Business data queries, record management, workflow automation

#### BigQuery
- **Status**: ⚠️ Needs credentials
- **Required**:
  - GCP service account
  - `GOOGLE_APPLICATION_CREDENTIALS` (path to JSON)
- **Get From**: [GCP Console](https://console.cloud.google.com)
- **Use Case**: Security event queries, data analysis, reporting

---

### Security & Monitoring

#### CrowdStrike Falcon
- **Status**: ⚠️ Needs credentials
- **Required**:
  - `FALCON_CLIENT_ID`
  - `FALCON_CLIENT_SECRET`
  - `FALCON_BASE_URL` (region URL)
- **Get From**: [CrowdStrike Console](https://falcon.crowdstrike.com) → Support → API Clients
- **Scopes**: Hosts:Read, Detections:Read, Spotlight:Read, Incidents:Read
- **Use Case**: Security host monitoring, detection analysis, vulnerability tracking

#### Contrast Security
- **Status**: ⚠️ Needs credentials
- **Required**:
  - `CONTRAST_HOST_NAME`
  - `CONTRAST_API_KEY`
  - `CONTRAST_SERVICE_KEY`
  - `CONTRAST_USERNAME`
  - `CONTRAST_ORG_ID`
- **Get From**: Contrast Security Settings
- **Use Case**: IAST vulnerability detection, application security scanning

---

### Optional: Local AI

#### PAI Local AI
- **Status**: ⚠️ Optional (works without it)
- **Required**:
  - Local AI server running
  - Network access to AI host
- **Default**: Uses Cursor AI if local AI unavailable
- **Use Case**: Local AI queries with PAI agent context

---

## Configuration Priority

### Start Here (No Config)
1. ✅ Use JARVIS core tools
2. ✅ Try Fabric patterns
3. ✅ Explore PAI agents
4. ✅ Test browser automation

### Add As Needed
1. ⚠️ **Slack** - If you use Slack for team communication
2. ⚠️ **Atlassian** - If you use Jira/Confluence
3. ⚠️ **GitHub** - If you manage repositories
4. ⚠️ **QuickBase** - If you need business data access
5. ⚠️ **Security Tools** - If you need security monitoring

---

## Configuration Template

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "Jarvis_MCP": {
      "command": "npx",
      "args": ["-y", "tsx", "/path/to/jarvis-mcp-server/index.ts"],
      "env": {
        "JARVIS_ROOT": "/path/to/JARVIS"
      }
    },
    "slack": {
      "command": "npx",
      "args": ["-y", "tsx", "/path/to/slack-mcp-server/index.ts"],
      "env": {
        "SLACK_BOT_TOKEN": "YOUR_BOT_TOKEN",
        "SLACK_USER_TOKEN": "YOUR_USER_TOKEN"
      }
    },
    "atlassian": {
      "command": "npx",
      "args": ["-y", "tsx", "/path/to/atlassian-mcp-server/index.ts"],
      "env": {
        "ATLASSIAN_HOST": "yourcompany.atlassian.net",
        "ATLASSIAN_EMAIL": "your-email@company.com",
        "ATLASSIAN_API_TOKEN": "your-api-token"
      }
    }
  }
}
```

---

## Verification

After configuring, verify:

1. **Restart Cursor IDE** (required after config changes)
2. **Run Discovery**:
   ```bash
   python3 Automation/capability-discovery.py --summary
   ```
3. **Check Status**: Look for "operational" vs "needs_credentials"
4. **Test Tool**: Try a simple tool from the configured server

---

## Security Notes

- ⚠️ **Never commit** `~/.cursor/mcp.json` with real credentials
- ✅ **Use backups** with `--backup-personal` for full config
- ✅ **Use default backups** (redacted) for sharing
- ✅ **Rotate tokens** regularly
- ✅ **Use least privilege** scopes for API tokens

---

## Quick Reference

| Integration | Tools | Config Required | Priority |
|------------|-------|----------------|----------|
| JARVIS Core | 21 | ❌ None | ✅ Start Here |
| Fabric Patterns | 233 | ❌ None | ✅ Start Here |
| PAI | 4 | ❌ None | ✅ Start Here |
| Browser Use | 15 | ❌ None | ✅ Start Here |
| Cursor MCP | 20 | ❌ None | ✅ Start Here |
| MS Learn Docs | 3 | ❌ None | ✅ Start Here |
| Slack | 10 | ⚠️ Yes | Medium |
| Atlassian | 7 | ⚠️ Yes | Medium |
| GitHub | - | ⚠️ Yes | Medium |
| QuickBase | 5 | ⚠️ Yes | Low |
| CrowdStrike | - | ⚠️ Yes | Low |
| Contrast | - | ⚠️ Yes | Low |
| Microsoft 365 | - | ⚠️ Yes | Low |
| BigQuery | - | ⚠️ Yes | Low |

---

**See**: `Documentation/USERS-GUIDE.md` for detailed setup instructions
