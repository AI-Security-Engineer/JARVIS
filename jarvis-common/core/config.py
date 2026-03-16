"""
Configuration management for JARVIS components.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from .base import BaseComponent, Configurable

class JarvisConfig(BaseComponent, Configurable):
    """Configuration manager for JARVIS components."""

    def __init__(self, config_path: Optional[str] = None):
        super().__init__(name="JarvisConfig", version="1.0.0")
        self.config_path = config_path
        self._config: Dict[str, Any] = {}

    def _initialize(self):
        """Initialize configuration."""
        if self.config_path and Path(self.config_path).exists():
            self.load_config(self.config_path)

    def load_config(self, config_path: str) -> bool:
        """Load configuration from file."""
        try:
            path = Path(config_path)
            if not path.exists():
                return False

            with open(path, 'r') as f:
                if path.suffix in ['.yaml', '.yml']:
                    self._config = yaml.safe_load(f) or {}
                elif path.suffix == '.json':
                    self._config = json.load(f)
                else:
                    return False

            self.config_path = config_path
            return True
        except Exception:
            return False

    def save_config(self, config_path: Optional[str] = None) -> bool:
        """Save configuration to file."""
        try:
            path = Path(config_path or self.config_path)
            if not path:
                return False

            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, 'w') as f:
                if path.suffix in ['.yaml', '.yml']:
                    yaml.dump(self._config, f, default_flow_style=False)
                elif path.suffix == '.json':
                    json.dump(self._config, f, indent=2)
                else:
                    return False

            self.config_path = str(path)
            return True
        except Exception:
            return False

    def validate_config(self) -> bool:
        """Validate current configuration."""
        # Basic validation - override for specific requirements
        return isinstance(self._config, dict)

    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self._config.copy()

    def update_config(self, updates: Dict[str, Any]) -> bool:
        """Update configuration."""
        try:
            self._config.update(updates)
            return True
        except Exception:
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> bool:
        """Set configuration value."""
        try:
            self._config[key] = value
            return True
        except Exception:
            return False
