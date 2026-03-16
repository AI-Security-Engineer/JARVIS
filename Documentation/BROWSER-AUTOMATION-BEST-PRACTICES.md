# Browser Automation Best Practices

**Date:** 2026-01-10
**Framework:** JARVIS v3.0
**Status:** ACTIVE

---

## Overview

JARVIS Framework provides unified browser automation capabilities through multiple MCP servers. This document outlines best practices for using browser automation tools effectively.

---

## Available Browser Automation Tools

### JARVIS Unified Tools (Recommended)

1. **`jarvis_browser_automation`** - Unified browser automation with automatic server selection
2. **`jarvis_browser_screenshot`** - Take screenshots of web pages or elements
3. **`jarvis_browser_interact`** - Interact with web elements (click, type, hover, select, press_key)
4. **`jarvis_browse_page`** - Browse and extract content from web pages
5. **`jarvis_extract_confluence_page`** - Extract Confluence page content

### Underlying MCP Servers

- **cursor-ide-browser** (Primary) - 15 tools, built into Cursor IDE
- **Playwright** (Advanced) - 10 tools, for complex automation scenarios
- **Browser Use** (Deprecated) - Minimal functionality, use cursor-ide-browser instead

---

## Server Selection Guidelines

### Use cursor-ide-browser (Default)

**Best for:**
- General web browsing and page extraction
- Screenshots and snapshots
- Simple interactions (click, type, hover)
- Confluence page extraction
- Most common automation tasks

**When to use:**
- Default choice for most scenarios
- When you need accessibility snapshots
- For Cursor IDE integration

### Use Playwright (Advanced)

**Best for:**
- Complex automation workflows
- Long-running automation tasks
- Advanced waiting conditions (timeouts > 5 seconds)
- Programmatic browser control

**When to use:**
- When cursor-ide-browser limitations are encountered
- For advanced automation scenarios
- When explicit Playwright features are needed

### Deprecated: Browser Use

**Status:** ⚠️ **REMOVED** (as of 2026-01-16)
**Reason:** Minimal functionality, redundant with cursor-ide-browser
**Action:** Use `cursor-ide-browser` (always available) or `Playwright` (lazy-loaded for advanced scenarios)
**Migration:** Browser Use server has been removed from MCP configuration. All tools now use `cursor-ide-browser` or `Playwright`.

---

## Tool Selection Guide

### Taking Screenshots

**Use:** `jarvis_browser_screenshot`

```typescript
// Full page screenshot
jarvis_browser_screenshot({
  url: "https://example.com",
  full_page: true,
  high_res: true
})

// Element screenshot
jarvis_browser_screenshot({
  url: "https://example.com",
  element: "#main-content",
  output_path: "screenshot.png"
})
```

### Interacting with Elements

**Use:** `jarvis_browser_interact`

```typescript
// Click an element
jarvis_browser_interact({
  url: "https://example.com",
  action: "click",
  element: "button#submit"
})

// Type text
jarvis_browser_interact({
  url: "https://example.com",
  action: "type",
  element: "input#username",
  text: "myusername"
})

// Select dropdown option
jarvis_browser_interact({
  url: "https://example.com",
  action: "select",
  element: "select#country",
  values: ["USA"]
})
```

### Complex Automation Sequences

**Use:** `jarvis_browser_automation`

```typescript
jarvis_browser_automation({
  url: "https://example.com",
  actions: [
    { type: "navigate", url: "https://example.com" },
    { type: "click", element: "button#login" },
    { type: "type", element: "input#username", text: "user" },
    { type: "type", element: "input#password", text: "pass" },
    { type: "click", element: "button#submit" },
    { type: "wait", text: "Welcome" },
    { type: "screenshot", fullPage: true }
  ],
  server: "auto" // Auto-selects best server
})
```

### Simple Page Browsing

**Use:** `jarvis_browse_page`

```typescript
jarvis_browse_page({
  url: "https://example.com",
  action: "extract",
  extract_selector: "#main-content"
})
```

### Confluence Page Extraction

**Use:** `jarvis_extract_confluence_page`

```typescript
jarvis_extract_confluence_page({
  url: "https://company.atlassian.net/wiki/spaces/SPACE/pages/12345/Page",
  output_path: "confluence-page.md",
  focus_areas: ["CI/CD", "Security"]
})
```

---

## Best Practices

### 1. Always Wait for Elements

Before interacting with elements, wait for them to be available:

