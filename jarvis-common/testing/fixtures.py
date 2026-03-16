"""Test fixtures and utilities."""

from typing import Callable, Optional
from contextlib import contextmanager


class TestFixture:
    """Test fixture manager."""

    def __init__(self, setup: Optional[Callable] = None,
                 teardown: Optional[Callable] = None):
        self.setup = setup
        self.teardown = teardown
        self.data = {}

    @contextmanager
    def use(self):
        """Context manager for fixture usage."""
        if self.setup:
            self.data = self.setup() or {}
        try:
            yield self.data
        finally:
            if self.teardown:
                self.teardown(self.data)
