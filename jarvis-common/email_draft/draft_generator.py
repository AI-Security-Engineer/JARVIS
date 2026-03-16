"""
Email Draft Generator
Creates RFC-compliant .eml files for Thunderbird and other email clients.
"""

# Use absolute imports to avoid conflicts with this module's directory name
import sys
import email.mime.text
import email.mime.multipart
from email.header import Header
from email.utils import formatdate, make_msgid
from pathlib import Path
from typing import List, Optional, Any
import re

# Minimal dependencies - avoid complex jarvis-common imports
# Simple logger fallback
class SimpleLogger:
    def __init__(self, context_name="EmailDraftGenerator"):
        self.context_name = context_name

    def info(self, operation, message, context=None):
        print(f"[INFO] {operation}: {message}", file=sys.stderr)

    def warning(self, operation, message, context=None):
        print(f"[WARN] {operation}: {message}", file=sys.stderr)

    def error(self, operation, message, context=None):
        print(f"[ERROR] {operation}: {message}", file=sys.stderr)

class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class EmailDraftConfig:
    """Configuration for email draft generation."""

    def __init__(
        self,
        from_email: str,
        from_name: Optional[str] = None,
        reply_to: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        organization: Optional[str] = None
    ):
        self.from_email = from_email
        self.from_name = from_name or from_email.split('@')[0]
        self.reply_to = reply_to or from_email
        self.cc = cc or []
        self.bcc = bcc or []
        self.organization = organization


class EmailDraftGenerator:
    """
    Generates RFC-compliant .eml email draft files.

    Creates drafts that can be opened directly in Thunderbird or other email clients.
    """

    def __init__(self, config: EmailDraftConfig, logger: Optional[Any] = None):
        self.config = config
        self.logger = logger or SimpleLogger(context_name="EmailDraftGenerator")

    def create_draft(
        self,
        to_email: str,
        to_name: Optional[str],
        subject: str,
        body_text: str,
        output_path: Path,
        body_html: Optional[str] = None,
        priority: str = "normal"
    ) -> Path:
        """
        Create an RFC-compliant .eml draft file.

        Args:
            to_email: Recipient email address
            to_name: Recipient display name (optional)
            subject: Email subject line
            body_text: Plain text email body
            body_html: HTML email body (optional)
            output_path: Path where .eml file should be saved
            priority: Email priority (normal, high, low)

        Returns:
            Path to created .eml file

        Raises:
            ValidationError: If required parameters are invalid
        """
        # Validate inputs
        if not to_email or '@' not in to_email:
            raise ValidationError(f"Invalid recipient email: {to_email}")
        if not subject:
            raise ValidationError("Subject is required")
        if not body_text:
            raise ValidationError("Email body is required")

        # Create message
        if body_html:
            msg = email.mime.multipart.MIMEMultipart('alternative')
            msg.attach(email.mime.text.MIMEText(body_text, 'plain', 'utf-8'))
            msg.attach(email.mime.text.MIMEText(body_html, 'html', 'utf-8'))
        else:
            msg = email.mime.text.MIMEText(body_text, 'plain', 'utf-8')

        # Set headers
        msg['From'] = self._format_address(self.config.from_email, self.config.from_name)
        msg['To'] = self._format_address(to_email, to_name)
        msg['Subject'] = Header(subject, 'utf-8')
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = make_msgid()

        if self.config.reply_to:
            msg['Reply-To'] = self.config.reply_to

        if self.config.cc:
            msg['Cc'] = ', '.join(self.config.cc)

        # Priority header
        priority_map = {
            'high': '1',
            'normal': '3',
            'low': '5'
        }
        msg['X-Priority'] = priority_map.get(priority.lower(), '3')
        msg['Priority'] = priority.capitalize()

        if self.config.organization:
            msg['Organization'] = self.config.organization

        # X-Mailer header
        msg['X-Mailer'] = 'JARVIS Email Draft Generator'

        # Ensure output directory exists
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Write .eml file
        with open(output_path, 'wb') as f:
            f.write(msg.as_bytes())

        self.logger.info(
            "email_draft_created",
            f"Created email draft: {output_path}",
            context={"to": to_email, "subject": subject[:50]}
        )

        return output_path

    def _format_address(self, email_addr: str, name: Optional[str] = None) -> str:
        """Format email address with optional display name."""
        if name and name != email_addr:
            # Escape special characters in name
            name = name.replace('\\', '\\\\').replace('"', '\\"')
            return f'"{name}" <{email_addr}>'
        return email_addr

    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename for use in file system.

        Removes or replaces characters that are invalid in filenames.
        """
        # Remove or replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove leading/trailing spaces and dots
        sanitized = sanitized.strip(' .')
        # Limit length
        if len(sanitized) > 200:
            sanitized = sanitized[:200]
        return sanitized
