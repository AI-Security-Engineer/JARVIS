/**
 * Model Compatibility Utilities
 * Handles model detection and tool search compatibility for Cursor's auto model selector
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

export interface ModelCompatibilityInfo {
  model: string;
  supportsToolSearch: boolean;
  toolSearchVariant: 'bm25' | 'regex' | null;
  fallbackRequired: boolean;
  detectedAt: string;
}

/**
 * Models that support tool search
 */
const SUPPORTED_MODELS = [
  'claude-sonnet-4-5',
  'claude-opus-4-5',
  'claude-sonnet-4-0',
  'claude-opus-4-0',
  'claude-sonnet-4',
  'claude-opus-4',
  // Handle version variations
  'sonnet-4-5',
  'opus-4-5',
  'sonnet-4-0',
  'opus-4-0',
  'sonnet-4',
  'opus-4'
];

/**
 * Check if a model supports tool search
 */
export function supportsToolSearch(model: string | null | undefined): boolean {
  if (!model) {
    return false;
  }

  const normalizedModel = model.toLowerCase();
  return SUPPORTED_MODELS.some(supported => normalizedModel.includes(supported));
}

/**
 * Get tool search variant for a model
 * Prefers BM25 for better natural language support
 */
export function getToolSearchVariant(model: string | null | undefined): 'bm25' | 'regex' | null {
  if (!supportsToolSearch(model)) {
    return null;
  }

  // Prefer BM25 for natural language queries
  return 'bm25';
}

/**
 * Detect model compatibility and return compatibility info
 */
export function detectModelCompatibility(model: string | null | undefined): ModelCompatibilityInfo {
  const supports = supportsToolSearch(model);
  const variant = getToolSearchVariant(model);

  return {
    model: model || 'unknown',
    supportsToolSearch: supports,
    toolSearchVariant: variant,
    fallbackRequired: !supports,
    detectedAt: new Date().toISOString()
  };
}

/**
 * Check if tool search should be enabled based on model and feature flag
 */
export function shouldEnableToolSearch(
  model: string | null | undefined,
  featureFlag: 'auto' | 'enabled' | 'disabled' = 'auto'
): boolean {
  // Explicit disable
  if (featureFlag === 'disabled') {
    return false;
  }

  // Explicit enable
  if (featureFlag === 'enabled') {
    return true;
  }

  // Auto mode: check model compatibility
  return supportsToolSearch(model);
}

/**
 * Get tool search tool configuration based on model compatibility
 */
export function getToolSearchConfig(
  model: string | null | undefined,
  featureFlag: 'auto' | 'enabled' | 'disabled' = 'auto'
): { enabled: boolean; variant: 'bm25' | 'regex' | null } {
  const enabled = shouldEnableToolSearch(model, featureFlag);
  const variant = enabled ? getToolSearchVariant(model) : null;

  return {
    enabled,
    variant
  };
}

/**
 * Log model compatibility information
 */
export function logModelCompatibility(info: ModelCompatibilityInfo, logger?: any): void {
  // Use structured logger if available, otherwise fallback to console
  if (logger && typeof logger.info === 'function') {
    logger.info(
      "model_compatibility_check",
      `Model compatibility detected: ${info.model}`,
      {
        model: info.model,
        supports_tool_search: info.supportsToolSearch,
        variant: info.toolSearchVariant,
        fallback_required: info.fallbackRequired,
        detected_at: info.detectedAt
      }
    );
  } else {
    // Fallback to console for MCP server logging
    const log = logger || console.error;
    log(`[JARVIS Model Compatibility] Model: ${info.model}`);
    log(`[JARVIS Model Compatibility] Tool Search Supported: ${info.supportsToolSearch}`);
    log(`[JARVIS Model Compatibility] Variant: ${info.toolSearchVariant || 'none'}`);
    log(`[JARVIS Model Compatibility] Fallback Required: ${info.fallbackRequired}`);
  }
}

/**
 * Get feature flag from environment variable
 */
export function getFeatureFlagFromEnv(): 'auto' | 'enabled' | 'disabled' {
  const flag = process.env.JARVIS_TOOL_SEARCH_ENABLED?.toLowerCase();

  if (flag === 'true' || flag === 'enabled' || flag === '1') {
    return 'enabled';
  }

  if (flag === 'false' || flag === 'disabled' || flag === '0') {
    return 'disabled';
  }

  return 'auto';
}

/**
 * Extract model name from various sources
 * Attempts to detect model from Cursor context or API response
 */
export function extractModelName(source: string | null | undefined): string | null {
  if (!source) {
    return null;
  }

  // Try to extract model name from common patterns
  // Match full model names with version numbers (e.g., claude-sonnet-4-5, claude-opus-4-0)
  const patterns = [
    /claude-(sonnet|opus)-[\d.-]+/i,  // Match claude-sonnet-4-5, claude-opus-4.0, etc.
    /(sonnet|opus)-[\d.-]+/i,          // Match sonnet-4-5, opus-4.0, etc.
    /model["\s:=]+([\w-]+)/i           // Match model: claude-opus-4-5
  ];

  for (const pattern of patterns) {
    const match = source.match(pattern);
    if (match) {
      // For the third pattern, use the captured group
      const result = pattern === patterns[2] ? match[1] : match[0];
      return result.toLowerCase();
    }
  }

  return source.toLowerCase();
}
