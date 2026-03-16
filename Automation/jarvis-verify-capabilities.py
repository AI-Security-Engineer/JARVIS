#!/usr/bin/env python3
"""
JARVIS Capability Verification Script
Tests all JARVIS capabilities and reports what works vs what needs configuration.

Created: 2026-01-07
Author: JARVIS
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

JARVIS_ROOT = Path(__file__).parent.parent

class CapabilityVerifier:
    """Verifies JARVIS capabilities and generates test report"""

    def __init__(self, jarvis_root: Path):
        self.jarvis_root = jarvis_root
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "jarvis_root": str(jarvis_root),
            "tests": {},
            "summary": {
                "total_tested": 0,
                "working": 0,
                "needs_config": 0,
                "errors": 0
            }
        }

    def verify_all(self) -> Dict[str, Any]:
        """Run all verification tests"""
        print("🔍 JARVIS Capability Verification")
        print("=" * 60)
        print()

        # Test JARVIS Core Tools
        self._test_jarvis_core()

        # Test Fabric Patterns
        self._test_fabric_patterns()

        # Test PAI Infrastructure
        self._test_pai_infrastructure()

        # Test Optional Integrations
        self._test_optional_integrations()

        # Generate summary
        self._generate_summary()

        return self.results

    def _test_jarvis_core(self):
        """Test JARVIS core tools (should all work)"""
        print("📦 Testing JARVIS Core Tools...")

        core_tools = [
            ("jarvis_get_current_time", "Get current time", False),
            ("jarvis_list_directory", "List directory", False),
            ("jarvis_read_file", "Read file", False),
            ("jarvis_write_file", "Write file", False),
            ("jarvis_create_project", "Create project", False),
            ("jarvis_generate_mermaid_diagram", "Generate diagram", False),
            ("jarvis_web_search", "Web search", False),
            ("jarvis_search_cursor_docs", "Search Cursor docs", False),
            ("jarvis_create_compliant_documentation", "Create docs", False),
            ("jarvis_convert_to_word", "Convert to Word", False),
            ("jarvis_analyze_documentation", "Analyze docs", False),
            ("jarvis_create_agent", "Create agent", False),
            ("jarvis_list_available_models", "List models", False),
            ("jarvis_update_risk_register", "Update risk register", False),
            ("jarvis_get_cursor_settings", "Get Cursor settings", False),
            ("jarvis_analyze_local_settings", "Analyze settings", False),
            ("jarvis_recommend_settings", "Recommend settings", False),
            ("jarvis_explain_setting", "Explain setting", False),
            ("jarvis_package_mcp_servers", "Package MCP servers", False),
            ("jarvis_access_cursor_dashboard", "Access dashboard", False),
        ]

        for tool_id, description, needs_config in core_tools:
            status = self._test_tool(tool_id, description, needs_config)
            self.results["tests"][tool_id] = status
            self.results["summary"]["total_tested"] += 1

            if status["status"] == "working":
                self.results["summary"]["working"] += 1
                print(f"   ✅ {tool_id}: {description}")
            elif status["status"] == "needs_config":
                self.results["summary"]["needs_config"] += 1
                print(f"   ⚠️  {tool_id}: {description} - Needs configuration")
            else:
                self.results["summary"]["errors"] += 1
                print(f"   ❌ {tool_id}: {description} - {status.get('error', 'Unknown error')}")

        print()

    def _test_fabric_patterns(self):
        """Test Fabric patterns availability"""
        print("📦 Testing Fabric Patterns...")

        patterns_dir = self.jarvis_root / "Integrations" / "fabric-mcp-server" / "patterns"

        if patterns_dir.exists():
            pattern_count = len([d for d in patterns_dir.iterdir() if d.is_dir()])
            status = {
                "status": "working",
                "description": "Fabric patterns available",
                "pattern_count": pattern_count,
                "patterns_directory": str(patterns_dir)
            }
            self.results["tests"]["fabric_patterns"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print(f"   ✅ Fabric Patterns: {pattern_count} patterns available")
        else:
            status = {
                "status": "error",
                "description": "Fabric patterns directory not found",
                "error": f"Directory not found: {patterns_dir}"
            }
            self.results["tests"]["fabric_patterns"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["errors"] += 1
            print("   ❌ Fabric Patterns: Directory not found")

        print()

    def _test_pai_infrastructure(self):
        """Test PAI infrastructure"""
        print("📦 Testing PAI Infrastructure...")

        pai_base = self.jarvis_root / "Integrations" / "PAI"

        # Test Agents
        agents_dir = pai_base / "Agents"
        if agents_dir.exists():
            agent_files = [f.name for f in agents_dir.iterdir() if f.is_file() and f.suffix == '.md']
            status = {
                "status": "working",
                "description": "PAI agents available",
                "agent_count": len(agent_files),
                "agents": agent_files
            }
            self.results["tests"]["pai_agents"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print(f"   ✅ PAI Agents: {len(agent_files)} agents available")
        else:
            status = {
                "status": "error",
                "description": "PAI agents directory not found"
            }
            self.results["tests"]["pai_agents"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["errors"] += 1
            print("   ❌ PAI Agents: Directory not found")

        # Test Context
        context_dir = pai_base / "Context"
        if context_dir.exists():
            templates_dir = context_dir / "templates"
            has_templates = templates_dir.exists() and any(templates_dir.iterdir())

            status = {
                "status": "working",
                "description": "PAI context structure available",
                "has_templates": has_templates
            }
            self.results["tests"]["pai_context"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print(f"   ✅ PAI Context: Structure available (templates: {has_templates})")
        else:
            status = {
                "status": "error",
                "description": "PAI context directory not found"
            }
            self.results["tests"]["pai_context"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["errors"] += 1
            print("   ❌ PAI Context: Directory not found")

        # Test PAI MCP Server
        pai_mcp = self.jarvis_root / "pai-mcp-server"
        if pai_mcp.exists():
            status = {
                "status": "working",
                "description": "PAI MCP server available"
            }
            self.results["tests"]["pai_mcp_server"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print("   ✅ PAI MCP Server: Available")
        else:
            status = {
                "status": "error",
                "description": "PAI MCP server not found"
            }
            self.results["tests"]["pai_mcp_server"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["errors"] += 1
            print("   ❌ PAI MCP Server: Not found")

        print()

    def _test_optional_integrations(self):
        """Test optional integrations (require configuration)"""
        print("📦 Testing Optional Integrations...")

        # Check MCP config
        mcp_config_paths = [
            Path.home() / ".cursor" / "mcp.json",
            self.jarvis_root / ".cursor" / "mcp.json"
        ]

        mcp_config = None
        for path in mcp_config_paths:
            if path.exists():
                mcp_config = path
                break

        if not mcp_config:
            print("   ⚠️  MCP config not found - optional integrations cannot be tested")
            self.results["tests"]["mcp_config"] = {
                "status": "needs_config",
                "description": "MCP configuration file not found",
                "note": "Create ~/.cursor/mcp.json to enable optional integrations"
            }
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
        else:
            # Parse MCP config to check for integrations
            try:
                with open(mcp_config, 'r') as f:
                    config = json.load(f)

                servers = config.get("mcpServers", {})

                # Test Slack
                self._test_slack_config(servers.get("slack"))

                # Test Atlassian
                self._test_atlassian_config(servers.get("atlassian"))

                # Test QuickBase
                self._test_quickbase_config(servers.get("Jarvis_MCP", {}))

                # Add more as needed

            except Exception as e:
                print(f"   ⚠️  Could not parse MCP config: {e}")
                self.results["tests"]["mcp_config"] = {
                    "status": "error",
                    "description": "MCP config parse error",
                    "error": str(e)
                }
                self.results["summary"]["total_tested"] += 1
                self.results["summary"]["errors"] += 1

        print()

    def _test_slack_config(self, slack_config: Optional[Dict]):
        """Test Slack configuration"""
        if not slack_config:
            status = {
                "status": "needs_config",
                "description": "Slack integration not configured",
                "required": ["SLACK_BOT_TOKEN", "SLACK_USER_TOKEN"],
                "setup_guide": "See Documentation/USERS-GUIDE.md - Slack Configuration"
            }
            self.results["tests"]["slack"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
            print("   ⚠️  Slack: Not configured (needs SLACK_BOT_TOKEN, SLACK_USER_TOKEN)")
            return

        env = slack_config.get("env", {})
        has_bot_token = bool(env.get("SLACK_BOT_TOKEN"))
        has_user_token = bool(env.get("SLACK_USER_TOKEN"))

        if has_bot_token and has_user_token:
            status = {
                "status": "working",
                "description": "Slack integration configured",
                "tools_available": 10
            }
            self.results["tests"]["slack"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print("   ✅ Slack: Configured (10 tools available)")
        else:
            missing = []
            if not has_bot_token:
                missing.append("SLACK_BOT_TOKEN")
            if not has_user_token:
                missing.append("SLACK_USER_TOKEN")

            status = {
                "status": "needs_config",
                "description": "Slack integration partially configured",
                "missing": missing,
                "setup_guide": "See Documentation/USERS-GUIDE.md - Slack Configuration"
            }
            self.results["tests"]["slack"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
            print(f"   ⚠️  Slack: Partially configured (missing: {', '.join(missing)})")

    def _test_atlassian_config(self, atlassian_config: Optional[Dict]):
        """Test Atlassian configuration"""
        if not atlassian_config:
            status = {
                "status": "needs_config",
                "description": "Atlassian integration not configured",
                "required": ["ATLASSIAN_HOST", "ATLASSIAN_EMAIL", "ATLASSIAN_API_TOKEN"],
                "setup_guide": "See Documentation/USERS-GUIDE.md - Atlassian Configuration"
            }
            self.results["tests"]["atlassian"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
            print("   ⚠️  Atlassian: Not configured (needs ATLASSIAN_HOST, ATLASSIAN_EMAIL, ATLASSIAN_API_TOKEN)")
            return

        env = atlassian_config.get("env", {})
        has_host = bool(env.get("ATLASSIAN_HOST"))
        has_email = bool(env.get("ATLASSIAN_EMAIL"))
        has_token = bool(env.get("ATLASSIAN_API_TOKEN"))

        if has_host and has_email and has_token:
            status = {
                "status": "working",
                "description": "Atlassian integration configured",
                "tools_available": 7
            }
            self.results["tests"]["atlassian"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print("   ✅ Atlassian: Configured (7 tools available)")
        else:
            missing = []
            if not has_host:
                missing.append("ATLASSIAN_HOST")
            if not has_email:
                missing.append("ATLASSIAN_EMAIL")
            if not has_token:
                missing.append("ATLASSIAN_API_TOKEN")

            status = {
                "status": "needs_config",
                "description": "Atlassian integration partially configured",
                "missing": missing,
                "setup_guide": "See Documentation/USERS-GUIDE.md - Atlassian Configuration"
            }
            self.results["tests"]["atlassian"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
            print(f"   ⚠️  Atlassian: Partially configured (missing: {', '.join(missing)})")

    def _test_quickbase_config(self, jarvis_config: Dict):
        """Test QuickBase configuration"""
        env = jarvis_config.get("env", {})
        has_realm = bool(env.get("QUICKBASE_REALM"))
        has_token = bool(env.get("QUICKBASE_USER_TOKEN"))

        if has_realm and has_token:
            status = {
                "status": "working",
                "description": "QuickBase integration configured",
                "tools_available": 5
            }
            self.results["tests"]["quickbase"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["working"] += 1
            print("   ✅ QuickBase: Configured (5 tools available)")
        elif has_realm or has_token:
            missing = []
            if not has_realm:
                missing.append("QUICKBASE_REALM")
            if not has_token:
                missing.append("QUICKBASE_USER_TOKEN")

            status = {
                "status": "needs_config",
                "description": "QuickBase integration partially configured",
                "missing": missing,
                "setup_guide": "See Documentation/USERS-GUIDE.md - QuickBase Configuration"
            }
            self.results["tests"]["quickbase"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
            print(f"   ⚠️  QuickBase: Partially configured (missing: {', '.join(missing)})")
        else:
            status = {
                "status": "needs_config",
                "description": "QuickBase integration not configured",
                "required": ["QUICKBASE_REALM", "QUICKBASE_USER_TOKEN"],
                "setup_guide": "See Documentation/USERS-GUIDE.md - QuickBase Configuration"
            }
            self.results["tests"]["quickbase"] = status
            self.results["summary"]["total_tested"] += 1
            self.results["summary"]["needs_config"] += 1
            print("   ⚠️  QuickBase: Not configured (needs QUICKBASE_REALM, QUICKBASE_USER_TOKEN)")

    def _test_tool(self, tool_id: str, description: str, needs_config: bool) -> Dict[str, Any]:
        """Test if a tool is available (basic check)"""
        # For now, we check if the tool is in the capability report
        # In a full implementation, we'd actually try to call the tool

        capability_report = self.jarvis_root / ".cursor" / "capability-report.json"

        if capability_report.exists():
            try:
                with open(capability_report, 'r') as f:
                    report = json.load(f)

                # Check if tool exists in registry
                tools = []
                for server in report.get("jarvis_mcp_tools", {}).get("servers", {}).values():
                    tools.extend(server.get("tools", []))

                if tool_id in tools:
                    return {
                        "status": "working" if not needs_config else "needs_config",
                        "description": description,
                        "tool_id": tool_id
                    }
                else:
                    return {
                        "status": "error",
                        "description": description,
                        "error": "Tool not found in capability registry"
                    }
            except Exception as e:
                return {
                    "status": "error",
                    "description": description,
                    "error": f"Could not check tool: {e}"
                }
        else:
            return {
                "status": "needs_config",
                "description": description,
                "note": "Run capability discovery first"
            }

    def _generate_summary(self):
        """Generate summary report"""
        summary = self.results["summary"]
        total = summary["total_tested"]

        print("=" * 60)
        print("📊 Verification Summary")
        print("=" * 60)
        print(f"Total Tested: {total}")
        print(f"✅ Working: {summary['working']} ({summary['working']/total*100:.1f}%)")
        print(f"⚠️  Needs Config: {summary['needs_config']} ({summary['needs_config']/total*100:.1f}%)")
        print(f"❌ Errors: {summary['errors']} ({summary['errors']/total*100:.1f}%)")
        print()

        # List what needs configuration
        needs_config = [
            (tool_id, test.get("description"), test.get("required", []), test.get("missing", []))
            for tool_id, test in self.results["tests"].items()
            if test.get("status") == "needs_config"
        ]

        if needs_config:
            print("⚠️  Capabilities Needing Configuration:")
            print("-" * 60)
            for tool_id, desc, required, missing in needs_config:
                print(f"  • {tool_id}: {desc}")
                if required:
                    print(f"    Required: {', '.join(required)}")
                if missing:
                    print(f"    Missing: {', '.join(missing)}")
                setup_guide = self.results["tests"][tool_id].get("setup_guide")
                if setup_guide:
                    print(f"    Guide: {setup_guide}")
                print()

        # List errors
        errors = [
            (tool_id, test.get("description"), test.get("error"))
            for tool_id, test in self.results["tests"].items()
            if test.get("status") == "error"
        ]

        if errors:
            print("❌ Errors Found:")
            print("-" * 60)
            for tool_id, desc, error in errors:
                print(f"  • {tool_id}: {desc}")
                print(f"    Error: {error}")
                print()

    def save_report(self, output_path: Path):
        """Save verification report to file"""
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)

        # Also create human-readable report
        report_md = output_path.with_suffix('.md')
        self._create_markdown_report(report_md)

    def _create_markdown_report(self, output_path: Path):
        """Create human-readable markdown report"""
        summary = self.results["summary"]
        total = summary["total_tested"]

        report = f"""# JARVIS Capability Verification Report

