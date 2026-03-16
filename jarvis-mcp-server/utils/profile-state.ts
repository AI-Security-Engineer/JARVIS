/**
 * Profile State Management
 * File-based state storage for active profile (MCP servers are stateless)
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import * as fs from "fs/promises";
import * as path from "path";
import * as utils from "../utils.js";
import { ToolSearchLogger, getToolSearchLogger } from "./tool-search-logger.js";

const logger = getToolSearchLogger("profile-state");

interface ProfileState {
  active_profile: string;
  detected_profile: string;
  confidence: number;
  detected_at: string;
  validated_by_user: boolean;
  validation_timestamp?: string;
  detection_reasoning?: string;
}

const STATE_FILE = path.join(utils.JARVIS_ROOT, "jarvis-mcp-server", ".profile-state.json");

/**
 * Load current profile state
 */
export async function loadProfileState(): Promise<ProfileState | null> {
  try {
    const content = await fs.readFile(STATE_FILE, "utf-8");
    const state = JSON.parse(content) as ProfileState;

    logger.debug(
      "load_state",
      "Profile state loaded",
      { profile: state.active_profile, validated: state.validated_by_user }
    );

    return state;
  } catch (error) {
    // File doesn't exist or is invalid - return null
    if ((error as any).code !== 'ENOENT') {
      logger.warn(
        "load_state",
        "Failed to load profile state",
        { error: error instanceof Error ? error.message : String(error) }
      );
    }
    return null;
  }
}

/**
 * Save profile state
 */
export async function saveProfileState(state: ProfileState): Promise<void> {
  try {
    const dir = path.dirname(STATE_FILE);
    await fs.mkdir(dir, { recursive: true });
    await fs.writeFile(STATE_FILE, JSON.stringify(state, null, 2), "utf-8");

    logger.info(
      "save_state",
      "Profile state saved",
      {
        active_profile: state.active_profile,
        validated: state.validated_by_user,
        confidence: state.confidence
      }
    );
  } catch (error) {
    logger.error(
      "save_state",
      "Failed to save profile state",
      { error: error instanceof Error ? error.message : String(error) }
    );
    throw error;
  }
}

/**
 * Get active profile (from state or environment)
 */
export async function getActiveProfile(): Promise<string | null> {
  // Check environment variable first (explicit override)
  if (process.env.JARVIS_TOOL_PROFILE) {
    logger.debug(
      "get_active_profile",
      "Using environment variable",
      { profile: process.env.JARVIS_TOOL_PROFILE }
    );
    return process.env.JARVIS_TOOL_PROFILE;
  }

  // Check state file
  const state = await loadProfileState();
  if (state?.active_profile) {
    logger.debug(
      "get_active_profile",
      "Using state file",
      { profile: state.active_profile, validated: state.validated_by_user }
    );
    return state.active_profile;
  }

  return null;
}

/**
 * Set active profile
 */
export async function setActiveProfile(
  profile: string,
  options: {
    validated_by_user?: boolean;
    confidence?: number;
    reasoning?: string;
  } = {}
): Promise<void> {
  const state: ProfileState = {
    active_profile: profile,
    detected_profile: profile,
    confidence: options.confidence || 100,
    detected_at: new Date().toISOString(),
    validated_by_user: options.validated_by_user ?? false,
    validation_timestamp: options.validated_by_user ? new Date().toISOString() : undefined,
    detection_reasoning: options.reasoning
  };

  await saveProfileState(state);

  logger.info(
    "set_active_profile",
    "Profile set",
    {
      profile,
      validated: state.validated_by_user,
      confidence: state.confidence
    }
  );
}

/**
 * Update profile validation status
 */
export async function validateProfile(profile: string, validated: boolean = true): Promise<void> {
  const state = await loadProfileState();
  if (!state) {
    throw new Error("No profile state found to validate");
  }

  if (state.active_profile !== profile) {
    throw new Error(`Profile mismatch: state has ${state.active_profile}, validating ${profile}`);
  }

  state.validated_by_user = validated;
  state.validation_timestamp = new Date().toISOString();

  await saveProfileState(state);

  logger.info(
    "validate_profile",
    "Profile validation updated",
    { profile, validated }
  );
}

/**
 * Clear profile state (reset to default)
 */
export async function clearProfileState(): Promise<void> {
  try {
    await fs.unlink(STATE_FILE);
    logger.info("clear_state", "Profile state cleared");
  } catch (error) {
    if ((error as any).code !== 'ENOENT') {
      throw error;
    }
    // File doesn't exist - that's fine
  }
}
