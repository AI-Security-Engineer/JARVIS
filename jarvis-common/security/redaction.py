"""
Secret redaction utilities.
"""

import re
from typing import Any, Dict, List


class SecretRedactor:
    """Secret redaction utility."""

    DEFAULT_PATTERNS = [
        (r'ghp_[a-zA-Z0-9]+', '[REDACTED_GITHUB_TOKEN]'),
        (r'github_pat_[a-zA-Z0-9_]+', '[REDACTED_GITHUB_PAT]'),
        (r'sk-[a-zA-Z0-9]{20,}', '[REDACTED_OPENAI_KEY]'),
        (r'xox[bpa]-[a-zA-Z0-9-]+', '[REDACTED_SLACK_TOKEN]'),
        (r'Bearer [a-zA-Z0-9\-\._~+/]+=*', 'Bearer [REDACTED_TOKEN]'),
        (r'(password|secret|key|token)\s*[:=]\s*["\']?([^"\']+)["\']?', r'\1: [REDACTED]'),
    ]

    def __init__(self, patterns: List[tuple] = None):
        self.patterns = [
            (re.compile(pattern), replacement)
            for pattern, replacement in (patterns or self.DEFAULT_PATTERNS)
        ]

    def redact(self, text: str) -> str:
        """Redact secrets from text."""
        if not isinstance(text, str):
            return text

        for pattern, replacement in self.patterns:
            text = pattern.sub(replacement, text)

        return text

    def redact_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively redact secrets from dictionary."""
        if isinstance(data, dict):
            return {k: self.redact_dict(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.redact_dict(item) for item in data]
        elif isinstance(data, str):
            return self.redact(data)
        else:
            return data