```typescript
// Good: Wait for element before clicking
jarvis_browser_interact({
  url: "https://example.com",
  action: "click",
  element: "button#submit",
  wait_for: "Processing complete"
})
```

### 2. Use Snapshots for Element Discovery

Take a snapshot before interacting to understand page structure:

```typescript
jarvis_browser_automation({
  url: "https://example.com",
  actions: [
    { type: "snapshot" }, // Capture page structure
    { type: "click", element: "button#submit" }
  ]
})
```

### 3. Handle Authentication

For pages requiring authentication, use `require_auth: true`:

```typescript
jarvis_browse_page({
  url: "https://secure.example.com",
  require_auth: true // Will prompt for user takeover
})
```

### 4. Use High-Resolution Screenshots for Documentation

When taking screenshots for documentation:

```typescript
jarvis_browser_screenshot({
  url: "https://example.com",
  full_page: true,
  high_res: true, // Better quality for docs
  output_path: "docs/screenshot.png"
})
```

### 5. Prefer Unified Tools

Use JARVIS unified tools (`jarvis_*`) instead of direct MCP server tools when possible:

- ✅ `jarvis_browser_screenshot` (unified)
- ❌ `mcp_cursor-ide-browser_browser_take_screenshot` (direct)

**Benefits:**
- Consistent interface
- Automatic server selection
- Better error handling
- Orchestration plans

### 6. Use Auto Server Selection

Let JARVIS choose the best server:

```typescript
jarvis_browser_automation({
  url: "https://example.com",
  actions: [...],
  server: "auto" // Recommended
})
```

---

## Common Patterns

### Pattern 1: Extract Content from Page

```typescript
// Step 1: Navigate and snapshot
const snapshot = await jarvis_browse_page({
  url: "https://example.com",
  action: "extract"
});

// Step 2: Extract specific content
// (Content extraction happens in orchestration plan)
```

### Pattern 2: Fill and Submit Form

```typescript
jarvis_browser_automation({
  url: "https://example.com/form",
  actions: [
    { type: "type", element: "input#name", text: "John Doe" },
    { type: "type", element: "input#email", text: "john@example.com" },
    { type: "select", element: "select#country", values: ["USA"] },
    { type: "click", element: "button#submit" },
    { type: "wait", text: "Thank you" },
    { type: "screenshot" }
  ]
})
```

### Pattern 3: Extract Confluence Documentation

```typescript
jarvis_extract_confluence_page({
  url: "https://company.atlassian.net/wiki/spaces/SPACE/pages/12345",
  output_path: "~/Projects/Project-Name/docs/confluence-page.md",
  focus_areas: ["Security", "CI/CD"]
})
```

---

## Error Handling

### Common Issues

1. **Element Not Found**
   - **Solution:** Take snapshot first to see page structure
   - **Solution:** Wait for element before interacting

2. **Authentication Required**
   - **Solution:** Set `require_auth: true` for user takeover
   - **Solution:** Use browser automation for SSO authentication

3. **Page Load Timeout**
   - **Solution:** Use `wait` action with appropriate timeout
   - **Solution:** Check network requests for page load status

4. **Screenshot Failed**
   - **Solution:** Ensure page is fully loaded
   - **Solution:** Wait for specific element before screenshot

---

## Performance Considerations

1. **Use Snapshots Sparingly** - Snapshots are comprehensive but resource-intensive
2. **Batch Actions** - Use `jarvis_browser_automation` for multiple actions
3. **Cache Results** - Save screenshots and extracted content for reuse
4. **Limit Full-Page Screenshots** - Use element screenshots when possible

---

## Migration from Browser Use

If you're currently using Browser Use MCP server:

1. **Replace with:** `jarvis_browser_automation` or `jarvis_browse_page`
2. **Update tool calls:** Change from `browser_*` to `jarvis_browser_*`
3. **Test workflows:** Verify functionality with new tools

---

## Compliance Alignment

Browser automation tools support:

- **NIST CSF 2.0:** DETECT function (monitoring, testing)
- **FFIEC:** Documentation and testing capabilities
- **Security Testing:** Automated security validation

---

## References

- Browser Automation Audit: `Shared-Outputs/framework/BROWSER-AUTOMATION-AUDIT.md`
- MCP Server Redundancy Plan: `Shared-Outputs/framework/CONTRAST-MCP-TOOLS-ANALYSIS.md`
- JARVIS Framework Documentation: `Documentation/JARVIS-FRAMEWORK-COMPREHENSIVE-REPORT.md`

---

**Last Updated:** 2026-01-10
**Maintained By:** JARVIS Framework
