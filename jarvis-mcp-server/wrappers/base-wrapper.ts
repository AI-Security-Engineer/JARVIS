#!/usr/bin/env node
/**
 * JARVIS Base Wrapper
 * Base class for all Miessler workflow wrappers
 * Ensures JARVIS code quality standards (error handling, logging, portability)
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as path from 'path';
import * as fs from 'fs/promises';

// JARVIS workspace root
const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(process.cwd(), '..');

/**
 * Base wrapper interface for all Miessler workflow integrations
 */
export interface JARVISWrapperResponse<T = any> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: any;
    timestamp: string;
  };
  timestamp: string;
}

/**
 * Base wrapper class providing common functionality
 */
export abstract class BaseJARVISWrapper {
  protected wrapperName: string;
  protected basePath: string;

  constructor(wrapperName: string, basePath?: string) {
    this.wrapperName = wrapperName;
    this.basePath = basePath || JARVIS_ROOT;
  }

  /**
   * Validate path exists
   */
  protected async validatePath(filePath: string): Promise<void> {
    try {
      await fs.access(filePath);
    } catch (error) {
      throw new Error(`Path not found: ${filePath}`);
    }
  }

  /**
   * Resolve path with environment variable support
   */
  protected resolvePath(relativePath: string): string {
    if (path.isAbsolute(relativePath)) {
      return relativePath;
    }
    return path.join(this.basePath, relativePath);
  }

  /**
   * Create success response
   */
  protected createSuccessResponse<T>(data: T): JARVISWrapperResponse<T> {
    return {
      success: true,
      data,
      timestamp: new Date().toISOString()
    };
  }

  /**
   * Create error response
   */
  protected createErrorResponse(
    code: string,
    message: string,
    details?: any
  ): JARVISWrapperResponse {
    return {
      success: false,
      error: {
        code,
        message,
        details,
        timestamp: new Date().toISOString()
      },
      timestamp: new Date().toISOString()
    };
  }

  /**
   * Log operation (placeholder - will integrate with JarvisLogger)
   */
  protected log(level: 'info' | 'error' | 'warn', message: string, metadata?: any): void {
    // TODO: Integrate with JarvisLogger
    const logEntry = {
      timestamp: new Date().toISOString(),
      wrapper: this.wrapperName,
      level,
      message,
      ...metadata
    };
    console.error(`[${level.toUpperCase()}] ${this.wrapperName}: ${message}`, metadata || '');
  }
}
