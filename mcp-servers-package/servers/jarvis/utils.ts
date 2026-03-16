/**
 * JARVIS MCP Server Utilities
 * Cross-platform helper functions
 */

import { exec } from "child_process";
import { promisify } from "util";
import * as fs from "fs/promises";
import * as path from "path";
import { platform } from "os";
import { fileURLToPath } from "url";

const execAsync = promisify(exec);

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(__dirname, "..");
export const CACHE_DIR = path.join(JARVIS_ROOT, "jarvis-mcp-server", ".cache");
export const MODELS_CACHE_FILE = path.join(CACHE_DIR, "available-models.json");

/**
 * Get platform-specific Python command
 */
export function getPythonCommand(): string {
  const osPlatform = platform();
  if (osPlatform === "win32") {
    return "python";
  }
  return "python3";
}

/**
 * Get platform-specific path separator
 */
export function getPathSeparator(): string {
  return platform() === "win32" ? "\\" : "/";
}

/**
 * Check if running on Windows
 */
export function isWindows(): boolean {
  return platform() === "win32";
}

/**
 * Check if running on Mac
 */
export function isMac(): boolean {
  return platform() === "darwin";
}

/**
 * Check if running on Linux
 */
export function isLinux(): boolean {
  return platform() === "linux";
}

/**
 * Execute Python script with cross-platform support
 */
export async function execPythonScript(
  scriptPath: string,
  args: string[] = [],
  input?: string
): Promise<{ stdout: string; stderr: string }> {
  const pythonCmd = getPythonCommand();
  const fullPath = path.isAbsolute(scriptPath) ? scriptPath : path.join(JARVIS_ROOT, scriptPath);
  const command = `"${pythonCmd}" "${fullPath}" ${args.join(" ")}`;

  try {
    const result = await execAsync(command, {
      maxBuffer: 10 * 1024 * 1024, // 10MB buffer
    });
    return { stdout: result.stdout, stderr: result.stderr };
  } catch (error: any) {
    // Try Node.js fallback for Windows/Mac if Python fails
    if (isWindows() || isMac()) {
      return await execNodeScript(scriptPath, args, input);
    }
    throw error;
  }
}

/**
 * Execute Node.js script (fallback for Windows/Mac)
 */
export async function execNodeScript(
  scriptPath: string,
  args: string[] = [],
  input?: string
): Promise<{ stdout: string; stderr: string }> {
  const fullPath = path.isAbsolute(scriptPath) ? scriptPath : path.join(JARVIS_ROOT, scriptPath);
  const command = `node "${fullPath}" ${args.join(" ")}`;

  try {
    const result = await execAsync(command, {
      maxBuffer: 10 * 1024 * 1024,
    });
    return { stdout: result.stdout, stderr: result.stderr };
  } catch (error) {
    throw new Error(`Failed to execute script: ${error instanceof Error ? error.message : String(error)}`);
  }
}

/**
 * Ensure cache directory exists
 */
export async function ensureCacheDir(): Promise<void> {
  try {
    await fs.mkdir(CACHE_DIR, { recursive: true });
  } catch (error) {
    // Ignore if already exists
  }
}

/**
 * Load cached models list
 */
export async function loadCachedModels(): Promise<string[] | null> {
  try {
    await ensureCacheDir();
    const content = await fs.readFile(MODELS_CACHE_FILE, "utf-8");
    const data = JSON.parse(content);
    // Check if cache is less than 24 hours old
    const cacheAge = Date.now() - (data.timestamp || 0);
    if (cacheAge < 24 * 60 * 60 * 1000) {
      return data.models || null;
    }
    return null;
  } catch (error) {
    return null;
  }
}

/**
 * Save models list to cache
 */
export async function saveCachedModels(models: string[]): Promise<void> {
  try {
    await ensureCacheDir();
    const data = {
      timestamp: Date.now(),
      models,
    };
    await fs.writeFile(MODELS_CACHE_FILE, JSON.stringify(data, null, 2), "utf-8");
  } catch (error) {
    // Ignore cache write errors
  }
}

