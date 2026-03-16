#!/usr/bin/env python3
"""
Base Report Generator
Generic framework for generating reports from any data source
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime

class BaseReportGenerator(ABC):
    """
    Base class for all report generators.
    Provides common functionality and defines interface for specific generators.
    """

    def __init__(self, report_name: str, report_period: str = "", metadata: Optional[Dict] = None):
        """
        Initialize report generator

        Args:
            report_name: Name of the report (e.g., "November 2025 Security Vulnerability Report")
            report_period: Period covered by report (e.g., "November 2025")
            metadata: Additional metadata (query, data source, etc.)
        """
        self.report_name = report_name
        self.report_period = report_period
        self.metadata = metadata or {}
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    @abstractmethod
    def generate(self, data: List[Dict[str, Any]], output_path: Optional[str] = None) -> str:
        """
        Generate report from data

        Args:
            data: List of data items to include in report
            output_path: Optional output file path

        Returns:
            Path to generated report file
        """
        pass

    def get_output_filename(self, extension: str, prefix: str = "") -> str:
        """Generate standardized output filename"""
        safe_name = self.report_name.replace(" ", "_").replace("/", "_").replace("-", "_")
        if prefix:
            return f"{prefix}_{safe_name}_{self.timestamp}.{extension}"
        return f"{safe_name}_{self.timestamp}.{extension}"

    def get_metadata(self) -> Dict[str, Any]:
        """Get report metadata"""
        return {
            'report_name': self.report_name,
            'report_period': self.report_period,
            'generated': datetime.now().isoformat(),
            'timestamp': self.timestamp,
            **self.metadata
        }
