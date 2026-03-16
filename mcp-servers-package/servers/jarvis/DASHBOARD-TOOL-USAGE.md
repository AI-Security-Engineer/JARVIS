# Using jarvis_access_cursor_dashboard Tool

**Date:** 2025-12-01
**Status:** ✅ Tool Ready

---

## How to Use in Cursor

After restarting Cursor, you can use the tool directly from Cursor chat:

### Basic Usage

```
Use jarvis_access_cursor_dashboard
```

### With Options

```
Use jarvis_access_cursor_dashboard with extract_activity=true, extract_stats=true, prompt_signin=true
```

---

## Expected Output

The tool will return JSON with:

```json
{
  "success": true,
  "url": "https://cursor.com/dashboard",
  "status": 200,
  "title": "Cursor Dashboard",
  "fetched_at": "2025-12-01T...",
  "headings": [...],
  "content_preview": "...",
  "activity_elements": [...],
  "statistics": {...},
  "authentication_required": false,
  "links": [...]
}
```

Or if authentication is required:

```json
{
  "success": true,
  "authentication_required": true,
  "note": "Dashboard requires authentication. To access with your MS Edge SSO session:\n\nOption 1: Use Browser Use MCP server tools:\n  - Use browser_navigate to go to https://cursor.com/dashboard\n  - If sign-in needed, use browser_click on sign-in button\n  - Use browser_snapshot to capture authenticated dashboard\n\n...",
  "recommendation": "Use Browser Use MCP: browser_navigate → browser_snapshot → extract data"
}
```

---

## For Authenticated Access (MS Edge SSO)

Since you use MS Edge SSO, use Browser Use MCP tools:

### Step 1: Navigate
```
Use browser_navigate with url="https://cursor.com/dashboard"
```

### Step 2: Check Page
```
Use browser_snapshot
```

### Step 3: Sign In (if needed)
```
Use browser_click on the sign-in button
```
(Your Edge SSO will handle authentication)

### Step 4: Capture Dashboard
```
Use browser_snapshot
```

### Step 5: Extract Data
The snapshot will contain all dashboard content including:
- User activity
- Statistics
- Account information
- Dashboard metrics

---

## Tool Status

✅ **Implemented** - Tool is ready
✅ **Integrated** - Added to JARVIS MCP server
✅ **Built** - TypeScript compilation successful
⏳ **Pending** - Cursor restart required to load

---

## Next Step

**Restart Cursor** to load the new tool, then use it from Cursor chat!

---

**Prepared By:** JARVIS (J.A.R.V.I.S.)
