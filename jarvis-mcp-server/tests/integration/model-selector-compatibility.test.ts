/**
 * Model Selector Compatibility Tests
 * Tests Cursor auto model selector compatibility
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2
 */

import { describe, it, expect } from '@jest/globals';
import {
  supportsToolSearch,
  detectModelCompatibility,
  getToolSearchConfig,
  extractModelName
} from '../../utils/model-compatibility.js';

describe('Cursor Auto Model Selector Compatibility', () => {
  describe('Model Detection', () => {
    it('should detect Sonnet 4.5 from various formats', () => {
      expect(supportsToolSearch('claude-sonnet-4-5')).toBe(true);
      expect(supportsToolSearch('claude-sonnet-4-5-20250929')).toBe(true);
      expect(supportsToolSearch('sonnet-4-5')).toBe(true);
    });

    it('should detect Opus 4.5 from various formats', () => {
      expect(supportsToolSearch('claude-opus-4-5')).toBe(true);
      expect(supportsToolSearch('claude-opus-4-5-20250929')).toBe(true);
      expect(supportsToolSearch('opus-4-5')).toBe(true);
    });

    it('should handle model name extraction from context strings', () => {
      expect(extractModelName('claude-sonnet-4-5')).toContain('sonnet');
      expect(extractModelName('model: claude-opus-4-5')).toContain('opus');
      expect(extractModelName('Using claude-sonnet-4-5 for this task')).toContain('sonnet');
    });
  });

  describe('Auto-Selector Scenarios', () => {
    it('should work when auto-selector chooses Sonnet 4.5', () => {
      const config = getToolSearchConfig('claude-sonnet-4-5', 'auto');
      expect(config.enabled).toBe(true);
      expect(config.variant).toBe('bm25');
    });

    it('should work when auto-selector chooses Opus 4.5', () => {
      const config = getToolSearchConfig('claude-opus-4-5', 'auto');
      expect(config.enabled).toBe(true);
      expect(config.variant).toBe('bm25');
    });

    it('should gracefully degrade when auto-selector chooses unsupported model', () => {
      const config = getToolSearchConfig('claude-haiku-3', 'auto');
      expect(config.enabled).toBe(false);
      expect(config.variant).toBe(null);
      // Should fallback to synchronous loading
    });

    it('should handle null/undefined model from auto-selector', () => {
      const configNull = getToolSearchConfig(null, 'auto');
      expect(configNull.enabled).toBe(false);

      const configUndefined = getToolSearchConfig(undefined, 'auto');
      expect(configUndefined.enabled).toBe(false);
    });
  });

  describe('Feature Flag Override', () => {
    it('should allow manual enable even for unsupported models', () => {
      const config = getToolSearchConfig('unsupported-model', 'enabled');
      expect(config.enabled).toBe(true);
      // Note: May not work in practice, but allows testing
    });

    it('should allow manual disable even for supported models', () => {
      const config = getToolSearchConfig('claude-sonnet-4-5', 'disabled');
      expect(config.enabled).toBe(false);
    });
  });

  describe('Compatibility Info', () => {
    it('should provide complete compatibility info for supported models', () => {
      const info = detectModelCompatibility('claude-sonnet-4-5');
      expect(info.supportsToolSearch).toBe(true);
      expect(info.toolSearchVariant).toBe('bm25');
      expect(info.fallbackRequired).toBe(false);
      expect(info.model).toBe('claude-sonnet-4-5');
    });

    it('should indicate fallback required for unsupported models', () => {
      const info = detectModelCompatibility('claude-haiku-3');
      expect(info.supportsToolSearch).toBe(false);
      expect(info.fallbackRequired).toBe(true);
    });
  });
});
