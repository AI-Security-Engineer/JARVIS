#!/usr/bin/env node
/**
 * JARVIS PAI Wrapper
 * Wraps Personal AI Infrastructure operations with JARVIS standards
 * Enhances existing PAI implementation with error handling, logging, and portability
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { BaseJARVISWrapper, JARVISWrapperResponse } from './base-wrapper.js';

// JARVIS workspace root
const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(process.cwd(), '..');
const PAI_BASE = path.join(JARVIS_ROOT, 'Integrations', 'PAI');

/**
 * PAI Query Options
 */
export interface PAIQueryOptions {
  prompt: string;
  agent_name?: string;
  context_files?: string[];
  model?: string;
  prefer_cursor?: boolean;
  prefer_local?: boolean;
  prefer_netbird?: boolean;
}

/**
 * PAI Context Management Options
 */
export interface PAIContextOptions {
  action: 'read' | 'write' | 'list' | 'switch';
  context_path?: string;
  content?: string;
  context_type?: 'work' | 'personal' | 'custom';
}

/**
 * PAI Agent Management Options
 */
export interface PAIAgentOptions {
  action: 'list' | 'load' | 'create';
  agent_name?: string;
  agent_content?: string;
}

/**
 * JARVIS PAI Wrapper
 * Enhances PAI operations with JARVIS code quality standards
 */
export class JARVISPAIWrapper extends BaseJARVISWrapper {
  private router: any;

  constructor() {
    super('PAI-Wrapper', JARVIS_ROOT);
  }

  /**
   * Initialize PAI router
   */
  async initializeRouter(): Promise<void> {
    try {
      const modelRouterPath = path.join(PAI_BASE, 'model_router.js');
      const fileUrl = 'file://' + modelRouterPath;
      const routerModule = await import(fileUrl);
      this.router = new routerModule.ModelRouter();
      await this.router.loadConfig();
      this.log('info', 'PAI Model Router initialized');
    } catch (error: any) {
      this.log('error', 'Failed to initialize router', { error: error.message });
      // Create minimal fallback router
      this.router = {
        route: async () => ({
          host: {
            name: 'local_primary',
            type: 'local',
            base_url: 'http://10.20.30.12:8001',
            timeout: 30000
          },
          endpoint: 'http://10.20.30.12:8001',
          method: 'http',
          fallback_hosts: []
        }),
        isInCursor: () => false,
        getAvailableHosts: () => [],
        loadConfig: async () => {}
      };
    }
  }

