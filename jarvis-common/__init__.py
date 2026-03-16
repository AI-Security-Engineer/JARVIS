"""
JARVIS Common Library
Shared utilities framework for JARVIS MCP Harness and MCP Server tools.

Version: 1.0.0
Date: 2025-12-31
"""

__version__ = "1.0.0"
__author__ = "JARVIS AI Agent"

# Core imports
from .core.base import BaseComponent, Configurable
from .core.config import JarvisConfig

# Logging
from .logging.logger import JarvisLogger, LogLevel

# Error Control
from .error_control.handlers import ErrorHandler, ErrorContext
from .error_control.exceptions import (
    JarvisError,
    ValidationError,
    ConfigurationError,
    SecurityError
)

# Validation
from .validation.validators import Validator, StringValidator, NumberValidator
from .validation.schemas import SchemaValidator

# Testing
from .testing.base import JarvisTestCase, TestFramework

# Documentation
from .documentation.generators import DocumentationGenerator

# Security
from .security.redaction import SecretRedactor

# Utils
from .utils.time import get_current_time, format_timestamp
from .utils.file import safe_write, safe_read
try:
    from .utils.rate_limiter import RateLimiter, RateLimitConfig
    from .utils.parallel import run_parallel, ParallelResult
    from .utils.audit_log import AuditLogWriter, append_record
except ImportError:
    # Stubs may not be fully implemented yet
    RateLimiter = None
    RateLimitConfig = None
    run_parallel = None
    ParallelResult = None
    AuditLogWriter = None
    append_record = None

# Email Draft
from .email_draft.draft_generator import EmailDraftGenerator, EmailDraftConfig
from .email_draft.template_engine import EmailTemplateEngine

# Main exports
__all__ = [
    # Core
    'BaseComponent',
    'Configurable',
    'JarvisConfig',

    # Logging
    'JarvisLogger',
    'LogLevel',

    # Error Control
    'ErrorHandler',
    'ErrorContext',
    'JarvisError',
    'ValidationError',
    'ConfigurationError',
    'SecurityError',

    # Validation
    'Validator',
    'StringValidator',
    'NumberValidator',
    'SchemaValidator',

    # Testing
    'JarvisTestCase',
    'TestFramework',

    # Documentation
    'DocumentationGenerator',

    # Security
    'SecretRedactor',

    # Utils
    'get_current_time',
    'format_timestamp',
    'safe_write',
    'safe_read',

    # New utilities (Phase 9)
    'RateLimiter',
    'RateLimitConfig',
    'run_parallel',
    'ParallelResult',
    'AuditLogWriter',
    'append_record',

    # Email
    'EmailDraftGenerator',
    'EmailDraftConfig',
    'EmailTemplateEngine',
]
