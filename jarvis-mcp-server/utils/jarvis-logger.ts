#!/usr/bin/env node
/**
 * JARVIS Logger for TypeScript/Node.js
 * Implements structured JSON logging with secret redaction
 * Compatible with Python logging_utility.py structure
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { randomUUID } from 'crypto';
import { hostname } from 'os';

// Framework constants
const SCHEMA_VERSION = '1.0.0';

export enum LogLevel {
  DEBUG = 'DEBUG',
  INFO = 'INFO',
  WARN = 'WARN',
  ERROR = 'ERROR',
  CRITICAL = 'CRITICAL'
}

interface LogEntry {
  log_id: string;
  timestamp: string;
  schema_version: string;
  node: string;
  component: string;
  level: string;
  operation: string;
  message: string;
  context?: any;
}

export class JarvisLogger {
  private nodeName: string;
  private level: LogLevel;
  private contextName: string;
  private logDirs: {
    operations: string;
    errors: string;
    audit: string;
  };
  private redactionPatterns: Array<[RegExp, string]>;

  constructor(
    nodeName?: string,
    logLevel: LogLevel = LogLevel.INFO,
    contextName: string = 'default',
    jarvisRoot?: string
  ) {
    this.nodeName = nodeName || hostname();
    this.level = logLevel;
    this.contextName = contextName;

    // Determine log directory base
    const root = jarvisRoot || process.env.JARVIS_ROOT || path.resolve(process.cwd(), '..');
    const logDirBase = path.join(root, 'Shared-Outputs', 'logs');

    this.logDirs = {
      operations: path.join(logDirBase, 'operations'),
      errors: path.join(logDirBase, 'errors'),
      audit: path.join(logDirBase, 'audit')
    };

    // Compile redaction patterns (matching Python logger)
    this.redactionPatterns = [
      [new RegExp('ghp_[a-zA-Z0-9]+'), '[REDACTED_GITHUB_TOKEN]'],
      [new RegExp('github_pat_[a-zA-Z0-9_]+'), '[REDACTED_GITHUB_PAT]'],
      [new RegExp('sk-[a-zA-Z0-9]{20,}'), '[REDACTED_OPENAI_KEY]'],
      [new RegExp('xox[bpa]-[a-zA-Z0-9-]+'), '[REDACTED_SLACK_TOKEN]'],
      [new RegExp('Bearer [a-zA-Z0-9\\-\\._~+/]+=*'), 'Bearer [REDACTED_TOKEN]'],
      [new RegExp('(password|secret|key|token)\\s*[:=]\\s*["\']?([^"\']+)["\']?', 'gi'), '$1: [REDACTED]']
    ];

    // Ensure log directories exist
    this.ensureLogDirs();
  }

  private async ensureLogDirs(): Promise<void> {
    try {
      await fs.mkdir(this.logDirs.operations, { recursive: true });
      await fs.mkdir(this.logDirs.errors, { recursive: true });
      await fs.mkdir(this.logDirs.audit, { recursive: true });
    } catch (error) {
      // If directory creation fails, log to stderr but don't throw
      console.error(`[JarvisLogger] Failed to create log directories: ${error}`);
    }
  }

  private redact(text: string): string {
    if (typeof text !== 'string') {
      return text;
    }
    let redacted = text;
    for (const [pattern, replacement] of this.redactionPatterns) {
      redacted = redacted.replace(pattern, replacement);
    }
    return redacted;
  }

  private redactContext(context: any): any {
    if (context === null || context === undefined) {
      return context;
    }
    if (typeof context === 'string') {
      return this.redact(context);
    }
    if (Array.isArray(context)) {
      return context.map(item => this.redactContext(item));
    }
    if (typeof context === 'object') {
      const redacted: any = {};
      for (const [key, value] of Object.entries(context)) {
        redacted[key] = this.redactContext(value);
      }
      return redacted;
    }
    return context;
  }

  private getLogFilePath(category: 'operations' | 'errors' | 'audit' = 'operations'): string {
    const dateStr = new Date().toISOString().split('T')[0];
    const dir = this.logDirs[category] || this.logDirs.operations;
    return path.join(dir, `${this.nodeName}_${dateStr}.jsonl`);
  }

  private async writeToFile(filePath: string, entry: LogEntry): Promise<void> {
    try {
      const line = JSON.stringify(entry) + '\n';
      await fs.appendFile(filePath, line, 'utf-8');
    } catch (error) {
      // Fallback to stderr if logging fails
      console.error(`[JarvisLogger] Failed to write log entry: ${error}`);
      console.error(`[JarvisLogger] Entry: ${JSON.stringify(entry)}`);
    }
  }

  /**
   * Write a structured log entry
   */
  async log(
    level: LogLevel | string,
    operation: string,
    message: string,
    context?: any,
    category: 'operations' | 'errors' | 'audit' = 'operations'
  ): Promise<void> {
    // Convert string level to enum if needed
    let logLevel: LogLevel;
    if (typeof level === 'string') {
      try {
        logLevel = LogLevel[level as keyof typeof LogLevel];
      } catch {
        logLevel = LogLevel.INFO;
      }
    } else {
      logLevel = level;
    }

    // Level filtering
    if (this.level !== LogLevel.DEBUG && logLevel === LogLevel.DEBUG) {
      return;
    }

    const timestamp = new Date().toISOString();

    const entry: LogEntry = {
      log_id: randomUUID(),
      timestamp,
      schema_version: SCHEMA_VERSION,
      node: this.nodeName,
      component: this.contextName,
      level: logLevel,
      operation,
      message: this.redact(message),
      context: context ? this.redactContext(context) : undefined
    };

    // Write to operations log
    const operationsPath = this.getLogFilePath('operations');
    await this.writeToFile(operationsPath, entry);

    // If ERROR or CRITICAL, also write to errors log
    if (logLevel === LogLevel.ERROR || logLevel === LogLevel.CRITICAL) {
      const errorsPath = this.getLogFilePath('errors');
      await this.writeToFile(errorsPath, entry);
    }
  }

  /**
   * Log debug message
   */
  async debug(operation: string, message: string, context?: any): Promise<void> {
    await this.log(LogLevel.DEBUG, operation, message, context);
  }

  /**
   * Log info message
   */
  async info(operation: string, message: string, context?: any): Promise<void> {
    await this.log(LogLevel.INFO, operation, message, context);
  }

  /**
   * Log warning message
   */
  async warning(operation: string, message: string, context?: any): Promise<void> {
    await this.log(LogLevel.WARN, operation, message, context);
  }

  /**
   * Log error message
   */
  async error(operation: string, message: string, context?: any): Promise<void> {
    await this.log(LogLevel.ERROR, operation, message, context);
  }

  /**
   * Log critical message
   */
  async critical(operation: string, message: string, context?: any): Promise<void> {
    await this.log(LogLevel.CRITICAL, operation, message, context);
  }
}
