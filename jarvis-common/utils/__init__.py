"""General utilities for JARVIS components."""

from .time import get_current_time, format_timestamp
from .file import safe_write, safe_read
from .api import APIHelper

# New utilities (Phase 9 implementation)
try:
    from .rate_limiter import RateLimiter, RateLimitConfig, RateLimitContext
    from .parallel import run_parallel, ParallelResult
    from .audit_log import AuditLogWriter, append_record
except ImportError:
    # Stubs may not be fully implemented yet
    RateLimiter = None
    RateLimitConfig = None
    RateLimitContext = None
    run_parallel = None
    ParallelResult = None
    AuditLogWriter = None
    append_record = None

__all__ = [
    'get_current_time',
    'format_timestamp',
    'safe_write',
    'safe_read',
    'APIHelper',
    # New utilities
    'RateLimiter',
    'RateLimitConfig',
    'RateLimitContext',
    'run_parallel',
    'ParallelResult',
    'AuditLogWriter',
    'append_record',
]
