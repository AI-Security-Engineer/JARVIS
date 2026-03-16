/**
 * Integration Tests for PAI + Fabric + Cursor Workflows
 * Tests end-to-end workflows and component integration
 */

import { describe, it, expect } from '@jest/globals';
import {
  handleExecuteFabricPatternWithCursor,
  handleQueryPAIWithCursor,
  handleCombinedFabricPAICursor,
  handleSearchPatterns,
  handleListPatternsByCategory
} from '../../enhanced-tools.js';

const JARVIS_ROOT = process.env.JARVIS_ROOT || '/home/augustine/Cursor_Projects/JARVIS';

describe('PAI + Fabric + Cursor Integration', () => {

  describe('Fabric Pattern Execution', () => {
    it('should execute summarize pattern', async () => {
      const result = await handleExecuteFabricPatternWithCursor(
        {
          pattern_name: 'summarize',
          input_content: 'This is a test article about AI and machine learning. It discusses various topics including transformers, attention mechanisms, and neural networks.'
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toBeDefined();
      expect(result.metadata.pattern_used).toBe('summarize');
    });

    it('should execute with agent context', async () => {
      const result = await handleExecuteFabricPatternWithCursor(
        {
          pattern_name: 'summarize',
          input_content: 'Test content',
          agent_name: 'test-agent'
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(true);
      expect(result.metadata.agent_used).toBe('test-agent');
    });
  });

  describe('PAI Query Execution', () => {
    it('should execute PAI query with context', async () => {
      const result = await handleQueryPAIWithCursor(
        {
          prompt: 'What are the current security threats?',
          context_files: ['Work/jarvis-integration-testing.md']
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('What are the current security threats?');
    });

    it('should execute with agent', async () => {
      const result = await handleQueryPAIWithCursor(
        {
          prompt: 'Analyze this security alert',
          agent_name: 'test-agent'
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(true);
      expect(result.metadata.agent_used).toBe('test-agent');
    });
  });

  describe('Combined Workflow', () => {
    it('should execute complete workflow', async () => {
      const result = await handleCombinedFabricPAICursor(
        {
          pattern_name: 'summarize',
          input_content: 'Test content for workflow',
          agent_name: 'test-agent',
          context_files: ['Work/jarvis-integration-testing.md'],
          workflow_name: 'test-workflow'
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(true);
      expect(result.formatted_prompt).toContain('Workflow: test-workflow');
      expect(result.formatted_prompt).toContain('Agent Context');
      expect(result.formatted_prompt).toContain('Background Context');
    });
  });

  describe('Pattern Discovery', () => {
    it('should search patterns', async () => {
      const result = await handleSearchPatterns(
        { query: 'security' },
        JARVIS_ROOT
      );

      expect(result.results).toBeDefined();
      expect(result.count).toBeGreaterThan(0);
      expect(result.results[0]).toHaveProperty('name');
      expect(result.results[0]).toHaveProperty('relevance_score');
    });

    it('should list patterns by category', async () => {
      const result = await handleListPatternsByCategory(
        {},
        JARVIS_ROOT
      );

      expect(result.categories).toBeDefined();
      expect(result.total).toBeGreaterThan(0);
      expect(result.categories.analysis.length).toBeGreaterThan(0);
    });
  });

  describe('Error Handling', () => {
    it('should handle invalid pattern gracefully', async () => {
      const result = await handleExecuteFabricPatternWithCursor(
        {
          pattern_name: 'invalid_pattern_name',
          input_content: 'Test'
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(false);
      expect(result.error).toBeDefined();
    });

    it('should handle invalid agent gracefully', async () => {
      const result = await handleQueryPAIWithCursor(
        {
          prompt: 'Test',
          agent_name: 'nonexistent_agent'
        },
        JARVIS_ROOT
      );

      expect(result.success).toBe(false);
      expect(result.error).toBeDefined();
    });
  });
});
