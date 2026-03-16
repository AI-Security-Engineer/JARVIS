/**
 * Model Router for JARVIS MCP Server
 * Routes tasks to appropriate AI models based on task type and configuration.
 * Reads from model_preferences.yaml following Anthropic guidance.
 */

import * as fs from "fs/promises";
import * as path from "path";
import yaml from "js-yaml";
import { JARVIS_ROOT } from "./utils.js";

export interface ModelConfig {
  version: string;
  last_updated: string;
  default_model: string;
  task_categories: {
    [key: string]: {
      description: string;
      preferred_models: string[];
      fallback: string;
      cost_sensitivity: "low" | "medium" | "high";
    };
  };
  overrides?: {
    [key: string]: string;
  };
}

export class ModelRouter {
  private config: ModelConfig;
  private configPath: string;

  constructor(configPath?: string) {
    this.configPath = configPath || path.join(JARVIS_ROOT, "jarvis-mcp-server", "model_preferences.yaml");
    this.config = this._loadDefaultConfig();
    this._loadConfig().catch((err) => {
      console.error(`[ModelRouter] Failed to load config: ${err}`);
    });
  }

  private _loadDefaultConfig(): ModelConfig {
    return {
      version: "1.0",
      last_updated: new Date().toISOString().split("T")[0],
      default_model: "claude-3-5-sonnet",
      task_categories: {
        complex_reasoning: {
          description: "High-level planning, architectural design, and synthesis of large contexts",
          preferred_models: ["claude-3-opus", "gpt-4o"],
          fallback: "claude-3-5-sonnet",
          cost_sensitivity: "low",
        },
        code_generation: {
          description: "Writing, refactoring, and reviewing code",
          preferred_models: ["claude-3-5-sonnet", "gpt-4o"],
          fallback: "gpt-4o-mini",
          cost_sensitivity: "medium",
        },
        quick_tasks: {
          description: "Simple lookups, formatting, and status checks",
          preferred_models: ["gpt-4o-mini", "claude-3-haiku"],
          fallback: "gpt-3.5-turbo",
          cost_sensitivity: "high",
        },
        creative_writing: {
          description: "Drafting emails, blog posts, and marketing copy",
          preferred_models: ["claude-3-opus", "gpt-4o"],
          fallback: "claude-3-5-sonnet",
          cost_sensitivity: "medium",
        },
      },
    };
  }

  private async _loadConfig(): Promise<void> {
    try {
      const content = await fs.readFile(this.configPath, "utf-8");
      const loaded = (yaml as any).load(content) as ModelConfig;
      if (loaded) {
        this.config = loaded;
      }
    } catch (error: any) {
      if (error.code !== "ENOENT") {
        console.error(`[ModelRouter] Error loading config from ${this.configPath}: ${error.message}`);
      }
      // Use default config if file doesn't exist
    }
  }

  /**
   * Determines the best model for a given task.
   *
   * Priority:
   * 1. Project-specific override
   * 2. User-specific override
   * 3. Task category preferred model
   * 4. Task category fallback
   * 5. Global default model
   */
  getModelForTask(
    taskType: string,
    userId?: string,
    projectId?: string
  ): string {
    // Reload config to ensure we have latest
    this._loadConfig().catch(() => {});

    // 1. Check Project Overrides
    if (projectId && this.config.overrides) {
      if (projectId in this.config.overrides) {
        return this.config.overrides[projectId];
      }
    }

    // 2. Check User Overrides
    if (userId && this.config.overrides) {
      const userKey = `user_${userId}`;
      if (userKey in this.config.overrides) {
        return this.config.overrides[userKey];
      }
    }

    // 3. Check Task Category
    if (taskType in this.config.task_categories) {
      const category = this.config.task_categories[taskType];
      const preferred = category.preferred_models;

      // Return the first preferred model
      // (Future: Implement load balancing or availability checks here)
      if (preferred && preferred.length > 0) {
        return preferred[0];
      }

      // 4. Fallback for category
      return category.fallback || this.config.default_model;
    }

    // 5. Global Default
    return this.config.default_model;
  }

  /**
   * Returns a list of supported task categories.
   */
  listSupportedTasks(): string[] {
    return Object.keys(this.config.task_categories);
  }

  /**
   * Get configuration for a specific task category.
   */
  getCategoryConfig(taskType: string): ModelConfig["task_categories"][string] | undefined {
    return this.config.task_categories[taskType];
  }

  /**
   * Get the full configuration.
   */
  getConfig(): ModelConfig {
    return this.config;
  }
}

// Export singleton instance
let routerInstance: ModelRouter | null = null;

export function getModelRouter(): ModelRouter {
  if (!routerInstance) {
    routerInstance = new ModelRouter();
  }
  return routerInstance;
}
