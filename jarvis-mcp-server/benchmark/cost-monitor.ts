/**
 * Cost and Performance Monitor
 * Tracks model usage, costs, and performance metrics over time
 *
 * @author JARVIS MCP Framework
 * @version 1.0.0
 * @date 2025-12-04
 */

import * as fs from 'fs';
import * as path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// ============================================================================
// Type Definitions
// ============================================================================

export interface UsageRecord {
  timestamp: string;
  model: string;
  category: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  latency_ms: number;
  cost_usd: number;
  user?: string;
  project?: string;
}

export interface DailySummary {
  date: string;
  total_requests: number;
  total_tokens: number;
  total_cost_usd: number;
  by_model: Record<string, {
    requests: number;
    tokens: number;
    cost_usd: number;
    avg_latency_ms: number;
  }>;
  by_category: Record<string, {
    requests: number;
    tokens: number;
    cost_usd: number;
  }>;
}

export interface CostAlert {
  type: 'daily_limit' | 'weekly_limit' | 'spike' | 'anomaly';
  message: string;
  threshold: number;
  actual: number;
  timestamp: string;
}

export interface MonitorConfig {
  daily_cost_limit_usd: number;
  weekly_cost_limit_usd: number;
  spike_threshold_percent: number;
  data_retention_days: number;
}

// ============================================================================
// Model Pricing
// ============================================================================

const MODEL_PRICING: Record<string, { input: number; output: number }> = {
  'claude-3-opus': { input: 0.015, output: 0.075 },
  'claude-3-5-sonnet': { input: 0.003, output: 0.015 },
  'claude-3-sonnet': { input: 0.003, output: 0.015 },
  'claude-3-haiku': { input: 0.00025, output: 0.00125 },
  'gpt-4o': { input: 0.005, output: 0.015 },
  'gpt-4o-mini': { input: 0.00015, output: 0.0006 },
  'gpt-4-turbo': { input: 0.01, output: 0.03 },
  'gpt-3.5-turbo': { input: 0.0005, output: 0.0015 },
};

// ============================================================================
// Cost Monitor Class
// ============================================================================

export class CostMonitor {
  private dataDir: string;
  private config: MonitorConfig;
  private usageRecords: UsageRecord[] = [];

  constructor(config?: Partial<MonitorConfig>) {
    // Store data in Shared-Outputs/monitoring
    const baseDir = __dirname.includes('/dist/')
      ? __dirname.replace('/dist/benchmark', '')
      : path.dirname(__dirname);
    this.dataDir = path.join(baseDir, '..', 'Shared-Outputs', 'monitoring');

    this.config = {
      daily_cost_limit_usd: config?.daily_cost_limit_usd ?? 50,
      weekly_cost_limit_usd: config?.weekly_cost_limit_usd ?? 200,
      spike_threshold_percent: config?.spike_threshold_percent ?? 200,
      data_retention_days: config?.data_retention_days ?? 90,
    };

    this.ensureDataDir();
    this.loadRecentRecords();
  }

  private ensureDataDir(): void {
    if (!fs.existsSync(this.dataDir)) {
      fs.mkdirSync(this.dataDir, { recursive: true });
    }
  }

  private loadRecentRecords(): void {
    const usageFile = path.join(this.dataDir, 'usage-records.json');
    if (fs.existsSync(usageFile)) {
      try {
        const data = fs.readFileSync(usageFile, 'utf8');
        this.usageRecords = JSON.parse(data);
      } catch {
        this.usageRecords = [];
      }
    }
  }

  private saveRecords(): void {
    const usageFile = path.join(this.dataDir, 'usage-records.json');
    fs.writeFileSync(usageFile, JSON.stringify(this.usageRecords, null, 2));
  }

  /**
   * Calculate cost for a model call
   */
  calculateCost(model: string, promptTokens: number, completionTokens: number): number {
    const pricing = MODEL_PRICING[model];
    if (!pricing) {
      return 0;
    }
    return (promptTokens / 1000) * pricing.input + (completionTokens / 1000) * pricing.output;
  }

