"""
Enhanced logging utility for JARVIS components.
Extends the base logging utility with additional features.
"""

import sys
from pathlib import Path

# Try to use existing logging utility
try:
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "Automation"))
    from logging_utility import JarvisLogger as BaseJarvisLogger, LogLevel
    _BASE_LOGGER_AVAILABLE = True
except ImportError:
    _BASE_LOGGER_AVAILABLE = False
    # Fallback LogLevel enum
    from enum import Enum
    class LogLevel(Enum):
        DEBUG = "DEBUG"
        INFO = "INFO"
        WARN = "WARN"
        ERROR = "ERROR"
        CRITICAL = "CRITICAL"


class JarvisLogger:
    """Enhanced logger wrapper."""

    def __init__(self, *args, **kwargs):
        if _BASE_LOGGER_AVAILABLE:
            self._logger = BaseJarvisLogger(*args, **kwargs)
        else:
            # Fallback basic logger
            self._logger = None
            self.context_name = kwargs.get('context_name', 'default')

    def log(self, level, operation, message, context=None, category="operations"):
        """Log message."""
        if self._logger:
            self._logger.log(level, operation, message, context, category)
        else:
            # Fallback to print
            print(f"[{level.value if hasattr(level, 'value') else level}] {operation}: {message}",
                  file=sys.stderr)

    def debug(self, operation, message, context=None):
        """Log debug message."""
        self.log(LogLevel.DEBUG, operation, message, context)

    def info(self, operation, message, context=None):
        """Log info message."""
        self.log(LogLevel.INFO, operation, message, context)

    def warning(self, operation, message, context=None):
        """Log warning message."""
        self.log(LogLevel.WARN, operation, message, context)

    def error(self, operation, message, context=None):
        """Log error message."""
        self.log(LogLevel.ERROR, operation, message, context)

    def critical(self, operation, message, context=None):
        """Log critical message."""
        self.log(LogLevel.CRITICAL, operation, message, context)
