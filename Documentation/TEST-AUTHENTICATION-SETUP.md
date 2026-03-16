# Test Authentication Setup Guide

**Purpose**: Comprehensive guide for setting up external tool authentication for JARVIS framework testing
**Last Updated**: January 08, 2026
**Status**: Production Ready

---

## Overview

This guide provides step-by-step instructions for configuring authentication for external tools used in JARVIS framework testing. Proper authentication setup enables full test execution and validates integration capabilities.

**Tools Covered**:
- GitHub (Personal and Work accounts)
- Atlassian (Jira and Confluence)

---

## Table of Contents

1. [GitHub Authentication](#github-authentication)
2. [Atlassian Authentication](#atlassian-authentication)
3. [Test Credentials Management](#test-credentials-management)
4. [Security Best Practices](#security-best-practices)
5. [Troubleshooting](#troubleshooting)

---

## GitHub Authentication

### Overview

GitHub authentication supports both personal and work accounts, enabling multi-account workflows for testing repository management, issue tracking, and code search capabilities.

### Personal Account Setup

#### Step 1: Generate Personal Access Token

1. Go to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Configure token:
   - **Note**: `JARVIS-Test-Personal`
   - **Expiration**: Choose appropriate duration (90 days recommended for testing)
   - **Scopes**: Select the following:
     - ✅ `repo` (Full control of private repositories)
     - ✅ `read:org` (Read org and team membership)
     - ✅ `read:user` (Read user profile data)
4. Click **"Generate token"**
5. **Copy the token immediately** (you won't be able to see it again)

#### Step 2: Configure GitHub CLI (Recommended)

For multi-account support, configure GitHub CLI with hostname aliases:

```bash
# Authenticate personal account
gh auth login --hostname github.com --hostname-alias github-personal --web

# Verify authentication
gh auth status --hostname github-personal
```

#### Step 3: Configure MCP Server

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "github-personal": {
      "command": "/home/augustine/Cursor_Projects/JARVIS/Integrations/mcp-harness/github-mcp-wrapper.sh",
      "args": [],
      "description": "GitHub MCP Server (Personal Account)",
      "env": {
        "GITHUB_ACCOUNT_TYPE": "personal",
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS",
        "GITHUB_API_URL": ""
      }
    }
  }
}
```

**Alternative**: Use Personal Access Token directly:

```json
{
  "mcpServers": {
    "github": {
      "env": {
        "GITHUB_TOKEN": "your-personal-access-token-here"
      }
    }
  }
}
```

### Work Account Setup

#### Step 1: Generate Work Access Token

1. Log in to your work GitHub account
2. Go to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
3. Generate token with same scopes as personal account
4. Copy the token

#### Step 2: Configure GitHub CLI for Work Account

```bash
# Authenticate work account
gh auth login --hostname github.com --hostname-alias github-work --web

# Verify authentication
gh auth status --hostname github-work
```

#### Step 3: Configure MCP Server for Work

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "github-work": {
      "command": "/home/augustine/Cursor_Projects/JARVIS/Integrations/mcp-harness/github-mcp-wrapper.sh",
      "args": [],
      "description": "GitHub MCP Server (Work Account)",
      "env": {
        "GITHUB_ACCOUNT_TYPE": "work",
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS"
      }
    }
  }
}
```

### Multi-Account Configuration

The JARVIS framework supports automatic account selection based on repository classification:

1. **Repository Classification**: Projects are classified as `work` or `personal` in `data/profiles/git-repo-profiles.yaml`
2. **Automatic Routing**: Git credential helper automatically selects appropriate account
3. **Manual Override**: Can specify account type in test scripts

### Verification

Test GitHub authentication:

```bash
# Test personal account
gh auth status --hostname github-personal

# Test work account
gh auth status --hostname github-work

# Test token access
gh api user --hostname github-personal
gh api user --hostname github-work
```

### Test Account Recommendations

For testing purposes, consider:

1. **Dedicated Test Account**: Create a GitHub account specifically for testing
2. **Test Organization**: Use a test organization for organization-level tests
3. **Test Repositories**: Create repositories with `test-` prefix for easy identification
4. **Limited Scopes**: Use minimal required scopes for test tokens

---

## Atlassian Authentication

### Overview

Atlassian authentication provides access to Jira (issue tracking) and Confluence (documentation) for testing integration capabilities.

### Step 1: Get Atlassian API Token

1. Go to [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click **"Create API token"**
3. Enter a label: `JARVIS-Test-Token`
4. Click **"Create"**
5. **Copy the token immediately** (you won't be able to see it again)

### Step 2: Gather Required Information

You'll need:
- **Atlassian Host**: Your Atlassian instance URL (e.g., `yourcompany.atlassian.net`)
- **Email**: Your Atlassian account email
- **API Token**: The token you just created

### Step 3: Configure MCP Server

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

**Alternative Environment Variable Names**:
- `JIRA_HOST` (instead of `ATLASSIAN_HOST`)
- `JIRA_EMAIL` (instead of `ATLASSIAN_EMAIL`)
- `JIRA_API_TOKEN` (instead of `ATLASSIAN_API_TOKEN`)

### Step 4: Verify Installation

1. Restart Cursor completely
2. Check MCP server status in Cursor settings
3. Test with a simple query:
   - "Search for open Jira issues"
   - "List Confluence pages"

### Test Project Access

For testing, ensure you have access to:

1. **Test Jira Project**: A project for creating test issues
2. **Test Confluence Space**: A space for creating test pages
3. **Permissions**:
   - Jira: Browse projects, Create issues, Edit issues
   - Confluence: View space, Create pages, Edit pages

### Verification

Test Atlassian authentication:

```bash
# Test API access (using curl)
curl -u "your-email@example.com:your-api-token" \
  "https://your-domain.atlassian.net/rest/api/3/myself"
```

---

## Test Credentials Management

### Environment Variables

Store test credentials securely using environment variables:

#### Option 1: JARVIS Single Source (Required – No Redundancy)

Store all credentials in **`jarvis-credentials/credentials.env`** only. Do not duplicate tokens elsewhere.

```bash
# GitHub (single source – no other files)
GITHUB_PERSONAL_ACCESS_TOKEN=your-personal-token-here
GITHUB_WORK_TOKEN=your-work-token-here
GITHUB_ENTERPRISE_ADMIN_TOKEN=your-enterprise-admin-token-here

# Atlassian
ATLASSIAN_HOST=your-domain.atlassian.net
ATLASSIAN_EMAIL=your-email@example.com
ATLASSIAN_API_TOKEN=your-api-token-here
```

Then run `Automation/update-mcp-with-credentials.sh` to push into MCP. Scripts: `source Automation/load-credentials.sh`.

**Security Note**: Never commit `credentials.env`. It is in `.gitignore`.

#### Option 2: MCP Configuration

Tokens are injected from `credentials.env` via `update-mcp-with-credentials.sh`. Do not paste tokens into `mcp.json`; keep them only in `credentials.env`.

### Credential Storage Best Practices

1. **Never Commit Credentials**: Use `.gitignore` for credential files
2. **Use Environment Variables**: Prefer environment variables over hardcoded values
3. **Rotate Regularly**: Update tokens every 90 days
4. **Minimal Scopes**: Use only required scopes for test tokens
5. **Separate Test Accounts**: Use dedicated test accounts when possible

### Test Account Creation Guide

#### GitHub Test Account

1. Create a new GitHub account: `github.com/join`
2. Create a test organization (optional)
3. Generate Personal Access Token with minimal scopes
4. Create test repositories with `test-` prefix

#### Atlassian Test Access

1. Request test project access from administrator
2. Create test space in Confluence
3. Generate API token for test account
4. Document test project keys and space keys

---

## Security Best Practices

### Token Security

1. **Never Share Tokens**: Keep tokens private
2. **Use Minimal Scopes**: Only grant required permissions
3. **Set Expiration**: Use token expiration dates
4. **Rotate Regularly**: Update tokens every 90 days
5. **Monitor Usage**: Review token usage logs regularly

### Credential Storage

1. **Environment Variables**: Store in environment variables, not code
2. **Encrypted Storage**: Use encrypted credential storage when available
3. **Access Control**: Limit access to credential files
4. **Audit Logging**: Log credential access for security auditing

### Test Environment Isolation

1. **Separate Test Accounts**: Use dedicated test accounts
2. **Test Data Isolation**: Use test projects/spaces separate from production
3. **Cleanup Procedures**: Automatically clean up test data after tests
4. **Access Restrictions**: Limit test account permissions

### Compliance Considerations

1. **Token Rotation Policy**: Follow organizational token rotation policies
2. **Audit Requirements**: Ensure test credentials meet audit requirements
3. **Access Logging**: Log all credential usage for compliance
4. **Data Retention**: Follow data retention policies for test data

---

## Troubleshooting

### GitHub Authentication Issues

#### "Authentication failed"

**Solutions**:
- Verify token is correct and not expired
- Check token has required scopes
- Ensure email matches GitHub account
- Try regenerating token

#### "Repository not found"

**Solutions**:
- Verify repository exists and is accessible
- Check token has `repo` scope
- Ensure account has access to repository
- Verify repository URL is correct

#### "Multi-account not working"

**Solutions**:
- Verify GitHub CLI hostname aliases configured
- Check `git-repo-profiles.yaml` has correct mappings
- Ensure credential helper script is configured
- Test with `gh auth status --hostname github-personal`

### Atlassian Authentication Issues

#### "Atlassian credentials not configured"

**Solutions**:
- Verify environment variables set in `mcp.json`
- Check variable names match (`ATLASSIAN_HOST`, `ATLASSIAN_EMAIL`, `ATLASSIAN_API_TOKEN`)
- Restart Cursor after configuration changes
- Check for typos in host/email/token

#### "Authentication failed"

**Solutions**:
- Verify API token is correct
- Check email matches Atlassian account
- Ensure token hasn't expired
- Try regenerating API token

#### "Project not found"

**Solutions**:
- Verify project key is correct
- Check user has access to project
- Ensure project exists in instance
- Verify permissions for project access

### General Troubleshooting

#### MCP Server Not Connecting

1. **Check Configuration**: Verify `mcp.json` syntax is correct
2. **Restart Cursor**: Fully close and reopen Cursor
3. **Check Logs**: Review Cursor developer console for errors
4. **Verify Paths**: Ensure file paths in config are correct
5. **Test Manually**: Try running MCP server command directly

#### Test Execution Failing

1. **Verify Credentials**: Check credentials are set correctly
2. **Check Permissions**: Ensure tokens have required scopes
3. **Test Manually**: Try API calls manually with curl/gh
4. **Review Logs**: Check test execution logs for specific errors
5. **Check Network**: Verify network connectivity to services

---

## Quick Reference

### GitHub Token Scopes

- `repo`: Full control of private repositories
- `read:org`: Read org and team membership
- `read:user`: Read user profile data
- `workflow`: Update GitHub Action workflows (if needed)

### Atlassian Required Permissions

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

- **MCP Configuration**: `~/.cursor/mcp.json`
- **GitHub CLI Config**: `~/.config/gh/`
- **Git Repo Profiles**: `data/profiles/git-repo-profiles.yaml`
- **Test Credentials Template**: `Examples/test-credentials-template.env`

---

## Next Steps

After completing authentication setup:

1. **Verify Setup**: Run test authentication verification
2. **Run Tests**: Execute test suite with authentication
3. **Review Results**: Check test execution reports
4. **Document Issues**: Report any authentication problems

---

**Related Documentation**:
- [GitHub Test Setup Guide](GITHUB-TEST-SETUP.md)
- [Atlassian Test Setup Guide](ATLASSIAN-TEST-SETUP.md)
- [User Guide](USERS-GUIDE.md)
- [Configuration Checklist](CONFIGURATION-CHECKLIST.md)

---

**Last Updated**: January 08, 2026
**Maintained By**: JARVIS Framework Team
