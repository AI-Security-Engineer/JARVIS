#!/usr/bin/env python3
"""
Multi-Agent Test Orchestration Framework

Provides test orchestration capabilities for multi-agent scenarios including:
- Multi-agent test setup
- Agent lifecycle management
- Test scenario definitions
- Orchestration scripts
"""

import json
import time
import uuid
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass

# Add jarvis-common parent to path for package imports
jarvis_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(jarvis_root))

# Simple fallback classes if imports fail
class JarvisLogger:
    def __init__(self, context_name):
        self.context_name = context_name
    def info(self, action, message, context=None):
        print(f"[INFO] {action}: {message}")
    def error(self, action, message, context=None):
        print(f"[ERROR] {action}: {message}")
    def warning(self, action, message, context=None):
        print(f"[WARNING] {action}: {message}")

class ErrorHandler:
    def __init__(self, logger=None):
        self.logger = logger
    def handle_error(self, error, action, context=None):
        if self.logger:
            self.logger.error(action, str(error), context)


@dataclass
class AgentConfig:
    """Agent configuration for testing."""
    agent_id: str
    agent_name: str
    agent_type: str  # 'working', 'qa', 'pm', 'specialized'
    workspace_path: str
    model: str
    task: str
    context_files: List[str]
    project_name: Optional[str] = None


@dataclass
class TestScenario:
    """Test scenario definition."""
    scenario_id: str
    scenario_name: str
    description: str
    agents: List[AgentConfig]
    expected_deliverables: List[str]
    validation_rules: Dict[str, Any]
    timeout_seconds: int = 3600


