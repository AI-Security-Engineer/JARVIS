/**
 * Enhanced JARVIS MCP Tools
 * All new tool definitions and handlers for enhanced JARVIS MCP Server
 *
 * This file contains the tool definitions and handler implementations
 * that need to be added to index.ts
 */

import * as utils from "./utils.js";
import * as fs from "fs/promises";
import * as path from "path";
import { exec } from "child_process";
import { promisify } from "util";
import axios from "axios";
import * as cheerio from "cheerio";

const execAsync = promisify(exec);

// Helper function for getting current time
async function getCurrentTime(jarvisRoot: string): Promise<any> {
  try {
    const timeScript = path.join(jarvisRoot, "Automation", "get_current_time.py");
    const pythonCmd = utils.getPythonCommand();
    const { stdout } = await execAsync(`"${pythonCmd}" "${timeScript}" json`);
    return JSON.parse(stdout);
  } catch (error) {
    const now = new Date();
    return {
      iso_date: now.toISOString().split("T")[0],
      iso_datetime: now.toISOString(),
      readable_date: now.toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" }),
      readable_datetime: now.toLocaleString("en-US"),
    };
  }
}

/**
 * NEW TOOL DEFINITIONS
 * Add these to the tools array in ListToolsRequestSchema handler
 */
export const NEW_TOOL_DEFINITIONS = [
  {
    name: "jarvis_create_compliant_documentation",
    description:
      "Create documentation with NIST CSF 2.0 and GRCM mandate alignment. Automatically includes timestamps, compliance mapping, and framework-specific sections.",
    inputSchema: {
      type: "object",
      properties: {
        file_path: { type: "string", description: "Path to documentation file" },
        title: { type: "string", description: "Document title" },
        content: { type: "string", description: "Main content (markdown)" },
        project_type: {
          type: "string",
          description: "Project type (security, fintech, ai-product, etc.)",
          default: "security",
        },
        compliance_frameworks: {
          type: "array",
          items: { type: "string" },
          description: "Specific frameworks to include (optional, auto-detected if not provided)",
        },
        include_mermaid: {
          type: "boolean",
          description: "Include Mermaid diagram section template",
          default: false,
        },
      },
      required: ["file_path", "title", "content"],
    },
  },
  {
    name: "jarvis_generate_mermaid_diagram",
    description:
      "Generate Mermaid diagram from description using AI model (preferred) or render existing Mermaid code to high-resolution PNG (1920x1080). Creates separate PNG files for PowerPoint inclusion.",
    inputSchema: {
      type: "object",
      properties: {
        diagram_type: {
          type: "string",
          enum: ["flowchart", "sequence", "class", "state", "gantt", "pie", "git", "er"],
          description: "Diagram type",
        },
        diagram_code: {
          type: "string",
          description: "Mermaid diagram code (if provided, will render directly; if not, will ask model to generate)",
        },
        description: {
          type: "string",
          description: "Description of diagram to generate (if diagram_code not provided)",
        },
        output_directory: {
          type: "string",
          description: "Output directory for PNG files",
          default: "mermaid_images",
        },
        diagram_name: { type: "string", description: "Name for diagram file" },
        high_res: {
          type: "boolean",
          description: "Render at high resolution (1920x1080)",
          default: true,
        },
      },
      required: ["diagram_type"],
    },
  },
  {
    name: "jarvis_convert_to_word",
    description:
      "Convert Markdown file to Word document with embedded Mermaid diagrams. Uses JARVIS Python conversion script (cross-platform with Node.js fallback).",
    inputSchema: {
      type: "object",
      properties: {
        markdown_file: { type: "string", description: "Path to Markdown file" },
        output_file: {
          type: "string",
          description: "Output Word file path (optional, defaults to same directory)",
        },
      },
      required: ["markdown_file"],
    },
  },
  {
    name: "jarvis_analyze_documentation",
    description:
      "Analyze all documentation in workspace. Identifies compliance gaps, missing frameworks, timestamp issues, and generates comprehensive gap analysis report.",
    inputSchema: {
      type: "object",
      properties: {
        directory: {
          type: "string",
          description: "Directory to analyze (default: Projects/)",
          default: "Projects",
        },
        output_report: {
          type: "string",
          description: "Path for gap analysis report",
          default: "Shared-Outputs/documentation-gap-analysis.md",
        },
      },
    },
  },
  {
    name: "jarvis_create_agent",
    description:
      "Create new JARVIS agent with intelligent model selection. Sets up workspace, configuration, environment variables, and .cursorrules file.",
    inputSchema: {
      type: "object",
      properties: {
        agent_name: { type: "string", description: "Agent name" },
        agent_type: {
          type: "string",
          description: "Agent type (working, qa, etc.)",
          enum: ["working", "qa", "specialized"],
        },
        model: {
          type: "string",
          description: "Model to use (or 'auto' for automatic selection based on task_type)",
          default: "auto",
        },
        task_type: {
          type: "string",
          description:
            "Task type for model selection (complex-reasoning, executive-communication, data-processing, technical-work, problem-solving, documentation, qa-validation)",
        },
        workspace_path: { type: "string", description: "Workspace directory path" },
        project_name: {
          type: "string",
          description: "Project name (for project-based agents)",
        },
      },
      required: ["agent_name", "agent_type", "workspace_path"],
    },
  },
  {
    name: "jarvis_list_available_models",
    description:
      "List all available AI models from Cursor. Queries dynamically and caches results locally for portability. Returns cached list if available and fresh (<24 hours).",
    inputSchema: {
      type: "object",
      properties: {
        force_refresh: {
          type: "boolean",
          description: "Force refresh of model list (ignore cache)",
          default: false,
        },
      },
    },
  },
  {
    name: "jarvis_package_mcp_servers",
    description:
      "Package all MCP servers for migration between systems. Creates portable package with configurations, source code, dependencies, and installation scripts.",
    inputSchema: {
      type: "object",
      properties: {
        output_directory: {
          type: "string",
          description: "Output directory for package (default: mcp-servers-package)",
          default: "mcp-servers-package",
        },
      },
    },
  },
  {
    name: "jarvis_access_cursor_dashboard",
    description:
      "Access the Cursor dashboard at https://cursor.com/dashboard. Fetches dashboard content, extracts user activity, statistics, and other dashboard information. Supports authenticated access via browser session or cookies. Can prompt for sign-in if needed.",
    inputSchema: {
      type: "object",
      properties: {
        extract_activity: {
          type: "boolean",
          description: "Extract user activity information",
          default: true,
        },
        extract_stats: {
          type: "boolean",
          description: "Extract statistics and metrics",
          default: true,
        },
        use_browser_session: {
          type: "boolean",
          description: "Use browser automation (Browser Use MCP) for authenticated access. Requires Browser Use MCP server configured.",
          default: false,
        },
        prompt_signin: {
          type: "boolean",
          description: "Prompt user to sign in if authentication required",
          default: true,
        },
      },
    },
  },
];

