/**
 * TCREI System Prompt Tools
 * Tools for Cursor configuration analysis, recommendations, and explanations
 *
 * Implements:
 * - analyzeLocalSettings
 * - recommendOptimizedSettings
 * - explainSetting
 * - TCREI response formatting
 * - Source citations and confidence levels
 */

import * as utils from "./utils.js";
import * as fs from "fs/promises";
import * as path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

/**
 * TCREI Response Formatter
 * Formats responses according to TCREI system prompt structure
 */
export interface TCREIResponse {
  recommendationSummary?: string;
  validatedSources: Array<{ url: string; date?: string; section?: string }>;
  confidenceLevel: "High" | "Medium" | "Low";
  confidenceReason: string;
  architecture?: string;
  implementationPlan?: string;
  configurationAnalysis?: any;
  recommendedChanges?: Array<{
    setting: string;
    current?: any;
    recommended: any;
    rationale: string;
    source: string;
    confidence: "High" | "Medium" | "Low";
  }>;
  limitations?: string[];
  assumptions?: Array<{ assumption: string; impact: string }>;
  verificationRequired?: string[];
  nextSteps?: string[];
}

export function formatTCREIResponse(data: Partial<TCREIResponse>): string {
  let output = "";

  if (data.recommendationSummary) {
    output += `## Recommendation Summary\n\n${data.recommendationSummary}\n\n`;
  }

  if (data.validatedSources && data.validatedSources.length > 0) {
    output += `## Validated Sources\n\n`;
    data.validatedSources.forEach((source) => {
      output += `- ${source.url}`;
      if (source.date) output += ` (${source.date})`;
      if (source.section) output += ` - ${source.section}`;
      output += `\n`;
    });
    output += `\n`;
  }

  if (data.confidenceLevel) {
    output += `## Confidence Level\n\n`;
    output += `**${data.confidenceLevel}** - ${data.confidenceReason}\n\n`;
  }

  if (data.architecture) {
    output += `## Architecture / Implementation Plan\n\n${data.architecture}\n\n`;
  }

  if (data.implementationPlan) {
    output += `## Implementation Plan\n\n${data.implementationPlan}\n\n`;
  }

  if (data.configurationAnalysis) {
    output += `## Configuration Analysis\n\n`;
    output += `\`\`\`json\n${JSON.stringify(data.configurationAnalysis, null, 2)}\n\`\`\`\n\n`;
  }

  if (data.recommendedChanges && data.recommendedChanges.length > 0) {
    output += `## Recommended Changes\n\n`;
    data.recommendedChanges.forEach((change) => {
      output += `### ${change.setting}\n\n`;
      if (change.current !== undefined) {
        output += `**Current:** \`${JSON.stringify(change.current)}\`\n\n`;
      }
      output += `**Recommended:** \`${JSON.stringify(change.recommended)}\`\n\n`;
      output += `**Rationale:** ${change.rationale}\n\n`;
      output += `**Source:** ${change.source}\n\n`;
      output += `**Confidence:** ${change.confidence}\n\n`;
    });
  }

  if (data.limitations && data.limitations.length > 0) {
    output += `## Limitations\n\n`;
    data.limitations.forEach((limitation) => {
      output += `- ${limitation}\n`;
    });
    output += `\n`;
  }

  if (data.assumptions && data.assumptions.length > 0) {
    output += `## Assumptions\n\n`;
    data.assumptions.forEach((assumption) => {
      output += `**ASSUMPTION:** ${assumption.assumption}\n`;
      output += `**Impact:** ${assumption.impact}\n\n`;
    });
  }

  if (data.verificationRequired && data.verificationRequired.length > 0) {
    output += `## Verification Required\n\n`;
    data.verificationRequired.forEach((item) => {
      output += `- ${item}\n`;
    });
    output += `\n`;
  }

  if (data.nextSteps && data.nextSteps.length > 0) {
    output += `## Next Steps\n\n`;
    data.nextSteps.forEach((step) => {
      output += `- ${step}\n`;
    });
    output += `\n`;
  }

  return output;
}

/**
 * Analyze Local Cursor Settings
 * Reads and analyzes local Cursor configuration files
 */
