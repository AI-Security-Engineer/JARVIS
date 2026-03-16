"""Schema validation utilities."""

from typing import Dict, Any
from ..error_control.exceptions import ValidationError


class SchemaValidator:
    """Schema-based validator."""

    def __init__(self, schema: Dict[str, Any]):
        self.schema = schema

    def validate(self, data: Dict[str, Any]) -> bool:
        """Validate data against schema."""
        try:
            self.validate_or_raise(data)
            return True
        except ValidationError:
            return False

    def validate_or_raise(self, data: Dict[str, Any]):
        """Validate data or raise exception."""
        errors = []

        for field, rules in self.schema.items():
            value = data.get(field)

            # Check required
            if rules.get('required', False) and value is None:
                errors.append(f"Field '{field}' is required")
                continue

            if value is None:
                continue

            # Type validation
            expected_type = rules.get('type')
            if expected_type and not isinstance(value, expected_type):
                errors.append(f"Field '{field}' must be of type {expected_type.__name__}")
                continue

            # Custom validators
            validators = rules.get('validators', [])
            for validator in validators:
                if not validator(value):
                    errors.append(f"Field '{field}' failed validation")
                    break

        if errors:
            raise ValidationError(
                "Schema validation failed",
                {'errors': errors, 'data': data}
            )
