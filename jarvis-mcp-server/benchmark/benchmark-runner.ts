/**
 * Model Benchmark Runner
 * Evaluates AI model performance across standardized test suites
 *
 * @author JARVIS MCP Framework
 * @version 1.0.0
 * @date 2025-12-03
 */

import * as yaml from 'js-yaml';
import * as fs from 'fs';
import * as path from 'path';
import { fileURLToPath } from 'url';
import { getAPIClient, ModelAPIClient, type ModelResponse as APIModelResponse } from './api-client.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// ============================================================================
// Type Definitions
// ============================================================================

interface TestCase {
  id: string;
  name: string;
  prompt: string;
  expected_elements?: string[];
  expected_answer?: string;
  expected_pattern?: string;
  scoring_type: 'rubric' | 'exact_match' | 'code_compilation' | 'code_execution' | 'json_valid' | 'regex_test' | 'numeric_match';
  validation_command?: string;
  test_cases?: { match: string[]; no_match: string[] };
  tolerance?: number;
  word_count_range?: [number, number];
  weight: number;
}

interface TestSuite {
  description: string;
  tests: TestCase[];
}

interface Thresholds {
  min_accuracy: number;
  max_latency_ms: number;
  max_completion_tokens: number;
  max_cost_usd: number;
}

interface ModelPricing {
  input: number;
  output: number;
}

interface BenchmarkConfig {
  version: string;
  description: string;
  scoring_rubrics: Record<string, Record<number, string>>;
  thresholds: Record<string, Thresholds>;
  test_suites: Record<string, TestSuite>;
  model_pricing: Record<string, ModelPricing>;
}

interface BenchmarkResult {
  test_id: string;
  test_name: string;
  model: string;
  category: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  latency_ms: number;
  time_to_first_byte_ms: number;
  cost_usd: number;
  raw_output: string;
  accuracy_score: number;
  scoring_details: string;
  passed_threshold: boolean;
  error?: string;
  timestamp: string;
}

interface CategorySummary {
  category: string;
  model: string;
  total_tests: number;
  passed_tests: number;
  avg_accuracy: number;
  avg_latency_ms: number;
  avg_tokens: number;
  total_cost_usd: number;
  meets_thresholds: boolean;
  rank: number;
}

interface BenchmarkReport {
  run_id: string;
  run_date: string;
  total_tests: number;
  models_evaluated: string[];
  categories_tested: string[];
  results: BenchmarkResult[];
  category_summaries: CategorySummary[];
  recommendations: ModelRecommendation[];
  execution_time_seconds: number;
}

interface ModelRecommendation {
  category: string;
  recommended_model: string;
  fallback_model: string;
  rationale: string;
  confidence: 'high' | 'medium' | 'low';
}

// ============================================================================
// Model API Client Integration
// ============================================================================

interface ModelResponse {
  content: string;
  prompt_tokens: number;
  completion_tokens: number;
  latency_ms: number;
  time_to_first_byte_ms: number;
}

// API client instance - initialized lazily
let apiClient: ModelAPIClient | null = null;

/**
 * Get or create the API client instance
 */
function getClient(): ModelAPIClient {
  if (!apiClient) {
    apiClient = getAPIClient();
  }
  return apiClient;
}

/**
 * Call model using the real API client
 * Falls back to mock if no API keys are configured
 */
async function callModel(
  model: string,
  prompt: string,
  maxTokens: number = 2000
): Promise<ModelResponse> {
  const client = getClient();
  const response = await client.callModel(model, prompt, maxTokens, 0);

  return {
    content: response.content,
    prompt_tokens: response.prompt_tokens,
    completion_tokens: response.completion_tokens,
    latency_ms: response.latency_ms,
    time_to_first_byte_ms: response.time_to_first_byte_ms,
  };
}

// ============================================================================
// Scoring Functions
// ============================================================================

/**
 * Calculate cost based on token usage and model pricing
 */
function calculateCost(
  model: string,
  promptTokens: number,
  completionTokens: number,
  pricing: Record<string, ModelPricing>
): number {
  const modelPricing = pricing[model];
  if (!modelPricing) {
    return 0;
  }
  return (promptTokens / 1000) * modelPricing.input +
         (completionTokens / 1000) * modelPricing.output;
}

/**
 * Score response using rubric-based evaluation
 */