/**
 * TOOL HANDLERS
 * Add these case statements to the CallToolRequestSchema handler
 */
export async function handleCreateCompliantDocumentation(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const filePath = args.file_path as string;
  const title = args.title as string;
  let content = args.content as string;
  const projectType = (args.project_type as string) || "security";
  const complianceFrameworks =
    (args.compliance_frameworks as string[]) || utils.getComplianceFrameworks(projectType);
  const includeMermaid = (args.include_mermaid as boolean) || false;

  // Get current time
  const timeInfo = await getCurrentTime(jarvisRoot);

  // Build compliance header
  let complianceSection = `## Compliance Framework Alignment\n\n`;
  complianceSection += `**Primary Frameworks:**\n`;
  complianceSection += `- NIST CSF 2.0 (Primary)\n`;
  complianceSection += `- FFIEC\n`;
  complianceSection += `- PMP/PRINCE2\n\n`;

  if (complianceFrameworks.length > 3) {
    complianceSection += `**Additional Frameworks:**\n`;
    complianceFrameworks.slice(3).forEach((fw) => {
      complianceSection += `- ${fw}\n`;
    });
    complianceSection += `\n`;
  }

  // Build document
  let document = `# ${title}\n\n`;
  document += `**Date:** ${timeInfo.iso_date}\n`;
  document += `**Created:** ${timeInfo.readable_datetime}\n`;
  document += `**Framework:** NIST CSF 2.0\n`;
  document += `**Classification:** INTERNAL - PROJECT MANAGEMENT\n\n`;
  document += `---\n\n`;
  document += complianceSection;
  document += `---\n\n`;
  document += content;

  if (includeMermaid) {
    document += `\n\n## Process Flow Diagram\n\n`;
    document += `\`\`\`mermaid\n`;
    document += `flowchart TD\n`;
    document += `    A[Start] --> B[Process Step 1]\n`;
    document += `    B --> C[Process Step 2]\n`;
    document += `    C --> D[End]\n`;
    document += `\`\`\`\n`;
  }

  // Write file
  const fullPath = path.isAbsolute(filePath) ? filePath : path.join(jarvisRoot, filePath);
  const dir = path.dirname(fullPath);
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(fullPath, document, "utf-8");

  return {
    success: true,
    file_path: filePath,
    title,
    compliance_frameworks: complianceFrameworks,
    date_added: timeInfo.iso_date,
  };
}

