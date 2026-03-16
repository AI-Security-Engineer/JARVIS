"""
Custom exception hierarchy for JARVIS components.
"""

class JarvisError(Exception):
    """Base exception for all JARVIS errors."""

    def __init__(self, message: str, context: dict = None, error_code: str = None):
        super().__init__(message)
        self.message = message
        self.context = context or {}
        self.error_code = error_code
        self.timestamp = None

    def to_dict(self) -> dict:
        """Convert exception to dictionary."""
        return {
            'error_type': self.__class__.__name__,
            'message': self.message,
            'error_code': self.error_code,
            'context': self.context,
            'timestamp': self.timestamp
        }


class ValidationError(JarvisError):
    """Raised when validation fails."""
    pass


class ConfigurationError(JarvisError):
    """Raised when configuration is invalid."""
    pass


class SecurityError(JarvisError):
    """Raised when security check fails."""
    pass


class APIError(JarvisError):
    """Raised when API call fails."""

    def __init__(self, message: str, status_code: int = None, response: dict = None, **kwargs):
        super().__init__(message, **kwargs)
        self.status_code = status_code
        self.response = response or {}


class FileError(JarvisError):
    """Raised when file operation fails."""

    def __init__(self, message: str, file_path: str = None, **kwargs):
        super().__init__(message, **kwargs)
        self.file_path = file_path
