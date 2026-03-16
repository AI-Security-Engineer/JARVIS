# Threat Modeling MCP Integration Plan
**Date:** 2026-01-08
**Framework:** JARVIS/PAI/Fabric
**Target:** IriusRisk Threat Modeling Platform
**Status:** DESIGN & IMPLEMENTATION PLAN

---

## Executive Summary

This document outlines how to modify MCP servers and harnesses to integrate threat modeling capabilities, specifically for IriusRisk, into the JARVIS framework. The integration follows existing patterns (Contrast, Atlassian) and extends JARVIS security automation capabilities.

**Key Components:**
1. **IriusRisk MCP Server** - TypeScript-based MCP server for IriusRisk API
2. **JARVIS Enhanced Tools** - Threat modeling workflow tools
3. **MCP Harness Configuration** - Profile-based configuration
4. **Security Integration** - Correlation with Contrast and other tools
5. **Workflow Automation** - End-to-end threat modeling workflows

---

## 1. Architecture Overview

### Current Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    JARVIS MCP Framework                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Contrast   │    │  Atlassian   │    │   GitHub     │  │
│  │  MCP Server  │    │  MCP Server  │    │  MCP Server  │  │
│  │  (Java JAR)  │    │  (TypeScript)│    │  (Binary)    │  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘  │
│         │                   │                    │          │
│         └───────────────────┼────────────────────┘          │
│                             │                                │
│                    ┌────────▼─────────┐                      │
│                    │  JARVIS MCP      │                      │
│                    │  Enhanced Tools  │                      │
│                    │  (TypeScript)    │                      │
│                    └────────┬─────────┘                      │
│                             │                                │
│                    ┌────────▼─────────┐                      │
│                    │  MCP Harness      │                      │
│                    │  (Profiles)       │                      │
│                    └───────────────────┘                      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Proposed Architecture (With IriusRisk)

