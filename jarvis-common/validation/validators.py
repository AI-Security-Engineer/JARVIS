"""
Input validation utilities.
"""

import re
from typing import Any, Optional
from ..error_control.exceptions import ValidationError


class Validator:
    """Base validator class."""

    def validate(self, value: Any) -> bool:
        """Validate value."""
        raise NotImplementedError

    def validate_or_raise(self, value: Any, error_message: str = "Validation failed"):
        """Validate value or raise exception."""
        if not self.validate(value):
            raise ValidationError(error_message, {'value': str(value)})


class StringValidator(Validator):
    """String validator."""

    def __init__(self, min_length: Optional[int] = None,
                 max_length: Optional[int] = None,
                 pattern: Optional[str] = None,
                 required: bool = True):
        self.min_length = min_length
        self.max_length = max_length
        self.pattern = re.compile(pattern) if pattern else None
        self.required = required

    def validate(self, value: Any) -> bool:
        """Validate string value."""
        if value is None:
            return not self.required

        if not isinstance(value, str):
            return False

        if self.min_length and len(value) < self.min_length:
            return False

        if self.max_length and len(value) > self.max_length:
            return False

        if self.pattern and not self.pattern.match(value):
            return False

        return True


class NumberValidator(Validator):
    """Number validator."""

    def __init__(self, min_value: Optional[float] = None,
                 max_value: Optional[float] = None,
                 integer_only: bool = False,
                 required: bool = True):
        self.min_value = min_value
        self.max_value = max_value
        self.integer_only = integer_only
        self.required = required

    def validate(self, value: Any) -> bool:
        """Validate number value."""
        if value is None:
            return not self.required

        try:
            if self.integer_only:
                num = int(value)
            else:
                num = float(value)
        except (ValueError, TypeError):
            return False

        if self.min_value is not None and num < self.min_value:
            return False

        if self.max_value is not None and num > self.max_value:
            return False

        return True


class EmailValidator(Validator):
    """Email validator."""

    EMAIL_PATTERN = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )

    def validate(self, value: Any) -> bool:
        """Validate email address."""
        if not isinstance(value, str):
            return False
        return bool(self.EMAIL_PATTERN.match(value))


class URLValidator(Validator):
    """URL validator."""

    URL_PATTERN = re.compile(
        r'^https?://[^\s/$.?#].[^\s]*$'
    )

    def validate(self, value: Any) -> bool:
        """Validate URL."""
        if not isinstance(value, str):
            return False
        return bool(self.URL_PATTERN.match(value))
