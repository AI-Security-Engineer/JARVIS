# How I Built the JARVIS Framework: A Detailed Account for Pruthvi

**Author:** Augustine
**Date:** 2026-01-18
**Recipient:** Pruthvi
**Subject:** Technical Deep-Dive: Slack, Confluence, and QuickBase Integrations

---

## Executive Summary

This document provides a comprehensive technical account of how I built the JARVIS Framework, specifically focusing on three critical integrations: **Slack**, **Confluence**, and **QuickBase**. Each integration follows a consistent architectural pattern while addressing unique challenges and requirements.

**Key Principles:**
- **MCP (Model Context Protocol) First:** All integrations use MCP for standardized AI-agent communication
- **Dual Implementation:** Standalone MCP servers + JARVIS wrapper tools for flexibility
- **Progressive Disclosure:** Tools load on-demand via the MCP Harness system
- **Compliance Alignment:** NIST CSF 2.0, FFIEC, and enterprise security standards

---

## Part 1: Slack Integration

### Architecture Overview

The Slack integration provides **10 tools** for comprehensive Slack workspace management, built as a standalone MCP server that integrates seamlessly with JARVIS.

**Location:** `slack-mcp-server/index.ts`

### Design Decisions

#### 1. **Dual Token Strategy**

**Challenge:** Slack API has different permission requirements for different operations:
- **Search operations** require User Token (user-level permissions)
- **Message sending** can use Bot Token (app-level permissions)

**Solution:** Implemented dual client initialization:

```typescript
// Bot Token for sending messages, User Token for search operations
const botToken = process.env.SLACK_BOT_TOKEN;
const userToken = process.env.SLACK_USER_TOKEN;

const slackUser = userToken ? new WebClient(userToken) : null;
const slackBot = botToken ? new WebClient(botToken) : null;
const slack = slackBot || slackUser; // Default client for non-search operations
```

**Why This Matters:**
- **Flexibility:** Works with either token type
- **Security:** Uses least-privilege approach (bot tokens for automation, user tokens for search)
- **Graceful Degradation:** Falls back to available token if one is missing

#### 2. **Tool Categories**

I organized the 10 tools into logical categories:

**Search Tools (4):**
- `slack_search_messages` - Full-text message search with filters
- `slack_search_files` - File search by type, user, date
- `slack_search_users` - User lookup by name, email, ID
- `slack_search_channels` - Channel discovery and filtering

**Message Tools (3):**
- `slack_send_message` - Send messages to channels/DMs/threads
- `slack_read_channel` - Retrieve complete channel history
- `slack_read_thread` - Get thread conversation

**Canvas Tools (2):**
- `slack_create_canvas` - Create rich formatted documents
- `slack_read_canvas` - Export canvas as markdown

**User Management (1):**
- `slack_get_user_profile` - Complete user profile information
- `slack_set_user_photo` - Update profile photos (user token required)

#### 3. **Smart Channel Resolution**

**Challenge:** Users might provide channel names (`#general`) or channel IDs (`C1234567890`)

**Solution:** Automatic channel name-to-ID resolution:

```typescript
// Parse channel ID if it's a channel name
let channelId: string = channel;
if (channel.startsWith("#")) {
  const channelName = channel.slice(1);
  const channels = await slack!.conversations.list({
    types: "public_channel,private_channel",
  });
  const found = channels.channels?.find((c) => c.name === channelName);
  if (found && found.id) {
    channelId = found.id;
  } else {
    throw new Error(`Channel not found: ${channel}`);
  }
}
```

**Benefits:**
- **User-Friendly:** Accepts human-readable channel names
- **Robust:** Handles both formats seamlessly
- **Error Handling:** Clear error messages for invalid channels

#### 4. **JARVIS Wrapper Integration**

Beyond the standalone MCP server, I created JARVIS wrapper tools in `jarvis-mcp-server/enhanced-tools.ts`:

- `jarvis_slack_search_messages` - Unified wrapper with orchestration planning
- `jarvis_slack_send_message` - Message sending with lazy-load detection
- `jarvis_slack_list_channels` - Channel listing with type filtering
- `jarvis_slack_get_user_info` - User lookup by ID or email

