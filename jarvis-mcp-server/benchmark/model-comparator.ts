/**
 * Model Comparator
 * Side-by-side comparison tool for evaluating model performance
 *
 * @author JARVIS MCP Framework
 * @version 1.0.0
 * @date 2025-12-03
 */

import * as yaml from 'js-yaml';
import * as fs from 'fs';
import * as path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// ============================================================================
// Type Definitions
// ============================================================================

interface ComparisonRequest {
  prompt: string;
  models: string[];
  category: string;
  expected_elements?: string[];
  expected_answer?: string;
}

interface ComparisonResult {
  model: string;
  response: string;
  prompt_tokens: number;
  completion_tokens: number;
  latency_ms: number;
  cost_usd: number;
  accuracy_score: number;
  scoring_details: string;
}

interface ComparisonReport {
  request: ComparisonRequest;
  results: ComparisonResult[];
  winner: string;
  ranking: string[];
  analysis: string;
  timestamp: string;
}

interface ModelPricing {
  input: number;
  output: number;
}

// ============================================================================
// Model Comparator Class
// ============================================================================

export class ModelComparator {
  private pricing: Record<string, ModelPricing>;

  constructor() {
    this.pricing = this.loadPricing();
  }

  private loadPricing(): Record<string, ModelPricing> {
    // Look for test-suites.yaml - handle both source and dist directories
    const baseDir = __dirname.includes('/dist/')
      ? __dirname.replace('/dist/benchmark', '/benchmark')
      : __dirname;
    const configPath = path.join(baseDir, 'test-suites.yaml');
    try {
      const content = fs.readFileSync(configPath, 'utf8');
      const config = yaml.load(content) as { model_pricing: Record<string, ModelPricing> };
      return config.model_pricing || {};
    } catch {
      // Default pricing if config not found
      return {
        'claude-3-opus': { input: 0.015, output: 0.075 },
        'claude-3-5-sonnet': { input: 0.003, output: 0.015 },
        'claude-3-haiku': { input: 0.00025, output: 0.00125 },
        'gpt-4o': { input: 0.005, output: 0.015 },
        'gpt-4o-mini': { input: 0.00015, output: 0.0006 },
      };
    }
  }

  /**
   * Calculate cost for a model response
   */
  private calculateCost(model: string, promptTokens: number, completionTokens: number): number {
    const modelPricing = this.pricing[model];
    if (!modelPricing) return 0;
    return (promptTokens / 1000) * modelPricing.input +
           (completionTokens / 1000) * modelPricing.output;
  }

  /**
   * Score response based on expected elements
   */
  private scoreResponse(
    response: string,
    expectedElements?: string[],
    expectedAnswer?: string
  ): { score: number; details: string } {
    if (expectedAnswer) {
      const normalized = response.toLowerCase().trim();
      const expected = expectedAnswer.toLowerCase().trim();
      if (normalized.includes(expected)) {
        return { score: 5, details: 'Exact match found' };
      }
      const words = expected.split(/\s+/);
      const matched = words.filter(w => normalized.includes(w));
      const coverage = matched.length / words.length;
      return {
        score: Math.round(coverage * 4),
        details: `Partial match: ${(coverage * 100).toFixed(1)}%`
      };
    }

    if (expectedElements && expectedElements.length > 0) {
      const found = expectedElements.filter(el =>
        response.toLowerCase().includes(el.toLowerCase())
      );
      const coverage = found.length / expectedElements.length;
      return {
        score: Math.round(coverage * 5),
        details: `Found ${found.length}/${expectedElements.length} elements`,
      };
    }

    return { score: 3, details: 'No scoring criteria provided' };
  }

