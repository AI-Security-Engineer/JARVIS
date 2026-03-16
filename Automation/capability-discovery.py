#!/usr/bin/env python3
"""
JARVIS Capability Discovery Script
Discovers and validates all JARVIS, PAI, and Fabric capabilities with logging and error control.

Purpose: Provide token-efficient, portable context for AI agents
Author: JARVIS
Date: 2026-01-07
Version: 1.0.0

Usage:
    python3 Automation/capability-discovery.py [--format json|yaml|markdown] [--output FILE]

Output: Structured capability report with validation status
"""

import os
import sys
import json
import yaml
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/capability-discovery.log"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("CapabilityDiscovery")


class CapabilityDiscoveryError(Exception):
    """Custom exception for capability discovery errors"""

    pass


class CapabilityDiscovery:
    """Discovers and validates JARVIS, PAI, and Fabric capabilities"""

    def __init__(self, jarvis_root: str):
        self.jarvis_root = Path(jarvis_root)
        self.discovery_time = datetime.now().isoformat()
        self.errors = []
        self.warnings = []
        self.capabilities = {
            "discovery_metadata": {
                "timestamp": self.discovery_time,
                "jarvis_root": str(self.jarvis_root),
                "version": "2.2.0",
            },
            "jarvis_mcp_tools": {},
            "fabric_patterns": {},
            "pai_infrastructure": {},
            "workflows": {},
            "project_structure": {},
            "cursor_features": {},
            "automation_capabilities": {},
            "github_audit_pipeline": {},
            "jarvis_kali": {},
            "local_tool_coverage": {},
            "appsec_pipeline_scripts": {},
            "validation": {},
        }

        logger.info(f"Initializing capability discovery at {jarvis_root}")

    def discover_all(self) -> Dict[str, Any]:
        """Execute complete capability discovery with error handling"""
        try:
            logger.info("=== Starting Capability Discovery ===")

            # Phase 1: JARVIS MCP Tools
            self._discover_jarvis_tools()

            # Phase 2: Fabric Patterns
            self._discover_fabric_patterns()

            # Phase 3: PAI Infrastructure
            self._discover_pai_infrastructure()

            # Phase 4: Workflows
            self._discover_workflows()

            # Phase 5: Project Structure
            self._discover_project_structure()

            # Phase 6: Cursor 2.4 Features
            self._discover_cursor_features()

            # Phase 6b: Automation capabilities (Contrast, etc.)
            self._discover_automation_capabilities()

            # Phase 6c: GitHub audit pipeline capability contract
            self._discover_github_audit_pipeline()

            # Phase 6d: JARVIS-Kali (DAST/recon tools on remote VM)
            self._discover_jarvis_kali_capabilities()

            # Phase 6e: Local tool coverage (Rule 08 tools on THIS host)
            self._discover_local_tool_coverage()

            # Phase 6f: AppSec pipeline scripts
            self._discover_appsec_pipeline_scripts()

            # Phase 7: Validation
            self._validate_capabilities()

            logger.info("=== Capability Discovery Complete ===")

            # Add error/warning summary
            self.capabilities["validation"]["errors"] = self.errors
            self.capabilities["validation"]["warnings"] = self.warnings
            self.capabilities["validation"]["status"] = "PASS" if len(self.errors) == 0 else "FAIL"

            return self.capabilities

        except Exception as e:
            logger.error(f"Fatal error during capability discovery: {e}", exc_info=True)
            self.errors.append(f"FATAL: {str(e)}")
            self.capabilities["validation"]["status"] = "ERROR"
            raise CapabilityDiscoveryError(f"Discovery failed: {e}")

    def _discover_jarvis_tools(self):
        """Discover JARVIS MCP tools from tool registry and enhanced-tools.ts"""
        logger.info("Discovering JARVIS MCP tools...")

        try:
            # Read tool registry
            registry_path = (
                self.jarvis_root / "Integrations/mcp-orchestration-engine/tool-registry.yaml"
            )
            if not registry_path.exists():
                self.errors.append(f"Tool registry not found: {registry_path}")
                return

            with open(registry_path, "r") as f:
                registry = yaml.safe_load(f)

            # Extract metadata
            self.capabilities["jarvis_mcp_tools"] = {
                "registry_version": registry.get("version"),
                "last_updated": registry.get("last_updated"),
                "servers": {},
                "total_tools": 0,
                "tools_by_category": registry.get("summary", {}).get("tools_by_category", {}),
            }

            # Count tools per server
            for server_name, server_data in registry.get("servers", {}).items():
                tool_count = server_data.get("tools_count", 0)
                status = server_data.get("status", "unknown")

                self.capabilities["jarvis_mcp_tools"]["servers"][server_name] = {
                    "status": status,
                    "tool_count": tool_count,
                    "tools": [tool["id"] for tool in server_data.get("tools", [])],
                }

                self.capabilities["jarvis_mcp_tools"]["total_tools"] += tool_count

            total = self.capabilities["jarvis_mcp_tools"]["total_tools"]
            servers_cnt = len(self.capabilities["jarvis_mcp_tools"]["servers"])
            logger.info(f"✓ Discovered {total} tools across {servers_cnt} servers")

            # Check registry freshness
            last_updated = datetime.fromisoformat(
                registry.get("last_updated", "").replace("Z", "+00:00")
            )
            days_old = (datetime.now().astimezone() - last_updated).days

            if days_old > 7:
                self.warnings.append(
                    f"Tool registry is {days_old} days old (last updated: {registry.get('last_updated')})"
                )
                logger.warning(f"⚠ Tool registry is {days_old} days old")
            else:
                logger.info(f"✓ Tool registry is current ({days_old} days old)")

        except Exception as e:
            self.errors.append(f"Error discovering JARVIS tools: {e}")
            logger.error(f"✗ Error discovering JARVIS tools: {e}")

    def _discover_fabric_patterns(self):
        """Discover Fabric patterns"""
        logger.info("Discovering Fabric patterns...")

        try:
            # Primary: user-level Fabric patterns (installed by `fabric --setup`)
            patterns_dir = Path.home() / ".config" / "fabric" / "patterns"
            # Fallback: JARVIS integration directory
            if not patterns_dir.exists():
                patterns_dir = (
                    self.jarvis_root / "Integrations" / "fabric-mcp-server" / "patterns"
                )
            if not patterns_dir.exists():
                self.errors.append(
                    "Patterns directory not found at ~/.config/fabric/patterns "
                    "or Integrations/fabric-mcp-server/patterns"
                )
                return

            # Count pattern directories
            pattern_dirs = [d for d in patterns_dir.iterdir() if d.is_dir()]
            pattern_count = len(pattern_dirs)

            expected_count = int(
                os.environ.get("JARVIS_EXPECTED_FABRIC_PATTERNS", "250")
            )

            self.capabilities["fabric_patterns"] = {
                "total_patterns": pattern_count,
                "expected_patterns": expected_count,
                "patterns_directory": str(patterns_dir),
                "pattern_names": [d.name for d in pattern_dirs],
            }

            logger.info(f"✓ Discovered {pattern_count} Fabric patterns")

            # Validate count
            if pattern_count != expected_count:
                self.warnings.append(
                    f"Pattern count mismatch: found {pattern_count}, expected {expected_count}"
                )
                logger.warning(
                    f"⚠ Pattern count mismatch: found {pattern_count}, expected {expected_count}"
                )
            else:
                logger.info(f"✓ Pattern count verified: {pattern_count} patterns")

        except Exception as e:
            self.errors.append(f"Error discovering Fabric patterns: {e}")
            logger.error(f"✗ Error discovering Fabric patterns: {e}")

    def _discover_pai_infrastructure(self):
        """Discover PAI agents and contexts"""
        logger.info("Discovering PAI infrastructure...")

        try:
            # Discover agents
            agents_dir = self.jarvis_root / "Integrations/PAI/Agents"
            if agents_dir.exists():
                agent_files = [
                    f.name for f in agents_dir.iterdir() if f.is_file() and f.suffix == ".md"
                ]
                agent_templates = []
                templates_dir = agents_dir / "templates"
                if templates_dir.exists():
                    agent_templates = [f.name for f in templates_dir.iterdir() if f.suffix == ".md"]

                self.capabilities["pai_infrastructure"]["agents"] = {
                    "count": len(agent_files),
                    "agents": agent_files,
                    "templates": agent_templates,
                }
                logger.info(
                    f"✓ Discovered {len(agent_files)} PAI agents, {len(agent_templates)} templates"
                )
            else:
                self.warnings.append(f"PAI agents directory not found: {agents_dir}")

            # Discover contexts
            context_dir = self.jarvis_root / "Integrations/PAI/Context"
            if context_dir.exists():
                work_contexts = []
                work_dir = context_dir / "Work"
                if work_dir.exists():
                    work_contexts = self._list_context_files(work_dir)

                personal_contexts = []
                personal_dir = context_dir / "Personal"
                if personal_dir.exists():
                    personal_contexts = self._list_context_files(personal_dir)

                self.capabilities["pai_infrastructure"]["contexts"] = {
                    "work": work_contexts,
                    "personal": personal_contexts,
                }
                logger.info(
                    f"✓ Discovered {len(work_contexts)} work contexts, {len(personal_contexts)} personal contexts"
                )
            else:
                self.warnings.append(f"PAI context directory not found: {context_dir}")

        except Exception as e:
            self.errors.append(f"Error discovering PAI infrastructure: {e}")
            logger.error(f"✗ Error discovering PAI infrastructure: {e}")

    def _list_context_files(self, directory: Path) -> List[str]:
        """Recursively list context files"""
        contexts = []
        for item in directory.rglob("*.md"):
            relative_path = item.relative_to(directory)
            contexts.append(str(relative_path))
        return contexts

    def _discover_workflows(self):
        """Discover workflow files"""
        logger.info("Discovering workflows...")

        try:
            # Example workflows
            workflows_dir = self.jarvis_root / "Examples/Workflows"
            if workflows_dir.exists():
                workflow_files = [f.name for f in workflows_dir.iterdir() if f.suffix == ".yaml"]
                self.capabilities["workflows"]["examples"] = workflow_files
                logger.info(f"✓ Discovered {len(workflow_files)} example workflows")
            else:
                self.warnings.append(f"Workflows directory not found: {workflows_dir}")

            # Synchronization patterns
            sync_dir = self.jarvis_root / "Integrations/synchronization-examples"
            if sync_dir.exists():
                sync_files = [f.name for f in sync_dir.iterdir() if f.suffix == ".yaml"]
                self.capabilities["workflows"]["synchronization_patterns"] = sync_files
                logger.info(f"✓ Discovered {len(sync_files)} synchronization patterns")
            else:
                self.warnings.append(f"Synchronization directory not found: {sync_dir}")

        except Exception as e:
            self.errors.append(f"Error discovering workflows: {e}")
            logger.error(f"✗ Error discovering workflows: {e}")

    def _discover_project_structure(self):
        """Discover project structure standards"""
        logger.info("Discovering project structure standards...")

        try:
            # Check project README
            projects_readme = self.jarvis_root / "Projects/README.md"
            if projects_readme.exists():
                self.capabilities["project_structure"]["readme_exists"] = True
                logger.info("✓ Projects README found")
            else:
                self.errors.append("Projects README not found")

            # Check project init script
            init_script = self.jarvis_root / "Automation/jarvis-project-init.py"
            if init_script.exists():
                self.capabilities["project_structure"]["init_script_exists"] = True
                logger.info("✓ Project initialization script found")
            else:
                self.warnings.append("Project initialization script not found")

            # Check project template
            template = self.jarvis_root / "Integrations/project-template.yaml"
            if template.exists():
                self.capabilities["project_structure"]["template_exists"] = True
                logger.info("✓ Project template found")
            else:
                self.warnings.append("Project template not found")

        except Exception as e:
            self.errors.append(f"Error discovering project structure: {e}")
            logger.error(f"✗ Error discovering project structure: {e}")

    def _discover_cursor_features(self):
        """Discover ALL Cursor features (Skills, Subagents, Image Generation, Rules, Hooks, Modes, etc.)"""
        logger.info("Discovering Cursor features...")

        try:
            cursor_features = {
                "version": "2.4",
                "core_features": {
                    "tab_completion": {
                        "available": True,
                        "description": "AI-powered code completion",
                    },
                    "composer": {"available": True, "description": "AI coding assistant"},
                    "chat_agent": {
                        "available": True,
                        "description": "Natural language code editing",
                    },
                    "codebase_indexing": {
                        "available": True,
                        "description": "Automatic codebase indexing",
                    },
                    "context_management": {
                        "available": True,
                        "description": "@ symbols, # files, context pills",
                    },
                    "checkpoints": {
                        "available": True,
                        "description": "Revert to previous code generation",
                    },
                    "history": {
                        "available": True,
                        "description": "Access previous Composer sessions",
                    },
                    "layout_options": {
                        "available": True,
                        "description": "Pane or Editor layout modes",
                    },
                },
                "agent_modes": {
                    "agent_mode": {"available": True, "description": "Proactive coding partner"},
                    "plan_mode": {
                        "available": True,
                        "description": "Design approach before coding",
                    },
                    "debug_mode": {"available": True, "description": "Runtime logs for bug fixing"},
                    "ask_mode": {"available": True, "description": "Read-only exploration"},
                    "manual_mode": {"available": True, "description": "Precise, targeted edits"},
                    "max_mode": {"available": True, "description": "Extended context window"},
                },
                "rules_system": {
                    "global_rules": {
                        "available": True,
                        "description": "Language-agnostic principles",
                    },
                    "project_rules": {"available": True, "description": ".cursorrules file"},
                    "pattern_rules": {
                        "available": True,
                        "description": ".mdc files for file patterns",
                    },
                },
                "skills": {},
                "subagents": {},
                "image_generation": {
                    "available": True,
                    "model": "Google Nano Banana Pro",
                    "default_save_location": "assets/",
                },
                "cli_features": {
                    "agent_mode": {"available": True, "description": "CLI agent mode"},
                    "ask_mode": {"available": True, "description": "CLI ask mode"},
                    "plan_mode": {"available": True, "description": "CLI plan mode"},
                    "manual_mode": {"available": True, "description": "CLI manual mode"},
                    "cloud_handoff": {"available": True, "description": "Push to Cloud Agent"},
                },
                "enterprise_features": {
                    "conversation_insights": {
                        "available": False,
                        "description": "Analyze work categories",
                        "requires_enterprise": True,
                    },
                    "billing_groups": {
                        "available": False,
                        "description": "Fine-grained billing visibility",
                        "requires_enterprise": True,
                    },
                    "service_accounts": {
                        "available": False,
                        "description": "Non-human accounts for automation",
                        "requires_enterprise": True,
                    },
                    "sandboxing": {
                        "available": False,
                        "description": "Agent sandboxing (Linux + macOS)",
                        "requires_enterprise": True,
                    },
                    "shared_transcripts": {
                        "available": False,
                        "description": "Read-only conversation transcripts",
                        "requires_enterprise": True,
                    },
                    "cursor_blame": {
                        "available": False,
                        "description": "AI attribution for code",
                        "requires_enterprise": True,
                    },
                    "team_rules": {
                        "available": False,
                        "description": "Shared context via cloud dashboard",
                        "requires_enterprise": True,
                    },
                },
                "mcp_integration": {
                    "mcp_servers": {
                        "available": True,
                        "description": "Model Context Protocol servers",
                    },
                    "mcp_tools": {
                        "available": True,
                        "description": "Tools provided by MCP servers",
                    },
                    "mcp_resources": {
                        "available": False,
                        "description": "Resources provided by MCP servers",
                    },
                },
                "hooks": {
                    "available": True,
                    "status": "beta",
                    "description": "Custom scripts to observe, control, and extend Agent loop",
                },
                "background_agents": {
                    "available": True,
                    "description": "Autonomous agents for extended tasks",
                },
            }

            # Discover Skills (project-level)
            project_skills_dir = self.jarvis_root / ".cursor" / "skills"
            if project_skills_dir.exists():
                skills = [d.name for d in project_skills_dir.iterdir() if d.is_dir()]
                cursor_features["skills"]["project_level"] = skills
                cursor_features["skills"]["project_count"] = len(skills)
                logger.info(f"✓ Discovered {len(skills)} project-level skills")
            else:
                cursor_features["skills"]["project_level"] = []
                cursor_features["skills"]["project_count"] = 0
                logger.info("No project-level skills directory found")

            # Discover Skills (user-level)
            user_skills_dir = Path.home() / ".cursor" / "skills"
            if user_skills_dir.exists():
                skills = [d.name for d in user_skills_dir.iterdir() if d.is_dir()]
                cursor_features["skills"]["user_level"] = skills
                cursor_features["skills"]["user_count"] = len(skills)
                logger.info(f"✓ Discovered {len(skills)} user-level skills")
            else:
                cursor_features["skills"]["user_level"] = []
                cursor_features["skills"]["user_count"] = 0

            # Discover Subagents (project-level)
            project_agents_dir = self.jarvis_root / ".cursor" / "agents"
            if project_agents_dir.exists():
                subagents = [f.stem for f in project_agents_dir.iterdir() if f.suffix == ".md"]
                cursor_features["subagents"]["project_level"] = subagents
                cursor_features["subagents"]["project_count"] = len(subagents)
                logger.info(f"✓ Discovered {len(subagents)} project-level subagents")
            else:
                cursor_features["subagents"]["project_level"] = []
                cursor_features["subagents"]["project_count"] = 0
                logger.info("No project-level subagents directory found")

            # Discover Subagents (user-level)
            user_agents_dir = Path.home() / ".cursor" / "agents"
            if user_agents_dir.exists():
                subagents = [f.stem for f in user_agents_dir.iterdir() if f.suffix == ".md"]
                cursor_features["subagents"]["user_level"] = subagents
                cursor_features["subagents"]["user_count"] = len(subagents)
                logger.info(f"✓ Discovered {len(subagents)} user-level subagents")
            else:
                cursor_features["subagents"]["user_level"] = []
                cursor_features["subagents"]["user_count"] = 0

            # Check for Cursor documentation
            cursor_24_docs = self.jarvis_root / "Documentation" / "CURSOR-2.4-FEATURES.md"
            cursor_mapping_docs = (
                self.jarvis_root / "Documentation" / "CURSOR-CAPABILITIES-COMPREHENSIVE-MAPPING.md"
            )

            cursor_features["documentation"] = {}
            if cursor_24_docs.exists():
                cursor_features["documentation"]["cursor_2_4"] = {
                    "available": True,
                    "path": str(cursor_24_docs.relative_to(self.jarvis_root)),
                }
                logger.info("✓ Cursor 2.4 features documentation found")
            else:
                cursor_features["documentation"]["cursor_2_4"] = {"available": False}

            if cursor_mapping_docs.exists():
                cursor_features["documentation"]["comprehensive_mapping"] = {
                    "available": True,
                    "path": str(cursor_mapping_docs.relative_to(self.jarvis_root)),
                }
                logger.info("✓ Cursor comprehensive mapping documentation found")
            else:
                cursor_features["documentation"]["comprehensive_mapping"] = {"available": False}

            # Check for Cursor rules
            cursor_24_rules = self.jarvis_root / ".cursor" / "rules" / "02-cursor-2.4-features.md"
            cursor_rules_file = self.jarvis_root / ".cursorrules"

            cursor_features["rules"] = {}
            if cursor_24_rules.exists():
                cursor_features["rules"]["cursor_2_4"] = {
                    "available": True,
                    "path": str(cursor_24_rules.relative_to(self.jarvis_root)),
                }
                logger.info("✓ Cursor 2.4 features rules found")
            else:
                cursor_features["rules"]["cursor_2_4"] = {"available": False}

            if cursor_rules_file.exists():
                cursor_features["rules"]["project_rules"] = {
                    "available": True,
                    "path": str(cursor_rules_file.relative_to(self.jarvis_root)),
                }
                logger.info("✓ Project rules (.cursorrules) found")
            else:
                cursor_features["rules"]["project_rules"] = {"available": False}

            # Check for pattern-specific rules (.mdc files)
            mdc_files = list(self.jarvis_root.glob("**/*.mdc"))
            if mdc_files:
                cursor_features["rules"]["pattern_rules"] = {
                    "available": True,
                    "count": len(mdc_files),
                    "files": [
                        str(f.relative_to(self.jarvis_root)) for f in mdc_files[:10]
                    ],  # Limit to 10
                }
                logger.info(f"✓ Found {len(mdc_files)} pattern-specific rule files (.mdc)")
            else:
                cursor_features["rules"]["pattern_rules"] = {"available": False, "count": 0}

            # Check for hooks
            hooks_dir = self.jarvis_root / ".cursor" / "hooks"
            if hooks_dir.exists():
                hooks = [f.name for f in hooks_dir.iterdir() if f.is_file()]
                cursor_features["hooks"]["files"] = hooks
                cursor_features["hooks"]["count"] = len(hooks)
                logger.info(f"✓ Found {len(hooks)} hook files")
            else:
                cursor_features["hooks"]["files"] = []
                cursor_features["hooks"]["count"] = 0
                logger.info("No hooks directory found")

            self.capabilities["cursor_features"] = cursor_features

            total_skills = (
                cursor_features["skills"]["project_count"] + cursor_features["skills"]["user_count"]
            )
            total_subagents = (
                cursor_features["subagents"]["project_count"]
                + cursor_features["subagents"]["user_count"]
            )

            # Count available features
            core_count = sum(
                1 for f in cursor_features["core_features"].values() if f.get("available")
            )
            modes_count = sum(
                1 for m in cursor_features["agent_modes"].values() if m.get("available")
            )
            cli_count = sum(
                1 for c in cursor_features["cli_features"].values() if c.get("available")
            )

            cursor_features["summary"] = {
                "core_features_available": core_count,
                "agent_modes_available": modes_count,
                "cli_features_available": cli_count,
                "total_skills": total_skills,
                "total_subagents": total_subagents,
                "hooks_count": cursor_features["hooks"].get("count", 0),
                "pattern_rules_count": cursor_features["rules"]
                .get("pattern_rules", {})
                .get("count", 0),
            }

            logger.info("✓ Cursor features discovery complete:")
            logger.info(f"  - Core features: {core_count}/8")
            logger.info(f"  - Agent modes: {modes_count}/6")
            logger.info(f"  - CLI features: {cli_count}/5")
            skills_proj = cursor_features["skills"].get("project_count", 0)
            skills_user = cursor_features["skills"].get("user_count", 0)
            logger.info(f"  - Skills: {total_skills} (project: {skills_proj}, user: {skills_user})")
            sub_proj = cursor_features["subagents"].get("project_count", 0)
            sub_user = cursor_features["subagents"].get("user_count", 0)
            logger.info(f"  - Subagents: {total_subagents} (project: {sub_proj}, user: {sub_user})")
            logger.info(f"  - Hooks: {cursor_features['hooks'].get('count', 0)}")
            logger.info(
                f"  - Pattern rules: {cursor_features['rules'].get('pattern_rules', {}).get('count', 0)}"
            )

        except Exception as e:
            self.errors.append(f"Error discovering Cursor features: {e}")
            logger.error(f"✗ Error discovering Cursor features: {e}")

    def _discover_automation_capabilities(self):
        """Discover Automation-layer capabilities (Contrast Security, etc.) for framework-first awareness."""
        logger.info("Discovering automation capabilities...")
        try:
            automation = self.capabilities["automation_capabilities"]
            # Contrast Security integration
            contrast_creds = self.jarvis_root / "Automation/contrast_credentials.py"
            contrast_scan = self.jarvis_root / "Automation/contrast_scan_create_project.py"
            contrast_probe = self.jarvis_root / "Automation/contrast_probe_api.py"
            contrast_rule = self.jarvis_root / ".cursor/rules/05-contrast-security-integration.md"
            automation["contrast"] = {
                "credential_module": "Automation/contrast_credentials.py",
                "credential_module_exists": contrast_creds.exists(),
                "get_contrast_credentials": (
                    "Use for all Contrast API auth; supports "
                    "CONTRAST_AUTHORIZATION_HEADER (raw) and API-Key."
                ),
                "scan_create_script": "Automation/contrast_scan_create_project.py",
                "scan_create_script_exists": contrast_scan.exists(),
                "probe_script": "Automation/contrast_probe_api.py",
                "probe_script_exists": contrast_probe.exists(),
                "scan_create_purpose": (
                    "Add repos as Contrast Scan (SAST) projects; "
                    "use --name owner/repo --language JAVASCRIPT."
                ),
                "contrast_mcp_view_only": True,
                "rule": ".cursor/rules/05-contrast-security-integration.md",
                "rule_exists": contrast_rule.exists(),
                "docs": [
                    "Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md",
                    "Documentation/CONTRAST-ADD-REPO-DX-DOCS-JARVIS-RULES.md",
                    "Documentation/CONTRAST-ADD-REPOS-DFH-PAYMENT-INSTRUCTIONS.md",
                ],
                "official_docs": [
                    "https://docs.contrastsecurity.com/en/personal-keys-287425.html",
                    "https://api.contrastsecurity.com/",
                    "https://api.contrastsecurity.com/scan/v1",
                    "https://docs.contrastsecurity.com/en/contrast-mcp-server.html",
                ],
            }
            logger.info("✓ Automation capabilities: Contrast (credentials + Scan create-project)")
        except Exception as e:
            self.warnings.append(f"Automation capabilities discovery: {e}")
            logger.warning(f"Automation capabilities discovery: {e}")

    def _discover_jarvis_kali_capabilities(self):
        """Discover JARVIS-Kali VM capabilities (DAST/recon tools) from cached assessment if present."""
        logger.info("Discovering JARVIS-Kali capabilities...")
        kali_file = self.jarvis_root / ".cursor" / "jarvis-kali-capabilities.json"
        try:
            if not kali_file.exists():
                self.capabilities["jarvis_kali"] = {
                    "available": False,
                    "message": "Run Automation/assess-jarvis-vm-tooling.py --output-dir .cursor to populate",
                    "runner": "Automation/run-dast-via-kali.py",
                    "docs": "Documentation/KALI-SECURITY-TOOLING.md",
                }
                logger.info(
                    "JARVIS-Kali: no cached assessment (run assess-jarvis-vm-tooling.py --output-dir .cursor)"
                )
                return
            with open(kali_file, "r") as f:
                data = json.load(f)
            if data.get("error"):
                self.capabilities["jarvis_kali"] = {
                    "available": False,
                    "error": data["error"],
                    "host": data.get("host"),
                    "runner": "Automation/run-dast-via-kali.py",
                }
                logger.warning(f"JARVIS-Kali assessment had error: {data['error']}")
                return
            tools_installed = data.get("tools_installed", 0)
            tools_checked = data.get("tools_checked", 0)
            by_cat = data.get("by_category", {})
            tools_by_category = {
                k: [t["tool"] for t in v if t.get("installed")] for k, v in by_cat.items()
            }
            # Extract sudo info from new bootstrap-generated JSON
            sudo_env = data.get("sudo_environment", {})
            sudo_tools = [t["tool"] for t in data.get("tools", []) if t.get("requires_sudo")]
            rule08_pct = data.get("rule08_compliance_pct")

            self.capabilities["jarvis_kali"] = {
                "available": True,
                "host": data.get("host"),
                "user": data.get("user"),
                "source": data.get("source", "unknown"),
                "tools_installed": tools_installed,
                "tools_checked": tools_checked,
                "rule08_compliance_pct": rule08_pct,
                "tools_by_category": tools_by_category,
                "dast_tools": tools_by_category.get("DAST", []),
                "recon_tools": tools_by_category.get("RECON", []),
                "sast_tools": tools_by_category.get("SAST", []),
                "sca_tools": tools_by_category.get("SCA", []),
                "secrets_tools": tools_by_category.get(
                    "Secrets", tools_by_category.get("SECRETS", [])
                ),
                "iac_tools": tools_by_category.get("IaC", []),
                "container_tools": tools_by_category.get("Container", []),
                "sudo_tools": sudo_tools,
                "sudo_environment": sudo_env,
                "runner": "Automation/run-dast-via-kali.py",
                "runner_usage": (
                    "python3 Automation/run-dast-via-kali.py --url <URL> "
                    "--tool zap|nuclei|nikto --output-dir <project>/dast"
                ),
                "base_pipeline": "Automation/run-security-scan-pipeline.py",
                "extended_pipeline": "Automation/extended_scan_tools.py",
                "tool_runner": "Automation/tool_runner.py",
                "bootstrap": data.get("bootstrap", "Automation/jarvis-tool-bootstrap.py"),
                "docs": "Documentation/KALI-SECURITY-TOOLING.md",
            }
            cats_summary = []
            for cat in ["DAST", "RECON", "SAST", "SCA", "SECRETS"]:
                tools = tools_by_category.get(cat, [])
                if tools:
                    cats_summary.append(f"{cat}: {tools}")
            logger.info(
                f"✓ JARVIS-Kali: {tools_installed} tools ({tools_checked} checked) — {'; '.join(cats_summary)}"
            )
        except Exception as e:
            self.warnings.append(f"JARVIS-Kali discovery: {e}")
            self.capabilities["jarvis_kali"] = {"available": False, "error": str(e)}
            logger.warning(f"JARVIS-Kali discovery: {e}")

    def _discover_local_tool_coverage(self):
        """Discover local Rule 08 tool coverage from tool-inventory-local.json."""
        logger.info("Discovering local tool coverage...")
        inv_file = self.jarvis_root / ".cursor" / "tool-inventory-local.json"
        try:
            if not inv_file.exists():
                self.capabilities["local_tool_coverage"] = {
                    "available": False,
                    "message": "Run: python3 Automation/jarvis-tool-bootstrap.py --regen",
                    "bootstrap": "Automation/jarvis-tool-bootstrap.py",
                }
                logger.info("Local tool inventory not found; run jarvis-tool-bootstrap.py")
                return
            with open(inv_file, "r") as f:
                data = json.load(f)
            summary = data.get("summary", {})
            sudo_env = data.get("sudo_environment", {})
            tools = data.get("tools", [])
            installed_names = [t["tool"] for t in tools if t.get("installed")]
            missing_names = [m["tool"] for m in data.get("missing", [])]
            self.capabilities["local_tool_coverage"] = {
                "available": True,
                "total_tools": summary.get("total_tools", 0),
                "installed": summary.get("installed", 0),
                "missing": summary.get("missing", 0),
                "compliance_pct": summary.get("compliance_pct", 0),
                "installed_tools": installed_names,
                "missing_tools": missing_names,
                "sudo_environment": sudo_env,
                "inventory_file": str(inv_file),
                "bootstrap": "Automation/jarvis-tool-bootstrap.py",
                "audit_script": "Automation/audit_local_tool_coverage.py",
            }
            logger.info(
                f"✓ Local tool coverage: {summary.get('installed', 0)}/{summary.get('total_tools', 0)} "
                f"({summary.get('compliance_pct', 0)}% Rule 08 compliance)"
            )
            if missing_names:
                logger.warning(f"⚠ Missing tools: {missing_names}")
        except Exception as e:
            self.warnings.append(f"Local tool coverage discovery: {e}")
            self.capabilities["local_tool_coverage"] = {"available": False, "error": str(e)}
            logger.warning(f"Local tool coverage discovery: {e}")

    def _discover_appsec_pipeline_scripts(self):
        """Discover AppSec pipeline scripts (Rule 08 automation)."""
        logger.info("Discovering AppSec pipeline scripts...")
        try:
            scripts = {
                "run_security_scan_pipeline": "Automation/run-security-scan-pipeline.py",
                "extended_scan_tools": "Automation/extended_scan_tools.py",
                "correlation_engine": "Automation/correlation_engine.py",
                "repo_risk_scorer": "Automation/repo_risk_scorer.py",
                "generate_risk_acceptance": "Automation/generate_risk_acceptance.py",
                "severity_mapping": "Automation/severity_mapping.py",
                "tool_runner": "Automation/tool_runner.py",
                "tool_bootstrap": "Automation/jarvis-tool-bootstrap.py",
                "audit_local_tool_coverage": "Automation/audit_local_tool_coverage.py",
                "github_audit_preflight": "Automation/github_audit_preflight.py",
                "github_audit_go_no_go": "Automation/github_audit_go_no_go.py",
            }
            script_status = {}
            found = 0
            for key, rel in scripts.items():
                exists = (self.jarvis_root / rel).exists()
                script_status[key] = {"path": rel, "exists": exists}
                if exists:
                    found += 1
            self.capabilities["appsec_pipeline_scripts"] = {
                "available": found > 0,
                "total_scripts": len(scripts),
                "scripts_found": found,
                "scripts": script_status,
                "rule": ".cursor/rules/08-appsec-pipeline-and-risk-acceptance.md",
            }
            logger.info(f"✓ AppSec pipeline: {found}/{len(scripts)} scripts found")
            missing = [k for k, v in script_status.items() if not v["exists"]]
            if missing:
                self.warnings.append(f"Missing AppSec pipeline scripts: {missing}")
                logger.warning(f"⚠ Missing pipeline scripts: {missing}")
        except Exception as e:
            self.warnings.append(f"AppSec pipeline discovery: {e}")
            self.capabilities["appsec_pipeline_scripts"] = {"available": False, "error": str(e)}
            logger.warning(f"AppSec pipeline discovery: {e}")

    def _discover_github_audit_pipeline(self):
        """Discover GitHub audit pipeline capabilities and interface contracts."""
        logger.info("Discovering GitHub audit pipeline capabilities...")
        try:
            scripts = {
                "assess_repo": "Automation/assess-github-repo.py",
                "scan_pipeline": "Automation/run-security-scan-pipeline.py",
                "unified_workflow": "Automation/security-scan-unified-workflow.py",
                "register_evidence": "Automation/register_github_audit_evidence.py",
                "sync_to_confluence": "Automation/sync_github_audit_to_confluence.py",
                "schedule_sync": "Automation/schedule_github_audit_sync.sh",
                "preflight": "Automation/github_audit_preflight.py",
                "go_no_go": "Automation/github_audit_go_no_go.py",
            }
            script_status = {}
            for key, rel in scripts.items():
                script_status[key] = {
                    "path": rel,
                    "exists": (self.jarvis_root / rel).exists(),
                }

            stages = [
                {
                    "stage": "discover_and_assess",
                    "owner": "appsec-automation",
                    "scripts": ["assess_repo"],
                    "required_env": [
                        "GITHUB_ENTERPRISE_ADMIN_TOKEN|GITHUB_WORK_TOKEN|GITHUB_TOKEN",
                        "GITHUB_API_URL(optional)",
                    ],
                    "required_inputs": ["owner/repo or GitHub URL"],
                    "outputs": ["repo assessment JSON/console output"],
                    "failure_modes": [
                        "missing token",
                        "invalid repo spec",
                        "GitHub API rate limit/network errors",
                    ],
                },
                {
                    "stage": "scan_and_manifest",
                    "owner": "appsec-automation",
                    "scripts": ["scan_pipeline", "unified_workflow"],
                    "required_env": [
                        "GITHUB_ENTERPRISE_ADMIN_TOKEN|GITHUB_WORK_TOKEN|GITHUB_TOKEN"
                    ],
                    "required_inputs": [
                        "owner/repo list or repo path",
                        "tool binaries: semgrep,trivy,osv-scanner,syft",
                    ],
                    "outputs": [
                        "security-scan-repos/<repo>/artifacts/*",
                        "scan-manifest.json",
                        "unified-report.{json,md}",
                    ],
                    "failure_modes": [
                        "tool missing",
                        "clone failures",
                        "scan timeout",
                        "artifact parse errors",
                    ],
                },
                {
                    "stage": "register_evidence",
                    "owner": "grc-automation",
                    "scripts": ["register_evidence"],
                    "required_env": ["ECR database writable", "schema availability"],
                    "required_inputs": ["GitHub audit summary data"],
                    "outputs": ["data/github_audit_evidence.json", "ECR evidence record"],
                    "failure_modes": [
                        "schema validation failure",
                        "ECR write failure",
                        "missing summary file",
                    ],
                },
                {
                    "stage": "publish_and_sync",
                    "owner": "grc-automation",
                    "scripts": ["sync_to_confluence", "schedule_sync"],
                    "required_env": ["ATLASSIAN_* credentials for publish", "ECR evidence id"],
                    "required_inputs": [
                        "validated ECR metadata",
                        "generated Confluence page payloads",
                    ],
                    "outputs": [
                        "data/github_audit_sync_log.json",
                        "Confluence publication artifacts",
                    ],
                    "failure_modes": [
                        "missing ECR evidence",
                        "Confluence API failures",
                        "cron misconfiguration",
                    ],
                },
                {
                    "stage": "gating",
                    "owner": "compliance-automation",
                    "scripts": ["preflight", "go_no_go"],
                    "required_env": ["credentials", "dependencies", "logs dir", "schema files"],
                    "required_inputs": ["runtime environment and filesystem checks"],
                    "outputs": ["go/no-go pass status", "optional JSON report"],
                    "failure_modes": [
                        "missing prerequisites",
                        "failing tests",
                        "invalid schema artifacts",
                    ],
                },
            ]

            self.capabilities["github_audit_pipeline"] = {
                "available": any(v["exists"] for v in script_status.values()),
                "scripts": script_status,
                "stages": stages,
                "required_credentials": {
                    "github": [
                        "GITHUB_ENTERPRISE_ADMIN_TOKEN",
                        "GITHUB_WORK_TOKEN",
                        "GITHUB_TOKEN",
                    ],
                    "atlassian": ["ATLASSIAN_API_TOKEN", "ATLASSIAN_EMAIL", "ATLASSIAN_BASE_URL"],
                },
                "artifact_roots": [
                    "Shared-Outputs/security-scan-repos/",
                    "Shared-Outputs/security-scan-unified/",
                    "data/",
                    "~/Cursor_Projects/Projects/<Assessment>/",
                ],
            }
            logger.info("✓ GitHub audit pipeline capability contract discovered")
        except Exception as e:
            self.warnings.append(f"GitHub audit pipeline discovery: {e}")
            logger.warning(f"GitHub audit pipeline discovery: {e}")

    def _validate_capabilities(self):
        """Validate discovered capabilities"""
        logger.info("Validating capabilities...")

        validation = {"checks_passed": 0, "checks_failed": 0, "checks_total": 0}

        # Check 1: Tool registry exists and is recent
        validation["checks_total"] += 1
        if self.capabilities["jarvis_mcp_tools"].get("last_updated"):
            validation["checks_passed"] += 1
            logger.info("✓ Tool registry validation passed")
        else:
            validation["checks_failed"] += 1
            logger.error("✗ Tool registry validation failed")

        # Check 2: Pattern count is correct
        validation["checks_total"] += 1
        expected = self.capabilities["fabric_patterns"].get("expected_patterns")
        if self.capabilities["fabric_patterns"].get("total_patterns") == expected:
            validation["checks_passed"] += 1
            logger.info("✓ Pattern count validation passed")
        else:
            validation["checks_failed"] += 1
            logger.error("✗ Pattern count validation failed")

        # Check 3: PAI infrastructure exists
        validation["checks_total"] += 1
        if self.capabilities["pai_infrastructure"].get("agents"):
            validation["checks_passed"] += 1
            logger.info("✓ PAI infrastructure validation passed")
        else:
            validation["checks_failed"] += 1
            logger.error("✗ PAI infrastructure validation failed")

        # Check 4: Cursor features documentation exists
        validation["checks_total"] += 1
        cursor_docs = self.capabilities.get("cursor_features", {}).get("documentation", {})
        if cursor_docs.get("cursor_2_4", {}).get("available") or cursor_docs.get(
            "comprehensive_mapping", {}
        ).get("available"):
            validation["checks_passed"] += 1
            logger.info("✓ Cursor features documentation validation passed")
        else:
            validation["checks_failed"] += 1
            logger.warning("⚠ Cursor features documentation not found (optional)")

        # Check 5: Cursor rules exist
        validation["checks_total"] += 1
        cursor_rules = self.capabilities.get("cursor_features", {}).get("rules", {})
        if cursor_rules.get("project_rules", {}).get("available"):
            validation["checks_passed"] += 1
            logger.info("✓ Cursor project rules validation passed")
        else:
            validation["checks_failed"] += 1
            logger.warning("⚠ Cursor project rules not found (optional)")

        self.capabilities["validation"].update(validation)
        logger.info(
            f"Validation complete: {validation['checks_passed']}/{validation['checks_total']} checks passed"
        )