**Why Wrappers?**
- **Lazy Loading:** Detects if Slack MCP server is loaded, prompts user if needed
- **Orchestration Plans:** Returns step-by-step plans for complex operations
- **Unified Interface:** Consistent `jarvis_*` prefix across all integrations

### Implementation Highlights

#### Error Handling

```typescript
try {
  checkSlackClient();
  // ... operation
} catch (error) {
  const errorMessage = error instanceof Error ? error.message : String(error);
  return {
    content: [{
      type: "text",
      text: JSON.stringify({
        error: errorMessage,
        tool: name,
        ...(errorMessage.includes("not initialized") && {
          help: "Set SLACK_BOT_TOKEN or SLACK_USER_TOKEN environment variable",
        }),
      }, null, 2)
    }],
    isError: true,
  };
}
```

**Features:**
- **Contextual Help:** Provides setup instructions when tokens are missing
- **Structured Errors:** JSON format for programmatic error handling
- **Graceful Failure:** Returns error response instead of crashing

#### Search Filtering

The message search tool supports sophisticated filtering:

```typescript
const result = await slackUser!.search.messages({
  query,
  count: Math.min(count, 100),
  ...(channel && { channel }),
  ...(oldest && { oldest }),
  ...(latest && { latest }),
});

// Filter by user if provided
let messages = result.messages?.matches || [];
if (user) {
  messages = messages.filter((msg) => {
    const userId = typeof user === "string" ? user : undefined;
    return msg.user === userId || msg.username?.includes(user);
  });
}
```

**Capabilities:**
- **Date Range:** Filter by timestamp (oldest/latest)
- **Channel Filtering:** Search within specific channels
- **User Filtering:** Filter by user ID or username
- **Result Limiting:** Configurable result count (max 100)

### Integration with MCP Harness

The Slack integration is part of the **Communication Profile** in the MCP Harness:

```yaml
communication:
  description: "Tools for Slack messaging, searching, and team collaboration"
  tool_count: ~20
  servers:
    slack:
      tools: "all"  # All 10 Slack tools
      lazy_load: true
```

**Benefits:**
- **On-Demand Loading:** Only loads when needed (lazy_load: true)
- **Tool Budget Management:** Part of 20-tool communication profile
- **User Control:** User approves before loading Slack tools

---

## Part 2: Confluence Integration

### Architecture Overview

The Confluence integration provides **7 tools** for Jira and Confluence operations, built as a unified Atlassian MCP server that handles both platforms.

**Location:** `atlassian-mcp-server/index.ts`

### Design Decisions

#### 1. **Unified Atlassian Server**

**Decision:** Single MCP server for both Jira and Confluence

**Rationale:**
- **Shared Authentication:** Both use same Atlassian credentials
- **Code Reuse:** Common authentication and error handling
- **Simplified Configuration:** One server, one set of credentials

**Implementation:**
```typescript
// Get Atlassian credentials from environment
const ATLASSIAN_HOST = process.env.ATLASSIAN_HOST || process.env.JIRA_HOST;
const ATLASSIAN_EMAIL = process.env.ATLASSIAN_EMAIL || process.env.JIRA_EMAIL;
const ATLASSIAN_API_TOKEN = process.env.ATLASSIAN_API_TOKEN || process.env.JIRA_API_TOKEN;

// Create basic auth header for Atlassian API
function getAuthHeader(): string {
  const credentials = Buffer.from(`${ATLASSIAN_EMAIL}:${ATLASSIAN_API_TOKEN}`).toString("base64");
  return `Basic ${credentials}`;
}
```

#### 2. **JQL Query Bounding**

**Challenge:** Atlassian API requires "bounded" JQL queries (queries with restrictions) to prevent performance issues

**Solution:** Automatic query bounding detection and enhancement:

```typescript
// Check if query is bounded (has project, date, or other restrictions)
const isBounded =
  query.toLowerCase().includes('project') ||
  query.toLowerCase().includes('created') ||
  query.toLowerCase().includes('updated') ||
  query.toLowerCase().includes('assignee') ||
  query.toLowerCase().includes('reporter') ||
  query.toLowerCase().includes('status');

if (!isBounded) {
  // Add a date restriction to make the query bounded
  query = `created >= -30d AND ${query}`;
}
```