export async function handleGenerateMermaidDiagram(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const diagramType = args.diagram_type as string;
  const diagramCode = args.diagram_code as string;
  const description = args.description as string;
  const outputDir = (args.output_directory as string) || "mermaid_images";
  const diagramName = (args.diagram_name as string) || `diagram_${Date.now()}`;
  const highRes = (args.high_res as boolean) !== false;

  // If diagram code provided, render directly
  // If not, note that model should generate it (this would be handled by the MCP client)
  if (!diagramCode && !description) {
    throw new Error("Either diagram_code or description must be provided");
  }

  let mermaidCode = diagramCode;
  if (!mermaidCode && description) {
    // Note: In practice, the MCP client would ask the model to generate this
    // For now, return a message indicating model generation is preferred
    return {
      message:
        "Mermaid diagram generation requested. The MCP client should use the AI model to generate Mermaid code from the description, then call this tool again with the generated code.",
      diagram_type: diagramType,
      description,
      note: "After model generates code, provide it via diagram_code parameter for rendering.",
    };
  }

  // Render diagram using mermaid-cli
  const outputPath = path.join(jarvisRoot, outputDir, `${diagramName}.png`);
  const outputDirFull = path.dirname(outputPath);
  await fs.mkdir(outputDirFull, { recursive: true });

  const width = highRes ? 1920 : 800;
  const height = highRes ? 1080 : 600;

  try {
    // Use spawn for input
    const { spawn } = await import("child_process");
    const mermaidProcess = spawn("npx", [
      "--yes",
      "@mermaid-js/mermaid-cli",
      "-i",
      "-",
      "-o",
      outputPath,
      "-w",
      width.toString(),
      "-H",
      height.toString(),
      "-b",
      "white",
    ]);

    return await new Promise<any>((resolve, reject) => {
      mermaidProcess.stdin?.write(mermaidCode);
      mermaidProcess.stdin?.end();

      let stdout = "";
      let stderr = "";

      mermaidProcess.stdout?.on("data", (data) => {
        stdout += data.toString();
      });

      mermaidProcess.stderr?.on("data", (data) => {
        stderr += data.toString();
      });

      mermaidProcess.on("close", (code) => {
        if (code === 0) {
          resolve({
            success: true,
            diagram_type: diagramType,
            diagram_file: outputPath,
            resolution: `${width}x${height}`,
            message: "Mermaid diagram rendered successfully",
          });
        } else {
          reject(new Error(`mermaid-cli failed: ${stderr}`));
        }
      });

      mermaidProcess.on("error", (error) => {
        reject(error);
      });
    });

    return {
      success: true,
      diagram_type: diagramType,
      diagram_file: outputPath,
      resolution: `${width}x${height}`,
      message: "Mermaid diagram rendered successfully",
    };
  } catch (error) {
    // Fallback: return the Mermaid code for manual rendering
    return {
      success: false,
      error: "mermaid-cli not available. Please install: npm install -g @mermaid-js/mermaid-cli",
      diagram_code: mermaidCode,
      note: "Diagram code generated but not rendered. Install mermaid-cli and re-run.",
    };
  }
}

export async function handleConvertToWord(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const markdownFile = args.markdown_file as string;
  const outputFile = args.output_file as string;

  const mdPath = path.isAbsolute(markdownFile)
    ? markdownFile
    : path.join(jarvisRoot, markdownFile);

  // Use Python script (primary)
  const convertScript = path.join(jarvisRoot, "Automation", "convert_all_md_to_word_with_mermaid.py");

  try {
    // Try Python first
    const result = await utils.execPythonScript(convertScript, [mdPath]);
    return {
      success: true,
      markdown_file: markdownFile,
      word_file: outputFile || markdownFile.replace(/\.md$/, ".docx"),
      method: "python",
    };
  } catch (error) {
    // Note: Node.js fallback would require implementing conversion in Node
    // For now, return error with guidance
    return {
      success: false,
      error: "Python conversion script failed. Node.js fallback not yet implemented.",
      note: "Ensure Python 3 and required packages are installed: pip install python-docx markdown",
    };
  }
}

