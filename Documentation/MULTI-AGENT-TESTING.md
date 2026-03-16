# Multi-Agent Testing Framework Documentation

**Created**: January 08, 2026
**Status**: Framework Complete
**Purpose**: Comprehensive testing framework for multi-agent orchestration

---

## Overview

The Multi-Agent Testing Framework provides comprehensive testing capabilities for JARVIS multi-agent orchestration scenarios. It supports testing of agent lifecycles, knowledge sharing, handoffs, and complex multi-agent workflows.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              Multi-Agent Test Framework                     │
│                                                             │
│  ┌──────────────────┐    ┌──────────────────┐            │
│  │ Test Orchestrator│    │ Agent Lifecycle  │            │
│  │                  │    │ Testing          │            │
│  │ - Scenario Mgmt  │    │ - Creation       │            │
│  │ - Agent Registry │    │ - Validation     │            │
│  │ - Execution      │    │ - Handoff        │            │
│  └──────────────────┘    └──────────────────┘            │
│           │                        │                       │
│           └────────────┬───────────┘                       │
│                        ▼                                    │
│              ┌──────────────────┐                           │
│              │ Knowledge Sharing│                           │
│              │ Testing          │                           │
│              │ - Creation       │                           │
│              │ - Access         │                           │
│              │ - Application    │                           │
│              │ - Persistence    │                           │
│              └──────────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

---

## Components

### 1. Test Orchestration Framework

**File**: `tests/multi-agent/test-orchestration-framework.py`

**Purpose**: Orchestrates multi-agent test scenarios

**Key Classes**:
- `MultiAgentOrchestrator`: Main orchestration class
- `AgentConfig`: Agent configuration dataclass
- `TestScenario`: Test scenario definition

**Features**:
- Agent configuration creation
- Agent registration
- Test scenario creation
- Scenario execution
- Result validation
- Test reporting

### 2. Agent Lifecycle Testing

**File**: `tests/multi-agent/test-agent-lifecycle.py`

**Purpose**: Tests agent lifecycle operations

**Test Cases**:
- Agent creation
- Agent registration
- Agent lifecycle validation
- Context package validation
- Handoff validation
- Deliverable validation

### 3. Knowledge Sharing Testing

**File**: `tests/multi-agent/test-knowledge-sharing.py`

**Purpose**: Tests knowledge sharing between agents

**Test Cases**:
- Shared context files
- Knowledge base access
- Knowledge application
- Knowledge persistence
- Multi-agent knowledge sharing
- Knowledge isolation

### 4. Test Scenarios

**File**: `tests/multi-agent/test-scenarios.yaml`

**Purpose**: Defines test scenarios for execution

**Scenarios**:
- Basic two-agent workflow
- Three-agent pipeline
- Knowledge sharing test
- Handoff validation
- Model diversity test

---

## Usage

### Basic Usage

```python
from tests.multi-agent.test_orchestration_framework import (
    MultiAgentOrchestrator,
    AgentConfig
)

# Create orchestrator
orchestrator = MultiAgentOrchestrator()

# Create agent configurations
agent1 = orchestrator.create_agent_config(
    agent_name="working-agent",
    agent_type="working",
    workspace_path="/path/to/workspace1",
    model="claude-3-5-sonnet",
    task="Test task",
    context_files=["context.md"]
)

agent2 = orchestrator.create_agent_config(
    agent_name="qa-agent",
    agent_type="qa",
    workspace_path="/path/to/workspace2",
    model="gpt-4o",
    task="QA task",
    context_files=["context.md"]
)

# Create test scenario
scenario = orchestrator.create_test_scenario(
    scenario_name="Test Scenario",
    description="Test multi-agent workflow",
    agents=[agent1, agent2],
    expected_deliverables=["/path/to/workspace1/deliverable.md"],
    validation_rules={"require_all_agents": True}
)

# Execute scenario
results = orchestrator.execute_test_scenario(scenario)

# Generate report
report = orchestrator.generate_test_report()
```

### Running Tests

```bash
# Run agent lifecycle tests
python3 tests/multi-agent/test-agent-lifecycle.py

# Run knowledge sharing tests
python3 tests/multi-agent/test-knowledge-sharing.py

# Run with test framework
python3 -m pytest tests/multi-agent/
```

---

## Test Scenarios

### Scenario 1: Basic Two-Agent Workflow

**Description**: Tests basic two-agent workflow with working and QA agents

**Agents**:
- Working agent (Claude 3.5 Sonnet)
- QA agent (GPT-4o)