  /**
   * Mock model call (replace with actual API in production)
   */
  private async callModel(model: string, prompt: string): Promise<{
    content: string;
    promptTokens: number;
    completionTokens: number;
    latencyMs: number;
  }> {
    const latencyMap: Record<string, number> = {
      'claude-3-opus': 3500,
      'claude-3-5-sonnet': 1800,
      'claude-3-haiku': 600,
      'gpt-4o': 2200,
      'gpt-4o-mini': 900,
    };

    const baseLatency = latencyMap[model] || 1500;
    const latency = baseLatency + Math.random() * 500;

    // Simulate response
    await new Promise(resolve => setTimeout(resolve, 50));

    return {
      content: `[${model}] Mock response for comparison. In production, this would be the actual model output for: "${prompt.substring(0, 50)}..."`,
      promptTokens: Math.ceil(prompt.length / 4),
      completionTokens: Math.floor(Math.random() * 400) + 150,
      latencyMs: latency,
    };
  }

  /**
   * Compare multiple models on a single prompt
   */
  async compare(request: ComparisonRequest): Promise<ComparisonReport> {
    const results: ComparisonResult[] = [];

    for (const model of request.models) {
      const response = await this.callModel(model, request.prompt);
      const scoring = this.scoreResponse(
        response.content,
        request.expected_elements,
        request.expected_answer
      );
      const cost = this.calculateCost(model, response.promptTokens, response.completionTokens);

      results.push({
        model,
        response: response.content,
        prompt_tokens: response.promptTokens,
        completion_tokens: response.completionTokens,
        latency_ms: response.latencyMs,
        cost_usd: cost,
        accuracy_score: scoring.score,
        scoring_details: scoring.details,
      });
    }

    // Rank models by composite score (accuracy * 2 - normalized_latency - normalized_cost)
    const maxLatency = Math.max(...results.map(r => r.latency_ms));
    const maxCost = Math.max(...results.map(r => r.cost_usd)) || 1;

    const rankedResults = results.map(r => ({
      ...r,
      compositeScore:
        r.accuracy_score * 2 -
        (r.latency_ms / maxLatency) -
        (r.cost_usd / maxCost),
    })).sort((a, b) => b.compositeScore - a.compositeScore);

    const ranking = rankedResults.map(r => r.model);
    const winner = ranking[0];

    // Generate analysis
    const analysis = this.generateAnalysis(rankedResults, request.category);

    return {
      request,
      results,
      winner,
      ranking,
      analysis,
      timestamp: new Date().toISOString(),
    };
  }

  /**
   * Generate analysis text
   */
  private generateAnalysis(
    rankedResults: (ComparisonResult & { compositeScore: number })[],
    category: string
  ): string {
    const best = rankedResults[0];
    const worst = rankedResults[rankedResults.length - 1];

    let analysis = `## Comparison Analysis for ${category}\n\n`;
    analysis += `**Winner:** ${best.model}\n\n`;
    analysis += `### Performance Summary\n\n`;

    for (const result of rankedResults) {
      analysis += `**${result.model}**\n`;
      analysis += `- Accuracy: ${result.accuracy_score}/5 (${result.scoring_details})\n`;
      analysis += `- Latency: ${result.latency_ms.toFixed(0)}ms\n`;
      analysis += `- Cost: $${result.cost_usd.toFixed(6)}\n`;
      analysis += `- Composite Score: ${result.compositeScore.toFixed(3)}\n\n`;
    }

    analysis += `### Key Insights\n\n`;
    analysis += `- Best accuracy: ${best.model} (${best.accuracy_score}/5)\n`;
    analysis += `- Fastest response: ${rankedResults.sort((a, b) => a.latency_ms - b.latency_ms)[0].model}\n`;
    analysis += `- Most cost-effective: ${rankedResults.sort((a, b) => a.cost_usd - b.cost_usd)[0].model}\n`;

    if (best.accuracy_score === worst.accuracy_score) {
      analysis += `- All models achieved similar accuracy; consider cost/latency for selection.\n`;
    }

    return analysis;
  }

  /**
   * Quick comparison for common scenarios
   */
  async quickCompare(
    prompt: string,
    category: string = 'general'
  ): Promise<ComparisonReport> {
    const defaultModels = ['claude-3-5-sonnet', 'gpt-4o', 'gpt-4o-mini'];
    return this.compare({
      prompt,
      models: defaultModels,
      category,
    });
  }

