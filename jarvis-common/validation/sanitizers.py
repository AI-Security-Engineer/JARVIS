"""Input sanitization utilities."""

import html
import re


class InputSanitizer:
    """Input sanitization utilities."""

    @staticmethod
    def sanitize_string(value: str, max_length: int = None) -> str:
        """Sanitize string input."""
        if not isinstance(value, str):
            return str(value)

        # Remove null bytes
        value = value.replace('\x00', '')

        # Trim whitespace
        value = value.strip()

        # Limit length
        if max_length:
            value = value[:max_length]

        return value

    @staticmethod
    def sanitize_html(value: str) -> str:
        """Sanitize HTML input."""
        if not isinstance(value, str):
            return str(value)

        # Escape HTML entities
        return html.escape(value)

    @staticmethod
    def sanitize_filename(value: str) -> str:
        """Sanitize filename."""
        if not isinstance(value, str):
            return "file"

        # Remove invalid characters
        value = re.sub(r'[<>:"/\\|?*]', '', value)

        # Remove leading/trailing dots and spaces
        value = value.strip('. ')

        # Limit length
        if len(value) > 255:
            value = value[:255]

        return value or "file"

    @staticmethod
    def sanitize_path(value: str) -> str:
        """Sanitize file path."""
        if not isinstance(value, str):
            return ""

        # Remove null bytes
        value = value.replace('\x00', '')

        # Normalize path separators
        value = value.replace('\\', '/')

        # Remove path traversal attempts
        while '../' in value:
            value = value.replace('../', '')

        return value