export async function handleAnalyzeLocalSettings(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const files = (args.files as string[]) || [];
  const includeWorkspace = (args.include_workspace as boolean) ?? true;
  const includeUser = (args.include_user as boolean) ?? true;

  const analysis: any = {
    mcpSettings: null,
    workspaceSettings: [],
    userSettings: null,
    installedServers: [],
    analysis: {
      serverCount: 0,
      configurationIssues: [],
      recommendations: [],
    },
    sources: [
      {
        url: "https://cursor.com/docs",
        date: new Date().toISOString().split("T")[0],
        section: "MCP Server Configuration",
      },
    ],
    confidence: "High" as const,
  };

  try {
    // Read MCP settings
    const mcpConfigPath = utils.getCursorMCPConfigPath();
    try {
      const mcpConfig = await utils.readCursorMCPConfig();
      analysis.mcpSettings = mcpConfig;
      analysis.installedServers = Object.keys(mcpConfig.mcpServers || {});
      analysis.analysis.serverCount = analysis.installedServers.length;
    } catch (error) {
      analysis.mcpSettings = { error: "Could not read MCP config" };
      analysis.analysis.configurationIssues.push(
        "MCP configuration file not found or unreadable"
      );
    }

    // Read workspace settings if requested
    if (includeWorkspace) {
      const workspaceDirs = files.length > 0 ? files : [jarvisRoot];
      for (const workspaceDir of workspaceDirs) {
        try {
          const cursorDir = path.join(workspaceDir, ".cursor");
          const settingsPath = path.join(cursorDir, "settings.json");
          const rulesPath = path.join(workspaceDir, ".cursorrules");

          const workspaceSettings: any = { path: workspaceDir };

          try {
            const settingsContent = await fs.readFile(settingsPath, "utf-8");
            workspaceSettings.settings = JSON.parse(settingsContent);
          } catch (error) {
            workspaceSettings.settings = null;
          }

          try {
            const rulesContent = await fs.readFile(rulesPath, "utf-8");
            workspaceSettings.cursorrules = rulesContent.substring(0, 1000); // First 1000 chars
          } catch (error) {
            workspaceSettings.cursorrules = null;
          }

          analysis.workspaceSettings.push(workspaceSettings);
        } catch (error) {
          // Workspace directory not accessible
        }
      }
    }

    // Analyze configuration
    if (analysis.installedServers.length === 0) {
      analysis.analysis.configurationIssues.push(
        "No MCP servers configured"
      );
      analysis.analysis.recommendations.push(
        "Consider configuring MCP servers for enhanced functionality"
      );
    }

    // Check for common issues
    if (analysis.mcpSettings?.mcpServers) {
      for (const [serverName, serverConfig] of Object.entries(
        analysis.mcpSettings.mcpServers
      )) {
        const config = serverConfig as any;
        if (config.command && typeof config.command === "string") {
          if (config.command.includes("/home/") || config.command.includes("C:\\")) {
            analysis.analysis.configurationIssues.push(
              `Server "${serverName}" uses hardcoded absolute path - may not work on other systems`
            );
          }
        }
      }
    }

    return {
      success: true,
      analysis,
      formatted: formatTCREIResponse({
        recommendationSummary: `Analyzed ${analysis.installedServers.length} MCP server(s) and ${analysis.workspaceSettings.length} workspace(s)`,
        validatedSources: analysis.sources,
        confidenceLevel: analysis.confidence,
        confidenceReason: "Analysis based on actual configuration files",
        configurationAnalysis: analysis,
        limitations: [
          "User-level Cursor settings may be in different locations",
          "Some settings may be stored in Cursor's internal database",
        ],
        assumptions: [
          {
            assumption: "MCP config is at standard location (~/.cursor/mcp.json)",
            impact: "May miss custom configuration locations",
          },
        ],
      }),
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : String(error),
      analysis: null,
    };
  }
}

/**
 * Recommend Optimized Settings
 * Provides tailored configuration recommendations
 */