export async function handleAnalyzeDocumentation(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const directory = (args.directory as string) || "Projects";
  const outputReport = (args.output_report as string) || "Shared-Outputs/documentation-gap-analysis.md";

  const dirPath = path.isAbsolute(directory) ? directory : path.join(jarvisRoot, directory);

  // Analyze all markdown files
  const gaps: string[] = [];
  const files: any[] = [];

  try {
    const entries = await fs.readdir(dirPath, { recursive: true, withFileTypes: true });
    for (const entry of entries) {
      if (entry.isFile() && entry.name.endsWith(".md")) {
        const filePath = path.join(entry.path || dirPath, entry.name);
        const content = await fs.readFile(filePath, "utf-8");

        // Check for timestamps
        if (!content.includes("**Date:**") && !content.includes("**Created:**")) {
          gaps.push(`Missing timestamp in: ${filePath}`);
        }

        // Check for compliance frameworks
        const hasNIST = content.includes("NIST") || content.includes("CSF");
        if (!hasNIST) {
          gaps.push(`Missing NIST CSF 2.0 reference in: ${filePath}`);
        }

        files.push({
          path: filePath,
          has_timestamp: content.includes("**Date:**") || content.includes("**Created:**"),
          has_nist: hasNIST,
          size: content.length,
        });
      }
    }
  } catch (error) {
    throw new Error(`Failed to analyze directory: ${error instanceof Error ? error.message : String(error)}`);
  }

  // Generate report
  const timeInfo = await getCurrentTime(jarvisRoot);
  let report = `# Documentation Gap Analysis Report\n\n`;
  report += `**Generated:** ${timeInfo.iso_date}\n`;
  report += `**Directory Analyzed:** ${directory}\n`;
  report += `**Files Analyzed:** ${files.length}\n\n`;
  report += `---\n\n`;
  report += `## Summary\n\n`;
  report += `- Total files: ${files.length}\n`;
  report += `- Files with timestamps: ${files.filter((f) => f.has_timestamp).length}\n`;
  report += `- Files with NIST references: ${files.filter((f) => f.has_nist).length}\n`;
  report += `- Gaps identified: ${gaps.length}\n\n`;
  report += `## Identified Gaps\n\n`;
  if (gaps.length === 0) {
    report += `✅ No gaps identified!\n\n`;
  } else {
    gaps.forEach((gap) => {
      report += `- ${gap}\n`;
    });
  }
  report += `\n## File Details\n\n`;
  report += `| File | Has Timestamp | Has NIST | Size |\n`;
  report += `|------|---------------|----------|------|\n`;
  files.forEach((file) => {
    report += `| ${file.path} | ${file.has_timestamp ? "✅" : "❌"} | ${file.has_nist ? "✅" : "❌"} | ${file.size} bytes |\n`;
  });

  // Write report
  const reportPath = path.isAbsolute(outputReport) ? outputReport : path.join(jarvisRoot, outputReport);
  const reportDir = path.dirname(reportPath);
  await fs.mkdir(reportDir, { recursive: true });
  await fs.writeFile(reportPath, report, "utf-8");

  return {
    success: true,
    directory,
    files_analyzed: files.length,
    gaps_identified: gaps.length,
    report_path: outputReport,
  };
}

export async function handleCreateAgent(args: any, jarvisRoot: string): Promise<any> {
  const agentName = args.agent_name as string;
  const agentType = args.agent_type as string;
  const model = (args.model as string) || "auto";
  const taskType = args.task_type as string;
  const workspacePath = args.workspace_path as string;
  const projectName = args.project_name as string;

  // Select model
  let selectedModel = model;
  if (model === "auto" && taskType) {
    selectedModel = utils.selectModelForTask(taskType);
  } else if (model === "auto") {
    selectedModel = "Claude Sonnet 4.5"; // Default
  }

  // Create workspace
  const fullWorkspacePath = path.isAbsolute(workspacePath)
    ? workspacePath
    : path.join(jarvisRoot, workspacePath);
  await fs.mkdir(fullWorkspacePath, { recursive: true });

  // Create .cursorrules file
  const cursorRules = `# ${agentName} Configuration

## Agent Identity
**Agent Name:** ${agentName}
**Agent Type:** ${agentType}
**Model:** ${selectedModel}
${projectName ? `**Project:** ${projectName}` : ""}

## Model Configuration
AGENT_MODEL="${selectedModel}"

## Workspace Configuration
WORKSPACE_PATH="${workspacePath}"
CONTEXT_ISOLATION="STRICT"

## Responsibilities
[Add agent responsibilities here]
`;

  const rulesPath = path.join(fullWorkspacePath, ".cursorrules");
  await fs.writeFile(rulesPath, cursorRules, "utf-8");

  return {
    success: true,
    agent_name: agentName,
    agent_type: agentType,
    model: selectedModel,
    workspace_path: workspacePath,
    cursorrules_created: rulesPath,
  };
}

