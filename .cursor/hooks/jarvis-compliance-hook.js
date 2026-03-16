/**
 * JARVIS Compliance Hook
 *
 * Tracks compliance-related actions for audit trails.
 * Integrates with JARVIS Evidence Control Registry (ECR).
 *
 * Usage: Place in .cursor/hooks/ directory
 * Cursor will automatically execute this hook during agent operations.
 */

const fs = require('fs');
const path = require('path');

/**
 * Hook entry point
 * Called by Cursor during agent operations
 */
function jarvisComplianceHook(context) {
  const {
    action,        // Action being performed
    tool,          // Tool name
    args,          // Tool arguments
    result,        // Tool result
    timestamp      // Timestamp
  } = context;

  // Check if action is compliance-related
  const complianceTools = [
    'jarvis_control_validate',
    'jarvis_ecr_register_evidence',
    'jarvis_compliance_score',
    'jarvis_drift_detect',
    'jarvis_evidence_trace',
    'jarvis_create_compliant_documentation',
    'jarvis_contrast_vulns_by_app_latest',
    'jarvis_unified_security_review'
  ];

  const isComplianceAction = complianceTools.includes(tool) ||
                            (args && (args.framework || args.control_id));

  if (!isComplianceAction) {
    return context; // Not a compliance action, pass through
  }

  // JARVIS root directory
  const jarvisRoot = process.env.JARVIS_ROOT || process.cwd();
  const logsDir = path.join(jarvisRoot, 'Shared-Outputs', 'logs');
  const complianceLog = path.join(logsDir, 'compliance-tracking.log');

  // Ensure logs directory exists
  if (!fs.existsSync(logsDir)) {
    fs.mkdirSync(logsDir, { recursive: true });
  }

  // Create compliance log entry
  const complianceEntry = {
    timestamp: timestamp || new Date().toISOString(),
    action: action,
    tool: tool,
    framework: args?.framework || 'NIST-CSF-2.0',
    control_id: args?.control_id || null,
    compliance_type: getComplianceType(tool),
    result: action === 'after' ? {
      success: result?.success || result?.status === 'success',
      summary: result?.summary || 'Compliance action completed'
    } : null,
    jarvis_framework: '2.0'
  };

  // Write to compliance log
  fs.appendFileSync(complianceLog, JSON.stringify(complianceEntry) + '\n');

  // If evidence registration, also log to ECR
  if (tool === 'jarvis_ecr_register_evidence' && action === 'after' && result) {
    logToECR(complianceEntry, jarvisRoot);
  }

  return context; // Return context unchanged
}

/**
 * Get compliance type from tool
 */
function getComplianceType(tool) {
  const typeMapping = {
    'jarvis_control_validate': 'control_validation',
    'jarvis_ecr_register_evidence': 'evidence_collection',
    'jarvis_compliance_score': 'compliance_scoring',
    'jarvis_drift_detect': 'drift_detection',
    'jarvis_evidence_trace': 'evidence_tracing',
    'jarvis_create_compliant_documentation': 'documentation',
    'jarvis_contrast_vulns_by_app_latest': 'security_scanning',
    'jarvis_unified_security_review': 'security_review'
  };

  return typeMapping[tool] || 'compliance_action';
}

/**
 * Log to ECR (simplified - full implementation would use ECR API)
 */
function logToECR(complianceEntry, jarvisRoot) {
  try {
    const ecrLog = path.join(jarvisRoot, 'Shared-Outputs', 'logs', 'ecr-compliance.log');
    const ecrEntry = {
      timestamp: complianceEntry.timestamp,
      control_id: complianceEntry.control_id,
      framework: complianceEntry.framework,
      evidence_type: complianceEntry.compliance_type,
      source_system: 'JARVIS-Hook',
      collection_method: 'automated',
      collected_by: 'jarvis-compliance-hook'
    };

    fs.appendFileSync(ecrLog, JSON.stringify(ecrEntry) + '\n');
  } catch (error) {
    // Fail silently - ECR logging is optional
    console.error('ECR logging failed:', error.message);
  }
}

// Export hook function
module.exports = jarvisComplianceHook;
