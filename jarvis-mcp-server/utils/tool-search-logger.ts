/**
 * Tool Search Logger
 * Structured logging for tool search operations
 * Aligned with jarvis_common.logging patterns
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (DETECT), FFIEC
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as utils from "../utils.js";

export enum LogLevel {
  DEBUG = "DEBUG",
  INFO = "INFO",
  WARN = "WARN",
  ERROR = "ERROR",
  CRITICAL = "CRITICAL"
}

export interface LogEntry {
  timestamp: string;
  level: LogLevel;
  operation: string;
  message: string;
  context?: Record<string, any>;
  category?: string;
  correlation_id?: string;
}

export class ToolSearchLogger {
  private contextName: string;
  private logDir: string;
  private correlationId: string;
  private logLevel: LogLevel;

  constructor(contextName: string = "tool-search", logLevel: LogLevel = LogLevel.INFO) {
    this.contextName = contextName;
    this.logLevel = logLevel;
    this.correlationId = this.generateCorrelationId();
    this.logDir = path.join(utils.JARVIS_ROOT, "data", "tool-search-logs");
    this.ensureLogDirectory();
  }

  private generateCorrelationId(): string {
    return `ts-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  private async ensureLogDirectory(): Promise<void> {
    try {
      await fs.mkdir(this.logDir, { recursive: true });
    } catch (error) {
      // Fallback to stderr if directory creation fails
      console.error(`[JARVIS] Failed to create log directory: ${error}`);
    }
  }

  private sanitizeLogData(data: any): any {
    if (!data || typeof data !== 'object') {
      return data;
    }

    const sanitized = { ...data };
    const sensitiveKeys = ['password', 'token', 'secret', 'key', 'credential', 'auth'];

    for (const key in sanitized) {
      const lowerKey = key.toLowerCase();
      if (sensitiveKeys.some(sk => lowerKey.includes(sk))) {
        sanitized[key] = '[REDACTED]';
      } else if (typeof sanitized[key] === 'object') {
        sanitized[key] = this.sanitizeLogData(sanitized[key]);
      }
    }

    return sanitized;
  }

  private shouldLog(level: LogLevel): boolean {
    const levels = [LogLevel.DEBUG, LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR, LogLevel.CRITICAL];
    const currentIndex = levels.indexOf(this.logLevel);
    const messageIndex = levels.indexOf(level);
    return messageIndex >= currentIndex;
  }

  private async writeLog(entry: LogEntry): Promise<void> {
    if (!this.shouldLog(entry.level)) {
      return;
    }

    // Sanitize context data
    if (entry.context) {
      entry.context = this.sanitizeLogData(entry.context);
    }

    // Add correlation ID if not present
    if (!entry.correlation_id) {
      entry.correlation_id = this.correlationId;
    }

    // Write to file (async, non-blocking)
    const logFile = path.join(this.logDir, `tool-search-${new Date().toISOString().split('T')[0]}.log`);
    const logLine = JSON.stringify(entry) + '\n';

    try {
      await fs.appendFile(logFile, logLine, 'utf-8');
    } catch (error) {
      // Fallback to stderr if file write fails
      console.error(`[JARVIS Logger Error] ${error}`);
      console.error(JSON.stringify(entry));
    }

    // Also log to stderr for MCP server visibility
    if (entry.level === LogLevel.ERROR || entry.level === LogLevel.CRITICAL) {
      console.error(`[${entry.level}] ${entry.operation}: ${entry.message}`);
    }
  }

  log(level: LogLevel, operation: string, message: string, context?: Record<string, any>, category: string = "operations"): void {
    const entry: LogEntry = {
      timestamp: new Date().toISOString(),
      level,
      operation,
      message,
      context,
      category,
      correlation_id: this.correlationId
    };

    // Write asynchronously (fire and forget)
    this.writeLog(entry).catch(err => {
      console.error(`[JARVIS Logger] Failed to write log: ${err}`);
    });
  }

  debug(operation: string, message: string, context?: Record<string, any>): void {
    this.log(LogLevel.DEBUG, operation, message, context, "debug");
  }

  info(operation: string, message: string, context?: Record<string, any>): void {
    this.log(LogLevel.INFO, operation, message, context, "operations");
  }

  warn(operation: string, message: string, context?: Record<string, any>): void {
    this.log(LogLevel.WARN, operation, message, context, "warnings");
  }

  error(operation: string, message: string, context?: Record<string, any>): void {
    this.log(LogLevel.ERROR, operation, message, context, "errors");
  }

  critical(operation: string, message: string, context?: Record<string, any>): void {
    this.log(LogLevel.CRITICAL, operation, message, context, "critical");
  }

  setCorrelationId(correlationId: string): void {
    this.correlationId = correlationId;
  }

  getCorrelationId(): string {
    return this.correlationId;
  }
}

// Singleton instance for tool search operations
let defaultLogger: ToolSearchLogger | null = null;

export function getToolSearchLogger(contextName?: string): ToolSearchLogger {
  if (!defaultLogger) {
    const logLevel = (process.env.JARVIS_LOG_LEVEL?.toUpperCase() as LogLevel) || LogLevel.INFO;
    defaultLogger = new ToolSearchLogger(contextName || "tool-search", logLevel);
  }
  return defaultLogger;
}
