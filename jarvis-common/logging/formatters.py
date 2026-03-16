"""Log formatters for different output formats."""

from abc import ABC, abstractmethod
from typing import Dict, Any
from datetime import datetime

class LogFormatter(ABC):
    """Base log formatter."""

    @abstractmethod
    def format(self, entry: Dict[str, Any]) -> str:
        """Format log entry."""
        pass


class JSONFormatter(LogFormatter):
    """JSON log formatter."""

    def format(self, entry: Dict[str, Any]) -> str:
        """Format as JSON."""
        import json
        return json.dumps(entry)


class TextFormatter(LogFormatter):
    """Text log formatter."""

    def format(self, entry: Dict[str, Any]) -> str:
        """Format as text."""
        timestamp = entry.get('timestamp', datetime.now().isoformat())
        level = entry.get('level', 'INFO')
        operation = entry.get('operation', 'unknown')
        message = entry.get('message', '')

        return f"[{timestamp}] [{level}] {operation}: {message}"