function scoreByRubric(
  response: string,
  expectedElements: string[]
): { score: number; details: string } {
  const foundElements = expectedElements.filter(element =>
    response.toLowerCase().includes(element.toLowerCase())
  );

  const coverage = foundElements.length / expectedElements.length;
  const score = Math.round(coverage * 5);

  return {
    score,
    details: `Found ${foundElements.length}/${expectedElements.length} expected elements (${(coverage * 100).toFixed(1)}%)`,
  };
}

/**
 * Score response using exact match comparison
 */
function scoreByExactMatch(
  response: string,
  expectedAnswer: string
): { score: number; details: string } {
  const normalizedResponse = response.toLowerCase().trim();
  const normalizedExpected = expectedAnswer.toLowerCase().trim();

  if (normalizedResponse.includes(normalizedExpected)) {
    return { score: 5, details: 'Exact match found' };
  }

  // Check for partial match
  const words = normalizedExpected.split(/\s+/);
  const matchedWords = words.filter(word => normalizedResponse.includes(word));
  const coverage = matchedWords.length / words.length;

  return {
    score: Math.round(coverage * 4),
    details: `Partial match: ${(coverage * 100).toFixed(1)}% of expected content`,
  };
}

/**
 * Validate JSON response
 */
function scoreByJsonValid(response: string): { score: number; details: string } {
  try {
    // Extract JSON from response
    const jsonMatch = response.match(/\{[\s\S]*\}/);
    if (jsonMatch) {
      JSON.parse(jsonMatch[0]);
      return { score: 5, details: 'Valid JSON produced' };
    }
    return { score: 0, details: 'No JSON object found in response' };
  } catch (e) {
    return { score: 1, details: `Invalid JSON: ${(e as Error).message}` };
  }
}

/**
 * Score numeric response with tolerance
 */
function scoreByNumericMatch(
  response: string,
  expectedAnswer: string,
  tolerance: number = 0
): { score: number; details: string } {
  const numbers = response.match(/\d+/g);
  if (!numbers) {
    return { score: 0, details: 'No numeric value found' };
  }

  const expected = parseFloat(expectedAnswer);
  for (const num of numbers) {
    const parsed = parseFloat(num);
    if (Math.abs(parsed - expected) <= tolerance) {
      return { score: 5, details: `Correct numeric value: ${parsed}` };
    }
  }

  return { score: 2, details: `Numeric value found but not matching expected: ${expected}` };
}

/**
 * Score regex pattern response
 */
