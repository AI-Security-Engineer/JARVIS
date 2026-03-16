/**
 * Tool Search Unit Tests
 * Tests tool search core functionality
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), JARVIS Framework Rules 6.1 & 6.2
 */

import { describe, it, expect, beforeEach, afterEach } from '@jest/globals';
import {
  supportsToolSearch,
  getToolSearchVariant,
  detectModelCompatibility,
  shouldEnableToolSearch,
  getToolSearchConfig,
  getFeatureFlagFromEnv
} from '../utils/model-compatibility.js';

describe('Tool Search Core Functionality', () => {
  describe('Model Compatibility', () => {
    it('should detect supported models', () => {
      expect(supportsToolSearch('claude-sonnet-4-5')).toBe(true);
      expect(supportsToolSearch('claude-opus-4-5')).toBe(true);
      expect(supportsToolSearch('claude-sonnet-4-0')).toBe(true);
      expect(supportsToolSearch('claude-opus-4-0')).toBe(true);
    });

    it('should detect unsupported models', () => {
      expect(supportsToolSearch('claude-haiku-3')).toBe(false);
      expect(supportsToolSearch('gpt-4')).toBe(false);
      expect(supportsToolSearch(null)).toBe(false);
      expect(supportsToolSearch(undefined)).toBe(false);
    });

    it('should prefer BM25 variant', () => {
      expect(getToolSearchVariant('claude-sonnet-4-5')).toBe('bm25');
      expect(getToolSearchVariant('claude-opus-4-5')).toBe('bm25');
      expect(getToolSearchVariant('claude-haiku-3')).toBe(null);
    });

    it('should detect model compatibility correctly', () => {
      const info = detectModelCompatibility('claude-sonnet-4-5');
      expect(info.supportsToolSearch).toBe(true);
      expect(info.toolSearchVariant).toBe('bm25');
      expect(info.fallbackRequired).toBe(false);
      expect(info.model).toBe('claude-sonnet-4-5');
      expect(info.detectedAt).toBeDefined();
    });

    it('should handle unknown models with fallback', () => {
      const info = detectModelCompatibility('unknown-model');
      expect(info.supportsToolSearch).toBe(false);
      expect(info.toolSearchVariant).toBe(null);
      expect(info.fallbackRequired).toBe(true);
    });
  });

  describe('Feature Flag Logic', () => {
    const originalEnv = process.env.JARVIS_TOOL_SEARCH_ENABLED;

    afterEach(() => {
      if (originalEnv) {
        process.env.JARVIS_TOOL_SEARCH_ENABLED = originalEnv;
      } else {
        delete process.env.JARVIS_TOOL_SEARCH_ENABLED;
      }
    });

    it('should respect explicit enable flag', () => {
      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'enabled';
      expect(shouldEnableToolSearch('unknown-model', 'enabled')).toBe(true);
    });

    it('should respect explicit disable flag', () => {
      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'disabled';
      expect(shouldEnableToolSearch('claude-sonnet-4-5', 'disabled')).toBe(false);
    });

    it('should auto-detect in auto mode', () => {
      expect(shouldEnableToolSearch('claude-sonnet-4-5', 'auto')).toBe(true);
      expect(shouldEnableToolSearch('unknown-model', 'auto')).toBe(false);
    });

    it('should get correct tool search config', () => {
      const config = getToolSearchConfig('claude-sonnet-4-5', 'auto');
      expect(config.enabled).toBe(true);
      expect(config.variant).toBe('bm25');

      const configDisabled = getToolSearchConfig('claude-sonnet-4-5', 'disabled');
      expect(configDisabled.enabled).toBe(false);
      expect(configDisabled.variant).toBe(null);
    });
  });
});
