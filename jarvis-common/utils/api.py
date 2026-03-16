"""API helper utilities."""

import subprocess
import json
from typing import Optional, Dict, Any
from ..error_control.exceptions import APIError


class APIHelper:
    """Helper for API calls via GitHub CLI."""

    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.api_calls = 0

    def call(self, endpoint: str, jq_filter: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Make API call via gh CLI."""
        try:
            cmd = ['gh', 'api', endpoint]
            if jq_filter:
                cmd.extend(['--jq', jq_filter])

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)

            if result.returncode == 0:
                self.api_calls += 1
                try:
                    return json.loads(result.stdout) if result.stdout else None
                except json.JSONDecodeError:
                    return result.stdout.strip() if result.stdout else None
            elif '404' in result.stderr or 'Not Found' in result.stderr:
                return None
            elif '403' in result.stderr or 'rate limit' in result.stderr.lower():
                raise APIError(
                    "Rate limit or permission issue",
                    status_code=403,
                    response={'error': result.stderr}
                )
            else:
                raise APIError(
                    f"API call failed: {result.stderr}",
                    status_code=result.returncode,
                    response={'error': result.stderr}
                )
        except subprocess.TimeoutExpired:
            raise APIError(f"Timeout for {endpoint}", status_code=408)
        except APIError:
            raise
        except Exception as e:
            raise APIError(f"Unexpected error: {str(e)}", status_code=500)
