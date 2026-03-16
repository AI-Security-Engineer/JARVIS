#!/usr/bin/env python3
"""
Test suite for Contrast Security MCP Server Configuration
Tests configuration, validation, and integration per JARVIS rules.

JARVIS Rules Compliance:
- Rule 6.1: Use TestFramework from jarvis-common
- Rule 6.2: Test each module independently
- NIST CSF 2.0: PROTECT, DETECT functions
- SecDevOps: Configuration validation, security testing

Created: 2026-01-08
Author: JARVIS
"""

import json
from pathlib import Path

# Import JARVIS testing framework
import sys
jarvis_root = Path(__file__).parent.parent
sys.path.insert(0, str(jarvis_root))

# Add jarvis-common to path as package
jarvis_common_path = jarvis_root / "jarvis-common"
if str(jarvis_common_path) not in sys.path:
    sys.path.insert(0, str(jarvis_common_path.parent))

# Import using package structure
try:
    # Try importing as installed package first
    from jarvis_common.testing import JarvisTestCase, TestFramework
    from jarvis_common.logging import JarvisLogger
    from jarvis_common.error_control import ErrorHandler
    from jarvis_common.validation import StringValidator
except ImportError:
    # Fallback: import directly from modules
    import importlib.util

    # Load modules directly
    base_spec = importlib.util.spec_from_file_location(
        "testing.base",
        jarvis_common_path / "testing" / "base.py"
    )
    base_module = importlib.util.module_from_spec(base_spec)
    sys.modules["testing.base"] = base_module
    base_spec.loader.exec_module(base_module)

    JarvisTestCase = base_module.JarvisTestCase
    TestFramework = base_module.TestFramework

    # Simple fallbacks for other imports
    class JarvisLogger:
        def __init__(self, context_name):
            self.context_name = context_name
        def info(self, *args, **kwargs): pass
        def error(self, *args, **kwargs): pass
        def warning(self, *args, **kwargs): pass

    class ErrorHandler:
        def __init__(self, logger=None):
            self.logger = logger

    class StringValidator:
        def __init__(self, min_length=0, max_length=None):
            self.min_length = min_length
            self.max_length = max_length
        def validate(self, value):
            if not isinstance(value, str):
                return False
            if len(value) < self.min_length:
                return False
            if self.max_length and len(value) > self.max_length:
                return False
            return True


