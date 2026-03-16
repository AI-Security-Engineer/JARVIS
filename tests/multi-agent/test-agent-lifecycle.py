#!/usr/bin/env python3
"""
Agent Lifecycle Testing

Tests agent lifecycle including:
- Agent creation
- Context package validation
- Handoff validation
- Deliverable validation
- Status tracking validation
"""

import unittest
import tempfile
import shutil
import sys
from pathlib import Path

# Add jarvis-common parent to path for package imports
jarvis_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(jarvis_root))

# Add tests directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Simple fallback classes if imports fail
class JarvisLogger:
    def __init__(self, context_name):
        self.context_name = context_name
    def info(self, *args, **kwargs): pass
    def error(self, *args, **kwargs): pass
    def warning(self, *args, **kwargs): pass

class ErrorHandler:
    def __init__(self, logger=None):
        self.logger = logger
    def handle_error(self, *args, **kwargs): pass

class JarvisTestCase(unittest.TestCase):
    def setUp(self):
        self.logger = JarvisLogger(context_name=f"test-{self.__class__.__name__}")
        self.error_handler = ErrorHandler(logger=self.logger)
        self.test_results = []
    def log_test_result(self, test_name, passed, message="", context=None):
        result = {
            'test_name': test_name,
            'passed': passed,
            'message': message,
            'context': context or {},
        }
        self.test_results.append(result)

