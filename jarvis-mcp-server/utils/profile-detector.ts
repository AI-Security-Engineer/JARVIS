/**
 * Intelligent Profile Detection
 * Automatically detects the most appropriate tool profile based on context analysis
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as yaml from "yaml";
import * as utils from "../utils.js";
import { ToolSearchLogger, getToolSearchLogger } from "./tool-search-logger.js";
import { loadProfilesConfig } from "./tool-filter.js";
import type { ToolProfilesConfig, ToolProfile } from "./tool-filter.js";

const logger = getToolSearchLogger("profile-detector");

interface ProfileSuggestion {
  profile: string;
  confidence: number; // 0-100
  reasoning: string;
  keywords_matched: string[];
  alternative_profiles?: Array<{ profile: string; confidence: number; reason: string }>;
}

interface SuggestionTrigger {
  keywords: string[];
  suggest_profile: string;
  prompt?: string;
}

let profilesConfig: ToolProfilesConfig | null = null;
let suggestionTriggers: Record<string, SuggestionTrigger> | null = null;

/**
 * Load profiles and suggestion triggers
 */
async function loadConfig(): Promise<{ profiles: ToolProfilesConfig; triggers: Record<string, SuggestionTrigger> }> {
  if (profilesConfig && suggestionTriggers) {
    return { profiles: profilesConfig, triggers: suggestionTriggers };
  }

  try {
    const profilesPath = path.join(utils.JARVIS_ROOT, "Integrations", "mcp-harness", "tool-profiles.yaml");
    const content = await fs.readFile(profilesPath, "utf-8");
    const config = yaml.parse(content) as any;

    profilesConfig = config as ToolProfilesConfig;
    suggestionTriggers = (config.suggestion_triggers || {}) as Record<string, SuggestionTrigger>;

    logger.info(
      "load_config",
      "Profile detection config loaded",
      {
        profiles_count: Object.keys(profilesConfig.profiles || {}).length,
        triggers_count: Object.keys(suggestionTriggers).length
      }
    );

    return { profiles: profilesConfig, triggers: suggestionTriggers };
  } catch (error) {
    logger.error(
      "load_config",
      "Failed to load profile config",
      { error: error instanceof Error ? error.message : String(error) }
    );
    throw error;
  }
}

/**
 * Analyze text for profile-relevant keywords
 */
function analyzeTextForProfile(text: string, triggers: Record<string, SuggestionTrigger> | null): Map<string, number> {
  const lowerText = text.toLowerCase();
  const profileScores = new Map<string, number>();

  if (!triggers) {
    return profileScores;
  }

  // Score each trigger
  for (const [triggerName, trigger] of Object.entries(triggers)) {
    let matches = 0;
    const matchedKeywords: string[] = [];

    for (const keyword of trigger.keywords) {
      if (lowerText.includes(keyword.toLowerCase())) {
        matches++;
        matchedKeywords.push(keyword);
      }
    }

    if (matches > 0) {
      // Score based on number of matches and keyword relevance
      const score = (matches / trigger.keywords.length) * 100;
      const profile = trigger.suggest_profile;

      // Accumulate scores if multiple triggers suggest same profile
      const currentScore = profileScores.get(profile) || 0;
      profileScores.set(profile, Math.max(currentScore, score));

      logger.debug(
        "analyze_text",
        `Trigger matched: ${triggerName} → ${profile}`,
        { matches, score, keywords: matchedKeywords }
      );
    }
  }

  return profileScores;
}

/**
 * Detect profile from conversation context
 */