/**
 * Get Cursor MCP config path (cross-platform)
 */
export function getCursorMCPConfigPath(): string {
  const homeDir = process.env.HOME || process.env.USERPROFILE || process.env.HOMEPATH || "~";
  if (isWindows()) {
    return path.join(homeDir, ".cursor", "mcp.json");
  }
  return path.join(homeDir, ".cursor", "mcp.json");
}

/**
 * Read Cursor MCP configuration
 */
export async function readCursorMCPConfig(): Promise<any> {
  try {
    const configPath = getCursorMCPConfigPath();
    const content = await fs.readFile(configPath, "utf-8");
    return JSON.parse(content);
  } catch (error) {
    return { mcpServers: {} };
  }
}

/**
 * Write Cursor MCP configuration
 */
export async function writeCursorMCPConfig(config: any): Promise<void> {
  const configPath = getCursorMCPConfigPath();
  const dir = path.dirname(configPath);
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(configPath, JSON.stringify(config, null, 2), "utf-8");
}

/**
 * Get GRC compliance frameworks based on project type
 */
export function getComplianceFrameworks(projectType: string): string[] {
  const primary = ["NIST CSF 2.0", "FFIEC", "PMP", "PRINCE2"];
  const fintech = [
    "ECOA",
    "FHA",
    "FCRA",
    "Banking Regulators' Model Risk Management (OCC 2011-12, SR 11-7, FDIC)",
    "State AI Accountability Laws (CA AB 2013, NY RAISE Act, CO SB 205)",
    "Bank Secrecy Act (AML/KYC)",
    "GLBA",
    "FTC Safeguards Rule",
    "NY SHIELD Act",
    "CAN-SPAM Act",
    "CalFIPA",
  ];
  const conditional = ["HIPAA", "PCI-DSS", "SOX", "GDPR", "CCPA/CPRA"];

  if (projectType === "fintech" || projectType === "ai-product") {
    return [...primary, ...fintech];
  }
  return primary;
}

/**
 * Select model for task type
 */
export function selectModelForTask(taskType: string, excludeModel?: string): string {
  const modelMap: Record<string, string[]> = {
    "complex-reasoning": ["Claude Opus", "o1", "GPT-4o", "Claude Sonnet 4.5"],
    "executive-communication": ["GPT-4o", "Claude Opus", "Claude Sonnet 4.5"],
    "data-processing": ["Gemini 2.0 Flash", "GPT-4o", "Claude Sonnet 4.5"],
    "technical-work": ["Claude Sonnet 4.5", "GPT-4o", "Gemini 2.0 Flash"],
    "problem-solving": ["o1", "Claude Opus", "GPT-4o"],
    "documentation": ["Claude Opus", "GPT-4o", "Claude Sonnet 4.5"],
    "qa-validation": ["GPT-4o", "Claude Opus", "Gemini 2.0 Flash"],
  };

  const models = modelMap[taskType] || ["Claude Sonnet 4.5", "GPT-4o", "Gemini 2.0 Flash"];
  return models.find((m) => m !== excludeModel) || models[0];
}

/**
 * Get QA model (must differ from agent model)
 */
export function getQAModel(agentModel: string): string {
  const modelAlternatives: Record<string, string[]> = {
    "Claude Sonnet 4.5": ["GPT-4o", "Gemini 2.0 Flash", "o1", "Claude Opus"],
    "GPT-4o": ["Claude Sonnet 4.5", "Gemini 2.0 Flash", "o1", "Claude Opus"],
    "Gemini 2.0 Flash": ["Claude Sonnet 4.5", "GPT-4o", "o1", "Claude Opus"],
    "o1": ["Claude Sonnet 4.5", "GPT-4o", "Gemini 2.0 Flash", "Claude Opus"],
    "Claude Opus": ["GPT-4o", "Claude Sonnet 4.5", "Gemini 2.0 Flash", "o1"],
  };

  const alternatives = modelAlternatives[agentModel] || ["GPT-4o", "Claude Sonnet 4.5"];
  return alternatives[0];
}