class TestFramework:
    def __init__(self, output_dir=None):
        self.output_dir = Path(output_dir) if output_dir else Path("test-reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
    def run_tests(self, test_module, output_file=None):
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(test_module)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return {
            'total_tests': result.testsRun,
            'successes': result.testsRun - len(result.failures) - len(result.errors),
            'failures': len(result.failures),
            'errors': len(result.errors),
        }

# Import orchestration framework
import importlib.util
orchestration_spec = importlib.util.spec_from_file_location(
    "test_orchestration_framework",
    Path(__file__).parent / "test-orchestration-framework.py"
)
orchestration_module = importlib.util.module_from_spec(orchestration_spec)
sys.modules["test_orchestration_framework"] = orchestration_module
orchestration_spec.loader.exec_module(orchestration_module)
MultiAgentOrchestrator = orchestration_module.MultiAgentOrchestrator
AgentConfig = orchestration_module.AgentConfig


class TestAgentLifecycle(JarvisTestCase):
    """Test agent lifecycle operations."""

    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.temp_dir = Path(tempfile.mkdtemp())
        self.orchestrator = MultiAgentOrchestrator(
            output_dir=str(self.temp_dir / "test-outputs")
        )

    def tearDown(self):
        """Clean up after test."""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
        super().tearDown()

    def test_agent_creation(self):
        """Test agent configuration creation."""
        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(self.temp_dir / "workspace"),
            model="claude-3-5-sonnet",
            task="Test task"
        )

        self.assertIsNotNone(agent.agent_id)
        self.assertEqual(agent.agent_name, "test-agent")
        self.assertEqual(agent.agent_type, "working")
        self.assertEqual(agent.model, "claude-3-5-sonnet")
        self.log_test_result("test_agent_creation", True, "Agent created successfully")

    def test_agent_registration(self):
        """Test agent registration."""
        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(self.temp_dir / "workspace"),
            model="claude-3-5-sonnet",
            task="Test task"
        )

        agent_id = self.orchestrator.register_agent(agent)
        self.assertEqual(agent_id, agent.agent_id)
        self.assertIn(agent_id, self.orchestrator.active_agents)
        self.log_test_result("test_agent_registration", True, "Agent registered successfully")

    def test_agent_lifecycle_validation(self):
        """Test agent lifecycle validation."""
        # Create workspace
        workspace = self.temp_dir / "workspace"
        workspace.mkdir(parents=True)

        # Create context file
        context_file = workspace / "context.md"
        context_file.write_text("# Test Context")

        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(workspace),
            model="claude-3-5-sonnet",
            task="Test task",
            context_files=[str(context_file)]
        )

        results = self.orchestrator.validate_agent_lifecycle(agent)

        self.assertEqual(results["status"], "passed")
        self.assertTrue(results["validations"]["config_valid"])
        self.assertTrue(results["validations"]["workspace_exists"])
        self.assertTrue(results["validations"]["context_files_exist"])
        self.assertTrue(results["validations"]["model_valid"])
        self.log_test_result("test_agent_lifecycle_validation", True, "Lifecycle validation passed")

    def test_agent_lifecycle_validation_missing_workspace(self):
        """Test agent lifecycle validation with missing workspace."""
        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(self.temp_dir / "nonexistent"),
            model="claude-3-5-sonnet",
            task="Test task"
        )

        results = self.orchestrator.validate_agent_lifecycle(agent)

        self.assertEqual(results["status"], "failed")
        self.assertFalse(results["validations"]["workspace_exists"])
        self.log_test_result(
            "test_agent_lifecycle_validation_missing_workspace",
            True,
            "Correctly detected missing workspace"
        )

    def test_agent_lifecycle_validation_missing_context(self):
        """Test agent lifecycle validation with missing context files."""
        workspace = self.temp_dir / "workspace"
        workspace.mkdir(parents=True)

        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(workspace),
            model="claude-3-5-sonnet",
            task="Test task",
            context_files=[str(workspace / "nonexistent.md")]
        )

        results = self.orchestrator.validate_agent_lifecycle(agent)

        self.assertEqual(results["status"], "failed")
        self.assertFalse(results["validations"]["context_files_exist"])
        self.log_test_result(
            "test_agent_lifecycle_validation_missing_context",
            True,
            "Correctly detected missing context files"
        )

    def test_agent_lifecycle_validation_invalid_model(self):
        """Test agent lifecycle validation with invalid model."""
        workspace = self.temp_dir / "workspace"
        workspace.mkdir(parents=True)

        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(workspace),
            model="invalid-model",
            task="Test task"
        )

        results = self.orchestrator.validate_agent_lifecycle(agent)

        self.assertEqual(results["status"], "failed")
        self.assertFalse(results["validations"]["model_valid"])
        self.log_test_result(
            "test_agent_lifecycle_validation_invalid_model",
            True,
            "Correctly detected invalid model"
        )

    def test_context_package_validation(self):
        """Test context package validation."""
        workspace = self.temp_dir / "workspace"
        workspace.mkdir(parents=True)

        # Create context package structure
        context_dir = workspace / "context"
        context_dir.mkdir()
        (context_dir / "task.md").write_text("# Task")
        (context_dir / "context.json").write_text('{"task": "test"}')

        agent = self.orchestrator.create_agent_config(
            agent_name="test-agent",
            agent_type="working",
            workspace_path=str(workspace),
            model="claude-3-5-sonnet",
            task="Test task",
            context_files=[str(context_dir / "task.md")]
        )

        results = self.orchestrator.validate_agent_lifecycle(agent)
        self.assertEqual(results["status"], "passed")
        self.log_test_result("test_context_package_validation", True, "Context package validated")

    def test_handoff_validation(self):
        """Test agent handoff validation."""
        # Create source agent
        source_workspace = self.temp_dir / "source-workspace"
        source_workspace.mkdir(parents=True)

        source_agent = self.orchestrator.create_agent_config(
            agent_name="source-agent",
            agent_type="working",
            workspace_path=str(source_workspace),
            model="claude-3-5-sonnet",
            task="Source task"
        )

        # Create target agent
        target_workspace = self.temp_dir / "target-workspace"
        target_workspace.mkdir(parents=True)

        target_agent = self.orchestrator.create_agent_config(
            agent_name="target-agent",
            agent_type="qa",
            workspace_path=str(target_workspace),
            model="gpt-4o",
            task="Target task",
            context_files=[str(source_workspace / "deliverable.md")]
        )

        # Validate both agents
        source_results = self.orchestrator.validate_agent_lifecycle(source_agent)
        self.orchestrator.validate_agent_lifecycle(target_agent)

        # For handoff, target should reference source deliverable
        # In this test, we create a deliverable
        deliverable = source_workspace / "deliverable.md"
        deliverable.write_text("# Deliverable")

        target_results_after = self.orchestrator.validate_agent_lifecycle(target_agent)

        self.assertEqual(source_results["status"], "passed")
        self.assertEqual(target_results_after["status"], "passed")
        self.log_test_result("test_handoff_validation", True, "Handoff validation passed")

    def test_deliverable_validation(self):
        """Test deliverable validation."""
        workspace = self.temp_dir / "workspace"
        workspace.mkdir(parents=True)

        deliverable = workspace / "deliverable.md"
        deliverable.write_text("# Deliverable")

        scenario = self.orchestrator.create_test_scenario(
            scenario_name="Deliverable Test",
            description="Test deliverable validation",
            agents=[],
            expected_deliverables=[str(deliverable)]
        )

        results = self.orchestrator.execute_test_scenario(scenario)

        self.assertTrue(results["deliverable_validation"][str(deliverable)])
        self.log_test_result("test_deliverable_validation", True, "Deliverable validated")


if __name__ == "__main__":
    framework = TestFramework(output_dir="test-reports/multi-agent")
    framework.run_tests(__import__(__name__))