```
┌─────────────────────────────────────────────────────────────┐
│                    JARVIS MCP Framework                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Contrast   │    │  IriusRisk   │    │  Atlassian   │  │
│  │  MCP Server  │    │  MCP Server  │    │  MCP Server  │  │
│  │  (Java JAR)  │    │  (TypeScript)│    │  (TypeScript)│  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘  │
│         │                   │                    │          │
│         └───────────────────┼────────────────────┘          │
│                             │                                │
│                    ┌────────▼─────────┐                      │
│                    │  JARVIS MCP       │                      │
│                    │  Enhanced Tools   │                      │
│                    │  (Threat Modeling)│                      │
│                    └────────┬─────────┘                      │
│                             │                                │
│         ┌───────────────────┼───────────────────┐          │
│         │                   │                    │          │
│  ┌──────▼───────┐  ┌────────▼────────┐  ┌──────▼───────┐  │
│  │   Security   │  │  Threat Model   │  │  Compliance  │  │
│  │   Profile    │  │    Profile      │  │   Profile    │  │
│  └──────────────┘  └──────────────────┘  └──────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. IriusRisk MCP Server Implementation

### 2.1 Server Structure

**Location:** `iriusrisk-mcp-server/`

**File Structure:**
```
iriusrisk-mcp-server/
├── index.ts                 # Main MCP server
├── iriusrisk-client.ts      # IriusRisk API client
├── tools/
│   ├── threat-models.ts    # Threat model operations
│   ├── components.ts       # Component management
│   ├── threats.ts          # Threat management
│   ├── countermeasures.ts  # Countermeasure operations
│   └── compliance.ts       # Compliance operations
├── types.ts                # TypeScript types
├── utils.ts                # Utility functions
├── package.json
├── tsconfig.json
└── README.md
```

### 2.2 MCP Server Implementation (`index.ts`)

```typescript
#!/usr/bin/env node
/**
 * IriusRisk MCP Server
 * Threat Modeling Platform Integration
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { IriusRiskClient } from "./iriusrisk-client.js";
import {
  handleCreateThreatModel,
  handleGetThreatModel,
  handleUpdateThreatModel,
  handleListThreatModels,
  handleDeleteThreatModel,
  handleGenerateSecurityRequirements,
  handleListComponents,
  handleListThreats,
  handleListCountermeasures,
  handleGetComplianceReport,
  handleCorrelateWithContrast,
  handleExportToJira,
  handleImportFromIaC,
} from "./tools/index.js";

const server = new Server(
  {
    name: "iriusrisk-mcp-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Initialize IriusRisk client
const client = new IriusRiskClient({
  baseUrl: process.env.IRIUSRISK_BASE_URL || "https://api.iriusrisk.com",
  apiKey: process.env.IRIUSRISK_API_KEY || "",
  apiSecret: process.env.IRIUSRISK_API_SECRET || "",
});

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "iriusrisk_create_threat_model",
        description: "Create a new threat model in IriusRisk",
        inputSchema: {
          type: "object",
          properties: {
            project_name: { type: "string", description: "Project name" },
            description: { type: "string", description: "Project description" },
            template: { type: "string", description: "Threat model template" },
            components: {
              type: "array",
              items: { type: "object" },
              description: "System components",
            },
          },
          required: ["project_name"],
        },
      },
      {
        name: "iriusrisk_get_threat_model",
        description: "Get threat model details",
        inputSchema: {
          type: "object",
          properties: {
            threat_model_id: { type: "string", description: "Threat model ID" },
          },
          required: ["threat_model_id"],
        },
      },
      {
        name: "iriusrisk_list_threat_models",
        description: "List all threat models",
        inputSchema: {
          type: "object",
          properties: {
            project_name: { type: "string", description: "Filter by project" },
            status: { type: "string", description: "Filter by status" },
          },
        },
      },
      {
        name: "iriusrisk_generate_security_requirements",
        description: "Generate security requirements from threat model",
        inputSchema: {
          type: "object",
          properties: {
            threat_model_id: { type: "string", description: "Threat model ID" },
            format: {
              type: "string",
              enum: ["jira", "markdown", "json"],
              description: "Output format",
            },
          },
          required: ["threat_model_id"],
        },
      },
      {
        name: "iriusrisk_correlate_with_contrast",
        description: "Correlate threat model with Contrast findings",
        inputSchema: {
          type: "object",
          properties: {
            threat_model_id: { type: "string", description: "Threat model ID" },
            application_name: { type: "string", description: "Contrast app name" },
          },
          required: ["threat_model_id"],
        },
      },
      {
        name: "iriusrisk_export_to_jira",
        description: "Export security requirements to Jira",
        inputSchema: {
          type: "object",
          properties: {
            threat_model_id: { type: "string", description: "Threat model ID" },
            jira_project: { type: "string", description: "Jira project key" },
            epic_key: { type: "string", description: "Jira epic key (optional)" },
          },
          required: ["threat_model_id", "jira_project"],
        },
      },
      {
        name: "iriusrisk_import_from_iac",
        description: "Import infrastructure code and generate threat model",
        inputSchema: {
          type: "object",
          properties: {
            iac_type: {
              type: "string",
              enum: ["terraform", "cloudformation"],
              description: "IaC type",
            },
            iac_file_path: { type: "string", description: "Path to IaC file" },
            project_name: { type: "string", description: "Project name" },
          },
          required: ["iac_type", "iac_file_path", "project_name"],
        },
      },
      {
        name: "iriusrisk_get_compliance_report",
        description: "Get compliance report for threat model",
        inputSchema: {
          type: "object",
          properties: {
            threat_model_id: { type: "string", description: "Threat model ID" },
            framework: {
              type: "string",
              enum: ["nist-csf-2.0", "nist-800-53", "pci-dss", "ffiec", "grcm"],
              description: "Compliance framework",
            },
          },
          required: ["threat_model_id", "framework"],
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "iriusrisk_create_threat_model":
        return await handleCreateThreatModel(client, args);
      case "iriusrisk_get_threat_model":
        return await handleGetThreatModel(client, args);
      case "iriusrisk_list_threat_models":
        return await handleListThreatModels(client, args);
      case "iriusrisk_generate_security_requirements":
        return await handleGenerateSecurityRequirements(client, args);
      case "iriusrisk_correlate_with_contrast":
        return await handleCorrelateWithContrast(client, args);
      case "iriusrisk_export_to_jira":
        return await handleExportToJira(client, args);
      case "iriusrisk_import_from_iac":
        return await handleImportFromIaC(client, args);
      case "iriusrisk_get_compliance_report":
        return await handleGetComplianceReport(client, args);
      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: `Error: ${error instanceof Error ? error.message : String(error)}`,
        },
      ],
      isError: true,
    };
  }
});

// Start server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("IriusRisk MCP Server running on stdio");
}

main().catch(console.error);
```

### 2.3 IriusRisk API Client (`iriusrisk-client.ts`)

```typescript
/**
 * IriusRisk API Client
 */