  /**
   * Generate comparison table in Markdown
   */
  formatAsMarkdown(report: ComparisonReport): string {
    let md = `# Model Comparison Report\n\n`;
    md += `**Category:** ${report.request.category}\n`;
    md += `**Timestamp:** ${report.timestamp}\n`;
    md += `**Winner:** ${report.winner}\n\n`;

    md += `## Prompt\n\n`;
    md += `\`\`\`\n${report.request.prompt.substring(0, 500)}...\n\`\`\`\n\n`;

    md += `## Results\n\n`;
    md += `| Model | Accuracy | Latency | Tokens | Cost | Rank |\n`;
    md += `|-------|----------|---------|--------|------|------|\n`;

    report.ranking.forEach((model, index) => {
      const result = report.results.find(r => r.model === model)!;
      md += `| ${model} | ${result.accuracy_score}/5 | ${result.latency_ms.toFixed(0)}ms | ${result.prompt_tokens + result.completion_tokens} | $${result.cost_usd.toFixed(6)} | #${index + 1} |\n`;
    });

    md += `\n${report.analysis}`;

    return md;
  }
}

// ============================================================================
// Threshold Validator
// ============================================================================

export interface ThresholdConfig {
  category: string;
  min_accuracy: number;
  max_latency_ms: number;
  max_tokens: number;
  max_cost_usd: number;
}

export class ThresholdValidator {
  private thresholds: Map<string, ThresholdConfig>;

  constructor() {
    this.thresholds = new Map();
    this.loadDefaultThresholds();
  }

  private loadDefaultThresholds(): void {
    const defaults: ThresholdConfig[] = [
      { category: 'complex_reasoning', min_accuracy: 4.0, max_latency_ms: 30000, max_tokens: 4000, max_cost_usd: 0.50 },
      { category: 'code_generation', min_accuracy: 4.0, max_latency_ms: 20000, max_tokens: 2000, max_cost_usd: 0.25 },
      { category: 'research_retrieval', min_accuracy: 3.5, max_latency_ms: 15000, max_tokens: 1500, max_cost_usd: 0.15 },
      { category: 'quick_tasks', min_accuracy: 4.0, max_latency_ms: 5000, max_tokens: 500, max_cost_usd: 0.05 },
      { category: 'creative_writing', min_accuracy: 3.5, max_latency_ms: 25000, max_tokens: 2000, max_cost_usd: 0.30 },
    ];

    for (const threshold of defaults) {
      this.thresholds.set(threshold.category, threshold);
    }
  }

  /**
   * Validate a result against category thresholds
   */
  validate(
    category: string,
    accuracy: number,
    latencyMs: number,
    tokens: number,
    costUsd: number
  ): { passed: boolean; failures: string[] } {
    const threshold = this.thresholds.get(category);
    if (!threshold) {
      return { passed: true, failures: ['Unknown category - no thresholds defined'] };
    }

    const failures: string[] = [];

    if (accuracy < threshold.min_accuracy) {
      failures.push(`Accuracy ${accuracy} < min ${threshold.min_accuracy}`);
    }
    if (latencyMs > threshold.max_latency_ms) {
      failures.push(`Latency ${latencyMs}ms > max ${threshold.max_latency_ms}ms`);
    }
    if (tokens > threshold.max_tokens) {
      failures.push(`Tokens ${tokens} > max ${threshold.max_tokens}`);
    }
    if (costUsd > threshold.max_cost_usd) {
      failures.push(`Cost $${costUsd.toFixed(4)} > max $${threshold.max_cost_usd}`);
    }

    return { passed: failures.length === 0, failures };
  }

  /**
   * Get threshold for a category
   */
  getThreshold(category: string): ThresholdConfig | undefined {
    return this.thresholds.get(category);
  }

  /**
   * Update threshold for a category
   */
  setThreshold(config: ThresholdConfig): void {
    this.thresholds.set(config.category, config);
  }

  /**
   * Export thresholds to YAML
   */
  exportToYaml(): string {
    const obj: Record<string, ThresholdConfig> = {};
    this.thresholds.forEach((value, key) => {
      obj[key] = value;
    });
    return yaml.dump(obj);
  }
}

// Exports only - CLI functionality moved to run-benchmark.ts
