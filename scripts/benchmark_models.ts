#!/usr/bin/env npx ts-node
/**
 * Model Benchmark CLI Script
 * Run standardized benchmarks and generate reports
 *
 * Usage:
 *   npx ts-node scripts/benchmark_models.ts [options]
 *
 * Options:
 *   --category <name>     Run benchmarks for a specific category only
 *   --models <list>       Comma-separated list of models to test
 *   --update-prefs        Update model_preferences.yaml with recommendations
 *   --output <dir>        Output directory for reports (default: Shared-Outputs)
 *   --compare             Run quick comparison mode
 *   --help                Show this help message
 *
 * @author JARVIS MCP Framework
 * @version 1.0.0
 * @date 2025-12-03
 */

import * as path from 'path';
import * as fs from 'fs';

// Import benchmark modules
const benchmarkDir = path.join(__dirname, '..', 'jarvis-mcp-server', 'benchmark');

interface CLIOptions {
  category?: string;
  models: string[];
  updatePrefs: boolean;
  outputDir: string;
  compareMode: boolean;
  help: boolean;
}

function parseArgs(): CLIOptions {
  const args = process.argv.slice(2);
  const options: CLIOptions = {
    models: ['claude-3-opus', 'claude-3-5-sonnet', 'gpt-4o', 'gpt-4o-mini'],
    updatePrefs: false,
    outputDir: path.join(__dirname, '..', 'Shared-Outputs'),
    compareMode: false,
    help: false,
  };

  for (let i = 0; i < args.length; i++) {
    switch (args[i]) {
      case '--category':
        options.category = args[++i];
        break;
      case '--models':
        options.models = args[++i].split(',').map(m => m.trim());
        break;
      case '--update-prefs':
        options.updatePrefs = true;
        break;
      case '--output':
        options.outputDir = args[++i];
        break;
      case '--compare':
        options.compareMode = true;
        break;
      case '--help':
        options.help = true;
        break;
    }
  }

  return options;
}

function showHelp(): void {
  console.log(`
╔══════════════════════════════════════════════════════════════════╗
║              JARVIS Model Benchmark CLI                          ║
╚══════════════════════════════════════════════════════════════════╝

USAGE:
  npx ts-node scripts/benchmark_models.ts [options]

OPTIONS:
  --category <name>     Run benchmarks for a specific category only
                        Categories: complex_reasoning, code_generation,
                                   research_retrieval, quick_tasks, creative_writing

  --models <list>       Comma-separated list of models to test
                        Default: claude-3-opus,claude-3-5-sonnet,gpt-4o,gpt-4o-mini

  --update-prefs        Update model_preferences.yaml with recommendations

  --output <dir>        Output directory for reports
                        Default: Shared-Outputs/

  --compare             Run in quick comparison mode (single prompt)

  --help                Show this help message

EXAMPLES:
  # Run full benchmark suite
  npx ts-node scripts/benchmark_models.ts

  # Benchmark code generation only
  npx ts-node scripts/benchmark_models.ts --category code_generation

  # Test specific models
  npx ts-node scripts/benchmark_models.ts --models "claude-3-5-sonnet,gpt-4o"

  # Run and update preferences
  npx ts-node scripts/benchmark_models.ts --update-prefs

OUTPUT:
  - benchmark-results.json    Raw benchmark data
  - model-benchmark-report.md Human-readable report
  - model_preferences.yaml    Updated (if --update-prefs)
`);
}

async function runBenchmark(options: CLIOptions): Promise<void> {
  console.log('\n' + '═'.repeat(70));
  console.log('  JARVIS Model Benchmark Runner');
  console.log('  Date: ' + new Date().toISOString());
  console.log('═'.repeat(70) + '\n');

  // Dynamic import of benchmark runner
  const { BenchmarkRunner } = await import(path.join(benchmarkDir, 'benchmark-runner'));

  const runner = new BenchmarkRunner();

  console.log('Configuration:');
  console.log(`  Models: ${options.models.join(', ')}`);
  console.log(`  Category: ${options.category || 'all'}`);
  console.log(`  Output: ${options.outputDir}`);
  console.log(`  Update Prefs: ${options.updatePrefs}`);
  console.log('');

  // Run benchmark
  const categories = options.category ? [options.category] : undefined;
  const report = await runner.runFullBenchmark(options.models, categories);

  // Ensure output directory exists
  if (!fs.existsSync(options.outputDir)) {
    fs.mkdirSync(options.outputDir, { recursive: true });
  }

  // Export results
  const jsonPath = path.join(options.outputDir, 'benchmark-results.json');
  const mdPath = path.join(options.outputDir, 'model-benchmark-report.md');

  runner.exportToJson(report, jsonPath);

  const markdownReport = runner.generateMarkdownReport(report);
  fs.writeFileSync(mdPath, markdownReport);

  console.log('\n' + '─'.repeat(70));
  console.log('Results exported:');
  console.log(`  JSON: ${jsonPath}`);
  console.log(`  Markdown: ${mdPath}`);

  // Update preferences if requested
  if (options.updatePrefs) {
    runner.updateModelPreferences(report.recommendations);
    console.log('  model_preferences.yaml: Updated');
  }

  // Print summary
  console.log('\n' + '─'.repeat(70));
  console.log('SUMMARY');
  console.log('─'.repeat(70));
  console.log(`Total tests: ${report.total_tests}`);
  console.log(`Execution time: ${report.execution_time_seconds.toFixed(2)}s`);
  console.log('\nRecommendations:');

  for (const rec of report.recommendations) {
    console.log(`  ${rec.category}:`);
    console.log(`    Recommended: ${rec.recommended_model}`);
    console.log(`    Fallback: ${rec.fallback_model}`);
    console.log(`    Confidence: ${rec.confidence}`);
  }

  console.log('\n' + '═'.repeat(70));
  console.log('  Benchmark Complete!');
  console.log('═'.repeat(70) + '\n');
}

async function runComparison(options: CLIOptions): Promise<void> {
  console.log('\n' + '═'.repeat(70));
  console.log('  JARVIS Model Comparator');
  console.log('═'.repeat(70) + '\n');

  const { ModelComparator } = await import(path.join(benchmarkDir, 'model-comparator'));

  const comparator = new ModelComparator();

  // Example comparison prompt
  const prompt = `
    Analyze the security implications of using JWT tokens for authentication
    in a microservices architecture. Consider:
    1. Token storage best practices
    2. Token refresh strategies
    3. Revocation challenges
    4. Cross-service authentication
  `;

  const report = await comparator.compare({
    prompt,
    models: options.models,
    category: options.category || 'research_retrieval',
    expected_elements: ['storage', 'refresh', 'revocation', 'cross-service', 'security'],
  });

  console.log(comparator.formatAsMarkdown(report));

  // Save comparison report
  const comparisonPath = path.join(options.outputDir, 'model-comparison.md');
  fs.writeFileSync(comparisonPath, comparator.formatAsMarkdown(report));
  console.log(`\nComparison saved to: ${comparisonPath}`);
}

// Main entry point
async function main(): Promise<void> {
  const options = parseArgs();

  if (options.help) {
    showHelp();
    return;
  }

  try {
    if (options.compareMode) {
      await runComparison(options);
    } else {
      await runBenchmark(options);
    }
  } catch (error) {
    console.error('Benchmark failed:', error);
    process.exit(1);
  }
}

main();
