#!/usr/bin/env node
/**
 * PAI MCP Server
 * Personal AI Infrastructure (PAI) MCP Server
 *
 * Provides PAI capabilities as MCP tools:
 * - Context management
 * - Agent routing
 * - Skill execution
 * - Multi-host AI querying (Cursor, local, NetBird)
 *
 * Works both:
 * - In Cursor IDE (via MCP)
 * - Standalone on-prem (when connected to network)
 *
 * @package pai-mcp-server
 * @version 1.0.0
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import * as fs from "fs/promises";
import * as path from "path";

// Determine JARVIS root (parent of this file's directory)
const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(process.cwd(), "..");
const PAI_BASE = path.join(JARVIS_ROOT, "Integrations", "PAI");

const server = new Server(
  {
    name: "pai-mcp-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

let router: any;

/**
 * Initialize router
 */
async function initializeRouter() {
  try {
    // Try to import ModelRouter from JARVIS_ROOT
    const modelRouterPath = path.join(JARVIS_ROOT, "Integrations", "PAI", "model_router.js");
    // Use file:// URL for ES module import
    const fileUrl = "file://" + modelRouterPath;
    const routerModule = await import(fileUrl);
    router = new routerModule.ModelRouter();
    await router.loadConfig();
    console.error("PAI Model Router initialized");
  } catch (error: any) {
    console.error("Failed to initialize router:", error.message);
    // Create a minimal router fallback
    router = {
      route: async () => ({
        host: {
          name: "local_primary",
          type: "local",
          base_url: "http://10.20.30.12:8001",
          timeout: 30000
        },
        endpoint: "http://10.20.30.12:8001",
        method: "http",
        fallback_hosts: []
      }),
      isInCursor: () => false,
      getAvailableHosts: () => [],
      loadConfig: async () => {}
    };
  }
}

/**
 * List available tools
 */
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "pai_manage_context",
        description: "Manage PAI context files (read, write, list, switch)",
        inputSchema: {
          type: "object",
          properties: {
            action: {
              type: "string",
              enum: ["read", "write", "list", "switch"],
              description: "Action to perform",
            },
            context_path: {
              type: "string",
              description: "Path to context file (for read/write)",
            },
            content: {
              type: "string",
              description: "Content to write (for write action)",
            },
            context_type: {
              type: "string",
              enum: ["work", "personal", "custom"],
              description: "Context type (for list/switch)",
            },
          },
          required: ["action"],
        },
      },
      {
        name: "pai_agent_router",
        description: "List, load, or create PAI agents",
        inputSchema: {
          type: "object",
          properties: {
            action: {
              type: "string",
              enum: ["list", "load", "create"],
              description: "Action to perform",
            },
            agent_name: {
              type: "string",
              description: "Agent name (for load/create)",
            },
            agent_content: {
              type: "string",
              description: "Agent definition content (for create)",
            },
          },
          required: ["action"],
        },
      },
      {
        name: "pai_run_skill",
        description: "Execute a PAI skill from the Skills directory",
        inputSchema: {
          type: "object",
          properties: {
            skill_name: {
              type: "string",
              description: "Name of the skill to run",
            },
            parameters: {
              type: "object",
              description: "Parameters for the skill",
            },
          },
          required: ["skill_name"],
        },
      },
      {
        name: "pai_query_ai",
        description: "Query AI (Cursor, local, or NetBird hosts) with optional agent context",
        inputSchema: {
          type: "object",
          properties: {
            prompt: {
              type: "string",
              description: "User prompt",
            },
            agent_name: {
              type: "string",
              description: "Optional agent to use for context",
            },
            context_files: {
              type: "array",
              items: { type: "string" },
              description: "Optional context files to load",
            },
            model: {
              type: "string",
              description: "Model name (defaults to configured model)",
            },
            prefer_cursor: {
              type: "boolean",
              description: "Prefer Cursor AI if available",
            },
            prefer_local: {
              type: "boolean",
              description: "Prefer local AI hosts",
            },
            prefer_netbird: {
              type: "boolean",
              description: "Prefer NetBird mesh hosts",
            },
          },
          required: ["prompt"],
        },
      },
      {
        name: "pai_list_hosts",
        description: "List available AI hosts and their status",
        inputSchema: {
          type: "object",
          properties: {},
        },
      },
    ],
  };
});

/**
 * Handle tool calls
 */
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "pai_manage_context": {
        return await handleManageContext(args as any);
      }
      case "pai_agent_router": {
        return await handleAgentRouter(args as any);
      }
      case "pai_run_skill": {
        return await handleRunSkill(args as any);
      }
      case "pai_query_ai": {
        return await handleQueryAI(args as any);
      }
      case "pai_list_hosts": {
        return await handleListHosts();
      }
      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error: any) {
    return {
      content: [
        {
          type: "text",
          text: `Error: ${error.message}`,
        },
      ],
      isError: true,
    };
  }
});

