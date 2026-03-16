#!/usr/bin/env node
/**
 * JARVIS Fabric Wrapper
 * Wraps Fabric CLI operations with JARVIS standards
 * Provides error handling, logging, and portability for Fabric pattern execution
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import { exec } from 'child_process';
import { promisify } from 'util';
import * as path from 'path';
import * as fs from 'fs/promises';
import { BaseJARVISWrapper, JARVISWrapperResponse } from './base-wrapper.js';

const execAsync = promisify(exec);

// JARVIS workspace root
const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(process.cwd(), '..');
const FABRIC_PATTERNS_BASE = process.env.FABRIC_PATTERNS_PATH ||
  path.join(JARVIS_ROOT, 'Integrations', 'fabric-mcp-server', 'patterns');

/**
 * Fabric Pattern Execution Options
 */
export interface FabricExecuteOptions {
  pattern_name: string;
  target_path: string;
  options?: Record<string, any>;
  timeout?: number;
}

/**
 * Fabric Pattern List Options
 */
export interface FabricListOptions {
  patterns_path?: string;
}

/**
 * Fabric Pattern Validation Options
 */
export interface FabricValidateOptions {
  pattern_name: string;
  patterns_path?: string;
}

/**
 * JARVIS Fabric Wrapper
 * Provides JARVIS-standardized Fabric pattern execution
 */
export class JARVISFabricWrapper extends BaseJARVISWrapper {
  private fabricPath: string;
  private patternsPath: string;

  constructor() {
    super('Fabric-Wrapper', JARVIS_ROOT);
    this.fabricPath = process.env.FABRIC_PATH || 'fabric';
    this.patternsPath = FABRIC_PATTERNS_BASE;
  }

  /**
   * Validate Fabric installation
   * NOTE: fabric --version hangs (tries to reach API). Use --help instead -
   * it works offline and proves the binary is executable.
   */
  async validateInstallation(): Promise<void> {
    try {
      this.log('info', 'Validating Fabric installation', { fabric_path: this.fabricPath });
      await execAsync(`${this.fabricPath} --help`, { timeout: 5000 });
      this.log('info', 'Fabric installation validated');
    } catch (error: any) {
      this.log('error', 'Fabric not found', {
        fabric_path: this.fabricPath,
        error: error.message
      });
      throw new Error(
        `Fabric not found at ${this.fabricPath}. ` +
        `Install via: pip install fabric-mcp or follow ` +
        `https://github.com/danielmiessler/Fabric installation instructions`
      );
    }
  }

  /**
   * Execute Fabric pattern
   */
  async executePattern(options: FabricExecuteOptions): Promise<JARVISWrapperResponse> {
    try {
      this.log('info', 'Fabric pattern execution initiated', {
        pattern_name: options.pattern_name,
        target_path: options.target_path
      });

      // Validate Fabric installation
      await this.validateInstallation();

      // Locate pattern file
      const patternFile = await this.findPatternFile(options.pattern_name);
      if (!patternFile) {
        throw new Error(`Pattern not found: ${options.pattern_name}`);
      }

      // Validate target path
      const targetPath = this.resolvePath(options.target_path);
      await this.validatePath(targetPath);

      // Build Fabric command
      const command = this.buildFabricCommand(patternFile, targetPath, options.options);

      this.log('info', 'Executing Fabric pattern', {
        command: command.substring(0, 100) + '...',
        pattern: options.pattern_name
      });

      // Execute pattern with timeout
      const timeout = options.timeout || 300000; // 5 minutes default
      const { stdout, stderr } = await execAsync(command, {
        timeout,
        cwd: path.dirname(targetPath),
        env: {
          ...process.env,
          FABRIC_PATTERNS_PATH: this.patternsPath
        }
      });

      this.log('info', 'Fabric pattern executed successfully', {
        pattern_name: options.pattern_name,
        output_length: stdout.length,
        has_warnings: stderr.length > 0
      });

      return this.createSuccessResponse({
        pattern_name: options.pattern_name,
        target_path: options.target_path,
        output: stdout,
        warnings: stderr || null,
        execution_time: new Date().toISOString()
      });
    } catch (error: any) {
      this.log('error', 'Fabric pattern execution failed', {
        pattern_name: options.pattern_name,
        target_path: options.target_path,
        error_code: error.code,
        error_message: error.message
      });

      // Handle timeout specifically
      if (error.code === 'ETIMEDOUT' || error.signal === 'SIGTERM') {
        return this.createErrorResponse(
          'FABRIC_TIMEOUT',
          `Fabric pattern execution timed out after ${options.timeout || 300000}ms`,
          {
            pattern_name: options.pattern_name,
            target_path: options.target_path
          }
        );
      }

      return this.createErrorResponse(
        'FABRIC_EXECUTION_ERROR',
        error.message || 'Error executing Fabric pattern',
        {
          pattern_name: options.pattern_name,
          target_path: options.target_path,
          error_code: error.code
        }
      );
    }
  }

