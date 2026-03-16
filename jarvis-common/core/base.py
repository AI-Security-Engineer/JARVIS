"""
Base classes and interfaces for JARVIS components.
Provides common functionality for all JARVIS tools and utilities.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime

class BaseComponent(ABC):
    """Base class for all JARVIS components."""

    def __init__(self, name: str, version: str = "1.0.0", config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.version = version
        self.config = config or {}
        self.created_at = datetime.now().isoformat()
        self.initialized = False

    def initialize(self) -> bool:
        """Initialize the component."""
        try:
            self._validate_config()
            self._initialize()
            self.initialized = True
            return True
        except Exception as e:
            self._handle_initialization_error(e)
            return False

    @abstractmethod
    def _initialize(self):
        """Component-specific initialization."""
        pass

    def _validate_config(self):
        """Validate component configuration."""
        # Override in subclasses for specific validation
        pass

    def _handle_initialization_error(self, error: Exception):
        """Handle initialization errors."""
        # Override in subclasses for specific error handling
        pass

    def get_metadata(self) -> Dict[str, Any]:
        """Get component metadata."""
        return {
            'name': self.name,
            'version': self.version,
            'created_at': self.created_at,
            'initialized': self.initialized,
            'config': self.config
        }

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', version='{self.version}')>"


class Configurable(ABC):
    """Interface for configurable components."""

    @abstractmethod
    def load_config(self, config_path: str) -> bool:
        """Load configuration from file."""
        pass

    @abstractmethod
    def save_config(self, config_path: str) -> bool:
        """Save configuration to file."""
        pass

    @abstractmethod
    def validate_config(self) -> bool:
        """Validate current configuration."""
        pass

    @abstractmethod
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        pass

    @abstractmethod
    def update_config(self, updates: Dict[str, Any]) -> bool:
        """Update configuration."""
        pass
