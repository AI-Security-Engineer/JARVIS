#!/usr/bin/env python3
"""
Knowledge Sharing Testing

Tests knowledge sharing between agents including:
- Knowledge creation testing
- Knowledge access testing
- Knowledge application testing
- Knowledge persistence testing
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


class TestKnowledgeSharing(JarvisTestCase):
    """Test knowledge sharing between agents."""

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

    def test_shared_context_files(self):
        """Test knowledge sharing via shared context files."""
        # Create shared context
        shared_context = self.temp_dir / "shared-context.md"
        shared_context.write_text("# Shared Knowledge\n\nThis is shared context.")

        # Create agent 1
        workspace1 = self.temp_dir / "workspace1"
        workspace1.mkdir(parents=True)

        agent1 = self.orchestrator.create_agent_config(
            agent_name="agent-1",
            agent_type="working",
            workspace_path=str(workspace1),
            model="claude-3-5-sonnet",
            task="Task 1",
            context_files=[str(shared_context)]
        )

        # Create agent 2
        workspace2 = self.temp_dir / "workspace2"
        workspace2.mkdir(parents=True)

        agent2 = self.orchestrator.create_agent_config(
            agent_name="agent-2",
            agent_type="qa",
            workspace_path=str(workspace2),
            model="gpt-4o",
            task="Task 2",
            context_files=[str(shared_context)]
        )

        # Validate knowledge sharing
        results = self.orchestrator.validate_knowledge_sharing([agent1, agent2])

        self.assertEqual(results["status"], "passed")
        self.assertEqual(results["validations"]["shared_context_count"], 1)
        self.assertTrue(results["validations"]["shared_context_valid"])
        self.assertTrue(results["validations"]["agent_coordination"])
        self.log_test_result("test_shared_context_files", True, "Shared context validated")

    def test_knowledge_base_access(self):
        """Test knowledge base access."""
        # Create knowledge base
        kb_dir = self.temp_dir / "knowledge-base"
        kb_dir.mkdir(parents=True)
        (kb_dir / "knowledge.md").write_text("# Knowledge Base")

        # Create agents
        workspace1 = self.temp_dir / "workspace1"
        workspace1.mkdir(parents=True)

        agent1 = self.orchestrator.create_agent_config(
            agent_name="agent-1",
            agent_type="working",
            workspace_path=str(workspace1),
            model="claude-3-5-sonnet",
            task="Task 1"
        )

        workspace2 = self.temp_dir / "workspace2"
        workspace2.mkdir(parents=True)

        agent2 = self.orchestrator.create_agent_config(
            agent_name="agent-2",
            agent_type="qa",
            workspace_path=str(workspace2),
            model="gpt-4o",
            task="Task 2"
        )

        # Validate knowledge base access
        results = self.orchestrator.validate_knowledge_sharing(
            [agent1, agent2],
            knowledge_base_path=str(kb_dir)
        )

        self.assertEqual(results["status"], "passed")
        self.assertTrue(results["validations"]["knowledge_base_exists"])
        self.log_test_result("test_knowledge_base_access", True, "Knowledge base access validated")

    def test_knowledge_application(self):
        """Test knowledge application across agents."""
        # Create shared knowledge
        shared_knowledge = self.temp_dir / "shared-knowledge.md"
        shared_knowledge.write_text(
            "# Shared Knowledge\n\n"
            "Key Information:\n"
            "- Pattern: Use X for Y\n"
            "- Rule: Always validate Z\n"
        )

        # Create agent 1 (creates knowledge)
        workspace1 = self.temp_dir / "workspace1"
        workspace1.mkdir(parents=True)
        (workspace1 / "output.md").write_text("Output using pattern X")

        agent1 = self.orchestrator.create_agent_config(
            agent_name="knowledge-creator",
            agent_type="working",
            workspace_path=str(workspace1),
            model="claude-3-5-sonnet",
            task="Create knowledge",
            context_files=[str(shared_knowledge)]
        )

        # Create agent 2 (applies knowledge)
        workspace2 = self.temp_dir / "workspace2"
        workspace2.mkdir(parents=True)

        agent2 = self.orchestrator.create_agent_config(
            agent_name="knowledge-applier",
            agent_type="qa",
            workspace_path=str(workspace2),
            model="gpt-4o",
            task="Apply knowledge",
            context_files=[str(shared_knowledge), str(workspace1 / "output.md")]
        )

        # Validate knowledge application
        results = self.orchestrator.validate_knowledge_sharing([agent1, agent2])

        self.assertEqual(results["status"], "passed")
        self.assertEqual(results["validations"]["shared_context_count"], 2)
        self.log_test_result("test_knowledge_application", True, "Knowledge application validated")

    def test_knowledge_persistence(self):
        """Test knowledge persistence."""
        # Create persistent knowledge store
        kb_dir = self.temp_dir / "knowledge-store"
        kb_dir.mkdir(parents=True)

        # Create knowledge file
        knowledge_file = kb_dir / "persistent-knowledge.md"
        knowledge_file.write_text("# Persistent Knowledge\n\nThis knowledge persists.")

        # Create agent 1
        workspace1 = self.temp_dir / "workspace1"
        workspace1.mkdir(parents=True)

        agent1 = self.orchestrator.create_agent_config(
            agent_name="agent-1",
            agent_type="working",
            workspace_path=str(workspace1),
            model="claude-3-5-sonnet",
            task="Task 1",
            context_files=[str(knowledge_file)]
        )

        # Simulate knowledge update
        knowledge_file.write_text(
            "# Persistent Knowledge\n\n"
            "This knowledge persists.\n"
            "Updated: New information added."
        )

        # Create agent 2 (accesses updated knowledge)
        workspace2 = self.temp_dir / "workspace2"
        workspace2.mkdir(parents=True)

        agent2 = self.orchestrator.create_agent_config(
            agent_name="agent-2",
            agent_type="qa",
            workspace_path=str(workspace2),
            model="gpt-4o",
            task="Task 2",
            context_files=[str(knowledge_file)]
        )

        # Validate knowledge persistence
        results = self.orchestrator.validate_knowledge_sharing(
            [agent1, agent2],
            knowledge_base_path=str(kb_dir)
        )

        self.assertEqual(results["status"], "passed")
        self.assertTrue(results["validations"]["knowledge_base_exists"])
        self.log_test_result("test_knowledge_persistence", True, "Knowledge persistence validated")

    def test_multi_agent_knowledge_sharing(self):
        """Test knowledge sharing across multiple agents."""
        # Create shared knowledge
        shared_kb = self.temp_dir / "shared-kb"
        shared_kb.mkdir(parents=True)
        (shared_kb / "knowledge.md").write_text("# Shared Knowledge")

        # Create multiple agents
        agents = []
        for i in range(3):
            workspace = self.temp_dir / f"workspace{i+1}"
            workspace.mkdir(parents=True)

            agent = self.orchestrator.create_agent_config(
                agent_name=f"agent-{i+1}",
                agent_type="working" if i == 0 else "qa" if i == 1 else "specialized",
                workspace_path=str(workspace),
                model="claude-3-5-sonnet" if i == 0 else "gpt-4o" if i == 1 else "gemini-2.0-flash",
                task=f"Task {i+1}",
                context_files=[str(shared_kb / "knowledge.md")]
            )
            agents.append(agent)

        # Validate multi-agent knowledge sharing
        results = self.orchestrator.validate_knowledge_sharing(
            agents,
            knowledge_base_path=str(shared_kb)
        )

        self.assertEqual(results["status"], "passed")
        self.assertEqual(results["validations"]["shared_context_count"], 1)
        self.assertTrue(results["validations"]["agent_coordination"])
        self.log_test_result(
            "test_multi_agent_knowledge_sharing",
            True,
            "Multi-agent knowledge sharing validated"
        )

    def test_knowledge_isolation(self):
        """Test knowledge isolation when agents don't share context."""
        # Create isolated contexts
        context1 = self.temp_dir / "context1.md"
        context1.write_text("# Isolated Context 1")

        context2 = self.temp_dir / "context2.md"
        context2.write_text("# Isolated Context 2")

        # Create agents with isolated contexts
        workspace1 = self.temp_dir / "workspace1"
        workspace1.mkdir(parents=True)

        agent1 = self.orchestrator.create_agent_config(
            agent_name="agent-1",
            agent_type="working",
            workspace_path=str(workspace1),
            model="claude-3-5-sonnet",
            task="Task 1",
            context_files=[str(context1)]
        )

        workspace2 = self.temp_dir / "workspace2"
        workspace2.mkdir(parents=True)

        agent2 = self.orchestrator.create_agent_config(
            agent_name="agent-2",
            agent_type="qa",
            workspace_path=str(workspace2),
            model="gpt-4o",
            task="Task 2",
            context_files=[str(context2)]
        )

        # Validate knowledge isolation
        results = self.orchestrator.validate_knowledge_sharing([agent1, agent2])

        # Should still pass (isolation is valid)
        self.assertEqual(results["status"], "passed")
        self.assertEqual(results["validations"]["shared_context_count"], 2)  # Both contexts counted
        self.log_test_result("test_knowledge_isolation", True, "Knowledge isolation validated")


if __name__ == "__main__":
    framework = TestFramework(output_dir="test-reports/multi-agent")
    framework.run_tests(__import__(__name__))
