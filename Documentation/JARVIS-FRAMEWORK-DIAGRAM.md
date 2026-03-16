# JARVIS Framework — Architecture Diagram

**Purpose:** High-level view of the JARVIS Framework: layers, components, and how they connect.
**Source:** Capability discovery (`.cursor/capability-report.json`), `.cursorrules`, and framework docs.

---

## Diagram (Mermaid)

Render in Cursor, VS Code, GitHub, or [Mermaid Live](https://mermaid.live).

```mermaid
flowchart TB
    subgraph User["👤 User"]
        Cursor["Cursor IDE\n(Chat / Composer / Agent)"]
    end

    subgraph JARVIS["JARVIS Framework"]
        direction TB
        subgraph Protocol["Protocol & Rules"]
            Rules[".cursorrules\n.cursor/rules/"]
            Discovery["capability-discovery.py\n→ .cursor/capability-report.json"]
            Hooks["Cursor Hooks\n(5: compliance, audit, backup)"]
        end
        subgraph Core["Core Services"]
            Creds["jarvis-credentials/\ncredentials.env"]
            JarvisMCP["JARVIS MCP Server\n(21 jarvis_* tools)"]
            Automation["Automation/\n(Python & shell scripts)"]
        end
        subgraph Standards["Standards"]
            Compliance["NIST CSF 2.0 · FFIEC · GRCM\nOWASP ASVS/MASVS"]
            Projects["Projects path:\n~/Cursor_Projects/Projects/"]
        end
    end

    subgraph MCP["MCP Layer (80 tools, 7 servers)"]
        Jarvis["JARVIS (21)"]
        Slack["Slack (10)"]
        MSLearn["MS Learn (3)"]
        Browser["Browser (15)"]
        CursorMCP["Cursor MCP"]
        Atlassian["Atlassian\n(Jira, Confluence)"]
        PAI["PAI\n(agents, context, local AI)"]
        Fabric["Fabric\n(233 patterns)"]
        QuickBase["QuickBase"]
    end

    subgraph Cursor24["Cursor 2.4"]
        Skills[".cursor/skills/"]
        Subagents[".cursor/agents/"]
        Modes["Agent · Plan · Debug · Ask · Manual · Max"]
    end

    subgraph External["External Systems & Programs"]
        GitHub["GitHub\n(API, clone, scan)"]
        AtlassianAPI["Atlassian API"]
        QuickBaseAPI["QuickBase API"]
        Contrast["Contrast Security API"]
        Kali["JARVIS-Kali VM\n(SSH, DAST)"]
        Semgrep["Semgrep\n(SAST)"]
        Trivy["Trivy\n(SCA, SBOM)"]
    end

    Cursor --> Rules
    Cursor --> Discovery
    Cursor --> JarvisMCP
    Cursor --> MCP
    Cursor --> Cursor24
    Rules --> Discovery
    JarvisMCP --> Creds
    Automation --> Creds
    Automation --> GitHub
    Automation --> AtlassianAPI
    Automation --> QuickBaseAPI
    Automation --> Contrast
    Automation --> Kali
    Automation --> Semgrep
    Automation --> Trivy
    Atlassian --> AtlassianAPI
    JarvisMCP --> MCP
    Discovery -.-> JarvisMCP
    Discovery -.-> MCP
    Discovery -.-> Automation
    Compliance --> Rules
    Projects --> Rules
```

---

## Simplified Flow: Request → Result

```mermaid
sequenceDiagram
    participant You
    participant Cursor
    participant JARVIS
    participant Creds
    participant External

    You->>Cursor: Request (e.g. assess repo, fetch Confluence)
    Cursor->>JARVIS: 1. Run capability discovery
    Cursor->>JARVIS: 2. Use jarvis_* or Automation script
    JARVIS->>Creds: Load credentials.env
    Creds-->>JARVIS: Tokens / keys
    JARVIS->>External: API or SSH (GitHub, Atlassian, QB, Contrast, Kali)
    External-->>JARVIS: Data / scan results
    JARVIS-->>Cursor: Results
    Cursor-->>You: Response + files (evidence, reports)
```

---

## Layer Summary

| Layer | Components |
|-------|-------------|
| **User** | Cursor IDE (Chat, Composer, Agent) |
| **Protocol** | .cursorrules, capability discovery, Cursor hooks |
| **Core** | credentials.env, JARVIS MCP (21 tools), Automation/ scripts |
| **MCP** | JARVIS, Slack, MS Learn, Browser, Cursor MCP, Atlassian, PAI, Fabric, QuickBase |
| **Cursor 2.4** | Skills, subagents, agent modes |
| **External** | GitHub, Atlassian, QuickBase, Contrast, JARVIS-Kali, Semgrep, Trivy |

---

*For latest tool and pattern counts, run: `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`*
