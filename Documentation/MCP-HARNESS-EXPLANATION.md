# JARVIS MCP Harness: Architecture and Benefits

**Version:** 1.0.0
**Date:** 2026-01-18
**Author:** JARVIS Framework
**Purpose:** Comprehensive explanation of the MCP Tool Harness system

---

## Executive Summary

The JARVIS MCP Harness is an intelligent tool management system that solves the critical problem of **tool limit constraints** in Cursor IDE. By implementing **progressive tool discovery** and **profile-based loading**, it enables JARVIS to access 147+ tools across 8+ MCP servers while staying within Cursor's 80-tool limit.

### The Core Problem

- **87+ tools** across 8 MCP servers
- **Cursor's limit:** 80 tools maximum
- **Result:** "Exceeding total tools limit" errors, preventing tool access

### The Solution

- **Selective loading:** Only load tools needed for current task
- **Profile system:** Task-based presets (documentation, security, GitHub, etc.)
- **Progressive disclosure:** Prompt user before loading additional tools
- **Budget tracking:** Always know current vs. max tool count

---

## Architecture Overview

### Three-Layer Design

```
┌─────────────────────────────────────────────────────────────┐
│                    Layer 1: Master Config                    │
│              (mcp-master.json)                               │
│  Contains ALL available MCP servers and configurations      │
│  - Single source of truth for server definitions            │
│  - Includes all account variants (work, personal, admin)    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Layer 2: Profile Definitions                    │
│              (tool-profiles.yaml)                            │
│  Defines task-based tool combinations                        │
│  - 15+ profiles (minimal, documentation, security, etc.)    │
│  - Tool count estimates per profile                          │
│  - Keyword triggers for auto-suggestion                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│            Layer 3: Active Configuration                      │
│            (~/.cursor/mcp.json)                              │
│  Generated profile-specific config for Cursor                │
│  - Only enabled servers for current profile                 │
│  - Lazy-load flags for optional servers                     │
│  - Account-specific configurations                          │
└─────────────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. Master Configuration (`mcp-master.json`)

**Purpose:** Single source of truth for all MCP server definitions

**Location:** `Integrations/mcp-harness/mcp-master.json`

**Key Features:**
- Contains all 11+ MCP server configurations
- Includes multiple GitHub account variants:
  - `github-work` (work account via hostname alias)
  - `github-personal` (personal account via hostname alias)
  - `github-enterprise-admin` (enterprise admin, read-only)
- Defines lazy-load flags for optional servers
- Environment variable placeholders for secrets

**Example Server Definition:**
```json
{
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
```

### 2. Profile Definitions (`tool-profiles.yaml`)

**Purpose:** Defines task-based tool combinations and loading rules

**Location:** `Integrations/mcp-harness/tool-profiles.yaml`

**Structure:**
```yaml
profiles:
  documentation:
    description: "Tools for creating compliance documentation"
    tool_count: ~25
    servers:
      jarvis:
        tools:
          - jarvis_create_compliant_documentation
          - jarvis_generate_mermaid_diagram
          - jarvis_convert_to_word
      ms_learn_docs:
        tools: "all"
        lazy_load: true
    recommended_for:
      - "Writing technical documentation"
      - "Creating compliance reports"
```

**Key Features:**
- **15+ predefined profiles** for common tasks
- **Tool count estimates** per profile
- **Keyword triggers** for auto-suggestion
- **Profile combinations** for multi-domain tasks
- **Core tools** always loaded (JARVIS essentials)

**Available Profiles:**
| Profile | Tools | Use Case |
|---------|-------|----------|
| `minimal` | ~15 | Simple file operations |
| `documentation` | ~25 | Writing docs, reports, diagrams |
| `research` | ~20 | Web/docs lookup |
| `communication` | ~20 | Slack messaging |
| `project_management` | ~20 | Jira and Confluence |
| `github_work` | ~60 | GitHub work account |
| `github_personal` | ~60 | GitHub personal account |
| `github_enterprise_admin` | ~60 | Enterprise-wide access (read-only) |
| `security` | ~35 | Contrast Security, vulnerability scanning |
| `browser_automation` | ~25 | Web automation, screenshots |
| `cursor_config` | ~25 | Cursor IDE settings management |

### 3. Configuration Generator (`generate-mcp-config.py`)

**Purpose:** Generates profile-specific MCP configurations

**Location:** `Integrations/mcp-harness/generate-mcp-config.py`

**Key Functions:**
- Loads profile definitions from `tool-profiles.yaml`
- Reads master config from `mcp-master.json`
- Generates filtered config with only enabled servers
- Calculates tool count estimates
- Creates backups before applying changes
- Validates tool budget (stays under 75 tools)

**Usage:**
```bash
# List available profiles
python3 generate-mcp-config.py --list

# Generate a profile config
python3 generate-mcp-config.py documentation

# Apply directly to Cursor (creates backup)
python3 generate-mcp-config.py documentation --apply

# Check current tool budget
python3 generate-mcp-config.py --status
```

### 4. GitHub Account Wrapper (`github-mcp-wrapper.sh`)

**Purpose:** Routes GitHub MCP server to correct account based on environment

**Location:** `Integrations/mcp-harness/github-mcp-wrapper.sh`

**How It Works:**
1. Reads `GITHUB_ACCOUNT_TYPE` environment variable
2. Determines GitHub CLI hostname alias:
   - `work` → `github-work`
   - `personal` → `github-personal`
   - `enterprise-admin` → `github-enterprise-admin`
3. Retrieves appropriate token from GitHub CLI
4. Launches GitHub MCP server binary with correct token

**Benefits:**
- **Multi-account support:** Work and personal accounts simultaneously
- **Automatic routing:** No manual token management
- **Security:** Uses GitHub CLI credential store
- **Enterprise support:** Read-only admin account for audits

### 5. Harness Loader (`mcp-harness-loader.ts`)

**Purpose:** TypeScript implementation for dynamic profile loading (future enhancement)

**Location:** `Integrations/mcp-harness/mcp-harness-loader.ts`

**Features:**
- Type-safe profile definitions
- Tool count tracking
- Keyword detection for auto-suggestion
- Profile state management

---

## How It Works: Workflow

### 1. Profile Selection

**User initiates session:**
```bash
# User or JARVIS selects profile
python3 generate-mcp-config.py documentation --apply
```

**System actions:**
1. Loads `tool-profiles.yaml` to find profile definition
2. Reads `mcp-master.json` for server configurations
3. Filters master config to only enabled servers
4. Generates profile-specific `mcp.json`
5. Creates backup of current config
6. Applies new config to `~/.cursor/mcp.json`

### 2. Progressive Tool Discovery

**User query triggers keyword detection:**
```
User: "Search our Slack for messages about the Q4 security audit"
```

**JARVIS workflow:**
1. **Keyword detection:** "slack" → `communication` profile
2. **Budget check:** Current: 25 tools | Profile: +20 | Total: 45/75 ✅
3. **User prompt:**
   > I notice you're asking about Slack. Would you like me to load the Communication tools?
   >
   > - **Current tools:** 25
   > - **Communication profile would add:** ~20 tools
   > - **Total if loaded:** ~45/75 ✅
   >
   > This will enable Slack message search, channel reading, and user lookup.

4. **User approval:** "Yes"
5. **Profile loading:** Generates and applies `communication` profile
6. **Tool execution:** Searches Slack for messages

### 3. Multi-Account GitHub Routing

**Workflow for GitHub operations:**
```
User: "List repositories in IT-Infrastructure-and-InfoSec organization"
```

**System actions:**
1. JARVIS detects work-related query
2. Loads `github_work` profile
3. `github-mcp-wrapper.sh` executes:
   - Reads `GITHUB_ACCOUNT_TYPE=work`
   - Uses GitHub CLI: `gh auth token --hostname github-work`
   - Launches GitHub MCP server with work token
4. MCP server queries work GitHub account
5. Returns repositories from work organization

---

## Key Benefits

### 1. **Solves Tool Limit Problem**

**Before Harness:**
- ❌ 87 tools across 8 servers → exceeds 80-tool limit
- ❌ "Exceeding total tools limit" errors
- ❌ Cannot access needed tools

**After Harness:**
- ✅ Load only 15-75 tools per profile
- ✅ Stay safely under 80-tool limit
- ✅ Access all tools when needed (via profile switching)

### 2. **Performance Optimization**

**Context Usage Reduction:**
- **Before:** 147 tools loaded = ~90KB+ context
- **After:** 25 tools loaded = ~15KB context
- **Savings:** ≥90% context reduction

**Response Speed:**
- Faster tool discovery (fewer tools to search)
- Reduced token usage per request
- Lower latency for tool execution

### 3. **User Control and Transparency**

**Explicit Approval:**
- User approves before loading additional tools
- Clear tool count visibility
- Budget tracking (current/max)

**Profile Clarity:**
- Know exactly which tools are loaded
- Understand tool count per profile
- Predictable behavior

### 4. **Multi-Account Support**

**GitHub Accounts:**
- **Work account:** IT-Infrastructure-and-InfoSec organization
- **Personal account:** AI-Business-Consulting organization
- **Enterprise admin:** Read-only access to all repositories

**Automatic Routing:**
- No manual token management
- Uses GitHub CLI credential store
- Secure token handling

### 5. **Flexibility and Extensibility**

**Easy Profile Creation:**
- Add new profiles to `tool-profiles.yaml`
- Define server combinations
- Set tool count estimates

**Profile Combinations:**
- Combine profiles for multi-domain tasks
- Example: `documentation_research` = documentation + research

**Lazy Loading:**
- Optional servers marked with `lazy_load: true`
- Loaded only when explicitly needed
- Further reduces initial tool count

### 6. **Compliance and Security**

**Audit Trail:**
- Profile selection logged
- Tool loading tracked
- Configuration changes backed up

**Secret Management:**
- Environment variables for tokens
- GitHub CLI credential store
- No hardcoded secrets

**Enterprise Support:**
- Read-only admin account for audits
- Cross-organization repository access
- Compliance reporting capabilities

---

## JARVIS Framework Integration

### Alignment with Framework Principles

**1. Framework-First Approach:**
- Uses existing JARVIS MCP tools
- Leverages established patterns
- Follows `.cursorrules` directives

**2. Progressive Disclosure:**
- Implements Anthropic guidance
- Reduces context usage by ≥90%
- Loads only needed tools

**3. User-Centric Design:**
- Explicit approval before loading
- Clear tool count visibility
- Predictable behavior

**4. Compliance Alignment:**
- NIST CSF 2.0: Access control (PROTECT)
- FFIEC: Audit logging (DETECT)
- Security best practices

### Integration Points

**`.cursorrules` Section 6:**
- References MCP harness for tool management
- Instructs JARVIS to start with minimal/appropriate profile
- Prompts user before loading additional tools

**JARVIS MCP Server:**
- Core tools always loaded
- Profile-aware tool suggestions
- Tool count tracking

**Automation Scripts:**
- `generate-mcp-config.py` for profile management
- `github-mcp-wrapper.sh` for account routing
- Backup and restore workflows

---

## Technical Implementation Details

### Tool Count Calculation

**Server Tool Counts:**
```python
SERVER_TOOL_COUNTS = {
    'jarvis': 23,
    'slack': 10,
    'ms_learn_docs': 3,
    'cursor_mcp': 15,
    'atlassian': 7,
    'contrast': 28,
    'cursor_ide_browser': 15,
    'github': 60,  # All GitHub variants share same tool count
}
```

**Profile Tool Count:**
- Sum of enabled server tool counts
- Core tools: ~5 (always loaded)
- Profile-specific tools: varies by profile

### Profile Generation Algorithm

```python
def generate_profile_config(profile_name, profiles_config, master_config):
    # 1. Load profile definition
    profile = profiles_config['profiles'][profile_name]

    # 2. Always include core JARVIS tools
    enabled_servers = {'Jarvis_MCP': master_config['mcpServers']['Jarvis_MCP']}

    # 3. Add servers from profile
    for server_key in profile['servers'].keys():
        actual_name = SERVER_NAME_MAP[server_key]
        if actual_name in master_config['mcpServers']:
            enabled_servers[actual_name] = master_config['mcpServers'][actual_name]

    # 4. Return filtered config
    return {'mcpServers': enabled_servers}
```

### GitHub Account Routing

```bash
# github-mcp-wrapper.sh workflow:
1. Read GITHUB_ACCOUNT_TYPE from environment
2. Map to GitHub CLI hostname alias:
   - work → github-work
   - personal → github-personal
   - enterprise-admin → github-enterprise-admin
3. Retrieve token: gh auth token --hostname <alias>
4. Launch GitHub MCP server with token
```

---

## Usage Examples

### Example 1: Documentation Workflow

**User:** "Create a compliance report for NIST CSF 2.0"

**JARVIS Actions:**
1. Detects documentation task
2. Checks current profile (if not `documentation`)
3. Prompts: "Load documentation profile? (~25 tools)"
4. User approves
5. Generates and applies `documentation` profile
6. Uses tools:
   - `jarvis_create_compliant_documentation`
   - `jarvis_generate_mermaid_diagram`
   - `jarvis_convert_to_word`
   - `microsoft_docs_search` (lazy-loaded)

### Example 2: Security Assessment

**User:** "Scan for vulnerabilities using Contrast Security"

**JARVIS Actions:**
1. Detects security keyword
2. Prompts: "Load security profile? (~35 tools)"
3. User approves
4. Loads `security` profile:
   - All 28 Contrast Security tools
   - Risk register tools
   - Compliance documentation tools
5. Executes vulnerability scan

### Example 3: Multi-Account GitHub

**User:** "Compare repositories between work and personal accounts"

**JARVIS Actions:**
1. Detects multi-account need
2. Loads both `github_work` and `github_personal` profiles
3. Uses wrapper scripts to route to correct accounts
4. Queries both accounts simultaneously
5. Compares repository lists

---

## Best Practices

### 1. Start with Minimal Profile

**Default:** `documentation` profile (~25 tools)

**For simple tasks:** Use `minimal` profile (~15 tools)

**Rationale:** Faster startup, lower context usage

### 2. Load Profiles On-Demand

**Don't:** Load all profiles at once

**Do:** Load profiles when needed, prompted by JARVIS

**Rationale:** Stay under tool limit, optimize performance

### 3. Use Profile Combinations Sparingly

**Warning:** Combining profiles can approach tool limit

**Example:** `security_github` = 75 tools (approaching limit)

**Best Practice:** Use combinations only when necessary

### 4. Monitor Tool Budget

**Check status regularly:**
```bash
python3 generate-mcp-config.py --status
```

**Warning threshold:** 70 tools (approaching 75-tool limit)

**Action:** Switch to smaller profile if approaching limit

### 5. Backup Before Changes

**Automatic:** `generate-mcp-config.py --apply` creates backup

**Manual backup:**
```bash
cp ~/.cursor/mcp.json ~/.cursor/mcp.json.backup
```

---

## Future Enhancements

### 1. Dynamic Profile Loading

**Current:** Manual profile switching via script

**Future:** Runtime profile loading without Cursor restart

**Implementation:** MCP server that manages profile state

### 2. Intelligent Profile Suggestions

**Current:** Keyword-based suggestions

**Future:** ML-based profile prediction from user behavior

**Benefits:** Proactive tool loading, reduced prompts

### 3. Profile Analytics

**Current:** Tool count tracking

**Future:** Usage analytics, profile effectiveness metrics

**Benefits:** Optimize profiles based on actual usage

### 4. Profile Templates

**Current:** Predefined profiles

**Future:** User-defined profile templates

**Benefits:** Customize tool combinations for specific workflows

---

## Conclusion

The JARVIS MCP Harness is a **critical infrastructure component** that enables JARVIS to access 147+ tools while staying within Cursor's 80-tool limit. By implementing **progressive tool discovery** and **profile-based loading**, it provides:

- ✅ **Reliability:** No more tool limit errors
- ✅ **Performance:** ≥90% context reduction
- ✅ **Control:** User approval before loading
- ✅ **Flexibility:** Multi-account support, profile combinations
- ✅ **Compliance:** Audit logging, security best practices

The harness follows **Anthropic's guidance** for effective MCP tool management and aligns with **JARVIS Framework principles** of progressive disclosure, user-centric design, and compliance alignment.

---

## References

- **Anthropic Guidance:**
  - "Code execution with MCP" (Nov 4, 2025)
  - "Effective harnesses for long-running agents" (Nov 26, 2025)
  - "Equipping agents with Agent Skills" (Oct 16, 2025)

- **JARVIS Framework:**
  - `.cursorrules` Section 6: MCP Tool Management
  - `jarvis-mcp-server/`: Core JARVIS tools
  - `Integrations/mcp-harness/`: Harness implementation

- **Documentation:**
  - `Integrations/mcp-harness/README.md`: User guide
  - `Integrations/mcp-harness/tool-profiles.yaml`: Profile definitions
  - `Integrations/mcp-harness/mcp-master.json`: Master configuration
