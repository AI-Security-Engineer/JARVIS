#!/usr/bin/env python3
"""
JARVIS Logging Utility
Implements the Engineering Framework's detailed logging standard.
Includes structured JSON logging, secret redaction, and schema versioning.
"""

import os
import json
import uuid
import re
import socket
from datetime import datetime
from enum import Enum

# Framework constants
SCHEMA_VERSION = "1.0.0"
LOG_DIR_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Shared-Outputs", "logs")

class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class JarvisLogger:
    def __init__(self, node_name=None, log_level=LogLevel.INFO, context_name="default"):
        self.node_name = node_name or socket.gethostname()
        self.level = log_level if isinstance(log_level, LogLevel) else LogLevel(log_level)
        self.context_name = context_name

        # Ensure log directories exist
        self.dirs = {
            "operations": os.path.join(LOG_DIR_BASE, "operations"),
            "errors": os.path.join(LOG_DIR_BASE, "errors"),
            "audit": os.path.join(LOG_DIR_BASE, "audit")
        }
        for d in self.dirs.values():
            os.makedirs(d, exist_ok=True)

        # Compile redaction patterns
        self.redaction_patterns = [
            (re.compile(r'ghp_[a-zA-Z0-9]+'), '[REDACTED_GITHUB_TOKEN]'),
            (re.compile(r'github_pat_[a-zA-Z0-9_]+'), '[REDACTED_GITHUB_PAT]'),
            (re.compile(r'sk-[a-zA-Z0-9]{20,}'), '[REDACTED_OPENAI_KEY]'),
            (re.compile(r'xox[bpa]-[a-zA-Z0-9-]+'), '[REDACTED_SLACK_TOKEN]'),
            (re.compile(r'Bearer [a-zA-Z0-9\-\._~+/]+=*'), 'Bearer [REDACTED_TOKEN]'),
            (re.compile(r'(password|secret|key|token)\s*[:=]\s*["\']?([^"\']+)["\']?', re.IGNORECASE), r'\1: [REDACTED]')
        ]

    def _redact(self, text):
        """Redact sensitive information from text."""
        if not isinstance(text, str):
            return text
        for pattern, replacement in self.redaction_patterns:
            text = pattern.sub(replacement, text)
        return text

    def _redact_context(self, context):
        """Recursively redact context dictionary."""
        if isinstance(context, dict):
            return {k: self._redact_context(v) for k, v in context.items()}
        elif isinstance(context, list):
            return [self._redact_context(i) for i in context]
        elif isinstance(context, str):
            return self._redact(context)
        else:
            return context

    def _get_log_file_path(self, category="operations"):
        """Get the daily log file path for the specific category."""
        date_str = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.dirs.get(category, self.dirs["operations"]), f"{self.node_name}_{date_str}.jsonl")

    def log(self, level, operation, message, context=None, category="operations"):
        """
        Write a structured log entry.

        Args:
            level (LogLevel): Severity level
            operation (str): Name of the operation/function
            message (str): Human readable message
            context (dict): Additional structured data
            category (str): Log category (operations, errors, audit)
        """
        # Level check
        if isinstance(level, str):
            try:
                level = LogLevel(level)
            except ValueError:
                level = LogLevel.INFO

        # If message level is lower than configured level, skip (simple filter)
        # Note: In a real system you'd want proper comparison, but Enum comparison works if ordered,
        # or we can just map to int. For now, we log everything if it's not DEBUG, or if we are in DEBUG.
        if self.level != LogLevel.DEBUG and level == LogLevel.DEBUG:
            return

        timestamp = datetime.now()

        entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": timestamp.isoformat(),
            "schema_version": SCHEMA_VERSION,
            "node": self.node_name,
            "component": self.context_name,
            "level": level.value,
            "operation": operation,
            "message": self._redact(message),
            "context": self._redact_context(context or {})
        }

        # Write to file
        file_path = self._get_log_file_path(category)

        # If ERROR or CRITICAL, also write to errors log
        if level in [LogLevel.ERROR, LogLevel.CRITICAL]:
             self._write_to_file(self._get_log_file_path("errors"), entry)

        self._write_to_file(file_path, entry)

    def _write_to_file(self, path, entry):
        """Atomic append to log file."""
        try:
            with open(path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry) + '\n')
        except Exception as e:
            # Fallback to stderr if logging fails
            import sys
            sys.stderr.write(f"LOGGING FAILURE: {str(e)}\nEntry: {json.dumps(entry)}\n")

    def debug(self, operation, message, context=None):
        self.log(LogLevel.DEBUG, operation, message, context)

    def info(self, operation, message, context=None):
        self.log(LogLevel.INFO, operation, message, context)

    def warning(self, operation, message, context=None):
        self.log(LogLevel.WARN, operation, message, context)

    def error(self, operation, message, context=None):
        self.log(LogLevel.ERROR, operation, message, context)

    def critical(self, operation, message, context=None):
        self.log(LogLevel.CRITICAL, operation, message, context)

if __name__ == "__main__":
    # Test the logger
    logger = JarvisLogger(context_name="LoggingUtilityTest")
    logger.info("test_init", "Logging utility initialized", {"test_id": 123})
    logger.warning("test_redaction", "Do not log secret ghp_ABC123XYZ", {"sensitive": "secret_value"})
    print("Test log entries written.")