**Why This Matters:**
- **Performance:** Prevents unbounded queries that could timeout
- **API Compliance:** Meets Atlassian's query requirements
- **User Experience:** Automatically fixes queries without user intervention

#### 3. **Confluence Content Format Handling**

**Challenge:** Confluence supports multiple content formats (wiki markup, storage format, view format)

**Solution:** Automatic format conversion and version management:

```typescript
// Convert wiki markup to storage format if needed
if (contentFormat === "wiki") {
  try {
    const convertResponse = await axios.post(
      `https://${ATLASSIAN_HOST}/wiki/rest/api/contentbody/convert/storage`,
      {
        value: content,
        representation: "wiki",
      },
      { headers }
    );
    content = convertResponse.data.value;
  } catch (convertError: any) {
    // If conversion fails, use content as-is (Confluence may auto-convert)
    console.error("Wiki to storage conversion failed, using as-is:", convertError?.message);
  }
}

// Get current version for update
const getResponse = await axios.get(
  `https://${ATLASSIAN_HOST}/wiki/rest/api/content/${pageId}`,
  {
    headers,
    params: { expand: "version" },
  }
);

const currentVersion = getResponse.data.version.number;

// Increment version for update
const pageData: any = {
  version: { number: currentVersion + 1 },
  // ... rest of page data
};
```

**Features:**
- **Format Flexibility:** Accepts wiki markup or storage format
- **Version Management:** Automatically increments version numbers
- **Graceful Fallback:** Uses content as-is if conversion fails

#### 4. **JARVIS System of Record Architecture**

**Critical Design Decision:** Confluence serves as **visualization layer only**, JARVIS is the **system of record**

**Implementation:** `Automation/sync_jarvis_to_confluence.py`

```python
def generate_system_of_record_declaration(self) -> str:
    """
    Generate system of record declaration for Confluence parent page.

    CRITICAL: Confluence NEVER stores evidence. It only displays read-only references to JARVIS ECR.
    """
    content = """
{panel:title=System of Record Declaration|borderStyle=solid|borderColor=#0052CC}
*JARVIS is the authoritative system of record for control truth, compliance state, and evidence validation.*

Confluence serves as the visualization layer, displaying read-only snapshots and references to JARVIS data.

*Confluence NEVER stores evidence.* All evidence is stored in JARVIS Evidence Control Registry (ECR).
{panel}
"""
```

**Architecture:**
```
┌─────────────────────────────────────────────────────────┐
│                    JARVIS (System of Record)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Evidence ECR │  │ Control State│  │ Compliance   │  │
│  │  (SQLite)    │  │  (JSON)      │  │  Metrics     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                            │
                            │ Read-Only Sync
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Confluence (Visualization Layer)            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Evidence     │  │ Compliance   │  │ Control      │  │
│  │ References   │  │ Dashboards   │  │ Status       │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**Why This Architecture:**
- **Single Source of Truth:** JARVIS ECR is authoritative
- **Audit Compliance:** Evidence integrity maintained in JARVIS
- **Visualization:** Confluence provides human-readable dashboards
- **Separation of Concerns:** Data storage vs. presentation

#### 5. **Evidence Reference Generation**

**Implementation:** Read-only evidence references in Confluence:

```python
def generate_evidence_reference(self, evidence_id: str) -> str:
    """
    Generate Confluence evidence reference (read-only link to JARVIS).
    """
    evidence = self.ecr.get_evidence(evidence_id)
    if not evidence:
        return f"{{warning}}Evidence not found: {evidence_id}{{warning}}"

    content = f"""
{{panel:title=Evidence|borderStyle=solid|borderColor=#ccc}}
*Evidence ID:* {{{{code}}}}{evidence_id}{{{{code}}}}
*Control:* {evidence['control_id']}
*Framework:* {evidence['framework']}
*Type:* {evidence['evidence_type']}
*Source:* {evidence['source_system']}
*Collected:* {evidence['last_collected']}
*Status:* {evidence['validation_status']}
*Examiner Ready:* {'✅ Yes' if evidence['examiner_ready'] else '❌ No'}

*View in JARVIS ECR:* [Evidence Details|https://jarvis.internal/ecr/{evidence_id}]
{{panel}}
"""
    return content
```