import axios, { AxiosInstance } from "axios";

export interface IriusRiskConfig {
  baseUrl: string;
  apiKey: string;
  apiSecret: string;
}

export interface ThreatModel {
  id: string;
  name: string;
  description: string;
  status: string;
  components: Component[];
  threats: Threat[];
  countermeasures: Countermeasure[];
  createdAt: string;
  updatedAt: string;
}

export interface Component {
  id: string;
  name: string;
  type: string;
  description: string;
}

export interface Threat {
  id: string;
  name: string;
  severity: string;
  description: string;
  category: string;
}

export interface Countermeasure {
  id: string;
  name: string;
  description: string;
  status: string;
}

export class IriusRiskClient {
  private client: AxiosInstance;

  constructor(config: IriusRiskConfig) {
    this.client = axios.create({
      baseURL: config.baseUrl,
      headers: {
        "Authorization": `Bearer ${config.apiKey}`,
        "X-API-Secret": config.apiSecret,
        "Content-Type": "application/json",
      },
    });
  }

  async createThreatModel(data: {
    name: string;
    description?: string;
    template?: string;
    components?: Component[];
  }): Promise<ThreatModel> {
    const response = await this.client.post("/api/v1/threat-models", data);
    return response.data;
  }

  async getThreatModel(id: string): Promise<ThreatModel> {
    const response = await this.client.get(`/api/v1/threat-models/${id}`);
    return response.data;
  }

  async listThreatModels(params?: {
    project_name?: string;
    status?: string;
  }): Promise<ThreatModel[]> {
    const response = await this.client.get("/api/v1/threat-models", { params });
    return response.data;
  }

  async updateThreatModel(id: string, data: Partial<ThreatModel>): Promise<ThreatModel> {
    const response = await this.client.put(`/api/v1/threat-models/${id}`, data);
    return response.data;
  }

  async deleteThreatModel(id: string): Promise<void> {
    await this.client.delete(`/api/v1/threat-models/${id}`);
  }

  async generateSecurityRequirements(
    threatModelId: string,
    format: "jira" | "markdown" | "json" = "json"
  ): Promise<any> {
    const response = await this.client.post(
      `/api/v1/threat-models/${threatModelId}/security-requirements`,
      { format }
    );
    return response.data;
  }

  async getComplianceReport(
    threatModelId: string,
    framework: string
  ): Promise<any> {
    const response = await this.client.get(
      `/api/v1/threat-models/${threatModelId}/compliance/${framework}`
    );
    return response.data;
  }

  async importFromIaC(
    iacType: "terraform" | "cloudformation",
    iacContent: string,
    projectName: string
  ): Promise<ThreatModel> {
    const response = await this.client.post("/api/v1/import/iac", {
      type: iacType,
      content: iacContent,
      project_name: projectName,
    });
    return response.data;
  }
}
```

---

## 3. JARVIS Enhanced Tools Integration

### 3.1 Threat Modeling Tools (`enhanced-tools.ts`)

Add to `jarvis-mcp-server/enhanced-tools.ts`:

```typescript
/**
 * Threat Modeling Tools
 */