  /**
   * Record a model usage event
   */
  recordUsage(
    model: string,
    category: string,
    promptTokens: number,
    completionTokens: number,
    latencyMs: number,
    user?: string,
    project?: string
  ): UsageRecord {
    const cost = this.calculateCost(model, promptTokens, completionTokens);

    const record: UsageRecord = {
      timestamp: new Date().toISOString(),
      model,
      category,
      prompt_tokens: promptTokens,
      completion_tokens: completionTokens,
      total_tokens: promptTokens + completionTokens,
      latency_ms: latencyMs,
      cost_usd: cost,
      user,
      project,
    };

    this.usageRecords.push(record);
    this.saveRecords();

    // Check for alerts
    this.checkAlerts();

    return record;
  }

  /**
   * Get daily summary for a specific date
   */
  getDailySummary(date?: string): DailySummary {
    const targetDate = date || new Date().toISOString().split('T')[0];

    const dayRecords = this.usageRecords.filter(r =>
      r.timestamp.startsWith(targetDate)
    );

    const byModel: DailySummary['by_model'] = {};
    const byCategory: DailySummary['by_category'] = {};

    for (const record of dayRecords) {
      // By model
      if (!byModel[record.model]) {
        byModel[record.model] = { requests: 0, tokens: 0, cost_usd: 0, avg_latency_ms: 0 };
      }
      byModel[record.model].requests++;
      byModel[record.model].tokens += record.total_tokens;
      byModel[record.model].cost_usd += record.cost_usd;
      byModel[record.model].avg_latency_ms =
        (byModel[record.model].avg_latency_ms * (byModel[record.model].requests - 1) + record.latency_ms) /
        byModel[record.model].requests;

      // By category
      if (!byCategory[record.category]) {
        byCategory[record.category] = { requests: 0, tokens: 0, cost_usd: 0 };
      }
      byCategory[record.category].requests++;
      byCategory[record.category].tokens += record.total_tokens;
      byCategory[record.category].cost_usd += record.cost_usd;
    }

    return {
      date: targetDate,
      total_requests: dayRecords.length,
      total_tokens: dayRecords.reduce((sum, r) => sum + r.total_tokens, 0),
      total_cost_usd: dayRecords.reduce((sum, r) => sum + r.cost_usd, 0),
      by_model: byModel,
      by_category: byCategory,
    };
  }

  /**
   * Get weekly summary
   */
  getWeeklySummary(): DailySummary[] {
    const summaries: DailySummary[] = [];
    const today = new Date();

    for (let i = 0; i < 7; i++) {
      const date = new Date(today);
      date.setDate(date.getDate() - i);
      const dateStr = date.toISOString().split('T')[0];
      summaries.push(this.getDailySummary(dateStr));
    }

    return summaries.reverse();
  }

  /**
   * Check for cost alerts
   */
  checkAlerts(): CostAlert[] {
    const alerts: CostAlert[] = [];
    const today = this.getDailySummary();
    const weekly = this.getWeeklySummary();
    const weeklyTotal = weekly.reduce((sum, d) => sum + d.total_cost_usd, 0);

    // Daily limit check
    if (today.total_cost_usd > this.config.daily_cost_limit_usd) {
      alerts.push({
        type: 'daily_limit',
        message: `Daily cost limit exceeded: $${today.total_cost_usd.toFixed(2)} > $${this.config.daily_cost_limit_usd}`,
        threshold: this.config.daily_cost_limit_usd,
        actual: today.total_cost_usd,
        timestamp: new Date().toISOString(),
      });
    }

    // Weekly limit check
    if (weeklyTotal > this.config.weekly_cost_limit_usd) {
      alerts.push({
        type: 'weekly_limit',
        message: `Weekly cost limit exceeded: $${weeklyTotal.toFixed(2)} > $${this.config.weekly_cost_limit_usd}`,
        threshold: this.config.weekly_cost_limit_usd,
        actual: weeklyTotal,
        timestamp: new Date().toISOString(),
      });
    }

    // Spike detection (compare to yesterday)
    if (weekly.length >= 2) {
      const yesterday = weekly[weekly.length - 2];
      if (yesterday.total_cost_usd > 0) {
        const changePercent = ((today.total_cost_usd - yesterday.total_cost_usd) / yesterday.total_cost_usd) * 100;
        if (changePercent > this.config.spike_threshold_percent) {
          alerts.push({
            type: 'spike',
            message: `Cost spike detected: ${changePercent.toFixed(0)}% increase from yesterday`,
            threshold: this.config.spike_threshold_percent,
            actual: changePercent,
            timestamp: new Date().toISOString(),
          });
        }
      }
    }

    // Save alerts
    if (alerts.length > 0) {
      const alertsFile = path.join(this.dataDir, 'alerts.json');
      let existingAlerts: CostAlert[] = [];
      if (fs.existsSync(alertsFile)) {
        try {
          existingAlerts = JSON.parse(fs.readFileSync(alertsFile, 'utf8'));
        } catch {}
      }
      existingAlerts.push(...alerts);
      fs.writeFileSync(alertsFile, JSON.stringify(existingAlerts, null, 2));
    }

    return alerts;
  }

