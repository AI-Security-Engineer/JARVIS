# Your Atlassian Access Summary

**Date:** December 01, 2025
**Prepared By:** JARVIS (J.A.R.V.I.S.)
**For:** Augustine Jolliffe

---

## ✅ Configuration Fixed

**Issue Found:** The Atlassian host was incorrectly configured as `candescent.atlassian.net`
**Fixed To:** `candescentco.atlassian.net` (with "co")

**Changes Made:**
1. ✅ Updated `~/.cursor/mcp.json` with correct host
2. ✅ Updated MCP server to use new `/rest/api/3/search/jql` endpoint
3. ✅ Added automatic query bounding (adds date restriction if needed)
4. ✅ Improved error handling with detailed messages

---

## 📊 What We Discovered

### **Jira Projects You Have Access To:**

Based on API testing, you have access to multiple projects including:

1. **SECOPS** - Security Operations
   - Example issue: SECOPS-111 "Wiz Integration test"
   - Project ID: 10432

2. **DIAP** - IFS-Admin Platform
   - Project ID: 10498

3. **BBP** - Business Banking Payments
   - Project ID: 10499

4. **APXB** - APXB
   - Project ID: 10500

5. **FSSRE** - Financial Services SRE Team
   - Project ID: 10501

*Note: There are likely more projects. Use the discovery queries below to see all of them.*

### **Confluence Spaces You Have Access To:**

1. **CompMig** - Compliance Migration
   - URL: https://candescentco.atlassian.net/wiki/spaces/CompMig/overview?homepageId=181698562

2. **NCRSecureSDLC** - Secure SDLC Documentation
   - Example page: Security Tools
   - URL: https://candescentco.atlassian.net/wiki/spaces/NCRSecureSDLC/pages/296517758/Security+Tools

---

## 🚀 Next Steps: Discover Your Full Access

**IMPORTANT:** Restart Cursor to load the updated MCP server configuration.

After restarting, use these queries in Cursor chat:

### **1. Find All Your Jira Projects:**
```
Use atlassian_search_jira_issues with jql="project = SECOPS ORDER BY created DESC", max_results=20
```

Or to see issues from all projects (last 30 days):
```
Use atlassian_search_jira_issues with jql="created >= -30d ORDER BY created DESC", max_results=20
```

### **2. Find Issues Assigned to You:**
```
Use atlassian_search_jira_issues with jql="assignee = currentUser()", max_results=50
```

### **3. Discover All Confluence Spaces:**
```
Use atlassian_search_confluence with query="lastModified >= now('-90d')", limit=50
```

### **4. Search Specific Confluence Spaces:**
```
Use atlassian_search_confluence with query="space = CompMig", limit=25
```

```
Use atlassian_search_confluence with query="space = NCRSecureSDLC", limit=25
```

### **5. Get Details on a Specific Issue:**
```
Use atlassian_get_jira_issue with issue_key="SECOPS-111"
```

### **6. Get Details on a Specific Confluence Page:**
```
Use atlassian_get_confluence_page with page_id="296517758"
```

---

## 📋 Understanding Your Access

### **Jira Projects:**
- **Project Key**: The short identifier (e.g., "SECOPS", "DIAP")
- **Project Name**: The full name (e.g., "Security Operations")
- **Issues**: Individual tasks, bugs, stories within each project

### **Confluence Spaces:**
- **Space Key**: The identifier (e.g., "CompMig", "NCRSecureSDLC")
- **Pages**: Individual documents within each space
- **Spaces**: Organized documentation areas

---

## 🔧 Troubleshooting

If queries don't work after restarting Cursor:

1. **Check MCP Server Status:**
   - Go to Settings > Tools & MCP > Installed MCP Servers
   - Verify "atlassian" server is listed and enabled

2. **Verify Configuration:**
   - Check `~/.cursor/mcp.json` has `candescentco.atlassian.net` (with "co")

3. **Test API Directly:**
   ```bash
   curl -u "augustine.jolliffe@candescent.com:YOUR_TOKEN" \
     "https://candescentco.atlassian.net/rest/api/3/project" \
     -H "Accept: application/json"
   ```

---

## 📚 Quick Reference

### **Jira Query Examples:**
- `project = SECOPS` - All issues in SECOPS project
- `assignee = currentUser()` - Your assigned issues
- `status = "In Progress"` - Issues in progress
- `created >= -30d` - Issues created in last 30 days
- `project = SECOPS AND status = Open` - Open issues in SECOPS

### **Confluence Query Examples:**
- `space = CompMig` - All pages in CompMig space
- `text ~ "security"` - Pages containing "security"
- `lastModified >= now('-30d')` - Pages modified in last 30 days
- `space = NCRSecureSDLC AND text ~ "tools"` - Security tools pages

---

**Ready to explore!** 🚀

**Prepared By:** JARVIS (J.A.R.V.I.S.)
**Date:** December 01, 2025