/**
 * Handle context management
 */
async function handleManageContext(args: {
  action: string;
  context_path?: string;
  content?: string;
  context_type?: string;
}) {
  const { action, context_path, content, context_type } = args;
  const contextBase = path.join(PAI_BASE, "Context");

  switch (action) {
    case "read": {
      if (!context_path) throw new Error("context_path required for read");
      const fullPath = path.isAbsolute(context_path)
        ? context_path
        : path.join(contextBase, context_path);
      const fileContent = await fs.readFile(fullPath, "utf-8");
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ path: context_path, content: fileContent }, null, 2),
          },
        ],
      };
    }
    case "write": {
      if (!context_path || !content) throw new Error("context_path and content required");
      const fullPath = path.isAbsolute(context_path)
        ? context_path
        : path.join(contextBase, context_path);
      await fs.mkdir(path.dirname(fullPath), { recursive: true });
      await fs.writeFile(fullPath, content, "utf-8");
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ path: context_path, written: true }, null, 2),
          },
        ],
      };
    }
    case "list": {
      const contextType = context_type || "work";
      const contextDir = path.join(contextBase, contextType.charAt(0).toUpperCase() + contextType.slice(1));
      try {
        const files = await fs.readdir(contextDir, { recursive: true, withFileTypes: true });
        const contextFiles = files
          .filter((f) => f.isFile() && f.name.endsWith(".md"))
          .map((f) => path.relative(contextBase, path.join(f.path, f.name)));
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify({ context_type: contextType, files: contextFiles }, null, 2),
            },
          ],
        };
      } catch {
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify({ context_type: contextType, files: [] }, null, 2),
            },
          ],
        };
      }
    }
    case "switch": {
      if (!context_type) throw new Error("context_type required for switch");
      const currentContextFile = path.join(PAI_BASE, ".current-context");
      await fs.writeFile(currentContextFile, context_type, "utf-8");
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ active_context: context_type }, null, 2),
          },
        ],
      };
    }
    default:
      throw new Error(`Unknown action: ${action}`);
  }
}

/**
 * Handle agent routing
 */
async function handleAgentRouter(args: {
  action: string;
  agent_name?: string;
  agent_content?: string;
}) {
  const { action, agent_name, agent_content } = args;
  const agentsDir = path.join(PAI_BASE, "Agents");

  switch (action) {
    case "list": {
      const files = await fs.readdir(agentsDir);
      const agents = files
        .filter((f) => f.endsWith(".md") && f !== "README.md")
        .map((f) => f.replace(".md", ""));
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ agents }, null, 2),
          },
        ],
      };
    }
    case "load": {
      if (!agent_name) throw new Error("agent_name required for load");
      const agentFile = path.join(agentsDir, `${agent_name}.md`);
      const content = await fs.readFile(agentFile, "utf-8");
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ agent_name, content }, null, 2),
          },
        ],
      };
    }
    case "create": {
      if (!agent_name || !agent_content) throw new Error("agent_name and agent_content required");
      const agentFile = path.join(agentsDir, `${agent_name}.md`);
      await fs.writeFile(agentFile, agent_content, "utf-8");
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ agent_name, created: true }, null, 2),
          },
        ],
      };
    }
    default:
      throw new Error(`Unknown action: ${action}`);
  }
}

/**
 * Handle skill execution
 */
async function handleRunSkill(args: { skill_name: string; parameters?: any }) {
  const { skill_name, parameters = {} } = args;
  const skillsDir = path.join(PAI_BASE, "Skills");
  const skillDir = path.join(skillsDir, skill_name);

  try {
    await fs.access(skillDir);
  } catch {
    throw new Error(`Skill '${skill_name}' not found`);
  }

  const claudeMd = path.join(skillDir, "CLAUDE.md");
  let skillDoc = "";
  try {
    skillDoc = await fs.readFile(claudeMd, "utf-8");
  } catch {
    // Optional
  }

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(
          {
            skill_name,
            documentation: skillDoc,
            parameters,
            note: "Skill execution implementation depends on skill type",
          },
          null,
          2
        ),
      },
    ],
  };
}

/**
 * Handle AI querying with routing
 */
