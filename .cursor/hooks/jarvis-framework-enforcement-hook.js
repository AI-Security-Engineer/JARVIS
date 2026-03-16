/**
 * JARVIS Framework Enforcement Hook
 *
 * Validates that AI agents follow JARVIS Framework rules:
 * 1. Capability discovery is run before major operations
 * 2. Framework-first approach is used
 * 3. Existing capabilities are checked before creating new code
 *
 * This hook runs during agent operations to ensure compliance.
 *
 * @version 1.0.0
 * @date 2026-01-23
 */

const fs = require('fs');
const path = require('path');

/**
 * Check if capability discovery was run recently
 * @returns {Object} { run: boolean, timestamp: string, age: number }
 */
function checkCapabilityDiscovery() {
  const capabilityReportPath = path.join(
    process.env.JARVIS_ROOT || process.cwd(),
    '.cursor',
    'capability-report.json'
  );

  if (!fs.existsSync(capabilityReportPath)) {
    return {
      run: false,
      timestamp: null,
      age: null,
      message: 'Capability discovery report not found. Run: python3 Automation/capability-discovery.py'
    };
  }

  const stats = fs.statSync(capabilityReportPath);
  const report = JSON.parse(fs.readFileSync(capabilityReportPath, 'utf8'));
  const discoveryTime = new Date(report.discovery_metadata?.timestamp || stats.mtime);
  const ageMinutes = (Date.now() - discoveryTime.getTime()) / (1000 * 60);

  return {
    run: true,
    timestamp: discoveryTime.toISOString(),
    age: ageMinutes,
    ageHours: Math.floor(ageMinutes / 60),
    message: ageMinutes < 60
      ? `Capability discovery run ${Math.floor(ageMinutes)} minutes ago`
      : `Capability discovery run ${Math.floor(ageMinutes / 60)} hours ago (consider re-running)`
  };
}

/**
 * Validate framework compliance
 * @param {Object} context - Agent operation context
 * @returns {Object} Validation result
 */
function validateFrameworkCompliance(context = {}) {
  const violations = [];
  const warnings = [];

  // Check 1: Capability discovery
  const discoveryCheck = checkCapabilityDiscovery();
  if (!discoveryCheck.run) {
    violations.push({
      rule: 'Capability Discovery',
      severity: 'CRITICAL',
      message: 'Capability discovery has not been run. This is REQUIRED before any operations.',
      action: 'Run: python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json'
    });
  } else if (discoveryCheck.age > 120) { // 2 hours
    warnings.push({
      rule: 'Capability Discovery Freshness',
      severity: 'WARNING',
      message: `Capability discovery is ${discoveryCheck.ageHours} hours old. Consider re-running for current state.`,
      action: 'Re-run capability discovery to ensure current capabilities are known'
    });
  }

  // Check 2: Framework-first approach indicators
  // This would check if agent is using jarvis_* tools vs direct MCP tools
  // This would check if agent is using profiles vs manual config
  // These checks would require more context about the operation

  return {
    compliant: violations.length === 0,
    violations,
    warnings,
    discovery: discoveryCheck
  };
}

/**
 * Log framework compliance check
 */
function logComplianceCheck(result) {
  const logPath = path.join(
    process.env.JARVIS_ROOT || process.cwd(),
    'Shared-Outputs',
    'logs',
    'framework-enforcement.log'
  );

  // Ensure log directory exists
  const logDir = path.dirname(logPath);
  if (!fs.existsSync(logDir)) {
    fs.mkdirSync(logDir, { recursive: true });
  }

  const logEntry = {
    timestamp: new Date().toISOString(),
    compliant: result.compliant,
    violations: result.violations.length,
    warnings: result.warnings.length,
    discovery: result.discovery
  };

  fs.appendFileSync(
    logPath,
    JSON.stringify(logEntry) + '\n',
    'utf8'
  );
}

// Export for use in Cursor hooks system
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    checkCapabilityDiscovery,
    validateFrameworkCompliance,
    logComplianceCheck
  };
}

// If running directly, perform check
if (require.main === module) {
  const result = validateFrameworkCompliance();
  console.log(JSON.stringify(result, null, 2));

  if (!result.compliant) {
    console.error('\n❌ Framework compliance check FAILED');
    result.violations.forEach(v => {
      console.error(`  ${v.severity}: ${v.message}`);
      console.error(`  Action: ${v.action}`);
    });
    process.exit(1);
  } else {
    console.log('\n✅ Framework compliance check PASSED');
    if (result.warnings.length > 0) {
      console.warn('\n⚠️  Warnings:');
      result.warnings.forEach(w => {
        console.warn(`  ${w.message}`);
      });
    }
    process.exit(0);
  }
}