async function detectProfileFromContext(
  recentQueries: string[],
  recentTools: string[],
  currentQuery?: string
): Promise<ProfileSuggestion> {
  const { profiles, triggers } = await loadConfig();

  // Combine all text for analysis
  const allText = [
    ...recentQueries,
    ...recentTools.map(t => t.replace(/jarvis_/g, '').replace(/_/g, ' ')),
    currentQuery || ''
  ].join(' ').toLowerCase();

  // Analyze for profile keywords
  const profileScores = analyzeTextForProfile(allText, triggers || {});

  // Find best match
  let bestProfile = profiles.default_profile;
  let bestScore = 0;
  const matchedKeywords: string[] = [];

  for (const [profile, score] of profileScores.entries()) {
    if (score > bestScore) {
      bestScore = score;
      bestProfile = profile;
    }
  }

  // Extract matched keywords for the best profile
  if (triggers) {
    for (const [triggerName, trigger] of Object.entries(triggers)) {
      if (trigger.suggest_profile === bestProfile) {
        for (const keyword of trigger.keywords) {
          if (allText.includes(keyword.toLowerCase())) {
            matchedKeywords.push(keyword);
          }
        }
      }
    }
  }

  // Calculate confidence
  let confidence = bestScore;

  // Boost confidence if multiple signals align
  if (recentTools.length > 0) {
    const toolProfileMatch = recentTools.some(tool => {
      const profile = profiles.profiles[bestProfile];
      if (!profile?.servers?.jarvis?.tools) return false;
      const tools = profile.servers.jarvis.tools;
      if (Array.isArray(tools)) {
        return tools.includes(tool);
      }
      return false;
    });
    if (toolProfileMatch) {
      confidence = Math.min(100, confidence + 20);
    }
  }

  // Generate reasoning
  const reasoning = confidence >= 70
    ? `Strong match: Detected ${matchedKeywords.length} relevant keywords (${matchedKeywords.slice(0, 3).join(', ')}${matchedKeywords.length > 3 ? '...' : ''}) indicating ${bestProfile} profile is most appropriate.`
    : confidence >= 50
    ? `Moderate match: Detected some relevant keywords (${matchedKeywords.slice(0, 3).join(', ')}${matchedKeywords.length > 3 ? '...' : ''}) suggesting ${bestProfile} profile.`
    : `Weak match: Limited signals detected. Defaulting to ${bestProfile} profile based on available context.`;

  // Find alternative profiles
  const alternatives: Array<{ profile: string; confidence: number; reason: string }> = [];
  for (const [profile, score] of profileScores.entries()) {
    if (profile !== bestProfile && score >= 30) {
      alternatives.push({
        profile,
        confidence: score,
        reason: `Detected ${score.toFixed(0)}% match based on keyword analysis`
      });
    }
  }
  alternatives.sort((a, b) => b.confidence - a.confidence);

  return {
    profile: bestProfile,
    confidence: Math.round(confidence),
    reasoning,
    keywords_matched: [...new Set(matchedKeywords)].slice(0, 10),
    alternative_profiles: alternatives.slice(0, 3)
  };
}

/**
 * Detect profile from recent tool usage patterns
 */
async function detectProfileFromToolUsage(recentTools: string[]): Promise<ProfileSuggestion | null> {
  if (recentTools.length === 0) {
    return null;
  }

  const { profiles } = await loadConfig();

  // Map tools to profiles
  const profileToolCounts = new Map<string, number>();

  for (const [profileName, profile] of Object.entries(profiles.profiles)) {
    if (profile.servers?.jarvis?.tools) {
      const tools = profile.servers.jarvis.tools;
      if (Array.isArray(tools)) {
        const matchingTools = recentTools.filter(tool => tools.includes(tool));
        if (matchingTools.length > 0) {
          profileToolCounts.set(profileName, matchingTools.length);
        }
      }
    }
  }

  if (profileToolCounts.size === 0) {
    return null;
  }

  // Find profile with most matching tools
  let bestProfile = '';
  let bestCount = 0;

  for (const [profile, count] of profileToolCounts.entries()) {
    if (count > bestCount) {
      bestCount = count;
      bestProfile = profile;
    }
  }

  if (bestProfile) {
    const confidence = Math.min(100, (bestCount / recentTools.length) * 100);
    return {
      profile: bestProfile,
      confidence: Math.round(confidence),
      reasoning: `Detected ${bestCount} of ${recentTools.length} recent tools match ${bestProfile} profile`,
      keywords_matched: []
    };
  }

  return null;
}

