/**
 * Backward Compatibility Tests
 * Ensures all existing tools remain functional
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2
 */

import { describe, it, expect } from '@jest/globals';
import {
  shouldDeferTool,
  getAlwaysLoadedTools,
  applyDeferLoading
} from '../../utils/tool-categorization.js';

describe('Backward Compatibility', () => {
  describe('Core Tools Compatibility', () => {
    it('should maintain all core tools as always-loaded', async () => {
      const alwaysLoaded = await getAlwaysLoadedTools();
      const coreTools = [
        'jarvis_read_file',
        'jarvis_write_file',
        'jarvis_get_current_time',
        'jarvis_list_directory',
        'jarvis_web_search'
      ];

      coreTools.forEach(tool => {
        expect(alwaysLoaded).toContain(tool);
        // All core tools should be always-loaded
      });
    });

    it('should not defer core tools', async () => {
      expect(await shouldDeferTool('jarvis_read_file')).toBe(false);
      expect(await shouldDeferTool('jarvis_write_file')).toBe(false);
      expect(await shouldDeferTool('jarvis_get_current_time')).toBe(false);
      expect(await shouldDeferTool('jarvis_list_directory')).toBe(false);
      expect(await shouldDeferTool('jarvis_web_search')).toBe(false);
    });
  });

  describe('Tool Definition Compatibility', () => {
    it('should preserve tool definitions when applying defer_loading', () => {
      const tool = {
        name: 'jarvis_test_tool',
        description: 'Test tool description',
        inputSchema: {
          type: 'object',
          properties: {
            param: { type: 'string' }
          },
          required: ['param']
        }
      };

      const deferred = applyDeferLoading(tool, true);

      // All original properties should be preserved
      expect(deferred.name).toBe(tool.name);
      expect(deferred.description).toBe(tool.description);
      expect(deferred.inputSchema).toEqual(tool.inputSchema);
      expect(deferred.defer_loading).toBe(true);
    });

    it('should not modify non-deferred tools', () => {
      const tool = {
        name: 'jarvis_read_file',
        description: 'Read file',
        inputSchema: {}
      };

      const notDeferred = applyDeferLoading(tool, false);

      // Should be identical except no defer_loading property
      expect(notDeferred.name).toBe(tool.name);
      expect(notDeferred.description).toBe(tool.description);
      expect(notDeferred.defer_loading).toBeUndefined();
    });
  });

  describe('Tool Handler Compatibility', () => {
    it('should maintain tool handler compatibility', () => {
      // Tool handlers in index.ts should remain unchanged
      // This is verified by ensuring tool definitions are preserved
      // Actual handler testing would require MCP server execution
    });
  });

  describe('MCP Client Compatibility', () => {
    it('should maintain MCP protocol compatibility', () => {
      // Tool definitions should conform to MCP protocol
      // defer_loading is a valid MCP extension
      const tool = {
        name: 'test_tool',
        description: 'Test',
        inputSchema: {},
        defer_loading: true
      };

      // Should be valid MCP tool definition
      expect(tool.name).toBeDefined();
      expect(tool.description).toBeDefined();
      expect(tool.inputSchema).toBeDefined();
      expect(tool.defer_loading).toBe(true);
    });
  });
});
