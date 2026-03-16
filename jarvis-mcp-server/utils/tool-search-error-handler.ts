/**
 * Tool Search Error Handler
 * Comprehensive error handling with recovery strategies
 * Aligned with jarvis_common.error_control patterns
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 * @compliance NIST CSF 2.0 (RESPOND, RECOVER), FFIEC
 */

import { ToolSearchLogger, LogLevel, getToolSearchLogger } from "./tool-search-logger.js";

export enum ErrorCode {
  MODEL_COMPATIBILITY_ERROR = "MODEL_COMPATIBILITY_ERROR",
  TOOL_SEARCH_ERROR = "TOOL_SEARCH_ERROR",
  TOOL_DISCOVERY_ERROR = "TOOL_DISCOVERY_ERROR",
  CONFIGURATION_ERROR = "CONFIGURATION_ERROR",
  TAXONOMY_ERROR = "TAXONOMY_ERROR",
  UNKNOWN_ERROR = "UNKNOWN_ERROR"
}

export interface ErrorContext {
  error_type: string;
  error_code: ErrorCode;
  message: string;
  context?: Record<string, any>;
  timestamp: string;
  recovery_action?: string;
  stack_trace?: string;
}

export class ToolSearchError extends Error {
  errorCode: ErrorCode;
  context: Record<string, any>;
  recoveryAction?: string;

  constructor(
    message: string,
    errorCode: ErrorCode,
    context?: Record<string, any>,
    recoveryAction?: string
  ) {
    super(message);
    this.name = "ToolSearchError";
    this.errorCode = errorCode;
    this.context = context || {};
    this.recoveryAction = recoveryAction;
  }
}

export class ToolSearchErrorHandler {
  private logger: ToolSearchLogger;
  private errorCount: number = 0;
  private errors: ErrorContext[] = [];

  constructor(logger?: ToolSearchLogger) {
    this.logger = logger || getToolSearchLogger("error-handler");
  }

  handleError(
    error: Error | ToolSearchError,
    operation: string,
    context?: Record<string, any>
  ): ErrorContext {
    this.errorCount++;

    const errorContext: ErrorContext = {
      error_type: error.constructor.name,
      error_code: error instanceof ToolSearchError ? error.errorCode : ErrorCode.UNKNOWN_ERROR,
      message: error.message,
      context: { ...context, ...(error instanceof ToolSearchError ? error.context : {}) },
      timestamp: new Date().toISOString(),
      recovery_action: error instanceof ToolSearchError ? error.recoveryAction : undefined,
      stack_trace: process.env.NODE_ENV === 'development' ? error.stack : undefined
    };

    this.errors.push(errorContext);

    // Log error
    this.logger.error(
      operation,
      `Error in ${operation}: ${error.message}`,
      {
        error_code: errorContext.error_code,
        error_type: errorContext.error_type,
        recovery_action: errorContext.recovery_action,
        ...errorContext.context
      }
    );

    return errorContext;
  }

  handleWithRecovery<T>(
    operation: string,
    fn: () => Promise<T>,
    recoveryFn?: (error: Error) => Promise<T>,
    context?: Record<string, any>
  ): Promise<T> {
    return fn().catch(async (error: Error) => {
      const errorContext = this.handleError(error, operation, context);

      // Try recovery if recovery function provided
      if (recoveryFn && errorContext.recovery_action) {
        try {
          this.logger.info(
            operation,
            `Attempting recovery: ${errorContext.recovery_action}`,
            { error_code: errorContext.error_code }
          );

          const result = await recoveryFn(error);

          this.logger.info(
            operation,
            `Recovery successful: ${errorContext.recovery_action}`,
            { error_code: errorContext.error_code }
          );

          return result;
        } catch (recoveryError) {
          this.logger.error(
            operation,
            `Recovery failed: ${recoveryError instanceof Error ? recoveryError.message : String(recoveryError)}`,
            {
              original_error: errorContext.message,
              recovery_error: recoveryError instanceof Error ? recoveryError.message : String(recoveryError)
            }
          );
          throw recoveryError;
        }
      }

      // Re-throw if no recovery or recovery failed
      throw error;
    });
  }

  getErrorCount(): number {
    return this.errorCount;
  }

  getErrors(): ErrorContext[] {
    return [...this.errors];
  }

  getRecentErrors(count: number = 10): ErrorContext[] {
    return this.errors.slice(-count);
  }

  reset(): void {
    this.errorCount = 0;
    this.errors = [];
  }

  // Recovery strategies
  static createModelCompatibilityRecovery(): (error: Error) => Promise<any> {
    return async (error: Error) => {
      // Fallback to synchronous tool loading
      return {
        fallback: true,
        message: "Falling back to synchronous tool loading due to model compatibility issue",
        original_error: error.message
      };
    };
  }

  static createToolSearchFailureRecovery(): (error: Error) => Promise<any> {
    return async (error: Error) => {
      // Fallback to synchronous tool loading
      return {
        fallback: true,
        message: "Falling back to synchronous tool loading due to tool search failure",
        original_error: error.message
      };
    };
  }

  static createTaxonomyLoadRecovery(): (error: Error) => Promise<any> {
    return async (error: Error) => {
      // Use default taxonomy
      return {
        fallback: true,
        message: "Using default taxonomy due to load failure",
        default_taxonomy: {
          always_loaded_tools: [
            "jarvis_read_file",
            "jarvis_write_file",
            "jarvis_get_current_time",
            "jarvis_list_directory",
            "jarvis_web_search"
          ]
        },
        original_error: error.message
      };
    };
  }
}
