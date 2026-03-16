/**
 * Unit Tests for Cursor AI Bridge
 * Tests pattern loading, context loading, and prompt formatting
 */

import { describe, it, expect, beforeAll } from '@jest/globals';
import { CursorAIBridge } from '../cursor-ai-bridge.js';
import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(__dirname, '../..');

describe('CursorAIBridge', () => {
  let bridge: CursorAIBridge;

  beforeAll(() => {
    bridge = new CursorAIBridge();
  });

  describe('executeFabricPatternWithCursor', () => {
    it('should load and format a simple pattern', async () => {
      const result = await bridge.executeFabricPatternWithCursor({
        pattern_name: 'summarize',
        input_content: 'Test content for summarization'
      });

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Test content for summarization');
      expect(result.metadata.pattern_used).toBe('summarize');
      expect(result.metadata.prompt_length).toBeGreaterThan(0);
    });

    it('should include agent context when specified', async () => {
      const result = await bridge.executeFabricPatternWithCursor({
        pattern_name: 'summarize',
        input_content: 'Test content',
        agent_name: 'test-agent'
      });

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Agent Context');
      expect(result.metadata.agent_used).toBe('test-agent');
    });

    it('should include PAI context when specified', async () => {
      const result = await bridge.executeFabricPatternWithCursor({
        pattern_name: 'summarize',
        input_content: 'Test content',
        context_files: ['Work/jarvis-integration-testing.md']
      });

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Background Context');
      expect(result.metadata.context_files_loaded).toContain('Work/jarvis-integration-testing.md');
    });

    it('should handle non-existent pattern gracefully', async () => {
      const result = await bridge.executeFabricPatternWithCursor({
        pattern_name: 'nonexistent_pattern',
        input_content: 'Test content'
      });

      expect(result.success).toBe(false);
      expect(result.error).toContain('Pattern not found');
    });
  });

  describe('queryPAIWithCursor', () => {
    it('should format PAI query with agent', async () => {
      const result = await bridge.queryPAIWithCursor({
        prompt: 'Test query',
        agent_name: 'test-agent'
      });

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Test query');
      expect(result.metadata.agent_used).toBe('test-agent');
    });

    it('should load context files', async () => {
      const result = await bridge.queryPAIWithCursor({
        prompt: 'Test query',
        context_files: ['Work/jarvis-integration-testing.md']
      });

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Background Context');
    });
  });

  describe('executeCombinedWorkflow', () => {
    it('should combine pattern + agent + context', async () => {
      const result = await bridge.executeCombinedWorkflow({
        pattern_name: 'summarize',
        input_content: 'Test content',
        agent_name: 'test-agent',
        context_files: ['Work/jarvis-integration-testing.md'],
        workflow_name: 'test-workflow'
      });

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Workflow: test-workflow');
      expect(result.formatted_prompt).toContain('Agent Context');
      expect(result.formatted_prompt).toContain('Background Context');
      expect(result.formatted_prompt).toContain('Test content');
    });
  });

  describe('searchPatterns', () => {
    it('should find relevant patterns', async () => {
      const results = await bridge.searchPatterns('security');

      expect(results.length).toBeGreaterThan(0);
      expect(results[0]).toHaveProperty('name');
      expect(results[0]).toHaveProperty('relevance_score');
      expect(results[0].relevance_score).toBeGreaterThan(0);
    });

    it('should rank results by relevance', async () => {
      const results = await bridge.searchPatterns('analyze threat');

      expect(results.length).toBeGreaterThan(0);
      // First result should have highest score
      if (results.length > 1) {
        expect(results[0].relevance_score).toBeGreaterThanOrEqual(results[1].relevance_score);
      }
    });
  });

  describe('listPatternsByCategory', () => {
    it('should categorize patterns', async () => {
      const result = await bridge.listPatternsByCategory();

      expect(result).toHaveProperty('categories');
      expect(result).toHaveProperty('total');
      expect(result.categories).toHaveProperty('analysis');
      expect(result.categories).toHaveProperty('extraction');
      expect(result.categories).toHaveProperty('creation');
      expect(result.total).toBeGreaterThan(0);
    });

    it('should have patterns in each category', async () => {
      const result = await bridge.listPatternsByCategory();

      expect(result.categories.analysis.length).toBeGreaterThan(0);
      expect(result.categories.extraction.length).toBeGreaterThan(0);
      expect(result.categories.creation.length).toBeGreaterThan(0);
    });
  });

  describe('getPatternMetadata', () => {
    it('should get pattern information', async () => {
      const metadata = await bridge.getPatternMetadata('summarize');

      expect(metadata).toHaveProperty('name');
      expect(metadata).toHaveProperty('path');
      expect(metadata).toHaveProperty('has_system');
      expect(metadata.name).toBe('summarize');
    });

    it('should handle non-existent pattern', async () => {
      await expect(
        bridge.getPatternMetadata('nonexistent')
      ).rejects.toThrow('Pattern not found');
    });
  });
});