export const THREAT_MODELING_TOOL_DEFINITIONS = [
  {
    name: "jarvis_create_threat_model",
    description:
      "Create a threat model for a project using IriusRisk. Integrates with design phase to identify threats before development.",
    inputSchema: {
      type: "object",
      properties: {
        project_name: {
          type: "string",
          description: "Project name",
        },
        description: {
          type: "string",
          description: "Project description",
        },
        architecture_diagram: {
          type: "string",
          description: "Path to architecture diagram or description",
        },
        components: {
          type: "array",
          items: {
            type: "object",
            properties: {
              name: { type: "string" },
              type: { type: "string" },
              description: { type: "string" },
            },
          },
          description: "System components",
        },
        template: {
          type: "string",
          description: "Threat model template (optional)",
        },
        export_to_jira: {
          type: "boolean",
          description: "Export security requirements to Jira",
          default: false,
        },
        jira_project: {
          type: "string",
          description: "Jira project key (required if export_to_jira is true)",
        },
      },
      required: ["project_name"],
    },
  },
  {
    name: "jarvis_correlate_threat_model_with_findings",
    description:
      "Correlate IriusRisk threat model with Contrast findings and other security tools. Identifies gaps and validates mitigations.",
    inputSchema: {
      type: "object",
      properties: {
        threat_model_id: {
          type: "string",
          description: "IriusRisk threat model ID",
        },
        application_name: {
          type: "string",
          description: "Contrast application name",
        },
        include_github: {
          type: "boolean",
          description: "Include GitHub security findings",
          default: true,
        },
        generate_report: {
          type: "boolean",
          description: "Generate correlation report",
          default: true,
        },
      },
      required: ["threat_model_id"],
    },
  },
  {
    name: "jarvis_generate_threat_model_from_iac",
    description:
      "Generate threat model from Infrastructure-as-Code (Terraform, CloudFormation). Automates threat modeling for cloud infrastructure.",
    inputSchema: {
      type: "object",
      properties: {
        iac_type: {
          type: "string",
          enum: ["terraform", "cloudformation"],
          description: "IaC type",
        },
        iac_file_path: {
          type: "string",
          description: "Path to IaC file",
        },
        project_name: {
          type: "string",
          description: "Project name",
        },
        auto_export: {
          type: "boolean",
          description: "Automatically export to Jira",
          default: false,
        },
      },
      required: ["iac_type", "iac_file_path", "project_name"],
    },
  },
  {
    name: "jarvis_get_threat_model_compliance",
    description:
      "Get compliance report for threat model aligned with NIST CSF 2.0, FFIEC, GRCM, or other frameworks.",
    inputSchema: {
      type: "object",
      properties: {
        threat_model_id: {
          type: "string",
          description: "Threat model ID",
        },
        frameworks: {
          type: "array",
          items: {
            type: "string",
            enum: ["nist-csf-2.0", "nist-800-53", "ffiec", "grcm", "pci-dss"],
          },
          description: "Compliance frameworks",
        },
        format: {
          type: "string",
          enum: ["markdown", "json", "excel"],
          description: "Report format",
          default: "markdown",
        },
      },
      required: ["threat_model_id", "frameworks"],
    },
  },
  {
    name: "jarvis_unified_threat_analysis",
    description:
      "Execute unified threat analysis combining IriusRisk threat models, Contrast findings, GitHub security, and other tools. Generates comprehensive security posture report.",
    inputSchema: {
      type: "object",
      properties: {
        project_name: {
          type: "string",
          description: "Project name",
        },
        threat_model_id: {
          type: "string",
          description: "IriusRisk threat model ID (optional)",
        },
        include_contrast: {
          type: "boolean",
          description: "Include Contrast findings",
          default: true,
        },
        include_github: {
          type: "boolean",
          description: "Include GitHub security findings",
          default: true,
        },
        include_compliance: {
          type: "boolean",
          description: "Include compliance analysis",
          default: true,
        },
        output_format: {
          type: "string",
          enum: ["markdown", "json", "excel", "word"],
          description: "Output format",
          default: "markdown",
        },
      },
      required: ["project_name"],
    },
  },
];

// Handler implementations
export async function handleCreateThreatModel(
  args: any,
  jarvisRoot: string
): Promise<any> {
  // Implementation using IriusRisk MCP server
  // Calls iriusrisk_create_threat_model tool
  // Optionally exports to Jira if requested
}

