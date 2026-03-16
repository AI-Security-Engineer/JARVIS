"""
Error handling framework for JARVIS components.
"""

import traceback
from contextlib import contextmanager
from typing import Optional, Callable, Dict, Any
from datetime import datetime

from .exceptions import JarvisError
from ..logging.logger import JarvisLogger


class ErrorContext:
    """Context manager for error tracking."""

    def __init__(self, operation: str, logger: Optional[JarvisLogger] = None):
        self.operation = operation
        self.logger = logger
        self.errors = []
        self.start_time = datetime.now()

    def add_error(self, error: Exception, context: Dict[str, Any] = None):
        """Add error to context."""
        error_info = {
            'error_type': type(error).__name__,
            'message': str(error),
            'traceback': traceback.format_exc(),
            'context': context or {},
            'timestamp': datetime.now().isoformat()
        }
        self.errors.append(error_info)

        if self.logger:
            self.logger.error(
                self.operation,
                f"Error in {self.operation}: {str(error)}",
                context or {}
            )

    def has_errors(self) -> bool:
        """Check if context has errors."""
        return len(self.errors) > 0

    def get_errors(self) -> list:
        """Get all errors."""
        return self.errors.copy()


class ErrorHandler:
    """Error handler with recovery strategies."""

    def __init__(self, logger: Optional[JarvisLogger] = None,
                 recovery_strategy: Optional[Callable] = None,
                 raise_on_error: bool = False):
        self.logger = logger
        self.recovery_strategy = recovery_strategy
        self.raise_on_error = raise_on_error
        self.error_count = 0

    @contextmanager
    def handle(self, operation: str, context: Dict[str, Any] = None):
        """Context manager for error handling."""
        error_context = ErrorContext(operation, self.logger)

        try:
            yield error_context
        except JarvisError as e:
            self.error_count += 1
            error_context.add_error(e, context)

            # Try recovery
            if self.recovery_strategy:
                try:
                    self.recovery_strategy(e, error_context)
                except Exception as recovery_error:
                    if self.logger:
                        self.logger.error(
                            operation,
                            f"Recovery strategy failed: {str(recovery_error)}",
                            {'original_error': str(e)}
                        )

            # Log error
            if self.logger:
                self.logger.error(
                    operation,
                    f"JarvisError in {operation}: {e.message}",
                    {'error_code': e.error_code, 'context': e.context, **(context or {})}
                )

            if self.raise_on_error:
                raise

        except Exception as e:
            self.error_count += 1
            error_context.add_error(e, context)

            # Log unexpected error
            if self.logger:
                self.logger.error(
                    operation,
                    f"Unexpected error in {operation}: {str(e)}",
                    {'traceback': traceback.format_exc(), **(context or {})}
                )

            if self.raise_on_error:
                raise

    def get_error_count(self) -> int:
        """Get total error count."""
        return self.error_count

    def reset(self):
        """Reset error count."""
        self.error_count = 0