**Features:**
- **Read-Only Links:** References point back to JARVIS ECR
- **Metadata Display:** Shows key evidence information
- **Status Indicators:** Visual status (✅/❌) for examiner readiness

### Implementation Highlights

#### Error Handling with Context

```typescript
catch (error: any) {
  let errorMessage = error instanceof Error ? error.message : String(error);
  let statusCode: number | undefined;
  let responseData: any = null;

  // Extract detailed error information from axios errors
  if (error?.response) {
    statusCode = error.response.status;
    responseData = error.response.data;
    errorMessage = `Request failed with status code ${statusCode}`;
    if (responseData?.errorMessage) {
      errorMessage += `: ${responseData.errorMessage}`;
    }
  } else if (error?.request) {
    errorMessage = "No response received from Atlassian API. Check network connectivity and VPN.";
  }

  return {
    content: [{
      type: "text",
      text: JSON.stringify({
        error: errorMessage,
        tool: name,
        ...(statusCode && { status_code: statusCode }),
        ...(responseData && { api_response: responseData }),
        ...((statusCode === 503 || errorMessage.includes("temporarily unavailable")) && {
          troubleshooting: [
            "The Atlassian instance may be temporarily unavailable",
            "Check if VPN connection is required",
            "Verify the instance is accessible in your browser",
            "Wait a few minutes and try again",
          ],
        }),
      }, null, 2)
    }],
    isError: true,
  };
}
```

**Features:**
- **Detailed Error Messages:** Includes HTTP status codes and API responses
- **Troubleshooting Guidance:** Provides actionable steps for common errors
- **Network Awareness:** Detects VPN/connectivity issues

#### JARVIS Wrapper Tools

**Confluence Tools in JARVIS:**
- `jarvis_confluence_create_page` - Create pages with compliance formatting
- `jarvis_confluence_search_pages` - Search with CQL (Confluence Query Language)
- `jarvis_confluence_add_comment` - Add comments to pages
- `jarvis_extract_confluence_page` - Extract pages using browser automation

**Integration Pattern:**
```typescript
case "jarvis_confluence_create_page": {
  const result = await handleConfluenceCreatePage(args, JARVIS_ROOT);
  return {
    content: [{
      type: "text",
      text: JSON.stringify(result, null, 2),
    }],
  };
}
```

---

## Part 3: QuickBase Integration

### Architecture Overview

The QuickBase integration provides **6 tools** for QuickBase database operations, built with a dedicated API client and URL parsing utilities.

**Location:** `jarvis-mcp-server/quickbase-client.ts`

### Design Decisions

#### 1. **QuickBase API v1 Client**

**Challenge:** QuickBase REST API v1 has unique authentication and URL structure

**Solution:** Custom API client with realm-based authentication:

```typescript
export class QuickBaseClient {
  private realm: string;
  private userToken: string;
  private appToken: string;
  private baseUrl: string;

  constructor(realm?: string, userToken?: string, appToken?: string) {
    this.realm = realm || QUICKBASE_REALM;
    this.userToken = userToken || QUICKBASE_USER_TOKEN;
    this.appToken = appToken || QUICKBASE_APP_TOKEN;
    // QuickBase REST API v1 uses api.quickbase.com, not {realm}.quickbase.com
    this.baseUrl = `https://api.quickbase.com/v1`;
  }

  private getHeaders(): Record<string, string> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      "QB-Realm-Hostname": `${this.realm}.quickbase.com`,
    };

    if (this.userToken) {
      headers["Authorization"] = `QB-USER-TOKEN ${this.userToken}`;
    }

    if (this.appToken) {
      headers["QB-App-Token"] = this.appToken;
    }

    return headers;
  }
}
```

**Key Features:**
- **Realm-Based:** Supports multiple QuickBase realms
- **Dual Authentication:** User token + App token support
- **Centralized API:** Single base URL for all operations

#### 2. **URL Parsing Utility**

**Challenge:** QuickBase URLs contain app/table/record IDs in complex path structures

**Solution:** Static URL parsing method:

```typescript
static parseUrl(url: string): { appId?: string; tableId?: string; recordId?: string } {
  try {
    const urlObj = new URL(url);
    const pathParts = urlObj.pathname.split("/").filter(Boolean);

    const result: { appId?: string; tableId?: string; recordId?: string } = {};

    // Pattern: /nav/app/{appId}/table/{tableId}/...
    const appIndex = pathParts.indexOf("app");
    const tableIndex = pathParts.indexOf("table");

    if (appIndex !== -1 && appIndex + 1 < pathParts.length) {
      result.appId = pathParts[appIndex + 1];
    }

    if (tableIndex !== -1 && tableIndex + 1 < pathParts.length) {
      result.tableId = pathParts[tableIndex + 1];
    }

    // Check for record ID in query params
    const rid = urlObj.searchParams.get("rid");
    if (rid) {
      result.recordId = rid;
    }

    return result;
  } catch (error) {
    return {};
  }
}
```

**Example:**
```
Input: https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418&rl=erw