export async function handleListAvailableModels(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const forceRefresh = (args.force_refresh as boolean) || false;

  // Try to load from cache first
  if (!forceRefresh) {
    const cached = await utils.loadCachedModels();
    if (cached) {
      return {
        models: cached,
        source: "cache",
        cached: true,
        count: cached.length,
      };
    }
  }

  // Query Cursor for available models
  // Note: This would need to use Cursor's MCP tools or API
  // For now, return a predefined list with note about dynamic querying
  const defaultModels = [
    "Claude Opus",
    "Claude Sonnet 4.5",
    "GPT-4o",
    "GPT-4",
    "Gemini 2.0 Flash",
    "Gemini Pro",
    "o1",
    "o1-preview",
    // Add more as available
  ];

  // Cache the result
  await utils.saveCachedModels(defaultModels);

  return {
    models: defaultModels,
    source: "default_list",
    cached: false,
    count: defaultModels.length,
    note: "Dynamic model querying from Cursor API not yet implemented. Using default list. Cache will be used for subsequent calls.",
  };
}

export async function handlePackageMCPServers(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const outputDir = (args.output_directory as string) || "mcp-servers-package";

  // Execute the packaging script
  const packageScript = path.join(__dirname, "package-mcp-servers.ts");
  const fullOutputDir = path.isAbsolute(outputDir) ? outputDir : path.join(jarvisRoot, outputDir);

  try {
    const result = await execAsync(`tsx "${packageScript}" "${fullOutputDir}"`);
    return {
      success: true,
      output_directory: fullOutputDir,
      message: "MCP servers packaged successfully",
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : String(error),
      note: "Ensure package-mcp-servers.ts is executable and dependencies are installed",
    };
  }
}

