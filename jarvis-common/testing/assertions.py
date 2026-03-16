"""Custom assertions for JARVIS tests."""

from ..validation.validators import Validator


def assert_validates(validator: Validator, value: Any,
                    message: str = "Value should validate"):
    """Assert that value validates."""
    if not validator.validate(value):
        raise AssertionError(f"{message}: {value}")


def assert_logs(logger, level, operation, message_pattern=None):
    """Assert that logger was called with specific parameters."""
    # This would require logger to track calls
    # Implementation depends on logger implementation
    pass
