"""
Sample Python code for testing code analysis capabilities.

This file contains various code patterns and potential issues
for testing JARVIS framework code analysis tools.
"""

from typing import List, Dict, Optional


class SampleClass:
    """Sample class for testing."""

    def __init__(self, name: str, value: int = 0):
        """Initialize sample class.

        Args:
            name: Name of the instance
            value: Initial value
        """
        self.name = name
        self.value = value
        self.data: List[Dict[str, str]] = []

    def add_item(self, key: str, value: str) -> None:
        """Add item to data list.

        Args:
            key: Item key
            value: Item value
        """
        self.data.append({"key": key, "value": value})

    def get_value(self) -> int:
        """Get current value.

        Returns:
            Current value
        """
        return self.value

    def process_data(self) -> List[str]:
        """Process data and return values.

        Returns:
            List of processed values
        """
        return [item["value"] for item in self.data]


def sample_function(x: int, y: int) -> int:
    """Sample function for testing.

    Args:
        x: First number
        y: Second number

    Returns:
        Sum of x and y
    """
    return x + y


def process_file(filepath: str) -> Optional[str]:
    """Process a file and return contents.

    Args:
        filepath: Path to file

    Returns:
        File contents or None if error
    """
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except FileNotFoundError:
        return None


if __name__ == "__main__":
    # Sample usage
    obj = SampleClass("test", 42)
    obj.add_item("key1", "value1")
    obj.add_item("key2", "value2")

    result = sample_function(10, 20)
    print(f"Result: {result}")

    processed = obj.process_data()
    print(f"Processed: {processed}")