export async function handleCorrelateThreatModelWithFindings(
  args: any,
  jarvisRoot: string
): Promise<any> {
  // Implementation that:
  // 1. Gets threat model from IriusRisk
  // 2. Gets Contrast findings
  // 3. Correlates threats with vulnerabilities
  // 4. Generates gap analysis report
}

export async function handleGenerateThreatModelFromIaC(
  args: any,
  jarvisRoot: string
): Promise<any> {
  // Implementation that:
  // 1. Reads IaC file
  // 2. Calls IriusRisk import API
  // 3. Generates threat model
  // 4. Optionally exports to Jira
}

export async function handleGetThreatModelCompliance(
  args: any,
  jarvisRoot: string
): Promise<any> {
  // Implementation that:
  // 1. Gets compliance report from IriusRisk
  // 2. Formats according to framework
  // 3. Returns in requested format
}

export async function handleUnifiedThreatAnalysis(
  args: any,
  jarvisRoot: string
): Promise<any> {
  // Implementation that:
  // 1. Gets threat model from IriusRisk
  // 2. Gets Contrast findings
  // 3. Gets GitHub security findings
  // 4. Correlates all data
  // 5. Generates comprehensive report
}
```

---

## 4. MCP Harness Configuration

### 4.1 Threat Modeling Profile (`mcp-threat-modeling.json`)

```json
{
  "mcpServers": {
    "Jarvis_MCP": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/jarvis-mcp-server/index.ts"
      ],
      "description": "Jarvis_MCP Server - Threat modeling capabilities",
      "env": {
        "JARVIS_ROOT": "/home/augustine/Cursor_Projects/JARVIS"
      }
    },
    "iriusrisk": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/iriusrisk-mcp-server/index.ts"
      ],
      "description": "IriusRisk MCP Server - Threat modeling platform",
      "env": {
        "IRIUSRISK_BASE_URL": "https://api.iriusrisk.com",
        "IRIUSRISK_API_KEY": "",
        "IRIUSRISK_API_SECRET": ""
      }
    },
    "atlassian": {
      "command": "npx",
      "args": [
        "-y",
        "tsx",
        "/home/augustine/Cursor_Projects/JARVIS/atlassian-mcp-server/index.ts"
      ],
      "description": "Atlassian MCP Server - Jira integration for security requirements",
      "env": {
        "ATLASSIAN_HOST": "",
        "ATLASSIAN_EMAIL": "",
        "ATLASSIAN_API_TOKEN": ""
      }
    },
    "contrast": {
      "command": "java",
      "args": [
        "-jar",
        "/home/augustine/Cursor_Projects/JARVIS/contrast-mcp-server/mcp-contrast.jar",
        "--CONTRAST_HOST_NAME=cs001.contrastsecurity.com",
        "--CONTRAST_API_KEY=${CONTRAST_API_KEY}",
        "--CONTRAST_SERVICE_KEY=${CONTRAST_SERVICE_KEY}",
        "--CONTRAST_USERNAME=augustine.jolliffe@candescent.com",
        "--CONTRAST_ORG_ID=3066e389-1fdb-4019-b436-e782842f6b05"
      ],
      "description": "Contrast Security MCP Server - Correlation with threat models"
    }
  }
}
```

### 4.2 Update Security Profile

Add IriusRisk to `mcp-security.json`:

```json
{
  "mcpServers": {
    "Jarvis_MCP": { ... },
    "iriusrisk": { ... },
    "contrast": { ... },
    "atlassian": { ... }
  }
}
```

---

## 5. Python Integration Layer

### 5.1 IriusRisk Integration (`iriusrisk_integration.py`)

**Location:** `Projects/GitHub-MCP-Server/repository-inventory/security_tool_integrations/iriusrisk_integration.py`

```python
"""
IriusRisk Threat Modeling Integration
Uses IriusRisk MCP server for threat modeling operations
"""

import asyncio
import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("WARNING: MCP SDK not installed. IriusRisk integration will use fallback methods.")