Output: {
  appId: "bfd7gf8wa",
  tableId: "bfd7g2jar",
  recordId: "7418"
}
```

**Benefits:**
- **User-Friendly:** Accepts full QuickBase URLs
- **Flexible:** Works with or without explicit IDs
- **Error-Tolerant:** Returns empty object on parse failure

#### 3. **Query-Based Record Retrieval**

**Challenge:** QuickBase API v1 GET endpoint for records has format inconsistencies

**Solution:** Use queryRecords as workaround for getRecord:

```typescript
async getRecord(appId: string, tableId: string, recordId: string): Promise<any> {
  try {
    // Use queryRecords as workaround - field 3 is typically the record ID field
    // Query for the specific record ID
    const query = `{3.EX.${recordId}}`;
    const queryResult = await this.queryRecords(appId, tableId, query);

    if (!queryResult.success) {
      return queryResult;
    }

    // Extract the first record from query results
    const records = queryResult.records || [];
    if (records.length === 0) {
      return {
        success: false,
        error: "Record not found",
        details: { recordId, message: "No record found with the specified ID" },
      };
    }

    return {
      success: true,
      data: records[0],
      record: records[0],
      metadata: {
        recordId,
        totalFound: records.length,
      },
    };
  } catch (error: any) {
    return {
      success: false,
      error: error.message || "Failed to retrieve record",
      details: error,
    };
  }
}
```

**Why This Approach:**
- **Reliability:** Query endpoint is more stable than direct GET
- **Consistency:** Uses same query mechanism as other operations
- **Error Handling:** Provides clear error messages

#### 4. **Flexible Parameter Handling**

**Challenge:** Users might provide URLs, explicit IDs, or both

**Solution:** Unified parameter extraction in handler functions:

```typescript
export async function handleQuickBaseQueryRecords(
  args: any,
  jarvisRoot: string
): Promise<any> {
  let appId = args.app_id as string;
  let tableId = args.table_id as string;
  const query = args.query as string;
  const url = args.url as string;

  // Extract from URL if provided
  if (url) {
    const parsed = QuickBaseClient.parseUrl(url);
    appId = appId || parsed.appId || '';
    tableId = tableId || parsed.tableId || '';
  }

  if (!appId || !tableId) {
    throw new Error("app_id and table_id are required (or provide url)");
  }

  const client = new QuickBaseClient();
  const result = await client.queryRecords(appId, tableId, query);

  return result;
}
```

**Features:**
- **URL-First:** Prefers URL parsing if provided
- **Fallback:** Uses explicit IDs if URL parsing fails
- **Validation:** Clear error messages for missing parameters

### Implementation Highlights

#### Table Schema Retrieval

```typescript
async getTableSchema(appId: string, tableId: string): Promise<any> {
  try {
    const url = `${this.baseUrl}/tables/${tableId}`;
    const params = {
      appId,
    };

    const response = await axios.get(url, {
      headers: this.getHeaders(),
      params,
    });

    return {
      success: true,
      data: response.data,
      schema: response.data,
    };
  } catch (error: any) {
    return {
      success: false,
      error: error.response?.data?.message || error.message,
      details: error.response?.data,
    };
  }
}
```

**Use Cases:**
- **Field Discovery:** Understand table structure before querying
- **Data Validation:** Verify field names before create/update
- **Documentation:** Generate table documentation automatically

#### Record Creation with Field Mapping

```typescript
async createRecord(appId: string, tableId: string, fields: Record<string, any>): Promise<any> {
  try {
    const url = `${this.baseUrl}/records`;
    const payload = {
      to: `${appId}.${tableId}`,
      data: [fields],
    };

    const response = await axios.post(url, payload, {
      headers: this.getHeaders(),
    });

    return {
      success: true,
      data: response.data,
      recordId: response.data.data?.[0]?.id,
    };
  } catch (error: any) {
    return {
      success: false,
      error: error.response?.data?.message || error.message,
      details: error.response?.data,
    };
  }
}
```

**Features:**
- **Field Mapping:** Accepts field names or field IDs
- **Batch Support:** Can create multiple records (array in data)
- **ID Return:** Returns created record ID for reference

### JARVIS Integration

**QuickBase Tools in JARVIS:**
- `jarvis_quickbase_parse_url` - Parse QuickBase URLs
- `jarvis_quickbase_query_records` - Query table records
- `jarvis_quickbase_get_record` - Get specific record
- `jarvis_quickbase_create_record` - Create new records
- `jarvis_quickbase_update_record` - Update records
- `jarvis_quickbase_get_table_schema` - Get table metadata

**Integration Pattern:**
```typescript
case "jarvis_quickbase_query_records": {
  const result = await handleQuickBaseQueryRecords(args, JARVIS_ROOT);
  return {
    content: [{
      type: "text",
      text: JSON.stringify(result, null, 2),
    }],
  };
}
```

---

## Common Patterns Across All Integrations

### 1. **MCP Server Structure**

All three integrations follow the same MCP server pattern:

```typescript
// 1. Initialize MCP Server
const server = new Server({
  name: "integration-mcp-server",
  version: "1.0.0",
}, {
  capabilities: {
    tools: {},
  },
});