def generate_token_efficient_summary(capabilities: Dict[str, Any]) -> str:
    """Generate token-efficient summary for AI agent context"""
    meta = capabilities["discovery_metadata"]
    val = capabilities["validation"]
    jm = capabilities["jarvis_mcp_tools"]
    fp = capabilities["fabric_patterns"]
    pai = capabilities["pai_infrastructure"]
    gh = capabilities.get("github_audit_pipeline", {})
    tools_cnt = jm["total_tools"]
    servers_cnt = len(jm["servers"])
    workflows_ex = len(capabilities["workflows"].get("examples", []))
    gh_status = "available" if gh.get("available") else "not detected"

    summary = f"""# JARVIS Capability Discovery Report
Generated: {meta["timestamp"]}
Status: {val["status"]}

## Quick Stats
- Tools: {tools_cnt} across {servers_cnt} servers
- Patterns: {fp["total_patterns"]}
- PAI Agents: {pai["agents"]["count"]}
- Workflows: {workflows_ex} examples
- GitHub Audit Pipeline: {gh_status}

## Tool Servers
"""
    for server, data in capabilities["jarvis_mcp_tools"]["servers"].items():
        summary += f"- {server}: {data['tool_count']} tools ({data['status']})\n"

    # Add Cursor features if available
    if capabilities.get("cursor_features"):
        cf = capabilities["cursor_features"]
        summary_data = cf.get("summary", {})
        total_skills = summary_data.get("total_skills", 0)
        total_subagents = summary_data.get("total_subagents", 0)

        summary += f"\n## Cursor Features (v{cf.get('version', '2.4')})\n"
        summary += (
            f"- Core Features: {summary_data.get('core_features_available', 0)}/8 available\n"
        )
        summary += f"- Agent Modes: {summary_data.get('agent_modes_available', 0)}/6 available\n"
        summary += f"- CLI Features: {summary_data.get('cli_features_available', 0)}/5 available\n"
        cf_skills = cf["skills"]
        cf_sub = cf["subagents"]
        summary += (
            f"- Skills: {total_skills} "
            f"({cf_skills.get('project_count', 0)} project, {cf_skills.get('user_count', 0)} user)\n"
        )
        summary += (
            f"- Subagents: {total_subagents} "
            f"({cf_sub.get('project_count', 0)} project, {cf_sub.get('user_count', 0)} user)\n"
        )
        summary += (
            f"- Image Generation: Available (model: {cf['image_generation'].get('model', 'N/A')})\n"
        )
        summary += f"- Hooks: {summary_data.get('hooks_count', 0)} files\n"
        summary += f"- Pattern Rules: {summary_data.get('pattern_rules_count', 0)} .mdc files\n"

        # Documentation
        docs = cf.get("documentation", {})
        if docs.get("cursor_2_4", {}).get("available") or docs.get("comprehensive_mapping", {}).get(
            "available"
        ):
            summary += "- Documentation: Available\n"

        # Rules
        rules = cf.get("rules", {})
        if rules.get("project_rules", {}).get("available"):
            summary += "- Project Rules: Available (.cursorrules)\n"

    # JARVIS-Kali (security tooling)
    jk = capabilities.get("jarvis_kali", {})
    if jk.get("available"):
        summary += "\n## JARVIS-Kali (Security Tooling)\n"
        summary += f"- Host: {jk.get('host')} (user: {jk.get('user')})\n"
        summary += f"- Tools: {jk.get('tools_installed', 0)} installed ({jk.get('tools_checked', 0)} checked)\n"
        for cat_key, cat_label in [
            ("dast_tools", "DAST"),
            ("recon_tools", "RECON"),
            ("sast_tools", "SAST"),
            ("sca_tools", "SCA"),
            ("secrets_tools", "SECRETS"),
        ]:
            tools = jk.get(cat_key, [])
            if tools:
                summary += f"- {cat_label}: {', '.join(tools)}\n"
        summary += (
            f"- Runner: {jk.get('runner')} "
            f"(--url <URL> --tool zap|nuclei --output-dir <project>/dast)\n"
        )
    elif jk:
        summary += "\n## JARVIS-Kali\n"
        summary += f"- Status: {jk.get('message', jk.get('error', 'Not assessed'))}\n"
        summary += "- To populate: Automation/assess-jarvis-vm-tooling.py --output-dir .cursor\n"

    summary += "\n## Validation\n"
    summary += f"- Checks: {val['checks_passed']}/{val['checks_total']} passed\n"

    if capabilities["validation"]["errors"]:
        summary += f"- Errors: {len(capabilities['validation']['errors'])}\n"
    if capabilities["validation"]["warnings"]:
        summary += f"- Warnings: {len(capabilities['validation']['warnings'])}\n"

    return summary