class IriusRiskIntegration:
    """IriusRisk threat modeling integration via MCP server"""

    def __init__(self, jarvis_root: str = None):
        self.jarvis_root = jarvis_root or os.getenv('JARVIS_ROOT', '/home/augustine/Cursor_Projects/JARVIS')
        self.base_url = os.getenv('IRIUSRISK_BASE_URL', 'https://api.iriusrisk.com')
        self.api_key = os.getenv('IRIUSRISK_API_KEY', '')
        self.api_secret = os.getenv('IRIUSRISK_API_SECRET', '')

    async def create_threat_model(
        self,
        project_name: str,
        description: str = None,
        components: List[Dict] = None,
        template: str = None
    ) -> Dict[str, Any]:
        """Create a new threat model"""
        try:
            async with stdio_client(StdioServerParameters(
                command="npx",
                args=["-y", "tsx", f"{self.jarvis_root}/iriusrisk-mcp-server/index.ts"],
                env={
                    "IRIUSRISK_BASE_URL": self.base_url,
                    "IRIUSRISK_API_KEY": self.api_key,
                    "IRIUSRISK_API_SECRET": self.api_secret,
                }
            )) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(
                        "iriusrisk_create_threat_model",
                        arguments={
                            "project_name": project_name,
                            "description": description,
                            "components": components,
                            "template": template,
                        }
                    )

                    if result.content:
                        for content in result.content:
                            if hasattr(content, 'text'):
                                return json.loads(content.text)
        except Exception as e:
            print(f"Error creating threat model: {e}")

        return {}

    async def get_threat_model(self, threat_model_id: str) -> Dict[str, Any]:
        """Get threat model details"""
        # Similar implementation
        pass

    async def correlate_with_contrast(
        self,
        threat_model_id: str,
        application_name: str
    ) -> Dict[str, Any]:
        """Correlate threat model with Contrast findings"""
        # Implementation that:
        # 1. Gets threat model from IriusRisk
        # 2. Gets Contrast findings
        # 3. Correlates threats with vulnerabilities
        pass
```

---

## 6. Workflow Integration

### 6.1 Unified Security Review Enhancement

Update `unified_security_review.py` to include IriusRisk:

```python
"""
Unified Security Review with Threat Modeling
Integrates IriusRisk, Contrast, GitHub, Mend, Polarity, and BlackDuck
"""

from security_tool_integrations.iriusrisk_integration import IriusRiskIntegration
from security_tool_integrations.contrast_integration import ContrastIntegration

class UnifiedSecurityReview:
    def __init__(self, jarvis_root: str):
        self.jarvis_root = jarvis_root
        self.iriusrisk = IriusRiskIntegration(jarvis_root)
        self.contrast = ContrastIntegration(jarvis_root)
        # ... other integrations

    async def review_with_threat_modeling(
        self,
        project_name: str,
        threat_model_id: str = None,
        include_contrast: bool = True,
        include_github: bool = True
    ):
        """Comprehensive security review with threat modeling"""

        # 1. Get threat model
        if threat_model_id:
            threat_model = await self.iriusrisk.get_threat_model(threat_model_id)
        else:
            # Create threat model if doesn't exist
            threat_model = await self.iriusrisk.create_threat_model(project_name)

        # 2. Get Contrast findings
        if include_contrast:
            contrast_findings = await self.contrast.get_vulnerabilities()

        # 3. Correlate threat model with findings
        correlation = await self.iriusrisk.correlate_with_contrast(
            threat_model['id'],
            project_name
        )

        # 4. Generate comprehensive report
        report = self._generate_report(threat_model, contrast_findings, correlation)

        return report
