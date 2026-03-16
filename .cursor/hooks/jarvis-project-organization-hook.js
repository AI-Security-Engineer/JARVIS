/**
 * JARVIS Project Organization Hook
 *
 * Enforces JARVIS project organization rules.
 * Prevents saving project files to wrong locations.
 *
 * Usage: Place in .cursor/hooks/ directory
 * Cursor will automatically execute this hook before file operations.
 */

const fs = require('fs');
const path = require('path');

/**
 * Hook entry point
 * Called by Cursor before file write operations
 */
function jarvisProjectOrganizationHook(context) {
  const {
    action,        // 'before_write' or 'before_create'
    filePath,       // File path being written
    content,        // File content
    workspaceRoot   // Workspace root directory
  } = context;

  // JARVIS root directory
  const jarvisRoot = process.env.JARVIS_ROOT || workspaceRoot;
  const forbiddenPath = path.join(jarvisRoot, 'Projects');
  const correctPath = path.resolve(jarvisRoot, '..', 'Projects');

  // Check if file is being saved to forbidden location
  if (filePath.includes(forbiddenPath) && !filePath.includes(correctPath)) {
    // Extract project name from path
    const projectMatch = filePath.match(/Projects[\/\\]([^\/\\]+)/);
    const projectName = projectMatch ? projectMatch[1] : 'Unknown';

    // Log violation
    const violationLog = path.join(jarvisRoot, 'Shared-Outputs', 'logs', 'project-organization-violations.log');
    const logDir = path.dirname(violationLog);
    if (!fs.existsSync(logDir)) {
      fs.mkdirSync(logDir, { recursive: true });
    }

    const violation = {
      timestamp: new Date().toISOString(),
      violation_type: 'FORBIDDEN_PATH',
      file_path: filePath,
      forbidden_path: forbiddenPath,
      correct_path: path.join(correctPath, projectName),
      project_name: projectName,
      action: action
    };

    fs.appendFileSync(violationLog, JSON.stringify(violation) + '\n');

    // Block the operation and return error
    return {
      ...context,
      blocked: true,
      error: `JARVIS Framework Rule Violation: Project files must be saved to ~/Cursor_Projects/Projects/{Project-Name}/, not ~/Cursor_Projects/JARVIS/Projects/`,
      suggestion: `Save to: ${path.join(correctPath, projectName)}`
    };
  }

  // Check if file should be in Projects directory but isn't
  const projectFilePatterns = [
    /documentation/i,
    /handoff/i,
    /report/i,
    /deliverable/i,
    /assessment/i,
    /compliance/i
  ];

  const isProjectFile = projectFilePatterns.some(pattern =>
    pattern.test(filePath) || pattern.test(content || '')
  );

  if (isProjectFile && !filePath.includes('Projects')) {
    // Suggest correct location
    return {
      ...context,
      warning: `This appears to be a project file. Consider saving to ~/Cursor_Projects/Projects/{Project-Name}/`,
      suggestion: `Use jarvis_create_project or save to Projects directory`
    };
  }

  // Allow operation
  return context;
}

// Export hook function
module.exports = jarvisProjectOrganizationHook;