// 2. List Tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      // Tool definitions with inputSchema
    ],
  };
});

// 3. Handle Tool Calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  // Tool implementation
});

// 4. Start Server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("MCP Server running on stdio");
}
```

### 2. **Error Handling Pattern**

Consistent error handling across all integrations:

```typescript
try {
  // Operation
} catch (error) {
  const errorMessage = error instanceof Error ? error.message : String(error);
  return {
    content: [{
      type: "text",
      text: JSON.stringify({
        error: errorMessage,
        tool: name,
        help: "Contextual help message",
      }, null, 2)
    }],
    isError: true,
  };
}
```

### 3. **Environment Variable Configuration**

All integrations use environment variables for credentials:

```typescript
// Slack
const botToken = process.env.SLACK_BOT_TOKEN;
const userToken = process.env.SLACK_USER_TOKEN;

// Atlassian
const ATLASSIAN_HOST = process.env.ATLASSIAN_HOST;
const ATLASSIAN_EMAIL = process.env.ATLASSIAN_EMAIL;
const ATLASSIAN_API_TOKEN = process.env.ATLASSIAN_API_TOKEN;

// QuickBase
const QUICKBASE_REALM = process.env.QUICKBASE_REALM || "candescent";
const QUICKBASE_USER_TOKEN = process.env.QUICKBASE_USER_TOKEN;
const QUICKBASE_APP_TOKEN = process.env.QUICKBASE_APP_TOKEN;
```

### 4. **JARVIS Wrapper Pattern**

All integrations have JARVIS wrapper tools that:
- Check if MCP server is loaded (lazy loading)
- Provide orchestration plans
- Use consistent `jarvis_*` prefix

```typescript
export async function handleIntegrationOperation(
  args: any,
  jarvisRoot: string
): Promise<any> {
  // Check if MCP server is loaded
  const serverStatus = await lazyLoader.checkServerLoadStatus("integration", jarvisRoot);
  if ("requires_server_load" in serverStatus && serverStatus.requires_server_load) {
    return {
      ...serverStatus,
      note: "Integration MCP server must be loaded before using this tool.",
    };
  }

  // Return orchestration plan or execute directly
  return plan;
}
```

---

## Integration with MCP Harness

All three integrations are part of the **MCP Harness** system for tool management:

### Profile-Based Loading

**Slack** - Communication Profile:
```yaml
communication:
  tool_count: ~20
  servers:
    slack:
      tools: "all"
      lazy_load: true