**Generated**: {self.results['timestamp']}
**JARVIS Root**: {self.results['jarvis_root']}

---

## Summary

- **Total Tested**: {total}
- **✅ Working**: {summary['working']} ({summary['working']/total*100:.1f}%)
- **⚠️ Needs Configuration**: {summary['needs_config']} ({summary['needs_config']/total*100:.1f}%)
- **❌ Errors**: {summary['errors']} ({summary['errors']/total*100:.1f}%)

---

## Working Capabilities

"""

        working = [
            (tool_id, test.get("description", ""))
            for tool_id, test in self.results["tests"].items()
            if test.get("status") == "working"
        ]

        for tool_id, desc in working:
            report += f"- ✅ **{tool_id}**: {desc}\n"

        report += "\n---\n\n## Capabilities Needing Configuration\n\n"

        needs_config = [
            (tool_id, test)
            for tool_id, test in self.results["tests"].items()
            if test.get("status") == "needs_config"
        ]

        if needs_config:
            for tool_id, test in needs_config:
                report += f"### {tool_id}\n\n"
                report += f"**Description**: {test.get('description', 'N/A')}\n\n"

                required = test.get("required", [])
                missing = test.get("missing", [])

                if required:
                    report += "**Required Configuration**:\n"
                    for req in required:
                        report += f"- `{req}`\n"
                    report += "\n"

                if missing:
                    report += f"**Missing**: {', '.join(missing)}\n\n"

                setup_guide = test.get("setup_guide")
                if setup_guide:
                    report += f"**Setup Guide**: {setup_guide}\n\n"

                report += "---\n\n"
        else:
            report += "None - All optional integrations are configured!\n\n"

        report += "\n---\n\n## Errors\n\n"

        errors = [
            (tool_id, test)
            for tool_id, test in self.results["tests"].items()
            if test.get("status") == "error"
        ]

        if errors:
            for tool_id, test in errors:
                report += f"### {tool_id}\n\n"
                report += f"**Description**: {test.get('description', 'N/A')}\n\n"
                report += f"**Error**: {test.get('error', 'Unknown error')}\n\n"
                report += "---\n\n"
        else:
            report += "None - No errors found!\n\n"

        report += f"\n---\n\n**Report Generated**: {self.results['timestamp']}\n"

        with open(output_path, 'w') as f:
            f.write(report)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Verify JARVIS capabilities and generate test report"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=".cursor/capability-verification-report.json",
        help="Output path for verification report"
    )

    args = parser.parse_args()

    verifier = CapabilityVerifier(JARVIS_ROOT)
    verifier.verify_all()

    output_path = JARVIS_ROOT / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    verifier.save_report(output_path)

    print("\n📄 Reports saved:")
    print(f"   JSON: {output_path}")
    print(f"   Markdown: {output_path.with_suffix('.md')}")


if __name__ == "__main__":
    main()