/**
 * Main profile detection function
 * Analyzes multiple signals to determine best profile
 */
export async function detectProfile(
  context: {
    currentQuery?: string;
    recentQueries?: string[];
    recentTools?: string[];
    conversationHistory?: string[];
  } = {}
): Promise<ProfileSuggestion> {
  const {
    currentQuery = '',
    recentQueries = [],
    recentTools = [],
    conversationHistory = []
  } = context;

  logger.info(
    "detect_profile",
    "Starting profile detection",
    {
      has_current_query: !!currentQuery,
      recent_queries_count: recentQueries.length,
      recent_tools_count: recentTools.length,
      conversation_length: conversationHistory.length
    }
  );

  // Try tool usage pattern first (strongest signal)
  const toolBasedSuggestion = await detectProfileFromToolUsage(recentTools);
  if (toolBasedSuggestion && toolBasedSuggestion.confidence >= 60) {
    logger.info(
      "detect_profile",
      "Profile detected from tool usage",
      { profile: toolBasedSuggestion.profile, confidence: toolBasedSuggestion.confidence }
    );
    return toolBasedSuggestion;
  }

  // Fall back to text analysis
  const allQueries = [
    ...conversationHistory,
    ...recentQueries,
    currentQuery
  ].filter(q => q && q.trim().length > 0);

  const textBasedSuggestion = await detectProfileFromContext(
    allQueries,
    recentTools,
    currentQuery
  );

  logger.info(
    "detect_profile",
    "Profile detected from text analysis",
    {
      profile: textBasedSuggestion.profile,
      confidence: textBasedSuggestion.confidence,
      keywords: textBasedSuggestion.keywords_matched.length
    }
  );

  return textBasedSuggestion;
}

/**
 * Get profile suggestion with human validation prompt
 */
export async function getProfileSuggestionWithValidation(
  context: {
    currentQuery?: string;
    recentQueries?: string[];
    recentTools?: string[];
  } = {}
): Promise<{
  suggestion: ProfileSuggestion;
  validation_prompt: string;
  requires_validation: boolean;
}> {
  const suggestion = await detectProfile(context);
  const { profiles } = await loadConfig();
  const profileInfo = profiles.profiles[suggestion.profile] as ToolProfile | undefined;

  // Build validation prompt
  const validationPrompt = suggestion.confidence >= 70
    ? `🎯 **Profile Auto-Detection**\n\n` +
      `I've detected that the **${suggestion.profile}** profile is most appropriate for your current work.\n\n` +
      `**Confidence:** ${suggestion.confidence}%\n` +
      `**Reasoning:** ${suggestion.reasoning}\n` +
      `**Tools:** ~${profileInfo?.tool_count || 'unknown'} tools\n` +
      `**Use Cases:** ${profileInfo?.recommended_for?.join(', ') || 'Various tasks'}\n\n` +
      `This will reduce your tool count from 101 to ~${profileInfo?.tool_count || 'unknown'} tools, improving performance.\n\n` +
      `**Options:**\n` +
      `- ✅ **Accept** (default): I'll apply this profile automatically\n` +
      `- 🔄 **Override**: Tell me which profile you prefer\n` +
      `- ❌ **Keep All Tools**: I'll disable profile filtering\n\n` +
      (suggestion.alternative_profiles && suggestion.alternative_profiles.length > 0
        ? `**Alternatives:** ${suggestion.alternative_profiles.map(a => `${a.profile} (${a.confidence}%)`).join(', ')}\n\n`
        : '') +
      `Should I proceed with the **${suggestion.profile}** profile?`
    : `🤔 **Profile Suggestion**\n\n` +
      `Based on your recent activity, I suggest the **${suggestion.profile}** profile.\n\n` +
      `**Confidence:** ${suggestion.confidence}% (moderate)\n` +
      `**Reasoning:** ${suggestion.reasoning}\n\n` +
      `Would you like me to apply this profile, or would you prefer a different one?`;

  return {
    suggestion,
    validation_prompt: validationPrompt,
    requires_validation: true
  };
}