**Expected Deliverables**:
- Working agent deliverable
- QA validation report

**Validation**:
- All agents pass lifecycle validation
- Knowledge sharing validated
- All deliverables exist

### Scenario 2: Three-Agent Pipeline

**Description**: Tests three-agent pipeline with sequential handoffs

**Agents**:
- Working agent (creates deliverable)
- QA agent (validates deliverable)
- PM agent (reviews and approves)

**Expected Deliverables**:
- Working agent deliverable
- QA validation report
- PM approval report

**Validation**:
- Sequential handoff validated
- All deliverables exist
- Context packages valid

### Scenario 3: Knowledge Sharing Test

**Description**: Tests knowledge sharing across multiple agents

**Agents**:
- Knowledge creator (creates knowledge base)
- Knowledge consumer 1 (uses knowledge)
- Knowledge consumer 2 (validates knowledge usage)

**Expected Deliverables**:
- Knowledge base
- Consumer outputs
- Validation reports

**Validation**:
- Knowledge sharing validated
- Knowledge persistence validated
- All agents coordinated

---

## Validation Rules

### Agent Lifecycle Validation

- ✅ Config valid
- ✅ Workspace exists
- ✅ Context files exist
- ✅ Model valid

### Knowledge Sharing Validation

- ✅ Shared context count > 0
- ✅ Knowledge base exists (optional)
- ✅ Agent coordination

### Deliverable Validation

- ✅ All expected deliverables exist
- ✅ Deliverable format valid

### Handoff Validation

- ✅ Context package exists
- ✅ Context package valid
- ✅ Deliverable referenced

---

## Test Results

### Result Format

```json
{
  "scenario_id": "scenario-abc123",
  "scenario_name": "Test Scenario",
  "start_time": "2026-01-08T20:00:00",
  "end_time": "2026-01-08T20:05:00",
  "duration_seconds": 300,
  "status": "passed",
  "agent_results": [
    {
      "agent_id": "agent-001",
      "status": "passed",
      "validations": {
        "config_valid": true,
        "workspace_exists": true,
        "context_files_exist": true,
        "model_valid": true
      }
    }
  ],
  "knowledge_sharing": {
    "status": "passed",
    "validations": {
      "shared_context_count": 1,
      "shared_context_valid": true,
      "agent_coordination": true
    }
  },
  "deliverable_validation": {
    "/path/to/deliverable.md": true
  },
  "errors": []
}
```

### Test Report Format

```json
{
  "timestamp": "2026-01-08T20:10:00",
  "total_scenarios": 5,
  "passed": 4,
  "failed": 1,
  "errors": 0,
  "timeouts": 0,
  "pass_rate": 80.0,
  "scenarios": [...]
}
```

---

## Best Practices

### 1. Agent Configuration

- Use unique agent IDs
- Specify valid workspace paths
- Include all required context files
- Use valid model names

### 2. Test Scenarios

- Define clear expected deliverables
- Set appropriate timeouts
- Include validation rules
- Document scenario purpose

### 3. Knowledge Sharing

- Use shared context files for coordination
- Validate knowledge base access
- Test knowledge persistence
- Verify knowledge application

### 4. Error Handling

- Handle missing workspaces gracefully
- Validate context files before use
- Check model availability
- Provide clear error messages

---

## Troubleshooting

### Common Issues

**Issue**: Agent validation fails
- **Solution**: Ensure workspace exists and context files are accessible

**Issue**: Knowledge sharing validation fails
- **Solution**: Verify shared context files exist and are accessible to all agents

**Issue**: Deliverable validation fails
- **Solution**: Check that deliverables are created in expected locations

**Issue**: Test timeout
- **Solution**: Increase timeout or optimize agent execution

---

## Future Enhancements

1. **Parallel Execution**: Support parallel agent execution
2. **Performance Metrics**: Track execution time and resource usage
3. **Visualization**: Create test execution dashboards
4. **Integration**: Integrate with CI/CD pipelines
5. **Advanced Scenarios**: Support more complex multi-agent workflows

---

## References

- JARVIS Framework: `Documentation/USERS-GUIDE.md`
- Multi-Agent PRD: `Shared-Outputs/framework/multi-agent-prd.md`
- Agent Handoff: `jarvis-mcp-server/HANDOFF-IMPLEMENTATION.md`

---

**Documentation Status**: ✅ Complete
**Framework Status**: ✅ Ready for Use

---

**End of Documentation**
