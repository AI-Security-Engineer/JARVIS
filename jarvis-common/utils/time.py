"""Time utilities for JARVIS components."""

from datetime import datetime
from typing import Optional


def get_current_time(iso_format: bool = True) -> str:
    """Get current time."""
    if iso_format:
        return datetime.now().isoformat()
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def format_timestamp(timestamp: Optional[datetime] = None,
                    format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """Format timestamp."""
    if timestamp is None:
        timestamp = datetime.now()
    return timestamp.strftime(format_str)
