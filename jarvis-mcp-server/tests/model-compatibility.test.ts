/**
 * Model Compatibility Tests
 * Tests model detection and compatibility checking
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
  getFeatureFlagFromEnv,
  extractModelName
} from '../utils/model-compatibility.js';

describe('Model Compatibility Detection', () => {
  describe('Model Support Detection', () => {
    it('should identify Sonnet 4.5 as supported', () => {
      expect(supportsToolSearch('claude-sonnet-4-5')).toBe(true);
      expect(supportsToolSearch('claude-sonnet-4-5-20250929')).toBe(true);
    });

    it('should identify Opus 4.5 as supported', () => {
      expect(supportsToolSearch('claude-opus-4-5')).toBe(true);
      expect(supportsToolSearch('claude-opus-4-5-20250929')).toBe(true);
    });

    it('should identify Sonnet 4.0 as supported', () => {
      expect(supportsToolSearch('claude-sonnet-4-0')).toBe(true);
    });

    it('should identify Opus 4.0 as supported', () => {
      expect(supportsToolSearch('claude-opus-4-0')).toBe(true);
    });

    it('should handle version variations', () => {
      expect(supportsToolSearch('sonnet-4-5')).toBe(true);
      expect(supportsToolSearch('opus-4-5')).toBe(true);
      expect(supportsToolSearch('SONNET-4-5')).toBe(true); // Case insensitive
    });

    it('should reject unsupported models', () => {
      expect(supportsToolSearch('claude-haiku-3')).toBe(false);
      expect(supportsToolSearch('claude-sonnet-3')).toBe(false);
      expect(supportsToolSearch('gpt-4')).toBe(false);
    });

    it('should handle null and undefined', () => {
      expect(supportsToolSearch(null)).toBe(false);
      expect(supportsToolSearch(undefined)).toBe(false);
      expect(supportsToolSearch('')).toBe(false);
    });
  });

  describe('Variant Selection', () => {
    it('should return BM25 for supported models', () => {
      expect(getToolSearchVariant('claude-sonnet-4-5')).toBe('bm25');
      expect(getToolSearchVariant('claude-opus-4-5')).toBe('bm25');
    });

    it('should return null for unsupported models', () => {
      expect(getToolSearchVariant('claude-haiku-3')).toBe(null);
      expect(getToolSearchVariant(null)).toBe(null);
    });
  });

  describe('Model Name Extraction', () => {
    it('should extract model name from various formats', () => {
      expect(extractModelName('claude-sonnet-4-5')).toBe('claude-sonnet-4-5');
      expect(extractModelName('model: claude-opus-4-5')).toContain('claude-opus');
      expect(extractModelName('sonnet-4-5')).toBe('sonnet-4-5');
    });

    it('should handle null and undefined', () => {
      expect(extractModelName(null)).toBe(null);
      expect(extractModelName(undefined)).toBe(null);
    });
  });

  describe('Feature Flag Environment Variable', () => {
    const originalEnv = process.env.JARVIS_TOOL_SEARCH_ENABLED;

    afterEach(() => {
      if (originalEnv) {
        process.env.JARVIS_TOOL_SEARCH_ENABLED = originalEnv;
      } else {
        delete process.env.JARVIS_TOOL_SEARCH_ENABLED;
      }
    });

    it('should return auto by default', () => {
      delete process.env.JARVIS_TOOL_SEARCH_ENABLED;
      expect(getFeatureFlagFromEnv()).toBe('auto');
    });

    it('should return enabled for true/enabled/1', () => {
      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'true';
      expect(getFeatureFlagFromEnv()).toBe('enabled');

      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'enabled';
      expect(getFeatureFlagFromEnv()).toBe('enabled');

      process.env.JARVIS_TOOL_SEARCH_ENABLED = '1';
      expect(getFeatureFlagFromEnv()).toBe('enabled');
    });

    it('should return disabled for false/disabled/0', () => {
      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'false';
      expect(getFeatureFlagFromEnv()).toBe('disabled');

      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'disabled';
      expect(getFeatureFlagFromEnv()).toBe('disabled');

      process.env.JARVIS_TOOL_SEARCH_ENABLED = '0';
      expect(getFeatureFlagFromEnv()).toBe('disabled');
    });

    it('should be case insensitive', () => {
      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'ENABLED';
      expect(getFeatureFlagFromEnv()).toBe('enabled');

      process.env.JARVIS_TOOL_SEARCH_ENABLED = 'DISABLED';
      expect(getFeatureFlagFromEnv()).toBe('disabled');
    });
  });

  describe('Compatibility Info Generation', () => {
    it('should generate complete compatibility info', () => {
      const info = detectModelCompatibility('claude-sonnet-4-5');

      expect(info.model).toBe('claude-sonnet-4-5');
      expect(info.supportsToolSearch).toBe(true);
      expect(info.toolSearchVariant).toBe('bm25');
      expect(info.fallbackRequired).toBe(false);
      expect(info.detectedAt).toBeDefined();
      expect(new Date(info.detectedAt).getTime()).toBeGreaterThan(0);
    });

    it('should handle unknown models', () => {
      const info = detectModelCompatibility('unknown-model');

      expect(info.model).toBe('unknown-model');
      expect(info.supportsToolSearch).toBe(false);
      expect(info.toolSearchVariant).toBe(null);
      expect(info.fallbackRequired).toBe(true);
    });

    it('should handle null model', () => {
      const info = detectModelCompatibility(null);

      expect(info.model).toBe('unknown');
      expect(info.supportsToolSearch).toBe(false);
      expect(info.fallbackRequired).toBe(true);
    });
  });
});
