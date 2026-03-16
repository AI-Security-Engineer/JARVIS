"""Enhanced logging utilities for JARVIS components."""

# Import from existing logging utility
import sys
from pathlib import Path

# Try to import from Automation directory
try:
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "Automation"))
    from logging_utility import JarvisLogger, LogLevel
except ImportError:
    # Fallback: import from local enhanced logger
    from .logger import JarvisLogger, LogLevel

from .formatters import LogFormatter, JSONFormatter, TextFormatter

__all__ = ['JarvisLogger', 'LogLevel', 'LogFormatter', 'JSONFormatter', 'TextFormatter']
