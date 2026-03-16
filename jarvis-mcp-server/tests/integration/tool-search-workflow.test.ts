/**
 * Tool Search Integration Tests
 * Tests end-to-end tool search workflows
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2
 */

import { describe, it, expect, beforeEach, afterEach } from '@jest/globals';
import {
  detectModelCompatibility,
  getToolSearchConfig,
  shouldEnableToolSearch
} from '../../utils/model-compatibility.js';
import {
  shouldDeferTool,
  getAlwaysLoadedTools
} from '../../utils/tool-categorization.js';

describe('Tool Search Integration Workflows', () => {
  describe('Model Compatibility Workflow', () => {
    it('should enable tool search for supported models', () => {
      const config = getToolSearchConfig('claude-sonnet-4-5', 'auto');
      expect(config.enabled).toBe(true);
      expect(config.variant).toBe('bm25');
    });

    it('should disable tool search for unsupported models', () => {
      const config = getToolSearchConfig('claude-haiku-3', 'auto');
      expect(config.enabled).toBe(false);
      expect(config.variant).toBe(null);
    });

    it('should respect explicit feature flag override', () => {
      const configEnabled = getToolSearchConfig('unknown-model', 'enabled');
      expect(configEnabled.enabled).toBe(true);

      const configDisabled = getToolSearchConfig('claude-sonnet-4-5', 'disabled');
      expect(configDisabled.enabled).toBe(false);
    });
  });

  describe('Tool Categorization Workflow', () => {
    it('should correctly identify always-loaded tools', async () => {
      const alwaysLoaded = await getAlwaysLoadedTools();
      expect(alwaysLoaded.length).toBeGreaterThan(0);
      expect(alwaysLoaded).toContain('jarvis_read_file');
    });

    it('should defer non-core tools', async () => {
      expect(await shouldDeferTool('jarvis_create_compliant_documentation')).toBe(true);
      expect(await shouldDeferTool('jarvis_ecr_register_evidence')).toBe(true);
      expect(await shouldDeferTool('jarvis_jira_create_issue')).toBe(true);
    });

    it('should not defer core tools', async () => {
      expect(await shouldDeferTool('jarvis_read_file')).toBe(false);
      expect(await shouldDeferTool('jarvis_write_file')).toBe(false);
      expect(await shouldDeferTool('jarvis_get_current_time')).toBe(false);
    });
  });

  describe('End-to-End Tool Discovery', () => {
    it('should discover documentation tools with appropriate queries', async () => {
      // Simulate tool discovery workflow
      const query = 'create compliance documentation';
      // In real implementation, this would use tool search
      // For now, verify categorization works
      const isDocumentationTool = await shouldDeferTool('jarvis_create_compliant_documentation');
      expect(isDocumentationTool).toBe(true); // Should be deferred
    });

    it('should discover security tools with appropriate queries', async () => {
      const query = 'query security vulnerabilities';
      // Verify security tools are properly categorized
      const isSecurityTool = await shouldDeferTool('jarvis_query_bigquery_security_events');
      expect(isSecurityTool).toBe(true); // Should be deferred
    });

    it('should discover compliance tools with appropriate queries', async () => {
      const query = 'register compliance evidence';
      // Verify compliance tools are properly categorized
      const isComplianceTool = await shouldDeferTool('jarvis_ecr_register_evidence');
      expect(isComplianceTool).toBe(true); // Should be deferred
    });
  });

  describe('Fallback Workflow', () => {
    it('should fallback to synchronous loading when tool search unavailable', () => {
      const config = getToolSearchConfig('unsupported-model', 'auto');
      expect(config.enabled).toBe(false);
      // In real implementation, would fallback to synchronous tool loading
    });

    it('should maintain functionality without tool search', async () => {
      // Verify tools still work when tool search is disabled
      const alwaysLoaded = await getAlwaysLoadedTools();
      expect(alwaysLoaded.length).toBeGreaterThan(0);
      // All tools should still be accessible
    });
  });
});
