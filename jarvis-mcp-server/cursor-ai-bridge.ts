#!/usr/bin/env node
/**
 * JARVIS Cursor AI Bridge
 * Enables Fabric patterns and PAI context to work with Cursor's AI models
 *
 * This bridge formats prompts for Cursor AI execution by:
 * 1. Loading Fabric patterns
 * 2. Loading PAI context and agents
 * 3. Combining them intelligently
 * 4. Returning formatted prompts for Cursor AI
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from 'fs/promises';
import * as path from 'path';

const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(process.cwd(), '..');
const PAI_BASE = path.join(JARVIS_ROOT, 'Integrations', 'PAI');
const FABRIC_PATTERNS_BASE = path.join(JARVIS_ROOT, 'Integrations', 'fabric-mcp-server', 'patterns');

/**
 * Cursor AI Response Interface
 */
export interface CursorAIResponse {
  success: boolean;
  formatted_prompt: string;
  metadata: {
    pattern_used?: string;
    agent_used?: string;
    context_files_loaded?: string[];
    model_suggested?: string;
    prompt_length: number;
    timestamp: string;
  };
  instructions_for_user: string;
  error?: string;
}

/**
 * Fabric Pattern Execution Options
 */
export interface FabricPatternCursorOptions {
  pattern_name: string;
  input_content: string;
  agent_name?: string;
  context_files?: string[];
  model?: string;
  custom_instructions?: string;
}

/**
 * PAI Query Options for Cursor
 */
export interface PAIQueryCursorOptions {
  prompt: string;
  agent_name?: string;
  context_files?: string[];
  model?: string;
  include_examples?: boolean;
}

/**
 * Combined Workflow Options
 */
export interface CombinedWorkflowOptions {
  pattern_name: string;
  input_content: string;
  agent_name: string;
  context_files: string[];
  model?: string;
  workflow_name?: string;
}

/**
 * Cursor AI Bridge
 * Formats Fabric patterns and PAI context for Cursor AI execution
 */
export class CursorAIBridge {

  /**
   * Execute Fabric pattern with Cursor AI
   */
  async executeFabricPatternWithCursor(
    options: FabricPatternCursorOptions
  ): Promise<CursorAIResponse> {
    try {
      // Load Fabric pattern
      const pattern = await this.loadFabricPattern(options.pattern_name);

      // Load PAI agent if specified
      let agentContext = '';
      if (options.agent_name) {
        agentContext = await this.loadPAIAgent(options.agent_name);
      }

      // Load PAI context files if specified
      let contextContent = '';
      if (options.context_files && options.context_files.length > 0) {
        contextContent = await this.loadPAIContext(options.context_files);
      }

      // Build formatted prompt for Cursor AI
      const formattedPrompt = this.buildFabricPrompt(
        pattern,
        options.input_content,
        agentContext,
        contextContent,
        options.custom_instructions
      );

      return {
        success: true,
        formatted_prompt: formattedPrompt,
        metadata: {
          pattern_used: options.pattern_name,
          agent_used: options.agent_name,
          context_files_loaded: options.context_files,
          model_suggested: options.model || 'claude-3-5-sonnet',
          prompt_length: formattedPrompt.length,
          timestamp: new Date().toISOString()
        },
        instructions_for_user: this.generateUserInstructions('fabric', options.pattern_name)
      };

    } catch (error: any) {
      return {
        success: false,
        formatted_prompt: '',
        metadata: {
          prompt_length: 0,
          timestamp: new Date().toISOString()
        },
        instructions_for_user: '',
        error: error.message || 'Failed to execute Fabric pattern with Cursor'
      };
    }
  }

  /**
   * Query PAI with Cursor AI
   */
  async queryPAIWithCursor(
    options: PAIQueryCursorOptions
  ): Promise<CursorAIResponse> {
    try {
      // Load PAI agent if specified
      let agentContext = '';
      if (options.agent_name) {
        agentContext = await this.loadPAIAgent(options.agent_name);
      }

      // Load PAI context files if specified
      let contextContent = '';
      if (options.context_files && options.context_files.length > 0) {
        contextContent = await this.loadPAIContext(options.context_files);
      }

      // Build formatted prompt for Cursor AI
      const formattedPrompt = this.buildPAIPrompt(
        options.prompt,
        agentContext,
        contextContent,
        options.include_examples
      );

      return {
        success: true,
        formatted_prompt: formattedPrompt,
        metadata: {
          agent_used: options.agent_name,
          context_files_loaded: options.context_files,
          model_suggested: options.model || 'claude-3-5-sonnet',
          prompt_length: formattedPrompt.length,
          timestamp: new Date().toISOString()
        },
        instructions_for_user: this.generateUserInstructions('pai', options.agent_name)
      };

    } catch (error: any) {
      return {
        success: false,
        formatted_prompt: '',
        metadata: {
          prompt_length: 0,
          timestamp: new Date().toISOString()
        },
        instructions_for_user: '',
        error: error.message || 'Failed to query PAI with Cursor'
      };
    }
  }

