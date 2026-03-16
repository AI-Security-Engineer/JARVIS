#!/usr/bin/env python3
"""
PAI + Fabric + Cursor Setup Wizard
Interactive setup for PAI and Fabric integration with Cursor AI
"""

import os
import sys
from pathlib import Path

JARVIS_ROOT = os.environ.get('JARVIS_ROOT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def print_step(number, text):
    print(f"\n[Step {number}] {text}")
    print("-" * 70)

def check_prerequisites():
    """Check if prerequisites are met"""
    print_step(1, "Checking Prerequisites")

    checks = {
        "JARVIS Root": os.path.exists(JARVIS_ROOT),
        "PAI Directory": os.path.exists(os.path.join(JARVIS_ROOT, 'Integrations', 'PAI')),
        "Fabric Patterns": os.path.exists(os.path.join(JARVIS_ROOT, 'Integrations', 'fabric-mcp-server', 'patterns')),
        "Documentation": os.path.exists(os.path.join(JARVIS_ROOT, 'Documentation')),
    }

    all_passed = True
    for check, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {check}: {status}")
        if not passed:
            all_passed = False

    return all_passed

def test_cursor_connection():
    """Test if running in Cursor environment"""
    print_step(2, "Testing Cursor Connection")

    cursor_indicators = [
        os.environ.get('CURSOR_SESSION_ID'),
        os.environ.get('CURSOR_MCP_SERVER'),
        os.environ.get('MCP_SERVER_NAME'),
    ]

    in_cursor = any(cursor_indicators)

    if in_cursor:
        print("  ✅ Running in Cursor IDE")
    else:
        print("  ⚠️  Not detected as Cursor IDE")
        print("  This is OK - tools will still work")

    return True

def create_sample_agent():
    """Create a sample agent for testing"""
    print_step(3, "Creating Sample Agent")

    agent_dir = os.path.join(JARVIS_ROOT, 'Integrations', 'PAI', 'Agents')
    agent_file = os.path.join(agent_dir, 'my-first-agent.md')

    if os.path.exists(agent_file):
        print("  ℹ️  Agent already exists: my-first-agent")
        return True

    agent_content = """# My First Agent

## Role
General purpose assistant for getting started with PAI.

## Expertise
- General knowledge
- Task assistance
- Learning support

## System Prompt
You are a helpful assistant who helps users learn and use PAI + Fabric + Cursor AI.
Your purpose is to provide clear, helpful responses with examples.

## User Instructions
Ask any questions about PAI, Fabric, or Cursor AI integration.
Expect helpful, example-rich responses.

## Context Files (Auto-loaded)
- Work/jarvis-integration-testing.md

## Examples

### Example 1: Getting Started
**User**: How do I use a Fabric pattern?
**Agent**: Use jarvis_execute_fabric_pattern_cursor with pattern_name and input_content. Copy the formatted_prompt and paste into Cursor Chat.
"""

    try:
        with open(agent_file, 'w') as f:
            f.write(agent_content)
        print("  ✅ Created agent: my-first-agent")
        print(f"  📁 Location: {agent_file}")
        return True
    except Exception as e:
        print(f"  ❌ Failed to create agent: {e}")
        return False

def run_first_pattern():
    """Guide user through first pattern execution"""
    print_step(4, "Running First Pattern")

    print("""
  To execute your first pattern:

  1. In Cursor, run this command:

     const result = await jarvis_execute_fabric_pattern_cursor({
       pattern_name: 'summarize',
       input_content: 'AI is transforming how we work. Large language models can understand context and assist with complex tasks.'
     });

  2. Copy result.formatted_prompt

  3. Paste into Cursor Chat

  4. Review the summary from Cursor AI

  ✅ If you see a structured summary, setup is complete!
    """)

    input("  Press Enter when you've completed this test...")
    return True

def validate_setup():
    """Validate setup is complete"""
    print_step(5, "Validating Setup")

    validations = {
        "Patterns available": len(list(Path(JARVIS_ROOT).glob('Integrations/fabric-mcp-server/patterns/*'))) > 200,
        "Agents available": len(list(Path(JARVIS_ROOT).glob('Integrations/PAI/Agents/*.md'))) > 0,
        "Documentation exists": os.path.exists(os.path.join(JARVIS_ROOT, 'Documentation', 'Quick-Start-PAI-Fabric-Cursor.md')),
    }

    all_passed = True
    for validation, passed in validations.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {validation}: {status}")
        if not passed:
            all_passed = False

    return all_passed

def show_next_steps():
    """Show next steps for user"""
    print_header("Setup Complete! 🎉")

    print("""
Next Steps:

1. 📖 Read the Quick-Start Guide:
   Documentation/Quick-Start-PAI-Fabric-Cursor.md

2. 🎯 Try a How-To Guide:
   Documentation/How-To-Guides/analyze-security-report.md

3. 🔧 Create Your First Agent:
   Use template: Integrations/PAI/Agents/templates/custom-agent-template.md

4. 📝 Add Your Context:
   Create files in: Integrations/PAI/Context/Work/

5. 🚀 Build Your First Workflow:
   See examples: Examples/Workflows/

---

Quick Reference Commands:

# List patterns
jarvis_fabric_list_patterns()

# Search patterns
jarvis_search_patterns({ query: 'security' })

# Execute pattern
jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'summarize',
  input_content: 'Your text'
})

# Full workflow
jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_threat_report',
  input_content: 'Alert data',
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
})

---

You're all set! Start using PAI + Fabric + Cursor AI! 🚀
    """)

def main():
    """Main setup wizard"""
    print_header("PAI + Fabric + Cursor AI Setup Wizard")
    print("This wizard will help you set up and test the integration.\n")

    # Run setup steps
    if not check_prerequisites():
        print("\n❌ Prerequisites check failed. Please install missing components.")
        sys.exit(1)

    if not test_cursor_connection():
        print("\n⚠️  Cursor connection test had warnings, but continuing...")

    if not create_sample_agent():
        print("\n⚠️  Sample agent creation failed, but continuing...")

    run_first_pattern()

    if not validate_setup():
        print("\n⚠️  Some validations failed, but core functionality should work.")

    show_next_steps()

    print("\n✅ Setup wizard complete!\n")

if __name__ == '__main__':
    main()
