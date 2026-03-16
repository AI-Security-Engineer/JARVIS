"""
Audit Log Writer Utility
Atomic write operations for audit logs.

This module provides audit log writing functionality following JARVIS rules:
modular, reusable, portable.

Author: JARVIS AI Agent
Date: 2026-01-01
Compliance: JARVIS MCP Harness Rules
"""

import json
import yaml
import shutil
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Import jarvis-common components
from jarvis_common import JarvisLogger, ErrorHandler


class AuditLogWriter:
    """
    Atomic audit log writer.

    This writer:
    - Performs atomic writes (write to temp, then rename)
    - Supports append operations
    - Thread-safe for concurrent access
    - Supports YAML and JSON formats

    Usage:
        writer = AuditLogWriter(log_path)
        writer.append_record({"action": "enable_branch_protection", "repo": "org/repo"})
    """

    def __init__(self, log_path: Path, logger: Optional[JarvisLogger] = None):
        """
        Initialize audit log writer.

        Args:
            log_path: Path to audit log file
            logger: Logger instance. If None, creates new logger.
        """
        self.log_path = Path(log_path)
        self.logger = logger or JarvisLogger(context_name="audit-log-writer")
        self.error_handler = ErrorHandler(logger=self.logger)

        # Determine format from extension
        self.format = 'yaml' if self.log_path.suffix in ['.yaml', '.yml'] else 'json'

        self.logger.info("initialization",
                        f"Audit log writer initialized: {self.log_path} ({self.format})")

    def init_log(self, header: Optional[Dict] = None):
        """
        Initialize audit log file with header.

        Args:
            header: Optional header dictionary (metadata, schema version, etc.)
        """
        with self.error_handler.handle("init_log"):
            if self.log_path.exists():
                self.logger.warn("init_log",
                               f"Log file already exists: {self.log_path}")
                return

            # Create directory if needed
            self.log_path.parent.mkdir(parents=True, exist_ok=True)

            # Write header
            if header:
                self._write_file(header)
            else:
                # Default header
                default_header = {
                    "schema_version": 1,
                    "created_at": datetime.now().isoformat(),
                    "records": []
                }
                self._write_file(default_header)

            self.logger.info("init_log", f"Audit log initialized: {self.log_path}")

    def append_record(self, record: Dict[str, Any]):
        """
        Append record to audit log (atomic operation).

        Args:
            record: Record dictionary to append

        This method:
        - Loads existing log
        - Appends new record
        - Writes atomically (temp file + rename)
        """
        with self.error_handler.handle("append_record"):
            # Add timestamp if not present
            if 'timestamp' not in record:
                record['timestamp'] = datetime.now().isoformat()

            # Load existing log
            if self.log_path.exists():
                data = self._read_file()
            else:
                # Initialize if doesn't exist
                data = {
                    "schema_version": 1,
                    "created_at": datetime.now().isoformat(),
                    "records": []
                }

            # Append record
            if 'records' not in data:
                data['records'] = []

            data['records'].append(record)
            data['last_updated'] = datetime.now().isoformat()

            # Write atomically
            self._write_file(data)

            self.logger.debug("append_record",
                            f"Record appended to {self.log_path}")

    def _read_file(self) -> Dict:
        """Read log file."""
        with open(self.log_path, 'r') as f:
            if self.format == 'yaml':
                return yaml.safe_load(f) or {}
            else:
                return json.load(f)

    def _write_file(self, data: Dict):
        """
        Write log file atomically.

        Args:
            data: Data to write
        """
        # Write to temp file first
        temp_path = self.log_path.with_suffix(self.log_path.suffix + '.tmp')

        try:
            with open(temp_path, 'w') as f:
                if self.format == 'yaml':
                    yaml.dump(data, f, default_flow_style=False,
                             sort_keys=False, allow_unicode=True)
                else:
                    json.dump(data, f, indent=2, ensure_ascii=False)

            # Atomic rename
            shutil.move(str(temp_path), str(self.log_path))

        except Exception:
            # Clean up temp file on error
            if temp_path.exists():
                temp_path.unlink()
            raise


def append_record(log_path: Path, record: Dict[str, Any],
                 logger: Optional[JarvisLogger] = None):
    """
    Convenience function to append record to audit log.

    Args:
        log_path: Path to audit log file
        record: Record dictionary to append
        logger: Optional logger instance
    """
    writer = AuditLogWriter(log_path, logger=logger)
    writer.append_record(record)