export async function handleRecommendSettings(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const role = (args.role as string) || "company_administrator";
  const workflows = (args.workflows as string[]) || [];
  const currentSettings = args.current_settings || {};

  // Read current settings if not provided
  let actualSettings = currentSettings;
  if (Object.keys(currentSettings).length === 0) {
    try {
      actualSettings = await utils.readCursorMCPConfig();
    } catch (error) {
      actualSettings = {};
    }
  }

  const recommendations: Array<{
    setting: string;
    current?: any;
    recommended: any;
    rationale: string;
    source: string;
    confidence: "High" | "Medium" | "Low";
  }> = [];

  const sources = [
    {
      url: "https://cursor.com/docs",
      date: new Date().toISOString().split("T")[0],
      section: "MCP Server Configuration",
    },
    {
      url: "https://modelcontextprotocol.io",
      date: new Date().toISOString().split("T")[0],
      section: "MCP Protocol Specification",
    },
  ];

  // Role-based recommendations
  if (role === "company_administrator") {
    // Recommend JARVIS server if not present
    const hasJarvis = actualSettings.mcpServers?.jarvis;
    if (!hasJarvis) {
      recommendations.push({
        setting: "mcpServers.jarvis",
        recommended: {
          command: "npx",
          args: ["-y", "tsx", "${JARVIS_ROOT}/jarvis-mcp-server/index.ts"],
          env: { JARVIS_ROOT: "${JARVIS_ROOT}" },
        },
        rationale:
          "JARVIS provides compliance-aware project management and documentation tools essential for company administrators",
        source: "https://cursor.com/docs",
        confidence: "High",
      });
    }

    // Recommend cursor-docs server
    const hasCursorDocs = actualSettings.mcpServers?.["cursor-docs"];
    if (!hasCursorDocs) {
      recommendations.push({
        setting: "mcpServers.cursor-docs",
        recommended: {
          command: "npx",
          args: ["-y", "tsx", "${JARVIS_ROOT}/cursor-docs-mcp-server/index.ts"],
        },
        rationale:
          "Cursor documentation access enables quick reference and troubleshooting",
        source: "https://cursor.com/docs",
        confidence: "High",
      });
    }
  }

  // Workflow-based recommendations
  if (workflows.includes("browser_automation")) {
    const hasBrowserUse = Object.keys(actualSettings.mcpServers || {}).some(
      (key) => key.toLowerCase().includes("browser")
    );
    if (!hasBrowserUse) {
      recommendations.push({
        setting: "mcpServers.browser-use",
        recommended: {
          url: "https://docs.browser-use.com/mcp",
        },
        rationale:
          "Browser automation enables dashboard access and web interaction workflows",
        source: "https://docs.browser-use.com/mcp",
        confidence: "Medium",
      });
    }
  }

  if (workflows.includes("slack_integration")) {
    const hasSlack = actualSettings.mcpServers?.slack;
    if (!hasSlack) {
      recommendations.push({
        setting: "mcpServers.slack",
        recommended: {
          command: "npx",
          args: ["-y", "tsx", "${JARVIS_ROOT}/slack-mcp-server/index.ts"],
          env: { SLACK_BOT_TOKEN: "${SLACK_BOT_TOKEN}" },
        },
        rationale:
          "Slack integration enables team communication and context sharing",
        source: "https://api.slack.com",
        confidence: "High",
      });
    }
  }

  // Best practice recommendations
  if (actualSettings.mcpServers) {
    for (const [serverName, serverConfig] of Object.entries(
      actualSettings.mcpServers
    )) {
      const config = serverConfig as any;
      if (config.args && Array.isArray(config.args)) {
        const hasHardcodedPath = config.args.some(
          (arg: string) =>
            typeof arg === "string" &&
            (arg.includes("/home/") ||
              arg.includes("C:\\") ||
              arg.includes("/Users/"))
        );
        if (hasHardcodedPath) {
          recommendations.push({
            setting: `mcpServers.${serverName}.args`,
            current: config.args,
            recommended: config.args.map((arg: string) => {
              if (typeof arg === "string" && arg.includes(jarvisRoot)) {
                return arg.replace(jarvisRoot, "${JARVIS_ROOT}");
              }
              return arg;
            }),
            rationale:
              "Use environment variables for paths to ensure cross-platform compatibility",
            source: "https://cursor.com/docs",
            confidence: "High",
          });
        }
      }
    }
  }

  const confidenceLevel =
    recommendations.length > 0 && recommendations.every((r) => r.confidence === "High")
      ? "High"
      : recommendations.length > 0
      ? "Medium"
      : "Low";

  return {
    success: true,
    recommendations,
    role,
    workflows,
    formatted: formatTCREIResponse({
      recommendationSummary: `Generated ${recommendations.length} configuration recommendation(s) for ${role} role with ${workflows.length} workflow(s)`,
      validatedSources: sources,
      confidenceLevel,
      confidenceReason:
        recommendations.length > 0
          ? "Recommendations based on role, workflows, and best practices"
          : "No recommendations needed - configuration appears optimal",
      recommendedChanges: recommendations,
      limitations: [
        "Recommendations based on standard Cursor configuration patterns",
        "Some settings may require workspace-specific customization",
      ],
      assumptions: [
        {
          assumption: "User has admin access to configure MCP servers",
          impact: "Recommendations assume ability to modify configuration",
        },
        {
          assumption: "Standard Cursor configuration locations",
          impact: "May not apply to custom configurations",
        },
      ],
      verificationRequired: [
        "Verify recommended paths exist on target system",
        "Confirm environment variables are set correctly",
        "Test MCP servers after applying recommendations",
      ],
      nextSteps: [
        "Review recommendations",
        "Update ~/.cursor/mcp.json with recommended settings",
        "Set required environment variables",
        "Restart Cursor to apply changes",
        "Verify servers appear in Settings > Tools & MCP",
      ],
    }),
  };
}