  /**
   * Query AI with PAI context
   */
  async queryAI(options: PAIQueryOptions): Promise<JARVISWrapperResponse> {
    try {
      this.log('info', 'PAI query initiated', {
        prompt_length: options.prompt.length,
        agent: options.agent_name,
        context_files: options.context_files?.length || 0
      });

      // Ensure router is initialized
      if (!this.router) {
        await this.initializeRouter();
      }

      // Load agent context if specified
      let systemPrompt = '';
      let userInstructions = '';
      let contextContent = '';

      if (options.agent_name) {
        const agentFile = path.join(PAI_BASE, 'Agents', `${options.agent_name}.md`);
        try {
          await this.validatePath(agentFile);
          const agentContent = await fs.readFile(agentFile, 'utf-8');
          const sections = this.parseAgentDefinition(agentContent);
          systemPrompt = sections.systemPrompt;
          userInstructions = sections.userInstructions;
        } catch (error: any) {
          this.log('warn', 'Agent not found, continuing without agent context', {
            agent_name: options.agent_name,
            error: error.message
          });
        }
      }

      // Load context files
      const contextBase = path.join(PAI_BASE, 'Context');
      for (const contextFile of options.context_files || []) {
        try {
          const fullPath = this.resolvePath(contextFile);
          const content = await fs.readFile(fullPath, 'utf-8');
          contextContent += `\n\n## Context: ${path.basename(contextFile)}\n${content}`;
        } catch (error: any) {
          this.log('warn', 'Context file not found, skipping', {
            context_file: contextFile,
            error: error.message
          });
        }
      }

      // Build full prompt
      const fullPrompt = [
        systemPrompt ? `## System Instructions\n${systemPrompt}\n` : '',
        userInstructions ? `## User Instructions\n${userInstructions}\n` : '',
        contextContent ? `## Context\n${contextContent}\n` : '',
        `## User Query\n${options.prompt}`
      ]
        .filter(Boolean)
        .join('\n');

      // Route to appropriate host
      const routingResult = await this.router.route({
        prompt: fullPrompt,
        model: options.model,
        prefer_cursor: options.prefer_cursor ?? this.router.isInCursor(),
        prefer_local: options.prefer_local ?? !this.router.isInCursor(),
        prefer_netbird: options.prefer_netbird ?? false
      });

      // Query AI host
      if (routingResult.method === 'mcp' && this.router.isInCursor()) {
        return this.createSuccessResponse({
          routed_to: 'cursor',
          method: 'mcp',
          note: 'Cursor MCP integration - use Cursor\'s AI tools directly',
          fallback_hosts: routingResult.fallback_hosts?.map((h: any) => h.name)
        });
      }

      // HTTP query
      const endpoint = routingResult.endpoint;
      const response = await fetch(`${endpoint}/v1/chat/completions`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          model: options.model || 'default',
          messages: [
            ...(systemPrompt ? [{ role: 'system', content: systemPrompt }] : []),
            { role: 'user', content: fullPrompt }
          ],
          temperature: 0.7,
          max_tokens: 2000
        }),
        signal: AbortSignal.timeout(routingResult.host.timeout || 30000)
      });

      if (!response.ok) {
        // Try fallback hosts
        if (routingResult.fallback_hosts && routingResult.fallback_hosts.length > 0) {
          const fallbackHost = routingResult.fallback_hosts[0];
          if (fallbackHost.base_url) {
            try {
              const fallbackResponse = await fetch(`${fallbackHost.base_url}/v1/chat/completions`, {
                method: 'POST',
                headers: {
                  'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                  model: options.model || 'default',
                  messages: [
                    ...(systemPrompt ? [{ role: 'system', content: systemPrompt }] : []),
                    { role: 'user', content: fullPrompt }
                  ],
                  temperature: 0.7,
                  max_tokens: 2000
                }),
                signal: AbortSignal.timeout(fallbackHost.timeout || 30000)
              });

              if (fallbackResponse.ok) {
                const fallbackData = await fallbackResponse.json();
                const aiResponse = fallbackData.choices?.[0]?.message?.content || 'No response';

                this.log('info', 'PAI query successful (fallback host)', {
                  host_used: fallbackHost.name,
                  primary_host_failed: routingResult.host.name
                });

                return this.createSuccessResponse({
                  response: aiResponse,
                  model: fallbackData.model,
                  usage: fallbackData.usage,
                  agent_used: options.agent_name || null,
                  context_files_used: options.context_files,
                  host_used: fallbackHost.name,
                  primary_host_failed: routingResult.host.name
                });
              }
            } catch (fallbackError: any) {
              this.log('error', 'Fallback host also failed', {
                fallback_host: fallbackHost.name,
                error: fallbackError.message
              });
            }
          }
        }

        const errorText = await response.text();
        throw new Error(`AI request failed: ${response.status} ${response.statusText} - ${errorText}`);
      }

      const data = await response.json();
      const aiResponse = data.choices?.[0]?.message?.content || 'No response';

      this.log('info', 'PAI query successful', {
        response_length: aiResponse.length,
        model: data.model,
        host_used: routingResult.host.name
      });

      return this.createSuccessResponse({
        response: aiResponse,
        model: data.model,
        usage: data.usage,
        agent_used: options.agent_name || null,
        context_files_used: options.context_files,
        host_used: routingResult.host.name,
        host_type: routingResult.host.type
      });
    } catch (error: any) {
      this.log('error', 'PAI query failed', {
        error_code: error.code,
        error_message: error.message,
        agent: options.agent_name,
        context_files: options.context_files
      });

      return this.createErrorResponse(
        error.code || 'PAI_QUERY_ERROR',
        error.message || 'Error querying PAI',
        {
          agent: options.agent_name,
          context_files: options.context_files
        }
      );
    }
  }

  /**
   * Manage PAI context
   */
  async manageContext(options: PAIContextOptions): Promise<JARVISWrapperResponse> {
    try {
      this.log('info', 'PAI context management', { action: options.action });

      const contextBase = path.join(PAI_BASE, 'Context');

      switch (options.action) {
        case 'read': {
          if (!options.context_path) {
            throw new Error('context_path required for read');
          }
          const fullPath = this.resolvePath(options.context_path);
          await this.validatePath(fullPath);
          const fileContent = await fs.readFile(fullPath, 'utf-8');
          return this.createSuccessResponse({
            path: options.context_path,
            content: fileContent
          });
        }

        case 'write': {
          if (!options.context_path || !options.content) {
            throw new Error('context_path and content required for write');
          }
          const fullPath = this.resolvePath(options.context_path);
          await fs.mkdir(path.dirname(fullPath), { recursive: true });
          await fs.writeFile(fullPath, options.content, 'utf-8');
          this.log('info', 'Context file written', { path: options.context_path });
          return this.createSuccessResponse({
            path: options.context_path,
            written: true
          });
        }

        case 'list': {
          const contextType = options.context_type || 'work';
          const contextDir = path.join(
            contextBase,
            contextType.charAt(0).toUpperCase() + contextType.slice(1)
          );
          try {
            const files = await fs.readdir(contextDir, {
              recursive: true,
              withFileTypes: true
            });
            const contextFiles = files
              .filter((f) => f.isFile() && f.name.endsWith('.md'))
              .map((f) => path.relative(contextBase, path.join(f.path, f.name)));
            return this.createSuccessResponse({
              context_type: contextType,
              files: contextFiles
            });
          } catch {
            return this.createSuccessResponse({
              context_type: contextType,
              files: []
            });
          }
        }

        case 'switch': {
          if (!options.context_type) {
            throw new Error('context_type required for switch');
          }
          const currentContextFile = path.join(PAI_BASE, '.current-context');
          await fs.writeFile(currentContextFile, options.context_type, 'utf-8');
          this.log('info', 'Context switched', { context_type: options.context_type });
          return this.createSuccessResponse({
            active_context: options.context_type
          });
        }

        default:
          throw new Error(`Unknown action: ${options.action}`);
      }
    } catch (error: any) {
      this.log('error', 'PAI context management failed', {
        action: options.action,
        error: error.message
      });
      return this.createErrorResponse(
        'PAI_CONTEXT_ERROR',
        error.message || 'Error managing PAI context',
        { action: options.action }
      );
    }
  }

  /**
   * Manage PAI agents
   */
  async manageAgent(options: PAIAgentOptions): Promise<JARVISWrapperResponse> {
    try {
      this.log('info', 'PAI agent management', { action: options.action });

      const agentsDir = path.join(PAI_BASE, 'Agents');

      switch (options.action) {
        case 'list': {
          const files = await fs.readdir(agentsDir);
          const agents = files
            .filter((f) => f.endsWith('.md') && f !== 'README.md')
            .map((f) => f.replace('.md', ''));
          return this.createSuccessResponse({ agents });
        }

        case 'load': {
          if (!options.agent_name) {
            throw new Error('agent_name required for load');
          }
          const agentFile = path.join(agentsDir, `${options.agent_name}.md`);
          await this.validatePath(agentFile);
          const content = await fs.readFile(agentFile, 'utf-8');
          return this.createSuccessResponse({
            agent_name: options.agent_name,
            content
          });
        }

        case 'create': {
          if (!options.agent_name || !options.agent_content) {
            throw new Error('agent_name and agent_content required for create');
          }
          const agentFile = path.join(agentsDir, `${options.agent_name}.md`);
          await fs.writeFile(agentFile, options.agent_content, 'utf-8');
          this.log('info', 'Agent created', { agent_name: options.agent_name });
          return this.createSuccessResponse({
            agent_name: options.agent_name,
            created: true
          });
        }

        default:
          throw new Error(`Unknown action: ${options.action}`);
      }
    } catch (error: any) {
      this.log('error', 'PAI agent management failed', {
        action: options.action,
        error: error.message
      });
      return this.createErrorResponse(
        'PAI_AGENT_ERROR',
        error.message || 'Error managing PAI agent',
        { action: options.action, agent_name: options.agent_name }
      );
    }
  }

  /**
   * List available AI hosts
   */
  async listHosts(): Promise<JARVISWrapperResponse> {
    try {
      if (!this.router) {
        await this.initializeRouter();
      }
      await this.router.loadConfig();
      const hosts = this.router.getAvailableHosts();

      return this.createSuccessResponse({
        in_cursor: this.router.isInCursor(),
        available_hosts: hosts.map((h: any) => ({
          name: h.name,
          type: h.type,
          priority: h.priority,
          health_status: h.health_status,
          base_url: h.base_url,
          models: h.models,
          capabilities: h.capabilities
        }))
      });
    } catch (error: any) {
      this.log('error', 'Failed to list hosts', { error: error.message });
      return this.createErrorResponse(
        'PAI_HOST_LIST_ERROR',
        error.message || 'Error listing AI hosts'
      );
    }
  }

  /**
   * Parse agent definition markdown
   */
  private parseAgentDefinition(content: string): {
    systemPrompt: string;
    userInstructions: string;
  } {
    const lines = content.split('\n');
    let currentSection = '';
    const sections: Record<string, string[]> = {
      systemPrompt: [],
      userInstructions: []
    };

    for (const line of lines) {
      if (line.startsWith('## System Prompt')) {
        currentSection = 'systemPrompt';
        continue;
      } else if (line.startsWith('## User Instructions')) {
        currentSection = 'userInstructions';
        continue;
      } else if (line.startsWith('#')) {
        currentSection = '';
        continue;
      }

      if (currentSection && sections[currentSection as keyof typeof sections]) {
        sections[currentSection as keyof typeof sections].push(line);
      }
    }

    return {
      systemPrompt: sections.systemPrompt.join('\n').trim(),
      userInstructions: sections.userInstructions.join('\n').trim()
    };
  }
}
