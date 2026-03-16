#!/usr/bin/env python3
"""
JARVIS Backup Manager
Creates portable backups of JARVIS core capabilities for testing on other systems.

Default mode: Core capabilities only (no secrets, no personal data)
--backup-personal: Full backup including secrets and personal data
--public: Public package for another team's Cursor (no credentials, tokens, or projects)
          Output: jarvis-framework-public-YYYYMMDD.tar.gz with SETUP-FOR-TEAM.md
--transfer-to: Transfer backup to a node (e.g. RoguePurple) after creation

Created: 2026-01-07
Author: JARVIS
"""

import os
import sys
import json
import logging
import shutil
import tarfile
import hashlib
import subprocess
import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple

# JARVIS root directory
JARVIS_ROOT = Path(__file__).parent.parent
BACKUP_DIR = JARVIS_ROOT / "Shared-Outputs" / "backups"
LOG_DIR = JARVIS_ROOT / "Shared-Outputs" / "logs"

# ---------------------------------------------------------------------------
# Structured logging (BUG-08 fix: log to Shared-Outputs/logs/ not just stdout)
# ---------------------------------------------------------------------------
LOG_DIR.mkdir(parents=True, exist_ok=True)
_log_file = LOG_DIR / f"jarvis-backup-manager_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

_logger = logging.getLogger("jarvis-backup-manager")
_logger.setLevel(logging.DEBUG)
_fh = logging.FileHandler(str(_log_file))
_fh.setFormatter(logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
_logger.addHandler(_fh)
_ch = logging.StreamHandler(sys.stdout)
_ch.setLevel(logging.INFO)
_ch.setFormatter(logging.Formatter("%(message)s"))
_logger.addHandler(_ch)


def _log_info(msg: str) -> None:
    _logger.info(msg)


def _log_warn(msg: str) -> None:
    _logger.warning(msg)


def _log_error(msg: str) -> None:
    _logger.error(msg)

# Patterns to exclude in default mode
EXCLUDE_PATTERNS = [
    "node_modules",
    "__pycache__",
    ".git",
    "*.pyc",
    "*.log",
    "*.tmp",
    ".DS_Store",
    "*.tar.gz",
    "*.deb",
    "*.rpm",
    ".venv",
    "venv",
    "env",
    ".env",
]

# Sensitive file patterns (excluded in default mode)
SENSITIVE_PATTERNS = [
    "**/.env",
    "**/.env.*",
    "**/*secret*",
    "**/*token*",
    "**/*credential*",
    "**/*password*",
    "**/*key*",
    "**/credentials*",
    "**/secrets*",
]

# Files to redact (include as templates with keys redacted)
REDACT_FILES = [
    ".cursor/mcp.json",
    "~/.cursor/mcp.json",
]

# PAI Context directories (user modifications excluded in default mode)
PAI_CONTEXT_WORK = JARVIS_ROOT / "Integrations" / "PAI" / "Context" / "Work"
PAI_CONTEXT_PERSONAL = JARVIS_ROOT / "Integrations" / "PAI" / "Context" / "Personal"
PAI_CONTEXT_TEMPLATES = JARVIS_ROOT / "Integrations" / "PAI" / "Context" / "templates"


class JARVISBackupManager:
    """Manages JARVIS backups with core capabilities and optional personal data"""

    def __init__(
        self,
        backup_personal: bool = False,
        transfer_destination: Optional[str] = None,
        public_package: bool = False,
    ):
        self.backup_personal = backup_personal
        self.transfer_destination = transfer_destination
        self.public_package = public_package
        if public_package:
            self.backup_personal = False  # Public package never includes credentials
            self.backup_id = f"jarvis-framework-public-{datetime.now().strftime('%Y%m%d')}"
        else:
            self.backup_id = f"jarvis-backup-{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.backup_path = BACKUP_DIR / self.backup_id
        self.metadata = {
            "backup_id": self.backup_id,
            "timestamp": datetime.now().isoformat(),
            "backup_personal": self.backup_personal,
            "transfer_destination": transfer_destination,
            "public_package": public_package,
            "jarvis_root": str(JARVIS_ROOT),
            "source_user": os.environ.get("USER", "unknown"),
            "components": {},
            "excluded": [],
            "redacted": [],
        }
        self._file_manifest: Dict[str, Dict] = {}

    def create_backup(self) -> Path:
        """Create backup and return path to backup archive"""
        _log_info(f"📦 Creating JARVIS backup: {self.backup_id}")
        if self.public_package:
            _log_info("   Mode: Public package (no credentials, tokens, or projects — for another team's Cursor)")
        else:
            _log_info(f"   Mode: {'Personal (includes secrets)' if self.backup_personal else 'Core capabilities only'}")
        _log_info(f"   Location: {self.backup_path}")
        _log_info(f"   Log file: {_log_file}")

        # Create backup directory
        self.backup_path.mkdir(parents=True, exist_ok=True)

        # Backup components
        self._backup_jarvis_core()
        self._backup_pai_core()
        self._backup_fabric_core()
        self._backup_mcp_servers()
        self._backup_mcp_integrations()
        if self.backup_personal:
            self._backup_projects_full()
            self._backup_credentials()
        else:
            self._backup_projects_structure()
        self._backup_configs()
        self._backup_additional_files()

        # Create metadata
        self._create_metadata()

        # Create archive (optional if transferring directly)
        if not self.transfer_destination:
            archive_path = self._create_archive()
            print(f"\n✅ Backup complete: {archive_path}")
            return archive_path
        else:
            # Transfer directly without creating archive
            self._transfer_to_destination()
            print(f"\n✅ Backup complete and transferred to {self.transfer_destination}")
            return self.backup_path

    def _backup_jarvis_core(self):
        """Backup JARVIS core components"""
        print("\n📦 Backing up JARVIS core...")

        jarvis_dirs = [
            "jarvis-mcp-server",
            "jarvis-common",
            "Automation",
            "config",
            "Documentation",
            "Knowledge-Base",
            ".cursor/rules",
        ]
        if self.public_package:
            jarvis_dirs.extend([".cursor/skills", ".cursor/agents"])

        jarvis_files = [
            ".cursorrules",
            "CLAUDE.md",
            "package.json",
            "requirements.txt",
            "pyproject.toml",
        ]

        dest_dir = self.backup_path / "jarvis-core"
        dest_dir.mkdir(parents=True, exist_ok=True)

        # Copy directories
        for dir_name in jarvis_dirs:
            src = JARVIS_ROOT / dir_name
            if src.exists():
                dest = dest_dir / dir_name
                self._copy_directory(src, dest, exclude_sensitive=not self.backup_personal)
                print(f"   ✓ {dir_name}")

        # Copy files
        for file_name in jarvis_files:
            src = JARVIS_ROOT / file_name
            if src.exists():
                dest = dest_dir / file_name
                self._copy_file(src, dest, redact=not self.backup_personal)
                print(f"   ✓ {file_name}")

        self.metadata["components"]["jarvis_core"] = {
            "directories": jarvis_dirs,
            "files": jarvis_files,
        }

    def _backup_pai_core(self):
        """Backup PAI core (repo-standard, exclude user modifications)"""
        print("\n📦 Backing up PAI core...")

        pai_base = JARVIS_ROOT / "Integrations" / "PAI"
        dest_dir = self.backup_path / "pai-core"
        dest_dir.mkdir(parents=True, exist_ok=True)

        # Always include Agents (structure)
        agents_src = pai_base / "Agents"
        if agents_src.exists():
            agents_dest = dest_dir / "Agents"
            self._copy_directory(agents_src, agents_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ Agents/")

        # Always include Skills (structure)
        skills_src = pai_base / "Skills"
        if skills_src.exists():
            skills_dest = dest_dir / "Skills"
            self._copy_directory(skills_src, skills_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ Skills/")

        # Always include Hooks (structure)
        hooks_src = pai_base / "Hooks"
        if hooks_src.exists():
            hooks_dest = dest_dir / "Hooks"
            self._copy_directory(hooks_src, hooks_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ Hooks/")

        # Context: Include templates, conditionally include Work/Personal
        context_dest = dest_dir / "Context"
        context_dest.mkdir(parents=True, exist_ok=True)

        # Always include templates
        if PAI_CONTEXT_TEMPLATES.exists():
            templates_dest = context_dest / "templates"
            self._copy_directory(PAI_CONTEXT_TEMPLATES, templates_dest)
            print("   ✓ Context/templates/")

        # Work/Personal: Include only if --backup-personal
        if self.backup_personal:
            if PAI_CONTEXT_WORK.exists():
                work_dest = context_dest / "Work"
                self._copy_directory(PAI_CONTEXT_WORK, work_dest)
                print("   ✓ Context/Work/ (personal data)")

            if PAI_CONTEXT_PERSONAL.exists():
                personal_dest = context_dest / "Personal"
                self._copy_directory(PAI_CONTEXT_PERSONAL, personal_dest)
                print("   ✓ Context/Personal/ (personal data)")
        else:
            # Create empty Work/Personal directories with README
            work_dest = context_dest / "Work"
            work_dest.mkdir(exist_ok=True)
            (work_dest / "README.md").write_text(
                "# Work Context\n\nThis directory is for work-related context files.\n"
            )

            personal_dest = context_dest / "Personal"
            personal_dest.mkdir(exist_ok=True)
            (personal_dest / "README.md").write_text(
                "# Personal Context\n\nThis directory is for personal context files.\n"
            )
            print("   ✓ Context/Work/ (empty structure)")
            print("   ✓ Context/Personal/ (empty structure)")

        # Include PAI MCP server
        pai_mcp_src = JARVIS_ROOT / "pai-mcp-server"
        if pai_mcp_src.exists():
            pai_mcp_dest = dest_dir / "pai-mcp-server"
            self._copy_directory(pai_mcp_src, pai_mcp_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ pai-mcp-server/")

        # Include README
        pai_readme = pai_base / "README.md"
        if pai_readme.exists():
            shutil.copy2(pai_readme, dest_dir / "README.md")
            print("   ✓ README.md")

        self.metadata["components"]["pai_core"] = {
            "agents": True,
            "skills": True,
            "hooks": True,
            "context_templates": True,
            "context_work": self.backup_personal,
            "context_personal": self.backup_personal,
        }

    def _backup_fabric_core(self):
        """Backup Fabric core (patterns and infrastructure)"""
        print("\n📦 Backing up Fabric core...")

        fabric_base = JARVIS_ROOT / "Integrations" / "fabric-mcp-server"
        dest_dir = self.backup_path / "fabric-core"
        dest_dir.mkdir(parents=True, exist_ok=True)

        if fabric_base.exists():
            self._copy_directory(fabric_base, dest_dir, exclude_sensitive=not self.backup_personal)
            print("   ✓ fabric-mcp-server/")

        self.metadata["components"]["fabric_core"] = {
            "patterns": True,
            "mcp_server": True,
        }

    def _backup_projects_structure(self):
        """Projects directory is excluded from JARVIS backups.

        Projects are now located outside JARVIS root (~/Cursor_Projects/Projects)
        and are backed up separately by node-specific backup software.
        This prevents project data from being overwritten during JARVIS restore operations.
        """
        print("\n📦 Projects directory excluded from backup (handled by node backup software)")
        self.metadata["components"]["projects"] = {
            "excluded": True,
            "reason": "Projects directory is outside JARVIS root and backed up separately",
            "location": "~/Cursor_Projects/Projects (or JARVIS_PROJECTS_DIR if set)",
        }

    def _backup_projects_full(self):
        """Projects directory is excluded from JARVIS backups.

        Projects are now located outside JARVIS root (~/Cursor_Projects/Projects)
        and are backed up separately by node-specific backup software.
        This prevents project data from being overwritten during JARVIS restore operations.
        """
        print("\n📦 Projects directory excluded from backup (handled by node backup software)")
        self.metadata["components"]["projects"] = {
            "excluded": True,
            "reason": "Projects directory is outside JARVIS root and backed up separately",
            "location": "~/Cursor_Projects/Projects (or JARVIS_PROJECTS_DIR if set)",
        }

    def _backup_mcp_servers(self):
        """Backup all MCP servers"""
        print("\n📦 Backing up MCP servers...")

        dest_dir = self.backup_path / "mcp-servers"
        dest_dir.mkdir(parents=True, exist_ok=True)

        mcp_servers = [
            "slack-mcp-server",
            "atlassian-mcp-server",
            "quickbase-mcp-server",
            "cursor-docs-mcp-server",
            "contrast-mcp-server",
        ]

        for server_name in mcp_servers:
            server_src = JARVIS_ROOT / server_name
            if server_src.exists():
                server_dest = dest_dir / server_name
                self._copy_directory(server_src, server_dest, exclude_sensitive=not self.backup_personal)
                print(f"   ✓ {server_name}")

        self.metadata["components"]["mcp_servers"] = mcp_servers

    def _backup_mcp_integrations(self):
        """Backup MCP Harness and Orchestration Engine"""
        print("\n📦 Backing up MCP integrations...")

        dest_dir = self.backup_path / "mcp-integrations"
        dest_dir.mkdir(parents=True, exist_ok=True)

        # MCP Harness
        mcp_harness_src = JARVIS_ROOT / "Integrations" / "mcp-harness"
        if mcp_harness_src.exists():
            mcp_harness_dest = dest_dir / "mcp-harness"
            self._copy_directory(mcp_harness_src, mcp_harness_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ mcp-harness")

        # MCP Orchestration Engine
        mcp_orch_src = JARVIS_ROOT / "Integrations" / "mcp-orchestration-engine"
        if mcp_orch_src.exists():
            mcp_orch_dest = dest_dir / "mcp-orchestration-engine"
            self._copy_directory(mcp_orch_src, mcp_orch_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ mcp-orchestration-engine")

        # Synchronization Engine
        sync_engine_src = JARVIS_ROOT / "Integrations" / "synchronization-engine"
        if sync_engine_src.exists():
            sync_engine_dest = dest_dir / "synchronization-engine"
            self._copy_directory(sync_engine_src, sync_engine_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ synchronization-engine")

        # Synchronization Examples
        sync_examples_src = JARVIS_ROOT / "Integrations" / "synchronization-examples"
        if sync_examples_src.exists():
            sync_examples_dest = dest_dir / "synchronization-examples"
            self._copy_directory(sync_examples_src, sync_examples_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ synchronization-examples")

        self.metadata["components"]["mcp_integrations"] = True

    def _backup_credentials(self):
        """Backup credentials and secrets (only when backup_personal=True)"""
        print("\n📦 Backing up credentials and secrets...")

        dest_dir = self.backup_path / "credentials"
        dest_dir.mkdir(parents=True, exist_ok=True)

        # jarvis-credentials directory (includes credentials.env)
        creds_src = JARVIS_ROOT / "jarvis-credentials"
        if creds_src.exists():
            creds_dest = dest_dir / "jarvis-credentials"
            self._copy_directory(creds_src, creds_dest, exclude_sensitive=False)
            print("   ✓ jarvis-credentials")

        # MCP master config
        mcp_master_src = JARVIS_ROOT / "Integrations" / "mcp-harness" / "mcp-master.json"
        if mcp_master_src.exists():
            shutil.copy2(mcp_master_src, dest_dir / "mcp-master.json")
            print("   ✓ mcp-master.json")

        # MCP communication profiles (contains Slack tokens and other credentials)
        mcp_profiles_src = JARVIS_ROOT / "Integrations" / "mcp-harness" / "profiles"
        if mcp_profiles_src.exists():
            profiles_dest = dest_dir / "mcp-profiles"
            self._copy_directory(mcp_profiles_src, profiles_dest, exclude_sensitive=False)
            print("   ✓ mcp-harness/profiles (contains tokens)")

        # Full MCP config from home directory (contains all tokens in env sections)
        home_mcp_config = Path.home() / ".cursor" / "mcp.json"
        if home_mcp_config.exists():
            shutil.copy2(home_mcp_config, dest_dir / "mcp.json.home")
            print("   ✓ ~/.cursor/mcp.json (full config with all tokens)")

        self.metadata["components"]["credentials"] = True

    def _backup_additional_files(self):
        """Backup additional important files"""
        print("\n📦 Backing up additional files...")

        # Examples and workflows
        examples_src = JARVIS_ROOT / "Examples"
        if examples_src.exists():
            examples_dest = self.backup_path / "Examples"
            self._copy_directory(examples_src, examples_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ Examples")

        # Schemas
        schemas_src = JARVIS_ROOT / "schemas"
        if schemas_src.exists():
            schemas_dest = self.backup_path / "schemas"
            self._copy_directory(schemas_src, schemas_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ schemas")

        # Data directory
        data_src = JARVIS_ROOT / "data"
        if data_src.exists():
            data_dest = self.backup_path / "data"
            self._copy_directory(data_src, data_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ data")

        # Runtime (minimal - exclude logs)
        runtime_src = JARVIS_ROOT / "runtime"
        if runtime_src.exists():
            runtime_dest = self.backup_path / "runtime"
            self._copy_directory(runtime_src, runtime_dest, exclude_sensitive=not self.backup_personal)
            print("   ✓ runtime")

        self.metadata["components"]["additional_files"] = True

    def _backup_configs(self):
        """Backup configuration files (redacted if not personal)"""
        print("\n📦 Backing up configurations...")

        configs_dir = self.backup_path / "configs"
        configs_dir.mkdir(parents=True, exist_ok=True)

        # MCP config (redact if not personal, include actual keys if personal)
        mcp_config_paths = [
            Path.home() / ".cursor" / "mcp.json",
            JARVIS_ROOT / ".cursor" / "mcp.json",
        ]

        for mcp_config in mcp_config_paths:
            if mcp_config.exists():
                if self.backup_personal:
                    # Personal backup: include actual keys
                    dest = configs_dir / "mcp.json"
                    shutil.copy2(mcp_config, dest)
                    print("   ✓ mcp.json (with actual keys - PERSONAL)")
                else:
                    # Default backup: redact keys
                    dest = configs_dir / "mcp.json.template"
                    self._redact_mcp_config(mcp_config, dest)
                    print("   ✓ mcp.json (as template with keys redacted)")
                    self.metadata["redacted"].append(str(mcp_config))
                break

        # Cursor rules (include as templates)
        cursor_rules = JARVIS_ROOT / ".cursor" / "rules"
        if cursor_rules.exists():
            rules_dest = configs_dir / "cursor-rules"
            self._copy_directory(cursor_rules, rules_dest)
            print("   ✓ .cursor/rules/")

        self.metadata["components"]["configs"] = {
            "mcp_config": "template",
            "cursor_rules": True,
        }

    def _redact_mcp_config(self, src: Path, dest: Path):
        """Redact API keys from MCP config, create template"""
        try:
            with open(src, "r") as f:
                config = json.load(f)

            # Redact all API keys and secrets
            redacted_config = self._redact_json_secrets(config)

            # Add header comment
            redacted_str = json.dumps(redacted_config, indent=2)
            template_content = f"""# MCP Configuration Template
# This file has been redacted for security.
# Replace placeholder values with your actual API keys and secrets.

{redacted_str}
"""

            dest.parent.mkdir(parents=True, exist_ok=True)
            with open(dest, "w") as f:
                f.write(template_content)

        except Exception as e:
            print(f"   ⚠ Warning: Could not redact {src}: {e}")

    def _redact_json_secrets(self, obj, depth=0):
        """Recursively redact secrets from JSON object"""
        if depth > 10:  # Prevent infinite recursion
            return obj

        if isinstance(obj, dict):
            redacted = {}
            for key, value in obj.items():
                key_lower = key.lower()
                # Redact common secret field names
                if any(
                    secret_term in key_lower
                    for secret_term in [
                        "key",
                        "secret",
                        "token",
                        "password",
                        "credential",
                        "api_key",
                        "auth",
                    ]
                ):
                    redacted[key] = "YOUR_SECRET_HERE"
                elif isinstance(value, (dict, list)):
                    redacted[key] = self._redact_json_secrets(value, depth + 1)
                else:
                    redacted[key] = value
            return redacted
        elif isinstance(obj, list):
            return [self._redact_json_secrets(item, depth + 1) for item in obj]
        else:
            return obj

    def _record_manifest_entry(self, dest_file: Path) -> None:
        """Record a file in the manifest with SHA256 checksum."""
        try:
            rel = dest_file.relative_to(self.backup_path)
            sha = hashlib.sha256(dest_file.read_bytes()).hexdigest()
            self._file_manifest[str(rel)] = {
                "sha256": sha,
                "size": dest_file.stat().st_size,
                "mtime": datetime.fromtimestamp(dest_file.stat().st_mtime).isoformat(),
            }
        except Exception:
            pass

    def _copy_directory(
        self, src: Path, dest: Path, exclude_sensitive: bool = True
    ):
        """Copy directory with exclusions"""
        if not src.exists():
            return

        dest.mkdir(parents=True, exist_ok=True)

        for item in src.rglob("*"):
            if item.is_dir():
                continue

            # Check exclusions
            if self._should_exclude(item, exclude_sensitive):
                continue

            # Calculate relative path
            rel_path = item.relative_to(src)
            dest_file = dest / rel_path

            # Create parent directories
            dest_file.parent.mkdir(parents=True, exist_ok=True)

            # Copy file
            try:
                shutil.copy2(item, dest_file)
                self._record_manifest_entry(dest_file)
            except Exception as e:
                _log_warn(f"   ⚠ Warning: Could not copy {item}: {e}")

    def _copy_file(self, src: Path, dest: Path, redact: bool = False):
        """Copy file, optionally redacting"""
        if not src.exists():
            return

        dest.parent.mkdir(parents=True, exist_ok=True)

        if redact and src.name == "mcp.json":
            self._redact_mcp_config(src, dest)
        else:
            shutil.copy2(src, dest)
        self._record_manifest_entry(dest)

    def _should_exclude(self, path: Path, exclude_sensitive: bool) -> bool:
        """Check if path should be excluded"""
        path_str = str(path)

        # Exclude old backups and archives
        if "backups" in path_str and "jarvis-backup-" in path_str:
            return True
        if "Archives" in path_str:
            return True
        if "Shared-Outputs/backups" in path_str:
            return True
        if "Shared-Outputs/packages" in path_str:
            return True

        # Exclude orphaned/archived assessment files
        if "reports/assessments/orphaned" in path_str:
            return True
        if "reports/assessments/archive_" in path_str:
            return True

        # Public package: never include workspace Projects/ or any credentials
        if self.public_package:
            if "/Projects/" in path_str or path_str.rstrip("/").endswith("/Projects"):
                self.metadata["excluded"].append(str(path))
                return True

        # Always include credentials.env in jarvis-credentials directory (even if .env pattern matches)
        if "jarvis-credentials" in path_str and path.name == "credentials.env":
            return False

        # Check exclude patterns
        for pattern in EXCLUDE_PATTERNS:
            if pattern in path_str or path.match(pattern):
                return True

        # Check sensitive patterns (only in default mode)
        if exclude_sensitive:
            for pattern in SENSITIVE_PATTERNS:
                if path.match(pattern):
                    # Exception: always include credentials.env in jarvis-credentials
                    if "jarvis-credentials" in path_str and path.name == "credentials.env":
                        continue
                    self.metadata["excluded"].append(str(path))
                    return True

        return False

    def _create_metadata(self):
        """Create backup metadata file and file manifest (BUG-07 fix)."""
        metadata_file = self.backup_path / "backup-metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(self.metadata, f, indent=2)

        manifest = {
            "schema_version": "1.0.0",
            "backup_id": self.backup_id,
            "timestamp": self.metadata["timestamp"],
            "source_user": self.metadata.get("source_user", "unknown"),
            "file_count": len(self._file_manifest),
            "total_size_bytes": sum(e["size"] for e in self._file_manifest.values()),
            "files": self._file_manifest,
        }
        manifest_file = self.backup_path / "manifest.json"
        with open(manifest_file, "w") as f:
            json.dump(manifest, f, indent=2)
        _log_info(f"   ✓ Manifest: {len(self._file_manifest)} files recorded with SHA256 checksums")

        # Copy verification, test, and install scripts to backup
        scripts_dir = self.backup_path / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)

        verify_script = JARVIS_ROOT / "Automation" / "jarvis-verify-capabilities.py"
        if verify_script.exists():
            shutil.copy2(verify_script, scripts_dir / "verify-capabilities.py")
            print("   ✓ Verification script included")

        test_script = JARVIS_ROOT / "Automation" / "test-jarvis-backup.sh"
        if test_script.exists():
            shutil.copy2(test_script, scripts_dir / "test-jarvis-backup.sh")
            # Make executable
            os.chmod(scripts_dir / "test-jarvis-backup.sh", 0o755)
            print("   ✓ Test script included")

        install_script = JARVIS_ROOT / "scripts" / "install-jarvis-debian.sh"
        if install_script.exists():
            shutil.copy2(install_script, scripts_dir / "install-jarvis-debian.sh")
            # Make executable
            os.chmod(scripts_dir / "install-jarvis-debian.sh", 0o755)
            print("   ✓ Install script included")

        restore_script = JARVIS_ROOT / "Automation" / "restore-jarvis.sh"
        if restore_script.exists():
            shutil.copy2(restore_script, scripts_dir / "restore-jarvis.sh")
            # Make executable
            os.chmod(scripts_dir / "restore-jarvis.sh", 0o755)
            print("   ✓ Restore script included")

        # Create README
        config_note = "with actual keys and secrets" if self.backup_personal else "templates (with keys redacted)"
        projects_note = "all project data" if self.backup_personal else "structure (as template, not data)"
        pai_context_note = "all Work/Personal context files" if self.backup_personal else "templates only (Work/Personal empty)"

        readme_content = f"""# JARVIS Backup: {self.backup_id}

**Created**: {self.metadata['timestamp']}
**Mode**: {'Personal (includes secrets and personal data)' if self.backup_personal else 'Core capabilities only (portable for testing)'}

## Contents

This backup contains:
- JARVIS core (MCP servers, tools, automation, framework)
- PAI core (agents, skills, hooks, context templates)
- PAI Context: {pai_context_note}
- Fabric core (patterns, MCP server)
- Projects: {projects_note}
- Configuration: {config_note}
- **Verification script** (`scripts/verify-capabilities.py`)
- **Test script** (`scripts/test-jarvis-backup.sh`)

## Usage

1. Extract this backup to a new system
2. **Install dependencies** (Debian-based Linux):
   ```bash
   # For Kali Linux (bare metal or WSL2), Ubuntu, Debian
   ./scripts/install-jarvis-debian.sh

   # Or install manually:
   # - System packages: sudo apt-get install python3 nodejs npm
   # - Python: pip install -r requirements.txt
   # - Node.js: npm install
   ```
3. {'Restore MCP settings from configs/mcp.json (includes your keys)' if self.backup_personal else 'Configure MCP settings (use configs/mcp.json.template and add your keys)'}
4. **Run verification script** to test all features
5. Review verification report

## Verification

After extraction, test all capabilities:

**Option 1: Use test script (recommended)**
```bash
./scripts/test-jarvis-backup.sh
```

**Option 2: Run verification directly**
```bash
python3 scripts/verify-capabilities.py
```

**What it tests**:
- ✅ All JARVIS core tools (21 tools)
- ✅ Fabric patterns availability (233 patterns)
- ✅ PAI infrastructure (agents, context, MCP server)
- ⚠️ Optional integrations (Slack, Atlassian, QuickBase, etc.)

**Output**:
- `capability-verification-report.json` - Machine-readable report
- `capability-verification-report.md` - Human-readable report

**Report shows**:
- ✅ Working capabilities (no config needed)
- ⚠️ Capabilities needing configuration (API keys, tokens, etc.)
- ❌ Errors or missing components
- Setup guides for each integration

## Restoration

See `RESTORE.md` for restoration instructions.
"""
        (self.backup_path / "README.md").write_text(readme_content)

        # Public package: add team setup guide
        if self.public_package:
            setup_team_content = """# JARVIS Framework — Setup for Another Team's Cursor Environment

This package is a **public** JARVIS Framework snapshot: no credentials, tokens, or project data are included. Use it to set up JARVIS in your team's Cursor environment.

## What's Included

- **JARVIS core**: MCP servers, automation, config, Documentation, Knowledge-Base
- **.cursor/rules**, **.cursor/skills**, **.cursor/agents**: Framework rules and Cursor 2.4 skills/agents
- **PAI core**: Agents, Skills, Hooks, context templates (Work/Personal are empty placeholders)
- **Fabric core**: Patterns and Fabric MCP server
- **MCP servers**: Slack, Atlassian, QuickBase, Cursor Docs, Contrast (configs as templates)
- **MCP integrations**: MCP Harness, Orchestration Engine, synchronization examples
- **Config**: `mcp.json.template` (redacted); add your own API keys per integration
- **Examples, schemas, data, runtime**: Framework examples and schemas

## What's Not Included (by design)

- No credentials, API keys, or tokens
- No project files or workspace-specific projects
- No PAI Context/Work or Personal content
- No internal handoffs or team-specific data

## Setup Steps (Another Team)

1. **Extract** the archive:
   ```bash
   tar -xzf jarvis-framework-public-YYYYMMDD.tar.gz
   cd jarvis-framework-public-YYYYMMDD
   ```

2. **Copy or clone** into your Cursor workspace (e.g. `YourOrg/JARVIS` or `~/Cursor_Projects/JARVIS`):
   - Merge contents into your repo so that `jarvis-core/`, `pai-core/`, `fabric-core/`, `mcp-servers/`, `mcp-integrations/`, `configs/`, etc. are placed under your JARVIS root as expected by the restore process.

3. **Install dependencies** (Debian-based Linux / WSL2):
   ```bash
   ./scripts/install-jarvis-debian.sh
   ```
   Or manually: install Python 3, Node.js, npm; then `pip install -r requirements.txt` and `npm install` in each MCP server directory as needed.

4. **Configure MCP for Cursor**:
   - Copy `configs/mcp.json.template` to your Cursor MCP config (e.g. `~/.cursor/mcp.json` or project `.cursor/mcp.json`).
   - Replace placeholders (`YOUR_SECRET_HERE`, etc.) with your team's API keys and tokens for Slack, Atlassian, QuickBase, Contrast, etc.
   - Enable only the servers your team uses.

5. **Configure Cursor project rules**:
   - Copy `.cursor/rules` from the package into your workspace `.cursor/rules`.
   - Ensure your project uses the JARVIS `.cursorrules` (or equivalent) so the AI follows the framework.

6. **Verify**:
   ```bash
   python3 scripts/verify-capabilities.py
   ```
   Or run `./scripts/test-jarvis-backup.sh` if included. Fix any missing config (e.g. API keys) reported.

7. **Projects**: Keep project work outside this repo (e.g. `~/Cursor_Projects/Projects/`). Do not store team projects inside the JARVIS workspace; use the same project-based organization as in the framework docs.

## Restore Layout

If your team uses the same layout as JARVIS (e.g. `jarvis-mcp-server/`, `Automation/`, `Integrations/PAI/`, etc.), you can place the contents of `jarvis-core/`, `pai-core/`, `fabric-core/`, `mcp-servers/`, `mcp-integrations/` into the corresponding directories under your JARVIS root. Use `RESTORE.md` in this package for detailed restore steps.

## Support

- Framework docs: see `Documentation/` and `README.md` in this package.
- Capability discovery: run `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json` from your JARVIS root after restore.
"""
            (self.backup_path / "SETUP-FOR-TEAM.md").write_text(setup_team_content)
            print("   ✓ SETUP-FOR-TEAM.md (team setup guide)")

    def _create_archive(self) -> Path:
        """Create tar.gz archive of backup"""
        print("\n📦 Creating archive...")

        archive_path = BACKUP_DIR / f"{self.backup_id}.tar.gz"

        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(self.backup_path, arcname=self.backup_id)

        # Calculate checksum
        sha256_hash = hashlib.sha256()
        with open(archive_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        checksum = sha256_hash.hexdigest()

        # Save checksum
        (self.backup_path / "checksum.sha256").write_text(f"{checksum}  {archive_path.name}\n")

        print(f"   ✓ Archive: {archive_path}")
        print(f"   ✓ Checksum: {checksum[:16]}...")

        self.metadata["archive"] = {
            "path": str(archive_path),
            "checksum": checksum,
            "size_bytes": archive_path.stat().st_size,
        }

        # Update metadata file
        metadata_file = self.backup_path / "backup-metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(self.metadata, f, indent=2)

        return archive_path

    def _load_ai_nodes_config(self) -> Dict:
        """Load AI nodes configuration from ai-hosts.yaml"""
        ai_hosts_path = JARVIS_ROOT / "Integrations" / "PAI" / "ai-hosts.yaml"
        if not ai_hosts_path.exists():
            return {}

        try:
            with open(ai_hosts_path, "r") as f:
                config = yaml.safe_load(f)
            return config.get("hosts", {}).get("netbird_hosts", {}).get("static_hosts", [])
        except Exception as e:
            print(f"   ⚠ Warning: Could not load ai-hosts.yaml: {e}")
            return {}

    def _get_node_info(self, node_name: str) -> Optional[Tuple[str, str, str]]:
        """Get node information from ai-hosts.yaml or parse custom format

        Returns: (user, host, path) or None if not found
        Supports:
        - Node name from ai-hosts.yaml (e.g., "RoguePurple", "ThinkBlack")
        - Custom format: user@host:path
        - Custom format: host:path (uses default user from config)
        """
        # Try to load from ai-hosts.yaml
        nodes = self._load_ai_nodes_config()
        for node in nodes:
            if node.get("name", "").lower() == node_name.lower():
                ssh_user = node.get("ssh_user", "augustine")
                # Prefer LAN IP if available, otherwise use hostname
                host = node.get("lan_ip") or node.get("hostname", "").replace(".netbird.cloud", "")
                if not host:
                    host = node.get("ip", "")
                # Default path based on user
                default_path = f"/home/{ssh_user}/Cursor_Projects/JARVIS"
                return (ssh_user, host, default_path)

        # Parse custom format: user@host:path
        if "@" in node_name and ":" in node_name:
            parts = node_name.split("@")
            if len(parts) == 2:
                user = parts[0]
                host_path = parts[1]
                if ":" in host_path:
                    host, path = host_path.split(":", 1)
                    return (user, host, path)

        # Parse custom format: host:path (use default user)
        if ":" in node_name and "@" not in node_name:
            host, path = node_name.split(":", 1)
            # Try to get user from ai-hosts.yaml by matching host
            nodes = self._load_ai_nodes_config()
            for node in nodes:
                if (node.get("lan_ip") == host or
                    node.get("hostname", "").replace(".netbird.cloud", "") == host or
                    node.get("ip") == host):
                    ssh_user = node.get("ssh_user", "augustine")
                    return (ssh_user, host, path)
            # Default user if not found
            return ("augustine", host, path)

        return None

    def _transfer_to_destination(self):
        """Transfer backup directly to specified destination using rsync"""
        print(f"\n📤 Transferring backup to {self.transfer_destination}...")

        # Get node information
        node_info = self._get_node_info(self.transfer_destination)
        if not node_info:
            print(f"   ✗ Error: Could not resolve destination '{self.transfer_destination}'")
            print("   Available nodes from ai-hosts.yaml:")
            nodes = self._load_ai_nodes_config()
            for node in nodes:
                name = node.get("name", "Unknown")
                ssh_user = node.get("ssh_user", "augustine")
                host = node.get("lan_ip") or node.get("hostname", "").replace(".netbird.cloud", "")
                print(f"     - {name} ({ssh_user}@{host})")
            print("\n   Or use custom format: user@host:path")
            raise ValueError(f"Invalid destination: {self.transfer_destination}")

        remote_user, remote_host, remote_path = node_info

        print(f"   Destination: {remote_user}@{remote_host}:{remote_path}")

        # Create remote directory
        print("   Creating remote directory...")
        try:
            subprocess.run(
                ["ssh", f"{remote_user}@{remote_host}", f"mkdir -p {remote_path}"],
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError as e:
            print(f"   ⚠ Warning: Could not create remote directory: {e}")
            print(f"   Make sure SSH key authentication is set up for {remote_user}@{remote_host}")
            return

        # Transfer using rsync
        print("   Syncing files...")
        try:
            subprocess.run(
                [
                    "rsync", "-avz", "--progress",
                    "--exclude=node_modules",
                    "--exclude=__pycache__",
                    "--exclude=*.pyc",
                    "--exclude=.git",
                    "--exclude=*.log",
                    f"{self.backup_path}/",
                    f"{remote_user}@{remote_host}:{remote_path}/"
                ],
                check=True
            )
            print("   ✓ Transfer complete!")
            self.metadata["transfer"] = {
                "destination": f"{remote_user}@{remote_host}:{remote_path}",
                "node_name": self.transfer_destination,
                "status": "success",
                "timestamp": datetime.now().isoformat(),
            }
        except subprocess.CalledProcessError as e:
            print(f"   ✗ Transfer failed: {e}")
            self.metadata["transfer"] = {
                "destination": f"{remote_user}@{remote_host}:{remote_path}",
                "node_name": self.transfer_destination,
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
            }
            raise


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Create JARVIS backup (core capabilities or full with personal data)"
    )
    parser.add_argument(
        "--backup-personal",
        action="store_true",
        help="Include personal data, secrets, and credentials (default: core capabilities only)",
    )
    parser.add_argument(
        "--transfer-to",
        type=str,
        metavar="DESTINATION",
        help="Transfer backup directly to specified destination after creation (implies --backup-personal). "
             "Can be: node name from ai-hosts.yaml (e.g., 'RoguePurple', 'ThinkBlack'), "
             "or custom format: 'user@host:path' or 'host:path'",
    )
    parser.add_argument(
        "--public",
        action="store_true",
        help="Create a public package for another team: no credentials, tokens, or projects. "
             "Output: jarvis-framework-public-YYYYMMDD.tar.gz with SETUP-FOR-TEAM.md",
    )
    parser.add_argument(
        "--list-nodes",
        action="store_true",
        help="List available AI nodes from ai-hosts.yaml and exit",
    )

    args = parser.parse_args()

    # Public package: force core-only, no transfer
    if args.public:
        args.backup_personal = False
        args.transfer_to = None

    # List nodes if requested
    if args.list_nodes:
        print("Available AI nodes from ai-hosts.yaml:")
        ai_hosts_path = JARVIS_ROOT / "Integrations" / "PAI" / "ai-hosts.yaml"
        if ai_hosts_path.exists():
            try:
                with open(ai_hosts_path, "r") as f:
                    config = yaml.safe_load(f)
                nodes = config.get("hosts", {}).get("netbird_hosts", {}).get("static_hosts", [])
                for node in nodes:
                    name = node.get("name", "Unknown")
                    ssh_user = node.get("ssh_user", "augustine")
                    host = node.get("lan_ip") or node.get("hostname", "").replace(".netbird.cloud", "")
                    enabled = node.get("enabled", True)
                    status = "✓" if enabled else "✗ (disabled)"
                    print(f"  {status} {name}: {ssh_user}@{host}")
                print("\nUsage: --transfer-to <node_name>")
                print("Example: --transfer-to RoguePurple")
                print("Or use custom format: --transfer-to user@host:path")
            except Exception as e:
                print(f"Error loading ai-hosts.yaml: {e}")
        else:
            print("ai-hosts.yaml not found")
        sys.exit(0)

    # Transfer implies personal backup (unless --public)
    backup_personal = args.backup_personal or bool(args.transfer_to)

    # Ensure backup directory exists
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    # Create backup
    manager = JARVISBackupManager(
        backup_personal=backup_personal,
        transfer_destination=args.transfer_to,
        public_package=args.public,
    )
    result_path = manager.create_backup()

    if args.transfer_to:
        transfer_info = manager.metadata.get("transfer", {})
        dest = transfer_info.get("destination", args.transfer_to)
        print("\n✅ Backup complete and transferred!")
        print(f"   Destination: {dest}")
        print("\n📋 Next steps on remote system:")
        print(f"   1. Verify files: ls -la {dest}")
        print("   2. Install dependencies if needed")
        print("   3. Configure Cursor to use JARVIS")
    else:
        if isinstance(result_path, Path) and result_path.suffix == ".gz":
            print("\n✅ Backup complete!")
            print(f"   Archive: {result_path}")
            print(f"   Size: {result_path.stat().st_size / 1024 / 1024:.2f} MB")
            print("\n📋 To restore on another system:")
            print(f"   1. Extract: tar -xzf {result_path.name}")
            print("   2. Follow README.md in extracted directory")
            print("\n📋 To transfer to an AI node:")
            print(f"   python3 {sys.argv[0]} --transfer-to <node_name>")
            print("   Use --list-nodes to see available nodes")
        else:
            print("\n✅ Backup complete!")
            print(f"   Location: {result_path}")


if __name__ == "__main__":
    main()
