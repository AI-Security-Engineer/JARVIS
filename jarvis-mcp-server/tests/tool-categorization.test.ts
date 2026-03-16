/**
 * Tool Categorization Tests
 * Tests tool taxonomy and defer_loading logic
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2
 */

import { describe, it, expect, beforeEach, afterEach } from '@jest/globals';
import * as fs from 'fs/promises';
import * as path from 'path';
import {
  shouldDeferTool,
  getAlwaysLoadedTools,
  applyDeferLoading
} from '../utils/tool-categorization.js';

describe('Tool Categorization', () => {
  describe('Always-Loaded Tools', () => {
    it('should identify always-loaded tools', async () => {
      const alwaysLoaded = await getAlwaysLoadedTools();

      expect(alwaysLoaded).toContain('jarvis_read_file');
      expect(alwaysLoaded).toContain('jarvis_write_file');
      expect(alwaysLoaded).toContain('jarvis_get_current_time');
      expect(alwaysLoaded).toContain('jarvis_list_directory');
      expect(alwaysLoaded).toContain('jarvis_web_search');
    });

    it('should not defer always-loaded tools', async () => {
      expect(await shouldDeferTool('jarvis_read_file')).toBe(false);
      expect(await shouldDeferTool('jarvis_write_file')).toBe(false);
      expect(await shouldDeferTool('jarvis_get_current_time')).toBe(false);
      expect(await shouldDeferTool('jarvis_list_directory')).toBe(false);
      expect(await shouldDeferTool('jarvis_web_search')).toBe(false);
    });
  });

  describe('Defer Loading Logic', () => {
    it('should defer documentation tools', async () => {
      expect(await shouldDeferTool('jarvis_create_compliant_documentation')).toBe(true);
      expect(await shouldDeferTool('jarvis_generate_mermaid_diagram')).toBe(true);
      expect(await shouldDeferTool('jarvis_convert_to_word')).toBe(true);
    });

    it('should defer security tools', async () => {
      expect(await shouldDeferTool('jarvis_contrast_vulns_by_app_latest')).toBe(true);
      expect(await shouldDeferTool('jarvis_query_bigquery_security_events')).toBe(true);
      expect(await shouldDeferTool('jarvis_unified_security_review')).toBe(true);
    });

    it('should defer compliance tools', async () => {
      expect(await shouldDeferTool('jarvis_ecr_register_evidence')).toBe(true);
      expect(await shouldDeferTool('jarvis_control_validate')).toBe(true);
      expect(await shouldDeferTool('jarvis_compliance_score')).toBe(true);
    });

    it('should defer integration tools', async () => {
      expect(await shouldDeferTool('jarvis_jira_create_issue')).toBe(true);
      expect(await shouldDeferTool('jarvis_confluence_create_page')).toBe(true);
      expect(await shouldDeferTool('jarvis_github_list_repositories')).toBe(true);
      expect(await shouldDeferTool('jarvis_slack_send_message')).toBe(true);
    });

    it('should defer unknown tools (new tools)', async () => {
      expect(await shouldDeferTool('jarvis_new_unknown_tool')).toBe(true);
    });
  });

  describe('Defer Loading Application', () => {
    it('should add defer_loading to deferred tools', () => {
      const tool = {
        name: 'jarvis_test_tool',
        description: 'Test tool',
        inputSchema: {}
      };

      const deferred = applyDeferLoading(tool, true);
      expect(deferred.defer_loading).toBe(true);
    });

    it('should not add defer_loading to non-deferred tools', () => {
      const tool = {
        name: 'jarvis_read_file',
        description: 'Read file',
        inputSchema: {}
      };

      const notDeferred = applyDeferLoading(tool, false);
      expect(notDeferred.defer_loading).toBeUndefined();
    });

    it('should preserve tool properties', () => {
      const tool = {
        name: 'jarvis_test_tool',
        description: 'Test tool',
        inputSchema: { type: 'object' }
      };

      const deferred = applyDeferLoading(tool, true);
      expect(deferred.name).toBe('jarvis_test_tool');
      expect(deferred.description).toBe('Test tool');
      expect(deferred.inputSchema).toEqual({ type: 'object' });
      expect(deferred.defer_loading).toBe(true);
    });
  });
});
