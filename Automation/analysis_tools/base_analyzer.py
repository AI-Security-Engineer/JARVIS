#!/usr/bin/env python3
"""
Base Analyzer
Generic framework for data analysis
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime

class BaseAnalyzer(ABC):
    """
    Base class for all analyzers.
    Provides common functionality for data analysis.
    """

    def __init__(self, analysis_name: str, metadata: Optional[Dict] = None):
        """
        Initialize analyzer

        Args:
            analysis_name: Name of the analysis
            metadata: Additional metadata
        """
        self.analysis_name = analysis_name
        self.metadata = metadata or {}
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    @abstractmethod
    def analyze(self, data: Any) -> Dict[str, Any]:
        """
        Perform analysis on data

        Args:
            data: Data to analyze (format depends on analyzer type)

        Returns:
            Analysis results dictionary
        """
        pass

    def get_metadata(self) -> Dict[str, Any]:
        """Get analysis metadata"""
        return {
            'analysis_name': self.analysis_name,
            'generated': datetime.now().isoformat(),
            'timestamp': self.timestamp,
            **self.metadata
        }
