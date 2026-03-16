# GitHub Test Setup Guide

**Purpose**: Detailed guide for GitHub authentication setup for JARVIS framework testing
**Last Updated**: January 08, 2026
**Status**: Production Ready

---

## Overview

This guide provides detailed instructions for setting up GitHub authentication for testing JARVIS framework capabilities including repository management, issue tracking, and code search.

**JARVIS single source (no redundancy):** All three GitHub tokens live only in `jarvis-credentials/credentials.env`:
- `GITHUB_PERSONAL_ACCESS_TOKEN` (personal / ai-business-consulting@proton.me)
- `GITHUB_WORK_TOKEN` (work / AI-Security-Engineer)
- `GITHUB_ENTERPRISE_ADMIN_TOKEN` (enterprise admin)

Run `Automation/update-mcp-with-credentials.sh` to push them into MCP. Scripts load via `source Automation/load-credentials.sh`. Do not store tokens in multiple files.

---

## Prerequisites

- GitHub account (personal and/or work)
- GitHub CLI installed (`gh` command)
- Cursor IDE with MCP support
- JARVIS framework installed

---

## Quick Start

### 1. Generate Personal Access Token

1. Go to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Configure:
   - **Note**: `JARVIS-Test-Personal`
   - **Expiration**: 90 days
   - **Scopes**: `repo`, `read:org`, `read:user`
4. Copy token

### 2. Configure GitHub CLI

```bash
gh auth login --hostname github.com --hostname-alias github-personal --web
```

### 3. Configure MCP Server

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
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS"
      }
    }
  }
}
```

### 4. Restart Cursor

Close and reopen Cursor to load the MCP server.

---

## Detailed Setup

### Personal Account Setup

#### Step 1: Create Personal Access Token

1. Navigate to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Fill in token details:
   - **Note**: Descriptive name like `JARVIS-Test-Personal`
   - **Expiration**:
     - For testing: 90 days
     - For production: Custom (recommend 1 year with rotation)
   - **Scopes**: Select required scopes:
     - ✅ `repo` - Full control of private repositories
     - ✅ `read:org` - Read org and team membership
     - ✅ `read:user` - Read user profile data
4. Click **"Generate token"**
5. **IMPORTANT**: Copy the token immediately - you won't be able to see it again

#### Step 2: Authenticate GitHub CLI

For multi-account support, use hostname aliases:

```bash
# Authenticate personal account
gh auth login --hostname github.com --hostname-alias github-personal --web

# Follow browser prompts to complete authentication

# Verify authentication
gh auth status --hostname github-personal
```

Expected output:
```
github.com
  ✓ Logged in to github.com as YourUsername (github-personal)
  ✓ Git operations for github.com configured to use github CLI
  ✓ Token: gho_xxxxxxxxxxxxxxxxxxxx
```

#### Step 3: Configure MCP Server

Edit `~/.cursor/mcp.json` and add:

```json
{
  "mcpServers": {
    "github-personal": {
      "command": "/home/augustine/Cursor_Projects/JARVIS/Integrations/mcp-harness/github-mcp-wrapper.sh",
      "args": [],
      "description": "GitHub MCP Server (Personal Account) - Uses personal GitHub account via GitHub CLI",
      "env": {
        "GITHUB_ACCOUNT_TYPE": "personal",
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS",
        "GITHUB_API_URL": ""
      }
    }
  }
}
```

**Alternative**: Direct token configuration (if not using GitHub CLI):

```json
{
  "mcpServers": {
    "github": {
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "(set in jarvis-credentials/credentials.env; run update-mcp-with-credentials.sh)"
      }
    }
  }
}
```

### Work Account Setup

#### Step 1: Create Work Access Token

1. Log in to your work GitHub account
2. Navigate to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
3. Generate token with same scopes as personal account
4. Copy the token

#### Step 2: Authenticate GitHub CLI for Work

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

The JARVIS framework supports automatic account selection:

1. **Repository Classification**: Projects classified in `data/profiles/git-repo-profiles.yaml`
2. **Automatic Routing**: Git credential helper selects appropriate account
3. **Manual Override**: Can specify account in test scripts

Example `git-repo-profiles.yaml`:

```yaml
repositories:
  - path: "AI-Business-Consulting/my-repo"
    profile: "personal"
  - path: "AI-Security-Engineer/work-repo"
    profile: "work"
```

---

## Verification

### Test GitHub CLI Authentication

```bash
# Test personal account
gh auth status --hostname github-personal

# Test work account
gh auth status --hostname github-work

