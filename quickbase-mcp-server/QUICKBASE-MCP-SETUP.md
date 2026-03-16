# QuickBase MCP Server - Setup and Testing Guide

**Date:** 2025-12-21
**Status:** ✅ Server Created - Ready for Configuration

---

## ✅ What's Been Created

### 1. QuickBase MCP Server Structure
- **Location:** `/home/augustine/Cursor_Projects/JARVIS/quickbase-mcp-server/`
- **Files Created:**
  - `index.ts` - Main MCP server with QuickBase API client
  - `package.json` - Dependencies and scripts
  - `tsconfig.json` - TypeScript configuration
  - `README.md` - Complete documentation

### 2. QuickBase Tools Available

| Tool | Description |
|------|-------------|
| `quickbase_parse_url` | Parse QuickBase URLs to extract app/table/record IDs |
| `quickbase_query_records` | Query records from QuickBase tables |
| `quickbase_get_record` | Get specific record by ID |
| `quickbase_create_record` | Create new records |
| `quickbase_update_record` | Update existing records |
| `quickbase_get_table_schema` | Get table metadata and field definitions |

---

## 🔧 Configuration Steps

### Step 1: Get QuickBase Tokens

1. **User Token** (Recommended):
   - Go to QuickBase → Settings → My Preferences → Manage Tokens
   - Create a new token
   - Copy the token value

2. **App Token** (Alternative):
   - Go to QuickBase App → Settings → App Management → App Tokens
   - Create a new app token
   - Copy the token value

### Step 2: Configure MCP Server

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "quickbase": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/quickbase-mcp-server/index.ts"
      ],
      "description": "QuickBase MCP Server",
      "env": {
        "QUICKBASE_REALM": "candescent",
        "QUICKBASE_USER_TOKEN": "your-user-token-here",
        "QUICKBASE_APP_TOKEN": "your-app-token-here"
      }
    }
  }
}
```

**Note:** You can use either `QUICKBASE_USER_TOKEN` OR `QUICKBASE_APP_TOKEN`. User token is recommended for broader access.

### Step 3: Restart Cursor

1. Close Cursor completely
2. Reopen Cursor
3. Go to Settings > Tools & MCP
4. Verify "quickbase" appears in "Installed MCP Servers"

---

## 🧪 Testing

### Test 1: Parse Sample URL

**Sample URL:**
```
https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418&rl=erw
```

**Expected Result:**
```json
{
  "appId": "bfd7gf8wa",
  "tableId": "bfd7g2jar",
  "recordId": "7418"
}
```

**Test Command:**
```
Use quickbase_parse_url with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418&rl=erw"
```

### Test 2: Get Table Schema

**Test Command:**
```
Use quickbase_get_table_schema with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/"
```

### Test 3: Query Records

**Test Command:**
```
Use quickbase_query_records with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/", query="{3.EX.123}"
```

### Test 4: Get Record

**Test Command:**
```
Use quickbase_get_record with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418"
```

---

## 📋 URL Structure

QuickBase URLs follow this pattern:
```
https://{realm}.quickbase.com/nav/app/{appId}/table/{tableId}/action/{action}?rid={recordId}
```

**Example:**
- **Realm:** `candescent`
- **App ID:** `bfd7gf8wa`
- **Table ID:** `bfd7g2jar`
- **Record ID:** `7418` (from `rid` query parameter)

---

## 🔗 Integration with JARVIS MCP

The QuickBase MCP server can be used alongside JARVIS MCP server:

1. **Standalone Mode** (Current):
   - Separate MCP server
   - Requires separate configuration
   - Independent tool namespace (`quickbase_*`)

2. **Integrated Mode** (Future):
   - Add QuickBase tools to JARVIS MCP server
   - Single configuration
   - Unified tool namespace (`jarvis_quickbase_*`)

---

## 🚀 Next Steps

1. ✅ **Server Created** - QuickBase MCP server structure complete
2. ⏳ **Configure Tokens** - Add QuickBase tokens to MCP config
3. ⏳ **Test Parsing** - Verify URL parsing works
4. ⏳ **Test API Calls** - Verify API authentication and queries
5. ⏳ **Documentation** - Add usage examples and troubleshooting

---

## 📚 QuickBase API Resources

- **API Documentation:** https://developer.quickbase.com/
- **Authentication:** https://developer.quickbase.com/authentication
- **Query Syntax:** https://developer.quickbase.com/operation/query
- **Field IDs:** Use `quickbase_get_table_schema` to discover field IDs

---

**Status:** Ready for token configuration and testing! 🎉