  /**
   * List available Fabric patterns
   */
  async listPatterns(options?: FabricListOptions): Promise<JARVISWrapperResponse> {
    try {
      this.log('info', 'Listing Fabric patterns', {
        patterns_path: options?.patterns_path || this.patternsPath
      });

      const patternsDir = options?.patterns_path
        ? this.resolvePath(options.patterns_path)
        : this.patternsPath;

      // Ensure patterns directory exists
      try {
        await fs.mkdir(patternsDir, { recursive: true });
      } catch {
        // Directory might already exist
      }

      const files = await fs.readdir(patternsDir, { withFileTypes: true });
      const patterns = files
        .filter((f) => f.isFile() && f.name.endsWith('.md'))
        .map((f) => ({
          name: f.name.replace('.md', ''),
          path: path.join(patternsDir, f.name),
          full_name: f.name
        }));

      this.log('info', 'Fabric patterns listed', { count: patterns.length });

      return this.createSuccessResponse({
        patterns_path: patternsDir,
        patterns,
        count: patterns.length
      });
    } catch (error: any) {
      this.log('error', 'Failed to list Fabric patterns', {
        error: error.message,
        patterns_path: options?.patterns_path || this.patternsPath
      });
      return this.createErrorResponse(
        'FABRIC_LIST_ERROR',
        error.message || 'Error listing Fabric patterns',
        { patterns_path: options?.patterns_path || this.patternsPath }
      );
    }
  }

  /**
   * Validate Fabric pattern
   */
  async validatePattern(options: FabricValidateOptions): Promise<JARVISWrapperResponse> {
    try {
      this.log('info', 'Validating Fabric pattern', {
        pattern_name: options.pattern_name
      });

      const patternFile = await this.findPatternFile(
        options.pattern_name,
        options.patterns_path
      );

      if (!patternFile) {
        return this.createErrorResponse(
          'FABRIC_PATTERN_NOT_FOUND',
          `Pattern not found: ${options.pattern_name}`,
          { pattern_name: options.pattern_name }
        );
      }

      // Validate pattern file structure (basic check)
      const content = await fs.readFile(patternFile, 'utf-8');
      const isValid = this.validatePatternStructure(content);

      if (!isValid.valid) {
        return this.createErrorResponse(
          'FABRIC_PATTERN_INVALID',
          `Pattern structure invalid: ${isValid.reason}`,
          {
            pattern_name: options.pattern_name,
            pattern_file: patternFile,
            reason: isValid.reason
          }
        );
      }

      this.log('info', 'Fabric pattern validated', {
        pattern_name: options.pattern_name
      });

      return this.createSuccessResponse({
        pattern_name: options.pattern_name,
        pattern_file: patternFile,
        valid: true
      });
    } catch (error: any) {
      this.log('error', 'Fabric pattern validation failed', {
        pattern_name: options.pattern_name,
        error: error.message
      });
      return this.createErrorResponse(
        'FABRIC_VALIDATION_ERROR',
        error.message || 'Error validating Fabric pattern',
        { pattern_name: options.pattern_name }
      );
    }
  }

  /**
   * Find pattern file by name
   */
  private async findPatternFile(
    patternName: string,
    customPath?: string
  ): Promise<string | null> {
    const patternsDir = customPath
      ? this.resolvePath(customPath)
      : this.patternsPath;

    // Try exact match first
    const exactPath = path.join(patternsDir, `${patternName}.md`);
    try {
      await this.validatePath(exactPath);
      return exactPath;
    } catch {
      // Try case-insensitive search
      const files = await fs.readdir(patternsDir, { withFileTypes: true });
      const match = files.find(
        (f) => f.isFile() &&
        f.name.toLowerCase().replace('.md', '') === patternName.toLowerCase()
      );
      if (match) {
        return path.join(patternsDir, match.name);
      }
    }

    return null;
  }

  /**
   * Build Fabric command
   */
  private buildFabricCommand(
    patternFile: string,
    targetPath: string,
    options?: Record<string, any>
  ): string {
    let command = `${this.fabricPath} --pattern "${patternFile}" --target "${targetPath}"`;

    // Add additional options if provided
    if (options) {
      for (const [key, value] of Object.entries(options)) {
        if (value !== undefined && value !== null) {
          command += ` --${key} "${value}"`;
        }
      }
    }

    return command;
  }

  /**
   * Validate pattern file structure
   */
  private validatePatternStructure(content: string): { valid: boolean; reason?: string } {
    // Basic validation: check for common Fabric pattern markers
    if (!content || content.trim().length === 0) {
      return { valid: false, reason: 'Pattern file is empty' };
    }

    // Check for common Fabric pattern sections
    const hasInstructions = content.includes('##') || content.includes('#');
    if (!hasInstructions) {
      return { valid: false, reason: 'Pattern lacks structure (no headers found)' };
    }

    return { valid: true };
  }
}
