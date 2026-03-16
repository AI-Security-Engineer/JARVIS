/**
 * Tool Search Performance Tests
 * Benchmarks tool search performance metrics
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2
 */

import { describe, it, expect, beforeAll, afterAll } from '@jest/globals';
import {
  detectModelCompatibility,
  getToolSearchConfig
} from '../../utils/model-compatibility.js';
import {
  shouldDeferTool,
  getAlwaysLoadedTools
} from '../../utils/tool-categorization.js';

describe('Tool Search Performance Benchmarks', () => {
  describe('Model Compatibility Performance', () => {
    it('should detect model compatibility quickly', () => {
      const start = performance.now();
      const info = detectModelCompatibility('claude-sonnet-4-5');
      const duration = performance.now() - start;

      expect(info.supportsToolSearch).toBe(true);
      expect(duration).toBeLessThan(10); // Should be < 10ms
    });

    it('should handle multiple compatibility checks efficiently', () => {
      const models = [
        'claude-sonnet-4-5',
        'claude-opus-4-5',
        'claude-haiku-3',
        'claude-sonnet-4-0',
        'unknown-model'
      ];

      const start = performance.now();
      models.forEach(model => detectModelCompatibility(model));
      const duration = performance.now() - start;

      expect(duration).toBeLessThan(50); // Should handle 5 models in < 50ms
    });
  });

  describe('Tool Categorization Performance', () => {
    it('should categorize tools quickly', async () => {
      const toolNames = [
        'jarvis_read_file',
        'jarvis_create_compliant_documentation',
        'jarvis_ecr_register_evidence',
        'jarvis_jira_create_issue',
        'jarvis_query_bigquery_security_events'
      ];

      const start = performance.now();
      const results = await Promise.all(
        toolNames.map(name => shouldDeferTool(name))
      );
      const duration = performance.now() - start;

      expect(results.length).toBe(5);
      expect(duration).toBeLessThan(100); // Should handle 5 tools in < 100ms
    });

    it('should load taxonomy efficiently', async () => {
      const start = performance.now();
      const alwaysLoaded = await getAlwaysLoadedTools();
      const duration = performance.now() - start;

      expect(alwaysLoaded.length).toBeGreaterThan(0);
      expect(duration).toBeLessThan(50); // Should load in < 50ms
    });
  });

  describe('Configuration Performance', () => {
    it('should generate tool search config quickly', () => {
      const start = performance.now();
      const config = getToolSearchConfig('claude-sonnet-4-5', 'auto');
      const duration = performance.now() - start;

      expect(config.enabled).toBe(true);
      expect(duration).toBeLessThan(5); // Should be < 5ms
    });
  });

  describe('Memory Usage', () => {
    it('should cache taxonomy to reduce memory usage', async () => {
      // First load
      const start1 = performance.now();
      await getAlwaysLoadedTools();
      const duration1 = performance.now() - start1;

      // Second load (should use cache)
      const start2 = performance.now();
      await getAlwaysLoadedTools();
      const duration2 = performance.now() - start2;

      // Cached load should be faster
      expect(duration2).toBeLessThanOrEqual(duration1);
    });
  });
});