  /**
   * Combined Fabric + PAI + Cursor workflow
   */
  async executeCombinedWorkflow(
    options: CombinedWorkflowOptions
  ): Promise<CursorAIResponse> {
    try {
      // Load all components
      const pattern = await this.loadFabricPattern(options.pattern_name);
      const agentContext = await this.loadPAIAgent(options.agent_name);
      const contextContent = await this.loadPAIContext(options.context_files);

      // Build comprehensive prompt
      const formattedPrompt = this.buildCombinedPrompt(
        pattern,
        options.input_content,
        agentContext,
        contextContent,
        options.workflow_name
      );

      return {
        success: true,
        formatted_prompt: formattedPrompt,
        metadata: {
          pattern_used: options.pattern_name,
          agent_used: options.agent_name,
          context_files_loaded: options.context_files,
          model_suggested: options.model || 'claude-3-5-sonnet',
          prompt_length: formattedPrompt.length,
          timestamp: new Date().toISOString()
        },
        instructions_for_user: this.generateUserInstructions('combined', options.pattern_name, options.agent_name)
      };

    } catch (error: any) {
      return {
        success: false,
        formatted_prompt: '',
        metadata: {
          prompt_length: 0,
          timestamp: new Date().toISOString()
        },
        instructions_for_user: '',
        error: error.message || 'Failed to execute combined workflow'
      };
    }
  }

  /**
   * Load Fabric pattern from file system
   */
  private async loadFabricPattern(patternName: string): Promise<string> {
    // Try subdirectory structure first (Fabric standard)
    const patternDir = path.join(FABRIC_PATTERNS_BASE, patternName);

    try {
      const systemFile = path.join(patternDir, 'system.md');
      const userFile = path.join(patternDir, 'user.md');

      let patternContent = '';

      // Load system.md (main pattern)
      try {
        const systemContent = await fs.readFile(systemFile, 'utf-8');
        patternContent += systemContent;
      } catch {
        // system.md not found
      }

      // Load user.md (additional instructions)
      try {
        const userContent = await fs.readFile(userFile, 'utf-8');
        if (userContent.trim()) {
          patternContent += '\n\n' + userContent;
        }
      } catch {
        // user.md not found or empty
      }

      if (patternContent) {
        return patternContent;
      }
    } catch {
      // Subdirectory approach failed
    }

    // Try direct .md file
    const patternFile = path.join(FABRIC_PATTERNS_BASE, `${patternName}.md`);
    try {
      return await fs.readFile(patternFile, 'utf-8');
    } catch {
      throw new Error(`Pattern not found: ${patternName}`);
    }
  }

  /**
   * Load PAI agent definition
   */
  private async loadPAIAgent(agentName: string): Promise<string> {
    const agentFile = path.join(PAI_BASE, 'Agents', `${agentName}.md`);

    try {
      const content = await fs.readFile(agentFile, 'utf-8');
      return this.parseAgentForPrompt(content);
    } catch {
      throw new Error(`Agent not found: ${agentName}`);
    }
  }

  /**
   * Load PAI context files
   */
  private async loadPAIContext(contextFiles: string[]): Promise<string> {
    const contextParts: string[] = [];

    for (const contextFile of contextFiles) {
      try {
        // Handle both absolute and relative paths
        let fullPath: string;
        if (path.isAbsolute(contextFile)) {
          fullPath = contextFile;
        } else if (contextFile.startsWith('Integrations/')) {
          fullPath = path.join(JARVIS_ROOT, contextFile);
        } else {
          fullPath = path.join(PAI_BASE, 'Context', contextFile);
        }

        const content = await fs.readFile(fullPath, 'utf-8');
        const fileName = path.basename(contextFile);
        contextParts.push(`## Context: ${fileName}\n\n${content}`);
      } catch (error: any) {
        console.warn(`Warning: Could not load context file ${contextFile}: ${error.message}`);
      }
    }

    return contextParts.join('\n\n');
  }

