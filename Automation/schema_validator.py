#!/usr/bin/env python3
"""
JARVIS Schema Validation Utility
Implements the Engineering Framework's file communication standards.
"""

import json
import os
import jsonschema
from jsonschema import validate

class SchemaValidator:
    def __init__(self, schema_dir=None):
        if schema_dir:
            self.schema_dir = schema_dir
        else:
            # Default to Shared-Outputs/coordination/schemas
            self.schema_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "Shared-Outputs", "coordination", "schemas"
            )

    def load_schema(self, schema_name):
        """Load a schema by name from the schema directory."""
        if not schema_name.endswith('.json'):
            schema_name += '.json'

        path = os.path.join(self.schema_dir, schema_name)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Schema not found: {path}")

        with open(path, 'r') as f:
            return json.load(f)

    def validate_data(self, data, schema_name):
        """
        Validate data against a named schema.
        Returns (True, None) or (False, error_message).
        """
        try:
            schema = self.load_schema(schema_name)
            validate(instance=data, schema=schema)

            # Check for schema_version if it exists in data
            if 'schema_version' in data:
                 # In a real implementation, we would compare with schema['version']
                 pass

            return True, None
        except jsonschema.exceptions.ValidationError as e:
            return False, f"Validation Error: {e.message}"
        except Exception as e:
            return False, f"System Error: {str(e)}"

if __name__ == "__main__":
    # Test stub
    print("Schema Validator initialized.")
