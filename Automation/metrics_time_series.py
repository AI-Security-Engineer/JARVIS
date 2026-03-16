#!/usr/bin/env python3
"""
JARVIS Framework - Time-Series Metrics Storage

Implements append-only time-series storage for DevSecOps metrics with:
- Unlimited historical data retention
- Monthly aggregation (calendar month boundaries)
- Efficient querying by date range
- Trend analysis (improving/stable/degrading)

Storage format: metrics/time-series/YYYY-MM.json

Author: JARVIS Framework
Date: 2026-02-12
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.dora_security_models import (
    TimeSeriesDataPoint,
    MonthlyAggregate,
    TrendDirection
)


class TimeSeriesStorage:
    """
    Time-series storage for DevSecOps metrics.

    Stores metrics in monthly JSON files for efficient access and unlimited retention.
    """

    def __init__(self, metrics_dir: Path):
        """
        Initialize time-series storage.

        Args:
            metrics_dir: Base directory for metrics storage (e.g., project/metrics/)
        """
        self.metrics_dir = Path(metrics_dir)
        self.time_series_dir = self.metrics_dir / "time-series"
        self.time_series_dir.mkdir(parents=True, exist_ok=True)

    def add_data_point(self, data_point: TimeSeriesDataPoint, repo: str):
        """
        Add a data point to time series.

        Args:
            data_point: TimeSeriesDataPoint with metrics
            repo: Repository name (owner/repo)
        """
        # Extract month from timestamp
        try:
            timestamp = datetime.fromisoformat(data_point.timestamp.replace('Z', '+00:00'))
        except ValueError:
            # Fallback to current time
            timestamp = datetime.now()

        month_str = timestamp.strftime("%Y-%m")
        monthly_file = self.time_series_dir / f"{month_str}.json"

        # Load existing monthly data or create new
        if monthly_file.exists():
            with open(monthly_file, 'r') as f:
                monthly_data = json.load(f)
        else:
            monthly_data = {
                "month": month_str,
                "repo": repo,
                "data_points": [],
                "summary": {}
            }

        # Add data point (convert to dict if dataclass)
        if hasattr(data_point, '__dict__'):
            point_dict = {
                "timestamp": data_point.timestamp,
                "dora": data_point.dora,
                "security": data_point.security,
                "compliance": data_point.compliance,
                "metadata": data_point.metadata
            }
        else:
            point_dict = data_point

        monthly_data["data_points"].append(point_dict)

        # Recalculate monthly summary
        monthly_aggregate = MonthlyAggregate(
            month=month_str,
            repo=repo,
            data_points=[TimeSeriesDataPoint(**dp) for dp in monthly_data["data_points"]]
        )
        monthly_aggregate.calculate_summary()
        monthly_data["summary"] = monthly_aggregate.summary

        # Save updated monthly data
        with open(monthly_file, 'w') as f:
            json.dump(monthly_data, f, indent=2)

    def get_month_data(self, year_month: str) -> Optional[Dict[str, Any]]:
        """
        Get data for a specific month.

        Args:
            year_month: Month in YYYY-MM format

        Returns:
            Monthly data dictionary or None if not found
        """
        monthly_file = self.time_series_dir / f"{year_month}.json"

        if not monthly_file.exists():
            return None

        with open(monthly_file, 'r') as f:
            return json.load(f)

    def get_date_range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get data points within a date range.

        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            List of data points within range
        """
        start_dt = datetime.fromisoformat(start_date)
        end_dt = datetime.fromisoformat(end_date)

        data_points = []

        # Iterate through months in range
        current_dt = start_dt.replace(day=1)
        while current_dt <= end_dt:
            month_str = current_dt.strftime("%Y-%m")
            month_data = self.get_month_data(month_str)

            if month_data:
                for dp in month_data.get("data_points", []):
                    dp_timestamp = datetime.fromisoformat(dp["timestamp"].replace('Z', '+00:00'))
                    if start_dt <= dp_timestamp <= end_dt:
                        data_points.append(dp)

            # Move to next month
            if current_dt.month == 12:
                current_dt = current_dt.replace(year=current_dt.year + 1, month=1)
            else:
                current_dt = current_dt.replace(month=current_dt.month + 1)

        return data_points

    def get_all_months(self) -> List[str]:
        """
        Get list of all months with data.

        Returns:
            List of month strings (YYYY-MM) sorted chronologically
        """
        months = []
        for file in self.time_series_dir.glob("*.json"):
            if file.stem != "YYYY-MM":  # Skip template file
                months.append(file.stem)

        return sorted(months)

    def calculate_trend(self, metric_path: str, months: int = 3) -> TrendDirection:
        """
        Calculate trend for a specific metric over recent months.

        Args:
            metric_path: Dot-notation path to metric (e.g., "security.critical")
            months: Number of months to analyze

        Returns:
            Trend direction (improving/stable/degrading)
        """
        all_months = self.get_all_months()
        if len(all_months) < 2:
            return TrendDirection.UNKNOWN

        # Get recent months
        recent_months = all_months[-months:]
        values = []

        for month in recent_months:
            month_data = self.get_month_data(month)
            if month_data:
                # Navigate to metric using path
                value = self._extract_metric_value(month_data.get("summary", {}), metric_path)
                if value is not None:
                    values.append(value)

        if len(values) < 2:
            return TrendDirection.UNKNOWN

        # Calculate trend using linear regression or simple comparison
        first_half = sum(values[:len(values)//2]) / (len(values)//2) if len(values) >= 2 else values[0]
        second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2) if len(values) >= 2 else values[-1]

        # For vulnerability counts, lower is better (improving)
        # For compliance scores, higher is better (improving)
        # Determine based on metric name
        if any(term in metric_path.lower() for term in ["vuln", "critical", "high", "medium", "low", "regression"]):
            # Lower is better
            if second_half < first_half * 0.95:
                return TrendDirection.IMPROVING
            elif second_half > first_half * 1.05:
                return TrendDirection.DEGRADING
        else:
            # Higher is better (compliance, pass rate, etc.)
            if second_half > first_half * 1.05:
                return TrendDirection.IMPROVING
            elif second_half < first_half * 0.95:
                return TrendDirection.DEGRADING

        return TrendDirection.STABLE

    @staticmethod
    def _extract_metric_value(data: Dict, path: str) -> Optional[float]:
        """Extract metric value from nested dict using dot notation."""
        keys = path.split('.')
        current = data

        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None

        return float(current) if isinstance(current, (int, float)) else None

    def export_to_csv(self, output_path: Path, metric_paths: List[str]):
        """
        Export time series data to CSV.

        Args:
            output_path: Path to output CSV file
            metric_paths: List of metric paths to export
        """
        import csv

        all_months = self.get_all_months()

        with open(output_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)

            # Header
            header = ['Month'] + metric_paths
            writer.writerow(header)

            # Data rows
            for month in all_months:
                month_data = self.get_month_data(month)
                if month_data:
                    row = [month]
                    for metric_path in metric_paths:
                        value = self._extract_metric_value(month_data.get("summary", {}), metric_path)
                        row.append(value if value is not None else "")
                    writer.writerow(row)

    def get_statistics(self, metric_path: str, months: Optional[int] = None) -> Dict[str, float]:
        """
        Calculate statistics for a metric over time.

        Args:
            metric_path: Dot-notation path to metric
            months: Number of recent months to analyze (None = all time)

        Returns:
            Dictionary with min, max, avg, median, std_dev
        """
        all_months = self.get_all_months()

        if months:
            all_months = all_months[-months:]

        values = []
        for month in all_months:
            month_data = self.get_month_data(month)
            if month_data:
                value = self._extract_metric_value(month_data.get("summary", {}), metric_path)
                if value is not None:
                    values.append(value)

        if not values:
            return {"min": 0, "max": 0, "avg": 0, "median": 0, "std_dev": 0}

        values.sort()
        n = len(values)

        import math

        avg = sum(values) / n
        median = values[n // 2] if n % 2 == 1 else (values[n // 2 - 1] + values[n // 2]) / 2
        variance = sum((x - avg) ** 2 for x in values) / n
        std_dev = math.sqrt(variance)

        return {
            "min": min(values),
            "max": max(values),
            "avg": round(avg, 2),
            "median": median,
            "std_dev": round(std_dev, 2),
            "count": n
        }


def main():
    """CLI for time-series operations."""
    import argparse

    parser = argparse.ArgumentParser(description="Time-series metrics storage operations")
    parser.add_argument("--metrics-dir", required=True, help="Path to metrics directory")
    parser.add_argument("--action", required=True, choices=["list", "get-month", "stats", "trend", "export"],
                       help="Action to perform")
    parser.add_argument("--month", help="Month in YYYY-MM format (for get-month)")
    parser.add_argument("--metric", help="Metric path (e.g., security.critical)")
    parser.add_argument("--output", help="Output file (for export)")
    parser.add_argument("--months", type=int, help="Number of months to analyze")

    args = parser.parse_args()

    storage = TimeSeriesStorage(Path(args.metrics_dir))

    if args.action == "list":
        months = storage.get_all_months()
        print(f"Found {len(months)} months with data:")
        for month in months:
            print(f"  - {month}")

    elif args.action == "get-month":
        if not args.month:
            print("Error: --month required for get-month action")
            return 1

        data = storage.get_month_data(args.month)
        if data:
            print(json.dumps(data, indent=2))
        else:
            print(f"No data found for {args.month}")

    elif args.action == "stats":
        if not args.metric:
            print("Error: --metric required for stats action")
            return 1

        stats = storage.get_statistics(args.metric, args.months)
        print(f"Statistics for {args.metric}:")
        for key, value in stats.items():
            print(f"  {key}: {value}")

    elif args.action == "trend":
        if not args.metric:
            print("Error: --metric required for trend action")
            return 1

        trend = storage.calculate_trend(args.metric, args.months or 3)
        print(f"Trend for {args.metric}: {trend.value}")

    elif args.action == "export":
        if not args.output or not args.metric:
            print("Error: --output and --metric required for export action")
            return 1

        metrics = [m.strip() for m in args.metric.split(',')]
        storage.export_to_csv(Path(args.output), metrics)
        print(f"Exported to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
