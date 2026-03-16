# Cursor Dashboard Access - Authentication Guide

**Date:** 2025-12-01
**Status:** ✅ Enhanced with Authentication Support

---

## Overview

The `jarvis_access_cursor_dashboard` tool now supports authenticated access to the Cursor dashboard using your MS Edge SSO session.

---

## Authentication Options

### Option 1: Browser Use MCP (Recommended for SSO)

**Best for:** MS Edge SSO users who want seamless authentication

**Steps:**
1. Use Browser Use MCP tools from Cursor chat:
   ```
   Use browser_navigate to go to https://cursor.com/dashboard
   ```

2. If sign-in is needed:
   ```
   Use browser_click on the sign-in button
   ```
   (This will use your existing Edge SSO session)

3. Capture the authenticated dashboard:
   ```
   Use browser_snapshot to capture the dashboard page
   ```

4. Extract data from the snapshot:
   - User activity
   - Statistics
   - Dashboard content

**Advantages:**
- ✅ Uses your existing Edge SSO session
- ✅ No manual sign-in needed
- ✅ Full access to authenticated content
- ✅ Can interact with dashboard elements

---

### Option 2: Manual Sign-In + Tool Access

**Best for:** Quick access without browser automation

**Steps:**
1. Sign in to https://cursor.com/dashboard in Edge manually
2. Use the JARVIS tool:
   ```
   Use jarvis_access_cursor_dashboard
   ```

**Note:** This may have limited access depending on cookie sharing between browser and MCP server.

---

### Option 3: Cookie-Based Access (Advanced)

**Best for:** Programmatic access with persistent authentication

**Steps:**
1. Extract cookies from Edge after sign-in
2. Provide cookies to the tool (future enhancement)
3. Tool uses cookies for authenticated requests

**Status:** Can be implemented if needed

---

## Tool Parameters

### `jarvis_access_cursor_dashboard`

**Parameters:**
- `extract_activity` (boolean, default: true) - Extract user activity
- `extract_stats` (boolean, default: true) - Extract statistics
- `use_browser_session` (boolean, default: false) - Use browser automation
- `prompt_signin` (boolean, default: true) - Show sign-in guidance

**Usage Examples:**

**Basic access (will detect auth requirement):**
```
Use jarvis_access_cursor_dashboard
```

**With browser session guidance:**
```
Use jarvis_access_cursor_dashboard with use_browser_session=true
```

---

## Recommended Workflow for MS Edge SSO Users

### Step 1: Navigate to Dashboard
```
Use browser_navigate with url="https://cursor.com/dashboard"
```

### Step 2: Check if Sign-In Needed
```
Use browser_snapshot
```
Review snapshot to see if sign-in is required.

### Step 3: Sign In (if needed)
```
Use browser_click on the sign-in button
```
Your Edge SSO will handle authentication automatically.

### Step 4: Capture Authenticated Dashboard
```
Use browser_snapshot
```

### Step 5: Extract Data
The snapshot will contain:
- User email/account info
- Activity information
- Statistics and metrics
- Dashboard content

---

## Integration with JARVIS Workflow

You can integrate dashboard access into JARVIS workflows:

```
1. JARVIS PM: "Check dashboard for user activity"
2. Use browser_navigate → browser_snapshot
3. Extract activity data
4. Create report with jarvis_create_compliant_documentation
5. Update risk register if needed
```

---

## Troubleshooting

### "Authentication Required" Message

**Solution:** Use Browser Use MCP tools for authenticated access:
```
Use browser_navigate with url="https://cursor.com/dashboard"
Use browser_snapshot
```

### Dashboard Shows "Loading Dashboard"

**Cause:** Page requires JavaScript execution or authentication

**Solution:** Use browser automation (Browser Use MCP) which executes JavaScript

### Can't Access Dashboard Data

**Solution:**
1. Ensure you're signed in to Cursor in Edge
2. Use Browser Use MCP for authenticated access
3. Check that Browser Use MCP server is configured

---

## Status: ✅ Ready

Enhanced dashboard access tool is ready. Use Browser Use MCP for best results with MS Edge SSO.

---

**Prepared By:** JARVIS (J.A.R.V.I.S.)
**For:** Augustine Jolliffe, AI Security Engineer
