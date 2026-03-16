"""File operation utilities."""

from pathlib import Path
from typing import Any
import json
import yaml

from ..error_control.exceptions import FileError


def safe_write(file_path: str, content: Any, format: str = 'text') -> bool:
    """Safely write content to file."""
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            if format == 'json':
                json.dump(content, f, indent=2)
            elif format == 'yaml':
                yaml.dump(content, f, default_flow_style=False)
            else:
                f.write(str(content))

        return True
    except Exception as e:
        raise FileError(f"Failed to write file: {str(e)}", file_path=file_path)


def safe_read(file_path: str, format: str = 'text') -> Any:
    """Safely read content from file."""
    try:
        path = Path(file_path)
        if not path.exists():
            raise FileError(f"File not found: {file_path}", file_path=file_path)

        with open(path, 'r', encoding='utf-8') as f:
            if format == 'json':
                return json.load(f)
            elif format == 'yaml':
                return yaml.safe_load(f)
            else:
                return f.read()
    except FileError:
        raise
    except Exception as e:
        raise FileError(f"Failed to read file: {str(e)}", file_path=file_path)