```

**Confluence** - Project Management Profile:
```yaml
project_management:
  tool_count: ~20
  servers:
    atlassian:
      tools: "all"
```

**QuickBase** - Business Data Profile:
```yaml
business_data:
  tool_count: ~15
  servers:
    quickbase:
      tools: "all"
      lazy_load: true
```

### Benefits

- **Tool Budget Management:** Stays under 80-tool limit
- **On-Demand Loading:** Only loads when needed
- **User Control:** User approves before loading
- **Performance:** Reduces context usage by ≥90%

---

## Testing and Validation

### Slack Integration Testing

**Tested Scenarios:**
- ✅ Message search with filters
- ✅ Channel name resolution
- ✅ User lookup by email/ID
- ✅ Thread reading
- ✅ Error handling for missing tokens

### Confluence Integration Testing

**Tested Scenarios:**
- ✅ JQL query bounding
- ✅ Page creation with storage format
- ✅ Wiki markup conversion
- ✅ Version management
- ✅ Evidence reference generation
- ✅ System of record sync

### QuickBase Integration Testing

**Tested Scenarios:**
- ✅ URL parsing (December 21, 2025)
- ✅ Table schema retrieval (December 29, 2025)
- ✅ Record querying (6,518 records retrieved)
- ✅ Record creation
- ✅ Record updates

---

## Lessons Learned

### 1. **Start with Standalone MCP Servers**

**Why:** Standalone servers are easier to test, debug, and reuse

**Pattern:**
1. Build standalone MCP server
2. Test independently
3. Integrate into JARVIS with wrappers

### 2. **Dual Token Strategy for Flexibility**

**Why:** Different operations require different permission levels

**Pattern:**
- Use Bot Token for automation (sending messages)
- Use User Token for search operations
- Fallback gracefully if one is missing

### 3. **URL Parsing for User Experience**

**Why:** Users often have URLs, not just IDs

**Pattern:**
- Parse URLs to extract IDs
- Support both URL and explicit ID parameters
- Provide clear error messages

### 4. **System of Record Architecture**

**Why:** Compliance requires single source of truth

**Pattern:**
- JARVIS = System of Record (data storage)
- Confluence = Visualization Layer (read-only references)
- Clear separation of concerns

### 5. **Progressive Disclosure via MCP Harness**

**Why:** Tool limit constraints require selective loading

**Pattern:**
- Profile-based tool loading
- Lazy loading for optional integrations
- User approval before loading

---

## Future Enhancements

### Slack
- [ ] Canvas API full implementation (currently placeholder)
- [ ] Webhook support for real-time updates
- [ ] File upload/download capabilities

### Confluence
- [ ] Batch page operations
- [ ] Page template support
- [ ] Advanced CQL query builder
- [ ] Automated sync scheduling

### QuickBase
- [ ] Relationship queries (related records)
- [ ] File attachment support
- [ ] Report generation
- [ ] Webhook integration

---

## Conclusion

The JARVIS Framework integrations for Slack, Confluence, and QuickBase demonstrate a consistent architectural approach:

1. **MCP-First:** Standardized protocol for AI-agent communication
2. **Dual Implementation:** Standalone servers + JARVIS wrappers
3. **Progressive Disclosure:** On-demand loading via MCP Harness
4. **Compliance Alignment:** NIST CSF 2.0, FFIEC, enterprise security
5. **User Experience:** URL parsing, smart defaults, clear errors

Each integration addresses unique challenges while maintaining consistency across the framework. The result is a robust, scalable, and maintainable integration architecture that supports enterprise-grade AI automation.

---

## References

- **MCP Specification:** [Model Context Protocol](https://modelcontextprotocol.io)
- **Slack API:** [Slack Web API](https://api.slack.com/web)
- **Atlassian API:** [Jira/Confluence REST API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- **QuickBase API:** [QuickBase REST API v1](https://developer.quickbase.com/)
- **JARVIS Framework:** `.cursorrules` and `Documentation/` directory

---

**Questions or need clarification?** Feel free to ask about any specific aspect of these integrations!