/**
 * Explain Setting
 * Explains what a Cursor or MCP setting does
 */
export async function handleExplainSetting(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const settingName = args.setting_name as string;
  if (!settingName) {
    throw new Error("setting_name is required");
  }

  // Known settings documentation
  const settingsDocs: Record<
    string,
    {
      description: string;
      default?: any;
      impact: string;
      source: string;
      confidence: "High" | "Medium" | "Low";
    }
  > = {
    "mcpServers": {
      description:
        "Configuration object for MCP (Model Context Protocol) servers. Each key is a server name, value is server configuration.",
      impact:
        "Defines which MCP servers are available in Cursor. Servers provide tools and resources to AI agents.",
      source: "https://cursor.com/docs",
      confidence: "High",
    },
    "mcpServers.*.command": {
      description:
        "Command to execute the MCP server. Typically 'npx', 'node', or a direct executable path.",
      default: "npx",
      impact:
        "Determines how the MCP server process is launched. Use 'npx' for npm packages, 'node' for Node.js scripts.",
      source: "https://cursor.com/docs",
      confidence: "High",
    },
    "mcpServers.*.args": {
      description:
        "Array of arguments passed to the MCP server command. Typically includes script path and options.",
      default: [],
      impact:
        "Arguments passed to the server command. Use environment variables (${VAR}) for cross-platform paths.",
      source: "https://cursor.com/docs",
      confidence: "High",
    },
    "mcpServers.*.env": {
      description:
        "Environment variables passed to the MCP server process. Useful for tokens, paths, and configuration.",
      default: {},
      impact:
        "Provides environment context to MCP servers. Commonly used for API keys, workspace paths, and configuration.",
      source: "https://cursor.com/docs",
      confidence: "High",
    },
    "mcpServers.*.description": {
      description:
        "Human-readable description of the MCP server. Displayed in Cursor settings.",
      impact: "Helps identify server purpose in Cursor UI.",
      source: "https://cursor.com/docs",
      confidence: "High",
    },
  };

  // Try to find exact match or partial match
  let settingInfo = settingsDocs[settingName];
  if (!settingInfo) {
    // Try to find partial match
    for (const [key, value] of Object.entries(settingsDocs)) {
      if (settingName.includes(key) || key.includes(settingName)) {
        settingInfo = value;
        break;
      }
    }
  }

  if (!settingInfo) {
    // Generic explanation
    settingInfo = {
      description: `Setting: ${settingName}`,
      impact:
        "This setting is part of Cursor's MCP server configuration. Refer to Cursor documentation for specific details.",
      source: "https://cursor.com/docs",
      confidence: "Low",
    };
  }

  return {
    success: true,
    setting: settingName,
    ...settingInfo,
    formatted: formatTCREIResponse({
      recommendationSummary: `Explanation of setting: ${settingName}`,
      validatedSources: [
        {
          url: settingInfo.source,
          date: new Date().toISOString().split("T")[0],
        },
      ],
      confidenceLevel: settingInfo.confidence,
      confidenceReason:
        settingInfo.confidence === "High"
          ? "Documented in official Cursor documentation"
          : "Based on general MCP configuration patterns",
      configurationAnalysis: {
        setting: settingName,
        description: settingInfo.description,
        default: settingInfo.default,
        impact: settingInfo.impact,
      },
      limitations: [
        "Some settings may have additional options not documented here",
        "Setting behavior may vary by Cursor version",
      ],
      assumptions: [
        {
          assumption: "Setting follows standard MCP configuration format",
          impact: "May not apply to custom or experimental settings",
        },
      ],
      verificationRequired: [
        "Verify setting exists in your Cursor version",
        "Test setting behavior in your environment",
      ],
    }),
  };
}
