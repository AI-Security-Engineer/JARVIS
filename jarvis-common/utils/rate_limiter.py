"""
Rate Limiter Utility
Token bucket implementation for API rate limiting.

This module provides rate limiting functionality for API calls,
following JARVIS rules: modular, reusable, portable.

Author: JARVIS AI Agent
Date: 2026-01-01
Compliance: JARVIS MCP Harness Rules
"""

import time
import threading
from typing import Optional
from dataclasses import dataclass

# Import jarvis-common components
from jarvis_common import JarvisLogger, ErrorHandler


@dataclass
class RateLimitConfig:
    """Configuration for rate limiter."""
    max_requests_per_minute: int = 300
    max_concurrent_requests: int = 20
    strategy: str = "token_bucket"  # "token_bucket" or "fixed_window"


class RateLimiter:
    """
    Token bucket rate limiter for API calls.

    This rate limiter:
    - Implements token bucket algorithm
    - Thread-safe for concurrent access
    - Configurable limits
    - Blocks until token available

    Usage:
        limiter = RateLimiter(config=RateLimitConfig(max_requests_per_minute=300))
        with limiter.acquire():
            # Make API call
            pass
    """

    def __init__(self, config: Optional[RateLimitConfig] = None,
                 logger: Optional[JarvisLogger] = None):
        """
        Initialize rate limiter.

        Args:
            config: Rate limit configuration. If None, uses defaults.
            logger: Logger instance. If None, creates new logger.
        """
        self.config = config or RateLimitConfig()
        self.logger = logger or JarvisLogger(context_name="rate-limiter")
        self.error_handler = ErrorHandler(logger=self.logger)

        # Token bucket state
        self.tokens = float(self.config.max_requests_per_minute)
        self.last_refill = time.time()
        self.lock = threading.Lock()

        # Concurrent request tracking
        self.semaphore = threading.Semaphore(self.config.max_concurrent_requests)
        self.active_requests = 0

        self.logger.info("initialization",
                        f"Rate limiter initialized: {self.config.max_requests_per_minute} req/min, "
                        f"{self.config.max_concurrent_requests} concurrent")

    def acquire(self, timeout: Optional[float] = None):
        """
        Acquire rate limit token (context manager).

        Args:
            timeout: Maximum time to wait for token (None = wait indefinitely)

        Returns:
            Context manager that releases token on exit

        Raises:
            TimeoutError: If timeout exceeded

        Usage:
            with limiter.acquire():
                # Make API call
                pass
        """
        return RateLimitContext(self, timeout)

    def _acquire_token(self, timeout: Optional[float] = None) -> bool:
        """
        Internal method to acquire token.

        VERIFICATION: Logs wait time for deterministic throttling.

        Args:
            timeout: Maximum time to wait

        Returns:
            True if token acquired, False if timeout

        Raises:
            TimeoutError: If timeout exceeded
        """
        start_time = time.time()
        wait_start = None

        while True:
            with self.lock:
                # Refill tokens based on elapsed time
                now = time.time()
                elapsed = now - self.last_refill
                tokens_to_add = (elapsed / 60.0) * self.config.max_requests_per_minute
                self.tokens = min(
                    self.config.max_requests_per_minute,
                    self.tokens + tokens_to_add
                )
                self.last_refill = now

                # Check if token available
                if self.tokens >= 1.0:
                    self.tokens -= 1.0
                    # VERIFICATION: Log wait time if we waited
                    if wait_start:
                        wait_duration = time.time() - wait_start
                        self.logger.debug("_acquire_token",
                                        f"Rate limit wait: {wait_duration:.3f}s")
                    return True

            # Track wait time
            if wait_start is None:
                wait_start = time.time()

            # Wait before retrying
            if timeout:
                elapsed = time.time() - start_time
                if elapsed >= timeout:
                    raise TimeoutError(f"Rate limit timeout after {timeout}s")

            time.sleep(0.1)  # Small delay before retry

    def _acquire_concurrent_slot(self):
        """Acquire concurrent request slot."""
        self.semaphore.acquire()
        with self.lock:
            self.active_requests += 1

    def _release_concurrent_slot(self):
        """Release concurrent request slot."""
        with self.lock:
            self.active_requests -= 1
        self.semaphore.release()


class RateLimitContext:
    """Context manager for rate limit acquisition."""

    def __init__(self, limiter: RateLimiter, timeout: Optional[float] = None):
        self.limiter = limiter
        self.timeout = timeout
        self.acquired = False

    def __enter__(self):
        """Acquire rate limit token and concurrent slot."""
        # Acquire concurrent slot first
        self.limiter._acquire_concurrent_slot()

        # Acquire rate limit token
        self.limiter._acquire_token(self.timeout)
        self.acquired = True

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Release concurrent slot."""
        if self.acquired:
            self.limiter._release_concurrent_slot()
        return False
