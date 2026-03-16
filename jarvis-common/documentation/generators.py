"""Documentation generation utilities."""

from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime

from ..core.base import BaseComponent
from ..utils.file import safe_write


class DocumentationGenerator(BaseComponent):
    """Documentation generator for JARVIS components."""

    def __init__(self, template_dir: Optional[str] = None):
        super().__init__(name="DocumentationGenerator", version="1.0.0")
        self.template_dir = Path(template_dir) if template_dir else None

    def _initialize(self):
        """Initialize documentation generator."""
        if self.template_dir and not self.template_dir.exists():
            self.template_dir.mkdir(parents=True, exist_ok=True)

    def generate_markdown(self, title: str, content: str,
                         metadata: Optional[Dict[str, Any]] = None,
                         output_path: Optional[str] = None) -> str:
        """Generate Markdown documentation."""
        md_content = f"# {title}\n\n"

        if metadata:
            md_content += f"**Date:** {metadata.get('date', datetime.now().strftime('%Y-%m-%d'))}\n"
            if 'version' in metadata:
                md_content += f"**Version:** {metadata['version']}\n"
            md_content += "\n---\n\n"

        md_content += content

        if output_path:
            safe_write(output_path, md_content, format='text')

        return md_content

    def generate_from_template(self, template_name: str,
                              variables: Dict[str, Any],
                              output_path: Optional[str] = None) -> str:
        """Generate documentation from template."""
        if not self.template_dir:
            raise ValueError("Template directory not set")

        template_path = self.template_dir / f"{template_name}.md"
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        with open(template_path, 'r') as f:
            template = f.read()

        # Simple variable substitution
        content = template
        for key, value in variables.items():
            content = content.replace(f"{{{{{key}}}}}", str(value))

        if output_path:
            safe_write(output_path, content, format='text')

        return content
