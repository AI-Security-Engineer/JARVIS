/**
 * JARVIS Audit Hook
 *
 * Logs all agent actions for compliance and audit trails.
 * Integrates with JARVIS Evidence Control Registry (ECR).
 *
 * Usage: Place in .cursor/hooks/ directory
 * Cursor will automatically execute this hook during agent operations.
 */

const fs = require('fs');
const path = require('path');

/**
 * Hook entry point
 * Called by Cursor before/after agent actions
 */
function jarvisAuditHook(context) {
  const {
    action,        // 'before' or 'after'
    tool,          // Tool name being called
    args,          // Tool arguments
    result,        // Tool result (if 'after')
    timestamp      // Timestamp
  } = context;

  // JARVIS root directory
  const jarvisRoot = process.env.JARVIS_ROOT || process.cwd();
  const logsDir = path.join(jarvisRoot, 'Shared-Outputs', 'logs');
  const auditLog = path.join(logsDir, 'jarvis-audit.log');

  // Ensure logs directory exists
  if (!fs.existsSync(logsDir)) {
    fs.mkdirSync(logsDir, { recursive: true });
  }

  // Create audit log entry
  const logEntry = {
    timestamp: timestamp || new Date().toISOString(),
    action: action,
    tool: tool,
    args: sanitizeArgs(args), // Remove sensitive data
    result: action === 'after' ? sanitizeResult(result) : null,
    jarvis_framework: '2.0',
    compliance: {
      framework: 'NIST-CSF-2.0',
      control_id: getControlId(tool),
      evidence_type: 'audit_trail'
    }
  };

  // Write to audit log
  fs.appendFileSync(auditLog, JSON.stringify(logEntry) + '\n');

  // Register in ECR if available
  if (action === 'after' && result) {
    registerInECR(logEntry, jarvisRoot);
  }

  return context; // Return context unchanged
}

/**
 * Sanitize arguments to remove sensitive data
 */
function sanitizeArgs(args) {
  if (!args || typeof args !== 'object') {
    return args;
  }

  const sensitiveKeys = ['password', 'secret', 'token', 'key', 'credential', 'api_key'];
  const sanitized = { ...args };

  for (const key in sanitized) {
    if (sensitiveKeys.some(sk => key.toLowerCase().includes(sk))) {
      sanitized[key] = '[REDACTED]';
    }
  }

  return sanitized;
}

/**
 * Sanitize result to remove sensitive data
 */
function sanitizeResult(result) {
  if (!result || typeof result !== 'object') {
    return result;
  }

  // Only log summary, not full result
  return {
    success: result.success || result.status === 'success',
    summary: result.summary || 'Action completed',
    timestamp: new Date().toISOString()
  };
}

/**
 * Get control ID for tool (NIST CSF 2.0 mapping)
 */
function getControlId(tool) {
  const controlMapping = {
    'jarvis_ecr_register_evidence': 'NIST-CSF-2.0-GV.OV-03',
    'jarvis_control_validate': 'NIST-CSF-2.0-PR.IP-12',
    'jarvis_compliance_score': 'NIST-CSF-2.0-GV.OV-03',
    'jarvis_write_documentation': 'NIST-CSF-2.0-GV.PO-01',
    'jarvis_create_compliant_documentation': 'NIST-CSF-2.0-GV.PO-01',
    // Add more mappings as needed
  };

  return controlMapping[tool] || 'NIST-CSF-2.0-GV.OV-03'; // Default
}

/**
 * Register audit entry in ECR
 */
function registerInECR(logEntry, jarvisRoot) {
  try {
    // Use JARVIS ECR Python module if available
    const { execSync } = require('child_process');
    const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
    const ecrScript = path.join(jarvisRoot, 'Automation', 'evidence_control_registry.py');

    if (fs.existsSync(ecrScript)) {
      const controlId = logEntry.compliance.control_id;
      const evidenceLocation = logEntry.audit_log || 'Shared-Outputs/logs/jarvis-audit.log';

      // Register evidence (simplified - full implementation would use ECR API)
      const ecrEntry = {
        control_id: controlId,
        framework: 'NIST-CSF-2.0',
        evidence_type: 'audit_trail',
        source_system: 'JARVIS-Hook',
        evidence_location: evidenceLocation,
        collection_method: 'automated',
        collected_by: 'jarvis-audit-hook'
      };

      // Log ECR registration attempt
      const ecrLog = path.join(jarvisRoot, 'Shared-Outputs', 'logs', 'ecr-registration.log');
      fs.appendFileSync(ecrLog, JSON.stringify(ecrEntry) + '\n');
    }
  } catch (error) {
    // Fail silently - ECR registration is optional
    console.error('ECR registration failed:', error.message);
  }
}

// Export hook function
module.exports = jarvisAuditHook;
