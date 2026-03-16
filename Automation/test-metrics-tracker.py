#!/usr/bin/env python3
"""
Test Metrics Tracker

Tracks test metrics over time including:
- Pass/fail/skip tracking
- Execution time trends
- Test category performance
- Phase performance
- Tool availability metrics
"""

import json
import sqlite3
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict

# Add jarvis-common parent to path for package imports
jarvis_root = Path(__file__).parent.parent
sys.path.insert(0, str(jarvis_root))

# Simple fallback classes if imports fail
class JarvisLogger:
    def __init__(self, context_name):
        self.context_name = context_name
    def info(self, action, message, context=None):
        print(f"[INFO] {action}: {message}")
    def error(self, action, message, context=None):
        print(f"[ERROR] {action}: {message}")
    def warning(self, action, message, context=None):
        print(f"[WARNING] {action}: {message}")

class ErrorHandler:
    def __init__(self, logger=None):
        self.logger = logger
    def handle_error(self, error, action, context=None):
        if self.logger:
            self.logger.error(action, str(error), context)


class TestMetricsTracker:
    """Tracks test metrics over time."""

    def __init__(self, db_path: Optional[str] = None):
        self.logger = JarvisLogger(context_name="TestMetricsTracker")
        self.error_handler = ErrorHandler(logger=self.logger)

        if db_path:
            self.db_path = Path(db_path)
        else:
            self.db_path = Path("test-reports/test-metrics.db")

        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()

    def _init_database(self):
        """Initialize metrics database."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            # Test execution table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS test_executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id TEXT NOT NULL,
                    test_name TEXT,
                    category TEXT,
                    phase TEXT,
                    status TEXT,
                    execution_time REAL,
                    timestamp TEXT,
                    metadata TEXT
                )
            """)

            # Test metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS test_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    total_tests INTEGER,
                    passed INTEGER,
                    failed INTEGER,
                    skipped INTEGER,
                    pass_rate REAL,
                    avg_execution_time REAL,
                    category_metrics TEXT,
                    phase_metrics TEXT,
                    timestamp TEXT
                )
            """)

            # Tool availability table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tool_availability (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tool_name TEXT NOT NULL,
                    available BOOLEAN,
                    timestamp TEXT,
                    error_message TEXT
                )
            """)

            conn.commit()
            conn.close()

            self.logger.info("_init_database", "Database initialized", {"db_path": str(self.db_path)})

        except Exception as e:
            self.error_handler.handle_error(e, "_init_database", {})

    def record_test_execution(
        self,
        test_id: str,
        test_name: str,
        status: str,
        execution_time: float,
        category: Optional[str] = None,
        phase: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Record a test execution."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO test_executions
                (test_id, test_name, category, phase, status, execution_time, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                test_id,
                test_name,
                category,
                phase,
                status,
                execution_time,
                datetime.now().isoformat(),
                json.dumps(metadata or {})
            ))

            conn.commit()
            conn.close()

            self.logger.info(
                "record_test_execution",
                f"Test execution recorded: {test_id}",
                {"status": status, "execution_time": execution_time}
            )

        except Exception as e:
            self.error_handler.handle_error(e, "record_test_execution", {})

    def calculate_daily_metrics(self, date: Optional[str] = None) -> Dict[str, Any]:
        """Calculate daily metrics for a specific date."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            # Get all tests for the date
            cursor.execute("""
                SELECT status, execution_time, category, phase
                FROM test_executions
                WHERE DATE(timestamp) = ?
            """, (date,))

            results = cursor.fetchall()

            if not results:
                return {
                    "date": date,
                    "total_tests": 0,
                    "passed": 0,
                    "failed": 0,
                    "skipped": 0,
                    "pass_rate": 0,
                    "avg_execution_time": 0
                }

            # Calculate metrics
            total = len(results)
            passed = sum(1 for r in results if r[0] == "passed" or r[0] == "partial")
            failed = sum(1 for r in results if r[0] == "failed")
            skipped = sum(1 for r in results if r[0] == "skipped")

            execution_times = [r[1] for r in results if r[1] is not None]
            avg_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0

            # Category metrics
            category_metrics = defaultdict(lambda: {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "partial": 0})
            for status, _, category, _ in results:
                if category:
                    category_metrics[category]["total"] += 1
                    # Normalize status
                    normalized_status = "passed" if status in ["passed", "partial"] else status
                    if normalized_status in category_metrics[category]:
                        category_metrics[category][normalized_status] += 1

            # Phase metrics
            phase_metrics = defaultdict(lambda: {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "partial": 0})
            for status, _, _, phase in results:
                if phase:
                    phase_metrics[phase]["total"] += 1
                    # Normalize status
                    normalized_status = "passed" if status in ["passed", "partial"] else status
                    if normalized_status in phase_metrics[phase]:
                        phase_metrics[phase][normalized_status] += 1

            metrics = {
                "date": date,
                "total_tests": total,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "pass_rate": round((passed / total * 100) if total > 0 else 0, 2),
                "avg_execution_time": round(avg_execution_time, 2),
                "category_metrics": dict(category_metrics),
                "phase_metrics": dict(phase_metrics)
            }

            # Store metrics
            cursor.execute("""
                INSERT OR REPLACE INTO test_metrics
                (date, total_tests, passed, failed, skipped, pass_rate, avg_execution_time,
                 category_metrics, phase_metrics, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                date,
                total,
                passed,
                failed,
                skipped,
                metrics["pass_rate"],
                avg_execution_time,
                json.dumps(metrics["category_metrics"]),
                json.dumps(metrics["phase_metrics"]),
                datetime.now().isoformat()
            ))

            conn.commit()
            conn.close()

            self.logger.info(
                "calculate_daily_metrics",
                f"Daily metrics calculated: {date}",
                {"pass_rate": metrics["pass_rate"]}
            )

            return metrics

        except Exception as e:
            self.error_handler.handle_error(e, "calculate_daily_metrics", {})
            return {}

    def get_trends(self, days: int = 30) -> Dict[str, Any]:
        """Get test trends over specified days."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT date, total_tests, passed, failed, skipped, pass_rate, avg_execution_time
                FROM test_metrics
                WHERE date >= ?
                ORDER BY date ASC
            """, (start_date,))

            results = cursor.fetchall()

            trends = {
                "period_days": days,
                "start_date": start_date,
                "end_date": datetime.now().strftime("%Y-%m-%d"),
                "data_points": [],
                "summary": {
                    "avg_pass_rate": 0,
                    "avg_execution_time": 0,
                    "total_tests": 0,
                    "trend_direction": "stable"
                }
            }

            if results:
                pass_rates = []
                execution_times = []
                total_tests_sum = 0

                for row in results:
                    date, total, passed, failed, skipped, pass_rate, exec_time = row
                    trends["data_points"].append({
                        "date": date,
                        "total_tests": total,
                        "passed": passed,
                        "failed": failed,
                        "skipped": skipped,
                        "pass_rate": pass_rate,
                        "avg_execution_time": exec_time
                    })

                    pass_rates.append(pass_rate)
                    execution_times.append(exec_time)
                    total_tests_sum += total

                # Calculate summary
                trends["summary"]["avg_pass_rate"] = round(sum(pass_rates) / len(pass_rates), 2)
                trends["summary"]["avg_execution_time"] = round(sum(execution_times) / len(execution_times), 2)
                trends["summary"]["total_tests"] = total_tests_sum

                # Determine trend direction
                if len(pass_rates) >= 2:
                    recent_avg = sum(pass_rates[-7:]) / len(pass_rates[-7:])
                    earlier_avg = sum(pass_rates[:7]) / len(pass_rates[:7]) if len(pass_rates) >= 7 else pass_rates[0]

                    if recent_avg > earlier_avg + 2:
                        trends["summary"]["trend_direction"] = "improving"
                    elif recent_avg < earlier_avg - 2:
                        trends["summary"]["trend_direction"] = "declining"
                    else:
                        trends["summary"]["trend_direction"] = "stable"

            conn.close()

            self.logger.info(
                "get_trends",
                f"Trends calculated for {days} days",
                {"data_points": len(trends["data_points"])}
            )

            return trends

        except Exception as e:
            self.error_handler.handle_error(e, "get_trends", {})
            return {}

    def record_tool_availability(self, tool_name: str, available: bool, error_message: Optional[str] = None):
        """Record tool availability."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO tool_availability (tool_name, available, timestamp, error_message)
                VALUES (?, ?, ?, ?)
            """, (tool_name, available, datetime.now().isoformat(), error_message))

            conn.commit()
            conn.close()

            self.logger.info(
                "record_tool_availability",
                f"Tool availability recorded: {tool_name}",
                {"available": available}
            )

        except Exception as e:
            self.error_handler.handle_error(e, "record_tool_availability", {})

    def get_tool_availability_metrics(self, days: int = 30) -> Dict[str, Any]:
        """Get tool availability metrics."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT tool_name, available, COUNT(*) as count
                FROM tool_availability
                WHERE DATE(timestamp) >= ?
                GROUP BY tool_name, available
            """, (start_date,))

            results = cursor.fetchall()

            metrics = {}
            for tool_name, available, count in results:
                if tool_name not in metrics:
                    metrics[tool_name] = {"available": 0, "unavailable": 0, "total": 0}

                if available:
                    metrics[tool_name]["available"] = count
                else:
                    metrics[tool_name]["unavailable"] = count

                metrics[tool_name]["total"] = metrics[tool_name]["available"] + metrics[tool_name]["unavailable"]
                metrics[tool_name]["availability_percent"] = round(
                    (metrics[tool_name]["available"] / metrics[tool_name]["total"] * 100) if metrics[tool_name]["total"] > 0 else 0, 2
                )

            conn.close()

            return metrics

        except Exception as e:
            self.error_handler.handle_error(e, "get_tool_availability_metrics", {})
            return {}


if __name__ == "__main__":
    tracker = TestMetricsTracker()

    # Calculate daily metrics
    metrics = tracker.calculate_daily_metrics()

    # Get trends
    trends = tracker.get_trends(days=30)

    print(f"Daily Metrics: {metrics.get('pass_rate', 0)}% pass rate")
    print(f"Trends: {trends.get('summary', {}).get('trend_direction', 'unknown')}")