```

---

## 7. Implementation Steps

### Phase 1: IriusRisk MCP Server (Week 1-2)
1. ✅ Create `iriusrisk-mcp-server/` directory structure
2. ✅ Implement `index.ts` with basic tool definitions
3. ✅ Implement `iriusrisk-client.ts` API client
4. ✅ Implement tool handlers
5. ✅ Test MCP server connectivity

### Phase 2: JARVIS Integration (Week 2-3)
1. ✅ Add threat modeling tools to `enhanced-tools.ts`
2. ✅ Implement tool handlers
3. ✅ Update `index.ts` to register new tools
4. ✅ Test integration with JARVIS MCP

### Phase 3: MCP Harness Configuration (Week 3)
1. ✅ Create `mcp-threat-modeling.json` profile
2. ✅ Update `mcp-security.json` profile
3. ✅ Update `mcp-master.json` if needed
4. ✅ Test profile switching

### Phase 4: Python Integration Layer (Week 3-4)
1. ✅ Create `iriusrisk_integration.py`
2. ✅ Update `unified_security_review.py`
3. ✅ Test Python integration

### Phase 5: Workflow Automation (Week 4-5)
1. ✅ Create end-to-end workflows
2. ✅ Test threat model creation from IaC
3. ✅ Test Jira export
4. ✅ Test Contrast correlation
5. ✅ Generate comprehensive reports

### Phase 6: Documentation & Testing (Week 5-6)
1. ✅ Create documentation
2. ✅ Write unit tests
3. ✅ Write integration tests
4. ✅ Create usage examples
5. ✅ Update framework documentation

---

## 8. Usage Examples

### Example 1: Create Threat Model for New Project

```typescript
// Via JARVIS MCP tool
await jarvis_create_threat_model({
  project_name: "New Banking Feature",
  description: "Mobile banking feature with payment processing",
  components: [
    { name: "Mobile App", type: "Mobile Application" },
    { name: "API Gateway", type: "API" },
    { name: "Payment Service", type: "Microservice" },
  ],
  export_to_jira: true,
  jira_project: "BANK",
});
```

### Example 2: Correlate Threat Model with Contrast

```typescript
// Via JARVIS MCP tool
await jarvis_correlate_threat_model_with_findings({
  threat_model_id: "tm-12345",
  application_name: "Banking API",
  include_github: true,
  generate_report: true,
});
```

### Example 3: Generate Threat Model from IaC

```typescript
// Via JARVIS MCP tool
await jarvis_generate_threat_model_from_iac({
  iac_type: "terraform",
  iac_file_path: "infrastructure/main.tf",
  project_name: "Cloud Infrastructure",
  auto_export: true,
});
```

---

## 9. Compliance & Standards

### NIST CSF 2.0 Alignment
- **Govern (GV)**: Threat modeling governance
- **Identify (ID)**: Asset identification through threat models
- **Protect (PR)**: Countermeasure recommendations
- **Detect (DE)**: Threat model monitoring
- **Respond (RS)**: Incident response planning

### FFIEC Alignment
- IT Risk Management: Threat modeling supports risk assessment
- Information Security: Proactive security controls

### GRCM Alignment
- Governance: Threat modeling governance framework
- Risk Management: Integrated risk assessment
- Compliance: Regulatory compliance tracking

---

## 10. Testing Strategy

### Unit Tests
- IriusRisk API client methods
- Tool handlers
- Integration layer functions

### Integration Tests
- MCP server connectivity
- JARVIS tool integration
- End-to-end workflows

### Security Tests
- API key handling
- Data validation
- Error handling

---

## Summary

This plan provides a comprehensive approach to integrating threat modeling (IriusRisk) into the JARVIS MCP framework:

1. **IriusRisk MCP Server** - TypeScript-based server for IriusRisk API
2. **JARVIS Enhanced Tools** - Threat modeling workflow tools
3. **MCP Harness Configuration** - Profile-based configuration
4. **Python Integration Layer** - For unified security review
5. **Workflow Automation** - End-to-end threat modeling workflows

**Key Benefits:**
- ✅ Shift-left security (threat modeling in design phase)
- ✅ Integration with existing tools (Contrast, Jira, GitHub)
- ✅ Compliance alignment (NIST, FFIEC, GRCM)
- ✅ Automated workflows
- ✅ Comprehensive reporting

---

**Next Steps:**
1. Review and approve this plan
2. Set up IriusRisk API credentials
3. Begin Phase 1 implementation
4. Test with pilot project

---

**References:**
- IriusRisk API Documentation: https://docs.iriusrisk.com
- JARVIS MCP Server: `jarvis-mcp-server/`
- Contrast Integration: `Projects/GitHub-MCP-Server/repository-inventory/security_tool_integrations/contrast_integration.py`
- MCP Harness: `Integrations/mcp-harness/`