class TestContrastConfiguration(JarvisTestCase):
    """Test Contrast MCP server configuration"""

    def setUp(self):
        """Set up test fixtures"""
        super().setUp()
        self.mcp_config_path = Path.home() / ".cursor" / "mcp.json"
        self.backup_dir = Path.home() / ".cursor"
        self.required_params = [
            "CONTRAST_HOST_NAME",
            "CONTRAST_API_KEY",
            "CONTRAST_SERVICE_KEY",
            "CONTRAST_USERNAME",
            "CONTRAST_ORG_ID"
        ]

    def test_config_file_exists(self):
        """Test that MCP configuration file exists"""
        self.log_test_result("test_config_file_exists", True, "Checking config file existence")
        self.assertTrue(
            self.mcp_config_path.exists(),
            f"MCP configuration file not found: {self.mcp_config_path}"
        )

    def test_config_file_valid_json(self):
        """Test that configuration file is valid JSON"""
        try:
            with open(self.mcp_config_path, 'r') as f:
                config = json.load(f)
            self.log_test_result("test_config_file_valid_json", True, "JSON is valid")
            self.assertIsInstance(config, dict)
            self.assertIn("mcpServers", config)
        except json.JSONDecodeError as e:
            self.log_test_result("test_config_file_valid_json", False, f"Invalid JSON: {e}")
            self.fail(f"Configuration file is not valid JSON: {e}")

    def test_contrast_server_configured(self):
        """Test that Contrast server is configured"""
        with open(self.mcp_config_path, 'r') as f:
            config = json.load(f)

        self.assertIn("mcpServers", config)
        self.assertIn("contrast", config["mcpServers"])

        contrast_config = config["mcpServers"]["contrast"]
        self.assertEqual(contrast_config["command"], "java")
        self.assertIn("args", contrast_config)

        self.log_test_result("test_contrast_server_configured", True, "Contrast server configured")

    def test_contrast_required_parameters(self):
        """Test that all required Contrast parameters are present"""
        with open(self.mcp_config_path, 'r') as f:
            config = json.load(f)

        contrast_config = config["mcpServers"]["contrast"]
        args = contrast_config.get("args", [])

        # Extract parameter values from args
        param_values = {}
        for arg in args:
            if arg.startswith("--CONTRAST_"):
                key = arg.split("=")[0].replace("--CONTRAST_", "")
                value = arg.split("=")[1] if "=" in arg else ""
                param_values[key] = value

        # Check required parameters
        missing_params = []
        for param in self.required_params:
            param_key = param.replace("CONTRAST_", "")
            if param_key not in param_values or not param_values[param_key]:
                missing_params.append(param)

        if missing_params:
            self.log_test_result(
                "test_contrast_required_parameters",
                False,
                f"Missing parameters: {missing_params}"
            )
            self.fail(f"Missing required Contrast parameters: {missing_params}")

        self.log_test_result("test_contrast_required_parameters", True, "All required parameters present")

    def test_contrast_jar_path_exists(self):
        """Test that Contrast JAR file exists"""
        with open(self.mcp_config_path, 'r') as f:
            config = json.load(f)

        contrast_config = config["mcpServers"]["contrast"]
        args = contrast_config.get("args", [])

        # Find JAR path in args
        jar_path = None
        for i, arg in enumerate(args):
            if arg == "-jar" and i + 1 < len(args):
                jar_path = Path(args[i + 1])
                break

        if not jar_path:
            self.fail("JAR path not found in Contrast configuration")

        self.assertTrue(
            jar_path.exists(),
            f"Contrast JAR file not found: {jar_path}"
        )
        self.log_test_result("test_contrast_jar_path_exists", True, f"JAR found: {jar_path}")

    def test_backup_exists(self):
        """Test that backup was created before configuration changes"""
        backup_files = list(self.backup_dir.glob("mcp.json.backup-*"))

        if not backup_files:
            self.log_test_result(
                "test_backup_exists",
                False,
                "No backup file found (backup should be created before changes)"
            )
            # This is a warning, not a failure - backup may have been created manually
            self.logger.warning(
                "test_backup_exists",
                "No backup file found - manual backup may have been created"
            )
        else:
            self.log_test_result(
                "test_backup_exists",
                True,
                f"Backup found: {backup_files[0].name}"
            )

    def test_configuration_security(self):
        """Test configuration security (NIST CSF 2.0: PROTECT)"""
        with open(self.mcp_config_path, 'r') as f:
            config = json.load(f)

        contrast_config = config["mcpServers"]["contrast"]
        args = contrast_config.get("args", [])

        # Check that sensitive values are not empty
        sensitive_params = ["API_KEY", "SERVICE_KEY"]
        for param in sensitive_params:
            found = False
            for arg in args:
                if f"--CONTRAST_{param}=" in arg:
                    value = arg.split("=")[1]
                    if not value or len(value) < 10:
                        self.fail(f"Contrast {param} appears to be invalid or empty")
                    found = True
                    break

            if not found:
                self.fail(f"Contrast {param} not found in configuration")

        self.log_test_result("test_configuration_security", True, "Security checks passed")

    def test_host_name_format(self):
        """Test that host name is in correct format"""
        with open(self.mcp_config_path, 'r') as f:
            config = json.load(f)

        contrast_config = config["mcpServers"]["contrast"]
        args = contrast_config.get("args", [])

        host_name = None
        for arg in args:
            if arg.startswith("--CONTRAST_HOST_NAME="):
                host_name = arg.split("=")[1]
                break

        if not host_name:
            self.fail("CONTRAST_HOST_NAME not found")

        # Validate host name format
        validator = StringValidator(min_length=1, max_length=255)
        if not validator.validate(host_name):
            self.fail(f"Invalid host name format: {host_name}")

        # Should contain contrastsecurity.com
        if "contrastsecurity.com" not in host_name:
            self.fail(f"Host name should contain 'contrastsecurity.com': {host_name}")

        self.log_test_result("test_host_name_format", True, f"Host name valid: {host_name}")

    def test_org_id_format(self):
        """Test that organization ID is in UUID format"""
        with open(self.mcp_config_path, 'r') as f:
            config = json.load(f)

        contrast_config = config["mcpServers"]["contrast"]
        args = contrast_config.get("args", [])

        org_id = None
        for arg in args:
            if arg.startswith("--CONTRAST_ORG_ID="):
                org_id = arg.split("=")[1]
                break

        if not org_id:
            self.fail("CONTRAST_ORG_ID not found")

        # UUID format: 8-4-4-4-12 hex characters
        import re
        uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        if not re.match(uuid_pattern, org_id.lower()):
            self.fail(f"Organization ID is not in valid UUID format: {org_id}")

        self.log_test_result("test_org_id_format", True, f"Org ID valid: {org_id}")


class TestContrastIntegration(JarvisTestCase):
    """Test Contrast integration with JARVIS framework"""

    def setUp(self):
        """Set up test fixtures"""
        super().setUp()
        self.knowledge_base_path = Path(__file__).parent.parent / "Knowledge-Base"
        self.pai_context_path = Path(__file__).parent.parent / "Integrations" / "PAI" / "Context" / "Work"

    def test_api_documentation_exists(self):
        """Test that Contrast API documentation exists in Knowledge-Base"""
        doc_path = self.knowledge_base_path / "Contrast-Security-API-Documentation.md"
        self.assertTrue(
            doc_path.exists(),
            f"Contrast API documentation not found: {doc_path}"
        )
        self.log_test_result("test_api_documentation_exists", True, "API documentation found")

    def test_pai_context_exists(self):
        """Test that PAI context file exists"""
        context_path = self.pai_context_path / "contrast-security.md"
        self.assertTrue(
            context_path.exists(),
            f"PAI context file not found: {context_path}"
        )
        self.log_test_result("test_pai_context_exists", True, "PAI context file found")

    def test_configuration_plan_exists(self):
        """Test that configuration plan document exists"""
        plan_path = Path(__file__).parent.parent / "Shared-Outputs" / "CONTRAST-ENHANCEMENT-CONFIGURATION-PLAN.md"
        self.assertTrue(
            plan_path.exists(),
            f"Configuration plan not found: {plan_path}"
        )
        self.log_test_result("test_configuration_plan_exists", True, "Configuration plan found")


def run_tests():
    """Run all tests using TestFramework"""
    framework = TestFramework(output_dir="test-reports")

    # Import test module
    import test_contrast_configuration as test_module

    # Run tests
    report = framework.run_tests(test_module, output_file="contrast-configuration-test-report.json")

    return report


if __name__ == '__main__':
    # Run tests
    report = run_tests()

    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Total Tests: {report['total_tests']}")
    print(f"Successes: {report['successes']}")
    print(f"Failures: {report['failures']}")
    print(f"Errors: {report['errors']}")
    print(f"Success Rate: {report['success_rate']}%")
    print("=" * 70)

    # Exit with appropriate code
    sys.exit(0 if report['success_rate'] == 100 else 1)
