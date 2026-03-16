"""
Email Template Engine
Simple template rendering for email content.
Uses string substitution (Jinja2 can be added later if needed).
"""

from pathlib import Path
from typing import Dict, Any, Optional
import re

# Minimal dependencies
class SimpleLogger:
    def __init__(self, context_name="EmailTemplateEngine"):
        self.context_name = context_name

class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class EmailTemplateEngine:
    """
    Simple template engine for email content.

    Supports:
    - Variable substitution: {{variable_name}}
    - Conditional blocks: {% if condition %}...{% endif %}
    - Loop blocks: {% for item in items %}...{% endfor %}
    """

    def __init__(self, template_dir: Optional[Path] = None, logger: Optional[SimpleLogger] = None):
        self.template_dir = template_dir
        self.logger = logger or SimpleLogger(context_name="EmailTemplateEngine")

    def load_template(self, template_name: str) -> str:
        """
        Load template from file.

        Args:
            template_name: Name of template file (with or without .md extension)

        Returns:
            Template content as string

        Raises:
            FileNotFoundError: If template file doesn't exist
        """
        if not self.template_dir:
            raise ValidationError("Template directory not configured")

        template_path = self.template_dir / template_name
        if not template_path.exists():
            # Try with .md extension
            template_path = self.template_dir / f"{template_name}.md"

        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()

    def render(self, template_content: str, context: Dict[str, Any]) -> str:
        """
        Render template with context variables.

        Args:
            template_content: Template string
            context: Dictionary of variables to substitute

        Returns:
            Rendered content
        """
        content = template_content

        # Handle conditional blocks: {% if variable %}...{% endif %}
        content = self._process_conditionals(content, context)

        # Handle loops: {% for item in items %}...{% endfor %}
        content = self._process_loops(content, context)

        # Handle variable substitution: {{variable}}
        content = self._substitute_variables(content, context)

        return content

    def render_from_file(self, template_name: str, context: Dict[str, Any]) -> str:
        """
        Load and render template from file.

        Args:
            template_name: Name of template file
            context: Dictionary of variables to substitute

        Returns:
            Rendered content
        """
        template_content = self.load_template(template_name)
        return self.render(template_content, context)

    def _substitute_variables(self, content: str, context: Dict[str, Any]) -> str:
        """Substitute {{variable}} with context values."""
        def replace_var(match):
            var_name = match.group(1).strip()
            # Support nested access like owner.name
            value = self._get_nested_value(context, var_name)
            return str(value) if value is not None else ''

        return re.sub(r'\{\{([^}]+)\}\}', replace_var, content)

    def _get_nested_value(self, context: Dict[str, Any], key: str) -> Any:
        """Get nested value from context using dot notation."""
        keys = key.split('.')
        value = context
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            elif hasattr(value, k):
                value = getattr(value, k)
            else:
                return None
            if value is None:
                return None
        return value

    def _process_conditionals(self, content: str, context: Dict[str, Any]) -> str:
        """Process {% if variable %}...{% endif %} blocks."""
        pattern = r'\{%\s*if\s+([^%]+)\s*%\}(.*?)\{%\s*endif\s*%\}'

        def process_conditional(match):
            condition = match.group(1).strip()
            block_content = match.group(2)

            # Evaluate condition
            value = self._get_nested_value(context, condition)
            is_true = bool(value) and value != '' and value != 'False' and value != 'false'

            return block_content if is_true else ''

        # Process nested conditionals by repeatedly applying pattern
        while re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, process_conditional, content, flags=re.DOTALL)

        return content

    def _process_loops(self, content: str, context: Dict[str, Any]) -> str:
        """Process {% for item in items %}...{% endfor %} blocks."""
        pattern = r'\{%\s*for\s+(\w+)\s+in\s+([^%]+)\s*%\}(.*?)\{%\s*endfor\s*%\}'

        def process_loop(match):
            item_var = match.group(1)
            items_key = match.group(2).strip()
            block_content = match.group(3)

            # Get items from context
            items = self._get_nested_value(context, items_key)
            if not items or not isinstance(items, (list, tuple)):
                return ''

            # Render block for each item
            result = []
            for item in items:
                # Create new context with item
                item_context = context.copy()
                item_context[item_var] = item
                # Recursively process this block
                rendered = self.render(block_content, item_context)
                result.append(rendered)

            return ''.join(result)

        # Process loops
        while re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, process_loop, content, flags=re.DOTALL)

        return content