  /**
   * Parse agent definition for prompt inclusion
   */
  private parseAgentForPrompt(agentContent: string): string {
    const lines = agentContent.split('\n');
    let systemPrompt = '';
    let userInstructions = '';
    let currentSection = '';

    for (const line of lines) {
      if (line.startsWith('## System Prompt')) {
        currentSection = 'system';
        continue;
      } else if (line.startsWith('## User Instructions')) {
        currentSection = 'user';
        continue;
      } else if (line.startsWith('#')) {
        currentSection = '';
        continue;
      }

      if (currentSection === 'system') {
        systemPrompt += line + '\n';
      } else if (currentSection === 'user') {
        userInstructions += line + '\n';
      }
    }

    return `# Agent Context\n\n## System Instructions\n${systemPrompt.trim()}\n\n## User Guidance\n${userInstructions.trim()}`;
  }

  /**
   * Build formatted prompt for Fabric pattern execution
   */
  private buildFabricPrompt(
    pattern: string,
    inputContent: string,
    agentContext: string,
    paiContext: string,
    customInstructions?: string
  ): string {
    const sections: string[] = [];

    // Add agent context if available
    if (agentContext) {
      sections.push(agentContext);
      sections.push('---');
    }

    // Add PAI context if available
    if (paiContext) {
      sections.push('# Background Context\n\n' + paiContext);
      sections.push('---');
    }

    // Add Fabric pattern
    sections.push('# Task Instructions (Fabric Pattern)\n\n' + pattern);
    sections.push('---');

    // Add custom instructions if provided
    if (customInstructions) {
      sections.push('# Additional Instructions\n\n' + customInstructions);
      sections.push('---');
    }

    // Add input content
    sections.push('# Input to Process\n\n' + inputContent);

    return sections.join('\n\n');
  }

  /**
   * Build formatted prompt for PAI query
   */
  private buildPAIPrompt(
    userPrompt: string,
    agentContext: string,
    paiContext: string,
    includeExamples?: boolean
  ): string {
    const sections: string[] = [];

    // Add agent context if available
    if (agentContext) {
      sections.push(agentContext);
      sections.push('---');
    }

    // Add PAI context if available
    if (paiContext) {
      sections.push('# Background Context\n\n' + paiContext);
      sections.push('---');
    }

    // Add user prompt
    sections.push('# User Query\n\n' + userPrompt);

    return sections.join('\n\n');
  }

  /**
   * Build combined prompt (Fabric + PAI + custom)
   */
  private buildCombinedPrompt(
    pattern: string,
    inputContent: string,
    agentContext: string,
    paiContext: string,
    workflowName?: string
  ): string {
    const sections: string[] = [];

    // Add workflow header if specified
    if (workflowName) {
      sections.push(`# Workflow: ${workflowName}\n\n`);
    }

    // Add agent context
    if (agentContext) {
      sections.push(agentContext);
      sections.push('---');
    }

    // Add PAI context
    if (paiContext) {
      sections.push('# Background Context\n\n' + paiContext);
      sections.push('---');
    }

    // Add Fabric pattern
    sections.push('# Task Instructions (Fabric Pattern)\n\n' + pattern);
    sections.push('---');

    // Add input content
    sections.push('# Input to Process\n\n' + inputContent);

    // Add execution note
    sections.push('---');
    sections.push('# Execution Note\n\nPlease execute the above task instructions on the provided input, using the agent context and background context to inform your analysis.');

    return sections.join('\n\n');
  }

  /**
   * Generate user instructions for using the formatted prompt
   */
  private generateUserInstructions(
    type: 'fabric' | 'pai' | 'combined',
    patternOrAgent?: string,
    agent?: string
  ): string {
    const baseInstructions = [
      'The formatted prompt has been prepared for Cursor AI execution.',
      '',
      'To use it:',
      '1. Copy the formatted_prompt from the response',
      '2. Open Cursor Chat or Composer',
      '3. Paste the prompt',
      '4. Cursor AI will execute using its models',
      '5. Review and use the response',
      ''
    ];

    if (type === 'fabric') {
      baseInstructions.push(`Pattern used: ${patternOrAgent}`);
      baseInstructions.push('This pattern provides structured instructions for consistent output.');
    } else if (type === 'pai') {
      baseInstructions.push(`Agent used: ${patternOrAgent}`);
      baseInstructions.push('The agent provides specialized context and expertise.');
    } else if (type === 'combined') {
      baseInstructions.push(`Pattern: ${patternOrAgent}, Agent: ${agent}`);
      baseInstructions.push('This combines Fabric pattern structure with PAI agent expertise.');
    }

    baseInstructions.push('');
    baseInstructions.push('Tip: Save successful prompts as workflows for reuse!');

    return baseInstructions.join('\n');
  }