class MultiAgentOrchestrator:
    """Orchestrates multi-agent test scenarios."""

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else Path("test-reports/multi-agent")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = JarvisLogger(context_name="MultiAgentOrchestrator")
        self.error_handler = ErrorHandler(logger=self.logger)
        self.active_agents: Dict[str, AgentConfig] = {}
        self.test_results: List[Dict[str, Any]] = []

    def create_agent_config(
        self,
        agent_name: str,
        agent_type: str,
        workspace_path: str,
        model: str,
        task: str,
        context_files: Optional[List[str]] = None,
        project_name: Optional[str] = None
    ) -> AgentConfig:
        """Create agent configuration for testing."""
        agent_id = f"test-agent-{uuid.uuid4().hex[:8]}"
        return AgentConfig(
            agent_id=agent_id,
            agent_name=agent_name,
            agent_type=agent_type,
            workspace_path=workspace_path,
            model=model,
            task=task,
            context_files=context_files or [],
            project_name=project_name
        )

    def register_agent(self, agent_config: AgentConfig) -> str:
        """Register an agent for testing."""
        self.active_agents[agent_config.agent_id] = agent_config
        self.logger.info(
            "register_agent",
            f"Agent registered: {agent_config.agent_name} ({agent_config.agent_id})",
            {"agent_id": agent_config.agent_id, "agent_type": agent_config.agent_type}
        )
        return agent_config.agent_id

    def create_test_scenario(
        self,
        scenario_name: str,
        description: str,
        agents: List[AgentConfig],
        expected_deliverables: List[str],
        validation_rules: Optional[Dict[str, Any]] = None,
        timeout_seconds: int = 3600
    ) -> TestScenario:
        """Create a test scenario."""
        scenario_id = f"scenario-{uuid.uuid4().hex[:8]}"
        return TestScenario(
            scenario_id=scenario_id,
            scenario_name=scenario_name,
            description=description,
            agents=agents,
            expected_deliverables=expected_deliverables,
            validation_rules=validation_rules or {},
            timeout_seconds=timeout_seconds
        )

    def validate_agent_lifecycle(self, agent_config: AgentConfig) -> Dict[str, Any]:
        """Validate agent lifecycle (creation, context, handoff, deliverable)."""
        results = {
            "agent_id": agent_config.agent_id,
            "agent_name": agent_config.agent_name,
            "validations": {},
            "status": "pending",
            "timestamp": datetime.now().isoformat()
        }

        try:
            # Validate agent configuration
            results["validations"]["config_valid"] = self._validate_config(agent_config)

            # Validate workspace exists
            workspace_path = Path(agent_config.workspace_path)
            results["validations"]["workspace_exists"] = workspace_path.exists()

            # Validate context files exist
            context_valid = True
            for context_file in agent_config.context_files:
                context_path = Path(context_file)
                if not context_path.exists():
                    context_valid = False
                    break
            results["validations"]["context_files_exist"] = context_valid

            # Validate model selection
            results["validations"]["model_valid"] = agent_config.model in [
                "claude-3-5-sonnet", "gpt-4o", "gemini-2.0-flash", "o1"
            ]

            # Overall status
            all_valid = all(results["validations"].values())
            results["status"] = "passed" if all_valid else "failed"

        except Exception as e:
            results["status"] = "error"
            results["error"] = str(e)
            self.error_handler.handle_error(e, "validate_agent_lifecycle", {
                "agent_id": agent_config.agent_id
            })

        return results

    def validate_knowledge_sharing(
        self,
        agent_configs: List[AgentConfig],
        knowledge_base_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Validate knowledge sharing between agents."""
        results = {
            "agents": [a.agent_id for a in agent_configs],
            "validations": {},
            "status": "pending",
            "timestamp": datetime.now().isoformat()
        }

        try:
            # Validate shared context files
            shared_context = set()
            for agent in agent_configs:
                shared_context.update(agent.context_files)

            results["validations"]["shared_context_count"] = len(shared_context)
            results["validations"]["shared_context_valid"] = len(shared_context) > 0

            # Validate knowledge base access
            if knowledge_base_path:
                kb_path = Path(knowledge_base_path)
                results["validations"]["knowledge_base_exists"] = kb_path.exists()
            else:
                results["validations"]["knowledge_base_exists"] = True  # Optional

            # Validate agent coordination
            results["validations"]["agent_coordination"] = len(agent_configs) > 1

            # Overall status - knowledge base is optional, so don't require shared context if KB exists
            required_validations = ["agent_coordination"]
            if knowledge_base_path:
                required_validations.append("knowledge_base_exists")
            else:
                # If no KB, require shared context
                required_validations.append("shared_context_valid")

            all_valid = all(results["validations"].get(key, False) for key in required_validations)
            results["status"] = "passed" if all_valid else "failed"

        except Exception as e:
            results["status"] = "error"
            results["error"] = str(e)
            self.error_handler.handle_error(e, "validate_knowledge_sharing", {
                "agent_count": len(agent_configs)
            })

        return results

    def execute_test_scenario(self, scenario: TestScenario) -> Dict[str, Any]:
        """Execute a test scenario."""
        start_time = time.time()
        results = {
            "scenario_id": scenario.scenario_id,
            "scenario_name": scenario.scenario_name,
            "start_time": datetime.now().isoformat(),
            "agent_results": [],
            "deliverable_validation": {},
            "status": "running",
            "errors": []
        }

        try:
            # Register all agents
            for agent in scenario.agents:
                self.register_agent(agent)

            # Validate agent lifecycles
            for agent in scenario.agents:
                agent_result = self.validate_agent_lifecycle(agent)
                results["agent_results"].append(agent_result)

            # Validate knowledge sharing
            knowledge_result = self.validate_knowledge_sharing(scenario.agents)
            results["knowledge_sharing"] = knowledge_result

            # Validate deliverables
            for deliverable in scenario.expected_deliverables:
                deliverable_path = Path(deliverable)
                results["deliverable_validation"][deliverable] = deliverable_path.exists()

            # Check timeout
            elapsed_time = time.time() - start_time
            if elapsed_time > scenario.timeout_seconds:
                results["status"] = "timeout"
                results["errors"].append(f"Scenario timed out after {elapsed_time:.2f} seconds")
            else:
                # Determine overall status
                all_agents_passed = all(
                    r["status"] == "passed" for r in results["agent_results"]
                )
                all_deliverables_exist = all(results["deliverable_validation"].values())
                knowledge_passed = results["knowledge_sharing"]["status"] == "passed"

                if all_agents_passed and all_deliverables_exist and knowledge_passed:
                    results["status"] = "passed"
                else:
                    results["status"] = "failed"
                    if not all_agents_passed:
                        results["errors"].append("Some agents failed validation")
                    if not all_deliverables_exist:
                        results["errors"].append("Some deliverables missing")
                    if not knowledge_passed:
                        results["errors"].append("Knowledge sharing validation failed")

            results["end_time"] = datetime.now().isoformat()
            results["duration_seconds"] = elapsed_time

        except Exception as e:
            results["status"] = "error"
            results["errors"].append(str(e))
            results["end_time"] = datetime.now().isoformat()
            self.error_handler.handle_error(e, "execute_test_scenario", {
                "scenario_id": scenario.scenario_id
            })

        # Save results
        self.test_results.append(results)
        self._save_scenario_results(scenario.scenario_id, results)

        return results

    def _validate_config(self, agent_config: AgentConfig) -> bool:
        """Validate agent configuration."""
        required_fields = ["agent_id", "agent_name", "agent_type", "workspace_path", "model", "task"]
        return all(getattr(agent_config, field) for field in required_fields)

    def _save_scenario_results(self, scenario_id: str, results: Dict[str, Any]):
        """Save scenario results to file."""
        results_file = self.output_dir / f"scenario-{scenario_id}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)

        self.logger.info(
            "save_scenario_results",
            f"Scenario results saved: {scenario_id}",
            {"status": results["status"], "file": str(results_file)}
        )

    def generate_test_report(self) -> Dict[str, Any]:
        """Generate comprehensive test report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_scenarios": len(self.test_results),
            "passed": sum(1 for r in self.test_results if r["status"] == "passed"),
            "failed": sum(1 for r in self.test_results if r["status"] == "failed"),
            "errors": sum(1 for r in self.test_results if r["status"] == "error"),
            "timeouts": sum(1 for r in self.test_results if r["status"] == "timeout"),
            "scenarios": self.test_results
        }

        if report["total_scenarios"] > 0:
            report["pass_rate"] = round(
                (report["passed"] / report["total_scenarios"]) * 100, 2
            )
        else:
            report["pass_rate"] = 0

        # Save report
        report_file = self.output_dir / f"test-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)

        self.logger.info(
            "generate_test_report",
            f"Test report generated: {report['pass_rate']}% pass rate",
            report
        )

        return report


if __name__ == "__main__":
    # Example usage
    orchestrator = MultiAgentOrchestrator()

    # Create test agents
    agent1 = orchestrator.create_agent_config(
        agent_name="test-working-agent",
        agent_type="working",
        workspace_path="/tmp/test-workspace-1",
        model="claude-3-5-sonnet",
        task="Test task for working agent",
        context_files=["test-context.md"]
    )

    agent2 = orchestrator.create_agent_config(
        agent_name="test-qa-agent",
        agent_type="qa",
        workspace_path="/tmp/test-workspace-2",
        model="gpt-4o",
        task="Test task for QA agent",
        context_files=["test-context.md"]
    )

    # Create test scenario
    scenario = orchestrator.create_test_scenario(
        scenario_name="Multi-Agent Test Scenario",
        description="Test multi-agent orchestration",
        agents=[agent1, agent2],
        expected_deliverables=["/tmp/test-workspace-1/deliverable.md"],
        validation_rules={"require_all_agents": True}
    )

    # Execute scenario
    results = orchestrator.execute_test_scenario(scenario)

    # Generate report
    report = orchestrator.generate_test_report()

    print(f"Test Status: {results['status']}")
    print(f"Pass Rate: {report['pass_rate']}%")
