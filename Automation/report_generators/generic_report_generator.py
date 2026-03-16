#!/usr/bin/env python3
"""
Generic Report Generator
Unified framework for generating reports from any data source in multiple formats
"""

import os
import sys
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class GenericReportGenerator:
    """
    Generic report generator that can handle multiple data sources and output formats
    Consolidates functionality from multiple report generators
    """

    def __init__(self,
                 report_name: str,
                 report_period: str = "",
                 data_source: str = "custom",
                 query: Optional[str] = None,
                 metadata: Optional[Dict] = None):
        """
        Initialize generic report generator

        Args:
            report_name: Name of the report
            report_period: Period covered (e.g., "November 2025")
            data_source: Source of data ("jira", "github", "bigquery", "custom")
            query: Query used to fetch data (JQL, SQL, etc.)
            metadata: Additional metadata
        """
        self.report_name = report_name
        self.report_period = report_period
        self.data_source = data_source
        self.query = query
        self.metadata = metadata or {}
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    def generate(self,
                 data: List[Dict[str, Any]],
                 formats: List[str] = ["excel", "word", "powerpoint", "markdown"],
                 output_directory: Optional[str] = None) -> Dict[str, str]:
        """
        Generate reports in multiple formats

        Args:
            data: Data to include in reports
            formats: List of formats to generate ("excel", "word", "powerpoint", "markdown", "json")
            output_directory: Output directory (defaults to current directory)

        Returns:
            Dictionary mapping format to output file path
        """
        if output_directory:
            os.makedirs(output_directory, exist_ok=True)
            original_dir = os.getcwd()
            os.chdir(output_directory)
        else:
            original_dir = None

        results = {}

        try:
            # Import format-specific generators
            # Use existing generators from Projects/GitHub-MCP-Server/repository-inventory/report_generators
            # These are already well-designed and can be reused

            script_dir = Path(__file__).parent.parent.parent / 'Projects' / 'GitHub-MCP-Server' / 'repository-inventory'
            sys.path.insert(0, str(script_dir))

            if "markdown" in formats:
                try:
                    from report_generators.markdown_generator import generate_markdown_report
                    md_file = generate_markdown_report(data, self.timestamp, self.report_name, self.query or "")
                    results['markdown'] = md_file
                except Exception as e:
                    print(f"⚠️  Markdown generation failed: {e}")

            if "excel" in formats:
                try:
                    from report_generators.excel_generator import generate_excel_report
                    excel_file = generate_excel_report(data, self.timestamp, self.query or "")
                    results['excel'] = excel_file
                except Exception as e:
                    print(f"⚠️  Excel generation failed: {e}")

            if "powerpoint" in formats:
                try:
                    from report_generators.powerpoint_generator import generate_powerpoint_report
                    pptx_file = generate_powerpoint_report(data, self.timestamp, self.query or "")
                    results['powerpoint'] = pptx_file
                except Exception as e:
                    print(f"⚠️  PowerPoint generation failed: {e}")

            if "word" in formats and "markdown" in results:
                # Convert Markdown to Word using MCP tool (via script for now)
                try:
                    md_path = results['markdown']
                    word_file = md_path.replace('.md', '.docx')
                    # Use MCP tool via script call
                    jarvis_root = Path(__file__).parent.parent.parent
                    convert_script = jarvis_root / 'Automation' / 'convert_single_md_to_word.py'
                    if convert_script.exists():
                        import subprocess
                        subprocess.run([sys.executable, str(convert_script), md_path, word_file], check=True)
                        results['word'] = word_file
                except Exception as e:
                    print(f"⚠️  Word conversion failed: {e}")

            if "json" in formats:
                try:
                    json_file = self._generate_json(data)
                    results['json'] = json_file
                except Exception as e:
                    print(f"⚠️  JSON generation failed: {e}")

        finally:
            if original_dir:
                os.chdir(original_dir)

        return results

    def _generate_json(self, data: List[Dict[str, Any]]) -> str:
        """Generate JSON report"""
        import json
        json_data = {
            'report_name': self.report_name,
            'report_period': self.report_period,
            'data_source': self.data_source,
            'query': self.query,
            'generated': datetime.now().isoformat(),
            'count': len(data),
            'metadata': self.metadata,
            'data': data
        }

        filename = f"{self.report_name.replace(' ', '_')}_{self.timestamp}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, default=str)

        return filename