  /**
   * Get pattern metadata
   */
  async getPatternMetadata(patternName: string): Promise<{
    name: string;
    path: string;
    has_system: boolean;
    has_user: boolean;
    description?: string;
  }> {
    const patternDir = path.join(FABRIC_PATTERNS_BASE, patternName);

    try {
      const files = await fs.readdir(patternDir);
      const hasSystem = files.includes('system.md');
      const hasUser = files.includes('user.md');

      // Try to extract description from system.md
      let description: string | undefined;
      if (hasSystem) {
        const systemContent = await fs.readFile(path.join(patternDir, 'system.md'), 'utf-8');
        const match = systemContent.match(/# IDENTITY and PURPOSE\s*\n\s*(.+)/);
        if (match) {
          description = match[1].trim();
        }
      }

      return {
        name: patternName,
        path: patternDir,
        has_system: hasSystem,
        has_user: hasUser,
        description
      };
    } catch {
      throw new Error(`Pattern not found: ${patternName}`);
    }
  }

  /**
   * List patterns by category
   */
  async listPatternsByCategory(): Promise<{
    categories: Record<string, string[]>;
    total: number;
  }> {
    const patterns = await fs.readdir(FABRIC_PATTERNS_BASE, { withFileTypes: true });

    const categories: Record<string, string[]> = {
      analysis: [],
      extraction: [],
      creation: [],
      improvement: [],
      review: [],
      transformation: [],
      other: []
    };

    for (const pattern of patterns) {
      if (!pattern.isDirectory()) continue;

      const name = pattern.name;

      // Categorize by name prefix
      if (name.startsWith('analyze_')) {
        categories.analysis.push(name);
      } else if (name.startsWith('extract_')) {
        categories.extraction.push(name);
      } else if (name.startsWith('create_')) {
        categories.creation.push(name);
      } else if (name.startsWith('improve_')) {
        categories.improvement.push(name);
      } else if (name.startsWith('review_') || name.startsWith('rate_')) {
        categories.review.push(name);
      } else if (name.startsWith('convert_') || name.includes('to_')) {
        categories.transformation.push(name);
      } else {
        categories.other.push(name);
      }
    }

    const total = Object.values(categories).reduce((sum, arr) => sum + arr.length, 0);

    return { categories, total };
  }

  /**
   * Search patterns by description or use case
   */
  async searchPatterns(query: string): Promise<Array<{
    name: string;
    description: string;
    relevance_score: number;
  }>> {
    const patterns = await fs.readdir(FABRIC_PATTERNS_BASE, { withFileTypes: true });
    const results: Array<{ name: string; description: string; relevance_score: number }> = [];

    const queryLower = query.toLowerCase();

    for (const pattern of patterns) {
      if (!pattern.isDirectory()) continue;

      try {
        const metadata = await this.getPatternMetadata(pattern.name);
        const description = metadata.description || '';

        // Simple relevance scoring
        let score = 0;
        if (pattern.name.toLowerCase().includes(queryLower)) score += 10;
        if (description.toLowerCase().includes(queryLower)) score += 5;

        // Check for keyword matches
        const keywords = queryLower.split(' ');
        for (const keyword of keywords) {
          if (pattern.name.toLowerCase().includes(keyword)) score += 2;
          if (description.toLowerCase().includes(keyword)) score += 1;
        }

        if (score > 0) {
          results.push({
            name: pattern.name,
            description,
            relevance_score: score
          });
        }
      } catch {
        // Skip patterns that can't be read
      }
    }

    // Sort by relevance
    results.sort((a, b) => b.relevance_score - a.relevance_score);

    return results.slice(0, 10); // Top 10 results
  }
}

/**
 * Singleton instance
 */
export const cursorAIBridge = new CursorAIBridge();