# Test API access
gh api user --hostname github-personal
gh api user --hostname github-work
```

### Test MCP Server Connection

1. Restart Cursor completely
2. Check Cursor Settings → Tools & MCP
3. Verify "github-personal" (and "github-work" if configured) appears
4. Test in Cursor chat:
   - "List my GitHub repositories"
   - "Search for issues in my repositories"

### Test Token Access

```bash
# Using GitHub CLI
gh api user --hostname github-personal

# Using curl with token
curl -H "Authorization: token YOUR_TOKEN" https://api.github.com/user
```

---

## Test Account Recommendations

### Dedicated Test Account

For comprehensive testing, consider:

1. **Create Test Account**: `github.com/join` with test-specific email
2. **Test Organization**: Create organization for organization-level tests
3. **Test Repositories**: Create repos with `test-` prefix:
   - `test-repo-1`
   - `test-repo-2`
4. **Minimal Scopes**: Use only required scopes for test tokens

### Test Repository Structure

```
test-organization/
├── test-repo-basic/          # Basic repository tests
├── test-repo-issues/          # Issue tracking tests
├── test-repo-branches/        # Branch management tests
└── test-repo-actions/         # GitHub Actions tests
```

---

## Token Management

### Token Scopes Reference

| Scope | Description | Required For |
|-------|-------------|--------------|
| `repo` | Full control of private repositories | Repository management, code access |
| `read:org` | Read org and team membership | Organization-level operations |
| `read:user` | Read user profile data | User information access |
| `workflow` | Update GitHub Action workflows | CI/CD testing (optional) |

### Token Rotation

**Best Practices**:
1. **Rotate Every 90 Days**: Update tokens regularly
2. **Monitor Usage**: Review token usage in GitHub settings
3. **Revoke Old Tokens**: Delete unused tokens
4. **Update Configuration**: Update `mcp.json` with new tokens

**Rotation Process**:
1. Generate new token
2. Update `mcp.json` with new token
3. Restart Cursor
4. Verify connection
5. Revoke old token

---

## Troubleshooting

### "Authentication failed"

**Causes**:
- Token expired or invalid
- Token missing required scopes
- Email doesn't match GitHub account

**Solutions**:
1. Verify token is correct and not expired
2. Check token has required scopes (`repo`, `read:org`, `read:user`)
3. Ensure email matches GitHub account
4. Try regenerating token

### "Repository not found"

**Causes**:
- Repository doesn't exist
- Token lacks `repo` scope
- Account doesn't have access

**Solutions**:
1. Verify repository exists and is accessible
2. Check token has `repo` scope
3. Ensure account has access to repository
4. Verify repository URL is correct

### "Multi-account not working"

**Causes**:
- GitHub CLI hostname aliases not configured
- Repository profile mapping incorrect
- Credential helper not configured

**Solutions**:
1. Verify GitHub CLI hostname aliases:
   ```bash
   gh auth status --hostname github-personal
   gh auth status --hostname github-work
   ```
2. Check `git-repo-profiles.yaml` has correct mappings
3. Ensure credential helper script is configured
4. Test with `gh api user --hostname github-personal`

### MCP Server Not Connecting

**Causes**:
- Configuration syntax error
- Cursor not restarted
- Path to wrapper script incorrect

**Solutions**:
1. Verify `mcp.json` syntax is valid JSON
2. Fully close and reopen Cursor
3. Check wrapper script path is correct
4. Review Cursor developer console for errors

---

## Security Considerations

### Token Security

1. **Never Commit Tokens**: Use `.gitignore` for credential files
2. **Minimal Scopes**: Use only required scopes
3. **Set Expiration**: Use token expiration dates
4. **Rotate Regularly**: Update tokens every 90 days
5. **Monitor Usage**: Review token usage logs

### Access Control

1. **Separate Test Accounts**: Use dedicated test accounts
2. **Test Data Isolation**: Use test repositories separate from production
3. **Limited Permissions**: Grant minimal required permissions
4. **Audit Logging**: Log all credential access

---

## Quick Reference

### Configuration Files

- **MCP Config**: `~/.cursor/mcp.json`
- **GitHub CLI Config**: `~/.config/gh/`
- **Repo Profiles**: `data/profiles/git-repo-profiles.yaml`

### Common Commands

```bash
# Authenticate
gh auth login --hostname github.com --hostname-alias github-personal --web

# Check status
gh auth status --hostname github-personal

# Test API
gh api user --hostname github-personal

# List repos
gh repo list --hostname github-personal
```

---

**Related Documentation**:
- [Test Authentication Setup Guide](TEST-AUTHENTICATION-SETUP.md)
- [Atlassian Test Setup Guide](ATLASSIAN-TEST-SETUP.md)
- [GitHub MCP Connection Fix](../Integrations/mcp-harness/GITHUB-MCP-CONNECTION-FIX.md)

---

**Last Updated**: January 08, 2026
**Maintained By**: JARVIS Framework Team