  /**
   * Generate a cost report in Markdown format
   */
  generateReport(): string {
    const today = this.getDailySummary();
    const weekly = this.getWeeklySummary();
    const weeklyTotal = weekly.reduce((sum, d) => sum + d.total_cost_usd, 0);

    let report = `# Model Usage & Cost Report\n\n`;
    report += `**Generated:** ${new Date().toISOString()}\n\n`;

    report += `## Today's Summary (${today.date})\n\n`;
    report += `- **Total Requests:** ${today.total_requests}\n`;
    report += `- **Total Tokens:** ${today.total_tokens.toLocaleString()}\n`;
    report += `- **Total Cost:** $${today.total_cost_usd.toFixed(4)}\n\n`;

    report += `### By Model\n\n`;
    report += `| Model | Requests | Tokens | Cost | Avg Latency |\n`;
    report += `|-------|----------|--------|------|-------------|\n`;
    for (const [model, stats] of Object.entries(today.by_model)) {
      report += `| ${model} | ${stats.requests} | ${stats.tokens.toLocaleString()} | $${stats.cost_usd.toFixed(4)} | ${stats.avg_latency_ms.toFixed(0)}ms |\n`;
    }

    report += `\n### By Category\n\n`;
    report += `| Category | Requests | Tokens | Cost |\n`;
    report += `|----------|----------|--------|------|\n`;
    for (const [category, stats] of Object.entries(today.by_category)) {
      report += `| ${category} | ${stats.requests} | ${stats.tokens.toLocaleString()} | $${stats.cost_usd.toFixed(4)} |\n`;
    }

    report += `\n## Weekly Summary\n\n`;
    report += `- **Total Cost (7 days):** $${weeklyTotal.toFixed(4)}\n`;
    report += `- **Daily Limit:** $${this.config.daily_cost_limit_usd}\n`;
    report += `- **Weekly Limit:** $${this.config.weekly_cost_limit_usd}\n\n`;

    report += `| Date | Requests | Tokens | Cost |\n`;
    report += `|------|----------|--------|------|\n`;
    for (const day of weekly) {
      report += `| ${day.date} | ${day.total_requests} | ${day.total_tokens.toLocaleString()} | $${day.total_cost_usd.toFixed(4)} |\n`;
    }

    report += `\n## Alerts\n\n`;
    const alerts = this.checkAlerts();
    if (alerts.length === 0) {
      report += `✅ No active alerts\n`;
    } else {
      for (const alert of alerts) {
        report += `⚠️ **${alert.type}:** ${alert.message}\n`;
      }
    }

    return report;
  }

  /**
   * Export report to file
   */
  exportReport(outputPath?: string): string {
    const report = this.generateReport();
    const filePath = outputPath || path.join(this.dataDir, 'cost-report.md');
    fs.writeFileSync(filePath, report);
    return filePath;
  }

  /**
   * Clean up old records based on retention policy
   */
  cleanupOldRecords(): number {
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - this.config.data_retention_days);
    const cutoffStr = cutoffDate.toISOString();

    const originalCount = this.usageRecords.length;
    this.usageRecords = this.usageRecords.filter(r => r.timestamp >= cutoffStr);
    this.saveRecords();

    return originalCount - this.usageRecords.length;
  }
}

// ============================================================================
// CLI Entry Point
// ============================================================================

async function main() {
  const monitor = new CostMonitor();

  console.log('JARVIS Cost Monitor');
  console.log('='.repeat(50));

  const report = monitor.generateReport();
  console.log(report);

  const reportPath = monitor.exportReport();
  console.log(`\nReport exported to: ${reportPath}`);
}

// Run if executed directly
const isMainModule = import.meta.url === `file://${process.argv[1]}`;
if (isMainModule) {
  main().catch(console.error);
}
