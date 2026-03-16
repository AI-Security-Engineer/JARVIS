/**
 * Tool Search Analytics
 * Collects and analyzes tool search usage patterns
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), FFIEC
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as utils from "../utils.js";
import { ToolSearchLogger, getToolSearchLogger } from "./tool-search-logger.js";

export interface ToolSearchMetrics {
  timestamp: string;
  query: string;
  model: string;
  tools_discovered: string[];
  tools_count: number;
  response_time_ms: number;
  success: boolean;
  correlation_id: string;
}

export interface AnalyticsSummary {
  total_queries: number;
  successful_queries: number;
  failed_queries: number;
  success_rate: number;
  average_response_time_ms: number;
  average_tools_discovered: number;
  model_distribution: Record<string, number>;
  top_queries: Array<{ query: string; count: number }>;
  top_tools_discovered: Array<{ tool: string; count: number }>;
  period_start: string;
  period_end: string;
}

export class ToolSearchAnalytics {
  private logger: ToolSearchLogger;
  private metricsFile: string;
  private metrics: ToolSearchMetrics[] = [];

  constructor() {
    this.logger = getToolSearchLogger("analytics");
    this.metricsFile = path.join(utils.JARVIS_ROOT, "data", "tool-search-metrics.json");
    this.loadMetrics();
  }

  private async loadMetrics(): Promise<void> {
    try {
      const content = await fs.readFile(this.metricsFile, "utf-8");
      this.metrics = JSON.parse(content);
    } catch (error) {
      // File doesn't exist yet, start with empty array
      this.metrics = [];
    }
  }

  private async saveMetrics(): Promise<void> {
    try {
      const dir = path.dirname(this.metricsFile);
      await fs.mkdir(dir, { recursive: true });
      await fs.writeFile(this.metricsFile, JSON.stringify(this.metrics, null, 2), "utf-8");
    } catch (error) {
      this.logger.error(
        "save_metrics",
        `Failed to save metrics: ${error instanceof Error ? error.message : String(error)}`,
        { metrics_file: this.metricsFile }
      );
    }
  }

  recordQuery(metrics: ToolSearchMetrics): void {
    this.metrics.push(metrics);

    // Keep only last 1000 metrics in memory
    if (this.metrics.length > 1000) {
      this.metrics = this.metrics.slice(-1000);
    }

    // Save asynchronously (fire and forget)
    this.saveMetrics().catch(err => {
      this.logger.error("record_query", `Failed to save metrics: ${err}`, {});
    });

    // Log metric
    this.logger.info(
      "tool_search_query",
      `Tool search query recorded`,
      {
        query: metrics.query.substring(0, 100), // Truncate for logging
        tools_count: metrics.tools_count,
        response_time_ms: metrics.response_time_ms,
        success: metrics.success
      }
    );
  }

  getSummary(days: number = 7): AnalyticsSummary {
    const cutoff = new Date();
    cutoff.setDate(cutoff.getDate() - days);
    const cutoffISO = cutoff.toISOString();

    const recentMetrics = this.metrics.filter(m => m.timestamp >= cutoffISO);

    const successful = recentMetrics.filter(m => m.success);
    const failed = recentMetrics.filter(m => !m.success);

    const responseTimes = recentMetrics.map(m => m.response_time_ms);
    const avgResponseTime = responseTimes.length > 0
      ? responseTimes.reduce((a, b) => a + b, 0) / responseTimes.length
      : 0;

    const toolsDiscovered = recentMetrics.map(m => m.tools_count);
    const avgToolsDiscovered = toolsDiscovered.length > 0
      ? toolsDiscovered.reduce((a, b) => a + b, 0) / toolsDiscovered.length
      : 0;

    // Model distribution
    const modelDistribution: Record<string, number> = {};
    recentMetrics.forEach(m => {
      modelDistribution[m.model] = (modelDistribution[m.model] || 0) + 1;
    });

    // Top queries
    const queryCounts: Record<string, number> = {};
    recentMetrics.forEach(m => {
      const normalizedQuery = m.query.toLowerCase().substring(0, 50);
      queryCounts[normalizedQuery] = (queryCounts[normalizedQuery] || 0) + 1;
    });
    const topQueries = Object.entries(queryCounts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10)
      .map(([query, count]) => ({ query, count }));

    // Top tools discovered
    const toolCounts: Record<string, number> = {};
    recentMetrics.forEach(m => {
      m.tools_discovered.forEach(tool => {
        toolCounts[tool] = (toolCounts[tool] || 0) + 1;
      });
    });
    const topToolsDiscovered = Object.entries(toolCounts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10)
      .map(([tool, count]) => ({ tool, count }));

    return {
      total_queries: recentMetrics.length,
      successful_queries: successful.length,
      failed_queries: failed.length,
      success_rate: recentMetrics.length > 0
        ? (successful.length / recentMetrics.length) * 100
        : 0,
      average_response_time_ms: Math.round(avgResponseTime),
      average_tools_discovered: Math.round(avgToolsDiscovered * 10) / 10,
      model_distribution: modelDistribution,
      top_queries: topQueries,
      top_tools_discovered: topToolsDiscovered,
      period_start: cutoffISO,
      period_end: new Date().toISOString()
    };
  }

  getMetrics(days: number = 7): ToolSearchMetrics[] {
    const cutoff = new Date();
    cutoff.setDate(cutoff.getDate() - days);
    const cutoffISO = cutoff.toISOString();

    return this.metrics.filter(m => m.timestamp >= cutoffISO);
  }

  clearMetrics(): void {
    this.metrics = [];
    this.saveMetrics();
    this.logger.info("clear_metrics", "Analytics metrics cleared", {});
  }
}

// Singleton instance
let analyticsInstance: ToolSearchAnalytics | null = null;

export function getToolSearchAnalytics(): ToolSearchAnalytics {
  if (!analyticsInstance) {
    analyticsInstance = new ToolSearchAnalytics();
  }
  return analyticsInstance;
}