async function handleQueryAI(args: {
  prompt: string;
  agent_name?: string;
  context_files?: string[];
  model?: string;
  prefer_cursor?: boolean;
  prefer_local?: boolean;
  prefer_netbird?: boolean;
}) {
  const { prompt, agent_name, context_files = [], model, prefer_cursor, prefer_local, prefer_netbird } = args;

  // Load agent context if specified
  let systemPrompt = "";
  let userInstructions = "";
  let contextContent = "";

  if (agent_name) {
    const agentFile = path.join(PAI_BASE, "Agents", `${agent_name}.md`);
    try {
      const agentContent = await fs.readFile(agentFile, "utf-8");
      const sections = parseAgentDefinition(agentContent);
      systemPrompt = sections.systemPrompt;
      userInstructions = sections.userInstructions;
    } catch {
      // Agent not found
    }
  }

  // Load context files
  const contextBase = path.join(PAI_BASE, "Context");
  for (const contextFile of context_files) {
    try {
      const fullPath = path.isAbsolute(contextFile)
        ? contextFile
        : path.join(contextBase, contextFile);
      const content = await fs.readFile(fullPath, "utf-8");
      contextContent += `\n\n## Context: ${path.basename(contextFile)}\n${content}`;
    } catch {
      // Skip
    }
  }

  // Build full prompt
  const fullPrompt = [
    systemPrompt ? `## System Instructions\n${systemPrompt}\n` : "",
    userInstructions ? `## User Instructions\n${userInstructions}\n` : "",
    contextContent ? `## Context\n${contextContent}\n` : "",
    `## User Query\n${prompt}`,
  ]
    .filter(Boolean)
    .join("\n");

  // Route to appropriate host
  const routingResult = await router.route({
    prompt: fullPrompt,
    model,
    prefer_cursor: prefer_cursor ?? router.isInCursor(),
    prefer_local: prefer_local ?? !router.isInCursor(),
    prefer_netbird: prefer_netbird ?? false,
  });

  // Query AI host
  if (routingResult.method === "mcp" && router.isInCursor()) {
    // In Cursor, could use Cursor's AI via MCP
    // For now, return routing info
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(
            {
              routed_to: "cursor",
              method: "mcp",
              note: "Cursor MCP integration - use Cursor's AI tools directly",
              fallback_hosts: routingResult.fallback_hosts?.map((h) => h.name),
            },
            null,
            2
          ),
        },
      ],
    };
  }

  // HTTP query
  const endpoint = routingResult.endpoint;
  const response = await fetch(`${endpoint}/v1/chat/completions`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: model || "default",
      messages: [
        ...(systemPrompt ? [{ role: "system", content: systemPrompt }] : []),
        { role: "user", content: fullPrompt },
      ],
      temperature: 0.7,
      max_tokens: 2000,
    }),
    signal: AbortSignal.timeout(routingResult.host.timeout || 30000),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`AI request failed: ${response.status} ${response.statusText} - ${errorText}`);
  }

  const data = await response.json();
  const aiResponse = data.choices?.[0]?.message?.content || "No response";

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(
          {
            response: aiResponse,
            model: data.model,
            usage: data.usage,
            agent_used: agent_name || null,
            context_files_used: context_files,
            host_used: routingResult.host.name,
            host_type: routingResult.host.type,
          },
          null,
          2
        ),
      },
    ],
  };
}

/**
 * Handle listing available hosts
 */
async function handleListHosts() {
  await router.loadConfig();
  const hosts = router.getAvailableHosts();

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(
          {
            in_cursor: router.isInCursor(),
            available_hosts: hosts.map((h) => ({
              name: h.name,
              type: h.type,
              priority: h.priority,
              health_status: h.health_status,
              base_url: h.base_url,
              models: h.models,
              capabilities: h.capabilities,
            })),
          },
          null,
          2
        ),
      },
    ],
  };
}

/**
 * Parse agent definition
 */
function parseAgentDefinition(content: string): {
  systemPrompt: string;
  userInstructions: string;
} {
  const lines = content.split("\n");
  let currentSection = "";
  const sections: Record<string, string[]> = {
    systemPrompt: [],
    userInstructions: [],
  };

  for (const line of lines) {
    if (line.startsWith("## System Prompt")) {
      currentSection = "systemPrompt";
      continue;
    } else if (line.startsWith("## User Instructions")) {
      currentSection = "userInstructions";
      continue;
    } else if (line.startsWith("#")) {
      currentSection = "";
      continue;
    }

    if (currentSection && sections[currentSection as keyof typeof sections]) {
      sections[currentSection as keyof typeof sections].push(line);
    }
  }

  return {
    systemPrompt: sections.systemPrompt.join("\n").trim(),
    userInstructions: sections.userInstructions.join("\n").trim(),
  };
}

/**
 * Start server
 */
async function main() {
  // Initialize router before starting server
  await initializeRouter();

  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("PAI MCP Server running on stdio");
}

main().catch(console.error);