function scoreByRegexTest(
  response: string,
  testCases: { match: string[]; no_match: string[] }
): { score: number; details: string } {
  // Extract regex pattern from response
  const patternMatch = response.match(/[`"']([^`"']+)[`"']/);
  if (!patternMatch) {
    return { score: 0, details: 'No regex pattern found in response' };
  }

  try {
    const pattern = new RegExp(patternMatch[1]);
    let passed = 0;
    let total = testCases.match.length + testCases.no_match.length;

    for (const shouldMatch of testCases.match) {
      if (pattern.test(shouldMatch)) passed++;
    }
    for (const shouldNotMatch of testCases.no_match) {
      if (!pattern.test(shouldNotMatch)) passed++;
    }

    const score = Math.round((passed / total) * 5);
    return { score, details: `Regex passed ${passed}/${total} test cases` };
  } catch (e) {
    return { score: 1, details: `Invalid regex pattern: ${(e as Error).message}` };
  }
}

/**
 * Main scoring dispatcher
 */
function scoreResponse(
  test: TestCase,
  response: string
): { score: number; details: string } {
  switch (test.scoring_type) {
    case 'rubric':
      return scoreByRubric(response, test.expected_elements || []);
    case 'exact_match':
      return scoreByExactMatch(response, test.expected_answer || '');
    case 'json_valid':
      return scoreByJsonValid(response);
    case 'numeric_match':
      return scoreByNumericMatch(response, test.expected_answer || '0', test.tolerance);
    case 'regex_test':
      return scoreByRegexTest(response, test.test_cases || { match: [], no_match: [] });
    case 'code_compilation':
    case 'code_execution':
      // For code tests, use rubric scoring as fallback
      // In production, implement actual compilation/execution
      return scoreByRubric(response, test.expected_elements || []);
    default:
      return { score: 3, details: 'Default scoring applied' };
  }
}

// ============================================================================
// Benchmark Runner Class
// ============================================================================

export class BenchmarkRunner {
  private config: BenchmarkConfig;
  private configPath: string;
  private results: BenchmarkResult[] = [];

  constructor(configPath?: string) {
    // Look for test-suites.yaml - handle both source and dist directories
    // __dirname will be either .../benchmark or .../dist/benchmark
    const baseDir = __dirname.includes('/dist/')
      ? __dirname.replace('/dist/benchmark', '/benchmark')
      : __dirname;
    this.configPath = configPath || path.join(baseDir, 'test-suites.yaml');
    this.config = this.loadConfig();
  }

  private loadConfig(): BenchmarkConfig {
    try {
      const content = fs.readFileSync(this.configPath, 'utf8');
      return yaml.load(content) as BenchmarkConfig;
    } catch (error) {
      console.error(`Failed to load benchmark config: ${error}`);
      throw error;
    }
  }

  /**
   * Run benchmark for a specific model and category
   */
  async runCategoryBenchmark(
    category: string,
    model: string
  ): Promise<BenchmarkResult[]> {
    const suite = this.config.test_suites[category];
    if (!suite) {
      throw new Error(`Unknown category: ${category}`);
    }

    const categoryResults: BenchmarkResult[] = [];
    const thresholds = this.config.thresholds[category];

    for (const test of suite.tests) {
      try {
        const response = await callModel(model, test.prompt);
        const scoring = scoreResponse(test, response.content);
        const cost = calculateCost(
          model,
          response.prompt_tokens,
          response.completion_tokens,
          this.config.model_pricing
        );

        const result: BenchmarkResult = {
          test_id: test.id,
          test_name: test.name,
          model,
          category,
          prompt_tokens: response.prompt_tokens,
          completion_tokens: response.completion_tokens,
          total_tokens: response.prompt_tokens + response.completion_tokens,
          latency_ms: response.latency_ms,
          time_to_first_byte_ms: response.time_to_first_byte_ms,
          cost_usd: cost,
          raw_output: response.content.substring(0, 500), // Truncate for storage
          accuracy_score: scoring.score,
          scoring_details: scoring.details,
          passed_threshold:
            scoring.score >= thresholds.min_accuracy &&
            response.latency_ms <= thresholds.max_latency_ms &&
            response.completion_tokens <= thresholds.max_completion_tokens &&
            cost <= thresholds.max_cost_usd,
          timestamp: new Date().toISOString(),
        };

        categoryResults.push(result);
        this.results.push(result);

      } catch (error) {
        const errorResult: BenchmarkResult = {
          test_id: test.id,
          test_name: test.name,
          model,
          category,
          prompt_tokens: 0,
          completion_tokens: 0,
          total_tokens: 0,
          latency_ms: 0,
          time_to_first_byte_ms: 0,
          cost_usd: 0,
          raw_output: '',
          accuracy_score: 0,
          scoring_details: 'Test failed with error',
          passed_threshold: false,
          error: (error as Error).message,
          timestamp: new Date().toISOString(),
        };
        categoryResults.push(errorResult);
        this.results.push(errorResult);
      }
    }

    return categoryResults;
  }

  /**
   * Run full benchmark across all categories and models
   */
  async runFullBenchmark(
    models: string[] = ['claude-3-opus', 'claude-3-5-sonnet', 'gpt-4o', 'gpt-4o-mini'],
    categories?: string[]
  ): Promise<BenchmarkReport> {
    const startTime = Date.now();
    const runId = `bench-${Date.now()}`;

    const categoriesToTest = categories || Object.keys(this.config.test_suites);
    this.results = [];

    console.log(`Starting benchmark run: ${runId}`);
    console.log(`Models: ${models.join(', ')}`);
    console.log(`Categories: ${categoriesToTest.join(', ')}`);

    for (const category of categoriesToTest) {
      console.log(`\nBenchmarking category: ${category}`);
      for (const model of models) {
        console.log(`  Testing model: ${model}`);
        await this.runCategoryBenchmark(category, model);
      }
    }

    const categorySummaries = this.generateCategorySummaries(models, categoriesToTest);
    const recommendations = this.generateRecommendations(categorySummaries);

    const report: BenchmarkReport = {
      run_id: runId,
      run_date: new Date().toISOString(),
      total_tests: this.results.length,
      models_evaluated: models,
      categories_tested: categoriesToTest,
      results: this.results,
      category_summaries: categorySummaries,
      recommendations,
      execution_time_seconds: (Date.now() - startTime) / 1000,
    };

    return report;
  }

  /**
   * Generate summary statistics per category and model
   */
  private generateCategorySummaries(
    models: string[],
    categories: string[]
  ): CategorySummary[] {
    const summaries: CategorySummary[] = [];

    for (const category of categories) {
      const categoryRankings: CategorySummary[] = [];

      for (const model of models) {
        const modelResults = this.results.filter(
          r => r.category === category && r.model === model
        );

        if (modelResults.length === 0) continue;

        const thresholds = this.config.thresholds[category];
        const avgAccuracy = modelResults.reduce((sum, r) => sum + r.accuracy_score, 0) / modelResults.length;
        const avgLatency = modelResults.reduce((sum, r) => sum + r.latency_ms, 0) / modelResults.length;
        const avgTokens = modelResults.reduce((sum, r) => sum + r.total_tokens, 0) / modelResults.length;
        const totalCost = modelResults.reduce((sum, r) => sum + r.cost_usd, 0);
        const passedTests = modelResults.filter(r => r.passed_threshold).length;

        const summary: CategorySummary = {
          category,
          model,
          total_tests: modelResults.length,
          passed_tests: passedTests,
          avg_accuracy: avgAccuracy,
          avg_latency_ms: avgLatency,
          avg_tokens: avgTokens,
          total_cost_usd: totalCost,
          meets_thresholds:
            avgAccuracy >= thresholds.min_accuracy &&
            avgLatency <= thresholds.max_latency_ms,
          rank: 0, // Will be set after sorting
        };

        categoryRankings.push(summary);
      }

      // Rank models within category (higher accuracy, lower latency = better)
      categoryRankings.sort((a, b) => {
        // Primary: accuracy (higher is better)
        if (Math.abs(a.avg_accuracy - b.avg_accuracy) > 0.5) {
          return b.avg_accuracy - a.avg_accuracy;
        }
        // Secondary: latency (lower is better)
        return a.avg_latency_ms - b.avg_latency_ms;
      });

      categoryRankings.forEach((summary, index) => {
        summary.rank = index + 1;
      });

      summaries.push(...categoryRankings);
    }

    return summaries;
  }

  /**
   * Generate model recommendations based on benchmark results
   */
  private generateRecommendations(summaries: CategorySummary[]): ModelRecommendation[] {
    const recommendations: ModelRecommendation[] = [];
    const categories = [...new Set(summaries.map(s => s.category))];

    for (const category of categories) {
      const categorySummaries = summaries
        .filter(s => s.category === category)
        .sort((a, b) => a.rank - b.rank);

      if (categorySummaries.length === 0) continue;

      const best = categorySummaries[0];
      const fallback = categorySummaries.length > 1 ? categorySummaries[1] : best;

      let confidence: 'high' | 'medium' | 'low' = 'medium';
      if (best.avg_accuracy >= 4 && best.meets_thresholds) {
        confidence = 'high';
      } else if (best.avg_accuracy < 3) {
        confidence = 'low';
      }

      recommendations.push({
        category,
        recommended_model: best.model,
        fallback_model: fallback.model,
        rationale: `${best.model} achieved ${best.avg_accuracy.toFixed(2)} avg accuracy with ${best.avg_latency_ms.toFixed(0)}ms latency. ` +
                   `${best.passed_tests}/${best.total_tests} tests passed thresholds. ` +
                   `Total cost: $${best.total_cost_usd.toFixed(4)}`,
        confidence,
      });
    }

    return recommendations;
  }

  /**
   * Export results to JSON file
   */
  exportToJson(report: BenchmarkReport, outputPath: string): void {
    fs.writeFileSync(outputPath, JSON.stringify(report, null, 2));
    console.log(`Benchmark report exported to: ${outputPath}`);
  }

  /**
   * Generate Markdown report
   */
  generateMarkdownReport(report: BenchmarkReport): string {
    let md = `# Model Benchmark Report\n\n`;
    md += `**Run ID:** ${report.run_id}\n`;
    md += `**Date:** ${report.run_date}\n`;
    md += `**Execution Time:** ${report.execution_time_seconds.toFixed(2)} seconds\n\n`;

    md += `## Summary\n\n`;
    md += `- **Total Tests:** ${report.total_tests}\n`;
    md += `- **Models Evaluated:** ${report.models_evaluated.join(', ')}\n`;
    md += `- **Categories Tested:** ${report.categories_tested.join(', ')}\n\n`;

    md += `## Recommendations\n\n`;
    md += `| Category | Recommended | Fallback | Confidence | Rationale |\n`;
    md += `|----------|-------------|----------|------------|------------|\n`;
    for (const rec of report.recommendations) {
      md += `| ${rec.category} | ${rec.recommended_model} | ${rec.fallback_model} | ${rec.confidence} | ${rec.rationale.substring(0, 80)}... |\n`;
    }

    md += `\n## Category Performance\n\n`;
    for (const category of report.categories_tested) {
      md += `### ${category}\n\n`;
      md += `| Model | Accuracy | Latency (ms) | Tokens | Cost | Rank |\n`;
      md += `|-------|----------|--------------|--------|------|------|\n`;

      const categorySummaries = report.category_summaries
        .filter(s => s.category === category)
        .sort((a, b) => a.rank - b.rank);

      for (const summary of categorySummaries) {
        md += `| ${summary.model} | ${summary.avg_accuracy.toFixed(2)} | ${summary.avg_latency_ms.toFixed(0)} | ${summary.avg_tokens.toFixed(0)} | $${summary.total_cost_usd.toFixed(4)} | #${summary.rank} |\n`;
      }
      md += '\n';
    }

    md += `## Detailed Results\n\n`;
    md += `<details>\n<summary>Click to expand detailed test results</summary>\n\n`;
    md += `| Test | Model | Accuracy | Latency | Passed |\n`;
    md += `|------|-------|----------|---------|--------|\n`;
    for (const result of report.results.slice(0, 50)) { // Limit to first 50 for readability
      md += `| ${result.test_name} | ${result.model} | ${result.accuracy_score}/5 | ${result.latency_ms.toFixed(0)}ms | ${result.passed_threshold ? '✓' : '✗'} |\n`;
    }
    md += `\n</details>\n`;

    return md;
  }

  /**
   * Update model_preferences.yaml based on benchmark results
   */
  updateModelPreferences(recommendations: ModelRecommendation[]): void {
    const prefsPath = path.join(__dirname, '..', 'model_preferences.yaml');

    try {
      const content = fs.readFileSync(prefsPath, 'utf8');
      const prefs = yaml.load(content) as Record<string, unknown>;

      // Update task categories with benchmark recommendations
      const taskCategories = prefs['task_categories'] as Record<string, Record<string, unknown>>;

      for (const rec of recommendations) {
        if (taskCategories[rec.category]) {
          taskCategories[rec.category]['preferred_models'] = [rec.recommended_model];
          taskCategories[rec.category]['fallback'] = rec.fallback_model;
          taskCategories[rec.category]['benchmark_confidence'] = rec.confidence;
          taskCategories[rec.category]['last_benchmarked'] = new Date().toISOString().split('T')[0];
        }
      }

      prefs['last_updated'] = new Date().toISOString().split('T')[0];
      prefs['benchmark_run_id'] = `bench-${Date.now()}`;

      fs.writeFileSync(prefsPath, yaml.dump(prefs, { lineWidth: 120 }));
      console.log('Updated model_preferences.yaml with benchmark recommendations');

    } catch (error) {
      console.error(`Failed to update model preferences: ${error}`);
    }
  }
}

// ============================================================================
// CLI Entry Point
// ============================================================================

async function main() {
  const args = process.argv.slice(2);
  const outputDir = args[0] || path.join(__dirname, '..', '..', 'Shared-Outputs');

  console.log('='.repeat(60));
  console.log('JARVIS Model Benchmark Runner');
  console.log('='.repeat(60));

  const runner = new BenchmarkRunner();

  // Run full benchmark
  const report = await runner.runFullBenchmark();

  // Export results
  const jsonPath = path.join(outputDir, 'benchmark-results.json');
  const mdPath = path.join(outputDir, 'model-benchmark-report.md');

  runner.exportToJson(report, jsonPath);

  const markdownReport = runner.generateMarkdownReport(report);
  fs.writeFileSync(mdPath, markdownReport);
  console.log(`Markdown report exported to: ${mdPath}`);

  // Optionally update preferences
  if (args.includes('--update-prefs')) {
    runner.updateModelPreferences(report.recommendations);
  }

  console.log('\n' + '='.repeat(60));
  console.log('Benchmark Complete!');
  console.log('='.repeat(60));
}

// Export types and class
export { BenchmarkConfig, BenchmarkResult, BenchmarkReport, ModelRecommendation };