def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description="JARVIS Capability Discovery")
    parser.add_argument(
        "--format",
        choices=["json", "yaml", "markdown"],
        default="json",
        help="Output format (default: json)",
    )
    parser.add_argument("--output", type=str, help="Output file (default: stdout)")
    parser.add_argument(
        "--jarvis-root",
        type=str,
        default=os.environ.get("JARVIS_ROOT", os.getcwd()),
        help="JARVIS root directory",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Generate token-efficient summary instead of full report",
    )

    args = parser.parse_args()

    # Create logs directory if it doesn't exist
    logs_dir = Path(args.jarvis_root) / "logs"
    logs_dir.mkdir(exist_ok=True)

    try:
        # Execute discovery
        discovery = CapabilityDiscovery(args.jarvis_root)
        capabilities = discovery.discover_all()

        # Generate output
        if args.summary:
            output = generate_token_efficient_summary(capabilities)
        elif args.format == "json":
            output = json.dumps(capabilities, indent=2)
        elif args.format == "yaml":
            output = yaml.dump(capabilities, default_flow_style=False)
        elif args.format == "markdown":
            output = generate_token_efficient_summary(capabilities)

        # Write output
        if args.output:
            with open(args.output, "w") as f:
                f.write(output)
            logger.info(f"Report written to: {args.output}")
        else:
            print(output)

        # Exit with appropriate code
        sys.exit(0 if capabilities["validation"]["status"] == "PASS" else 1)

    except Exception as e:
        logger.error(f"Discovery failed: {e}", exc_info=True)
        sys.exit(2)


if __name__ == "__main__":
    main()