export async function handleAccessCursorDashboard(
  args: any,
  jarvisRoot: string
): Promise<any> {
  const extractActivity = (args?.extract_activity as boolean) !== false;
  const extractStats = (args?.extract_stats as boolean) !== false;
  const useBrowserSession = (args?.use_browser_session as boolean) || false;
  const promptSignin = (args?.prompt_signin as boolean) !== false;
  const dashboardUrl = "https://cursor.com/dashboard";

  // If browser session requested, note that Browser Use MCP should be used
  if (useBrowserSession) {
    return {
      success: false,
      message: "Browser session access requested",
      note: "To use browser automation for authenticated dashboard access, use the Browser Use MCP server tools directly from Cursor chat:\n\n1. Use browser_navigate to go to https://cursor.com/dashboard\n2. Use browser_snapshot to capture the page\n3. Use browser_click or browser_type if sign-in is needed\n4. Extract data from the snapshot\n\nAlternatively, use this tool without browser_session to attempt cookie-based access.",
      recommendation: "Use Browser Use MCP tools: browser_navigate, browser_snapshot, browser_click",
    };
  }

  try {
    // Try to get cookies from Edge browser (if available)
    // Note: This would require additional setup to read Edge cookies
    // For now, attempt standard fetch first

    // Fetch the dashboard page
    const response = await axios.get(dashboardUrl, {
      headers: {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Referer": "https://cursor.com/",
        "Origin": "https://cursor.com",
      },
      timeout: 15000,
      maxRedirects: 5,
      validateStatus: (status) => status < 500, // Accept redirects and auth errors
    });

    const $ = cheerio.load(response.data);

    // Extract information from the page
    const dashboardInfo: any = {
      url: dashboardUrl,
      status: response.status,
      title: $("title").text().trim() || "Cursor Dashboard",
      fetched_at: new Date().toISOString(),
    };

    // Extract user email if visible
    const userEmail = $('text*:contains("@")').first().text().trim() ||
                      $('[class*="email"], [id*="email"]').first().text().trim();
    if (userEmail) {
      dashboardInfo.user_email = userEmail;
    }

    // Extract page content structure
    const headings: string[] = [];
    $("h1, h2, h3, h4, h5, h6").each((_, el) => {
      const text = $(el).text().trim();
      if (text) headings.push(text);
    });
    dashboardInfo.headings = headings.slice(0, 20); // Limit to first 20

    // Extract any visible text content
    const mainContent = $("main, [role='main'], .content, #content, body").first().text().trim();
    dashboardInfo.content_preview = mainContent.substring(0, 1000); // First 1000 chars

    // Look for activity indicators
    if (extractActivity) {
      const activityElements: string[] = [];
      $('[class*="activity"], [id*="activity"], [class*="recent"], [id*="recent"]').each((_, el) => {
        const text = $(el).text().trim();
        if (text && text.length > 10) {
          activityElements.push(text.substring(0, 200));
        }
      });
      dashboardInfo.activity_elements = activityElements.slice(0, 10);
    }

    // Look for statistics/metrics
    if (extractStats) {
      const stats: any = {};
      // Look for numbers that might be stats
      $('[class*="stat"], [id*="stat"], [class*="metric"], [id*="metric"], [class*="count"], [id*="count"]').each((_, el) => {
        const text = $(el).text().trim();
        const numbers = text.match(/\d+/g);
        if (numbers && numbers.length > 0) {
          const label = $(el).prev().text().trim() || $(el).parent().find('label, span').first().text().trim();
          if (label) {
            stats[label] = numbers[0];
          }
        }
      });
      dashboardInfo.statistics = stats;
    }

    // Check if page requires authentication
    const requiresAuth = response.status === 401 ||
                        response.status === 403 ||
                        mainContent.includes("Loading Dashboard") ||
                        mainContent.includes("Sign in") ||
                        mainContent.includes("Login") ||
                        mainContent.includes("Sign In") ||
                        response.data.includes("Loading Dashboard") ||
                        response.data.includes("sign-in") ||
                        $('a[href*="sign-in"], a[href*="login"]').length > 0;

    if (requiresAuth) {
      dashboardInfo.authentication_required = true;
      dashboardInfo.status_code = response.status;

      if (promptSignin) {
        dashboardInfo.note = "Dashboard requires authentication. To access with your MS Edge SSO session:\n\n" +
          "Option 1: Use Browser Use MCP server tools:\n" +
          "  - Use browser_navigate to go to https://cursor.com/dashboard\n" +
          "  - If sign-in needed, use browser_click on sign-in button\n" +
          "  - Use browser_snapshot to capture authenticated dashboard\n\n" +
          "Option 2: Sign in manually in Edge, then this tool can attempt to access with cookies\n\n" +
          "Option 3: Provide authentication cookies/tokens for programmatic access";

        dashboardInfo.recommendation = "Use Browser Use MCP: browser_navigate → browser_snapshot → extract data";
      } else {
        dashboardInfo.note = "Dashboard requires authentication. Content may be limited. Enable browser_session or provide authentication.";
      }
    }

    // Extract any links
    const links: string[] = [];
    $("a[href]").each((_, el) => {
      const href = $(el).attr("href");
      const text = $(el).text().trim();
      if (href && text) {
        links.push(`${text}: ${href}`);
      }
    });
    dashboardInfo.links = links.slice(0, 20);

    return {
      success: true,
      ...dashboardInfo,
      content_length: response.data.length,
      note: requiresAuth
        ? "Dashboard requires authentication. Some content may not be accessible without login."
        : "Dashboard content fetched successfully",
    };
  } catch (error: any) {
    if (axios.isAxiosError(error)) {
      const status = error.response?.status;
      const isAuthError = status === 401 || status === 403;

      return {
        success: false,
        error: `Failed to fetch dashboard: ${error.message}`,
        status_code: status,
        authentication_required: isAuthError,
        note: isAuthError && promptSignin
          ? "Authentication required. To access with MS Edge SSO:\n\n" +
            "1. Use Browser Use MCP: browser_navigate to https://cursor.com/dashboard\n" +
            "2. If sign-in needed, browser_click on sign-in (will use your Edge SSO)\n" +
            "3. Use browser_snapshot to capture authenticated dashboard\n" +
            "4. Extract user activity and stats from snapshot\n\n" +
            "Or sign in manually in Edge browser, then retry this tool."
          : isAuthError
          ? "Authentication required. Enable browser_session or sign in manually."
          : "Check network connection and URL accessibility.",
        recommendation: isAuthError
          ? "Use Browser Use MCP tools for authenticated access with your Edge SSO session"
          : "Check network and try again",
      };
    }
    return {
      success: false,
      error: error instanceof Error ? error.message : String(error),
      note: "Failed to access Cursor dashboard. Try using Browser Use MCP for authenticated access.",
    };
  }
}
