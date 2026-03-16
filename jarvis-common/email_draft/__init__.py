"""
JARVIS Email Draft Module
Reusable email draft generation for JARVIS projects.

Provides RFC-compliant .eml file generation for Thunderbird and other email clients.
"""

from .draft_generator import EmailDraftGenerator, EmailDraftConfig
from .template_engine import EmailTemplateEngine

__all__ = [
    'EmailDraftGenerator',
    'EmailDraftConfig',
    'EmailTemplateEngine',
]
