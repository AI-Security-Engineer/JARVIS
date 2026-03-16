#!/usr/bin/env python3
"""
Test Coverage Dashboard Generator

Generates HTML dashboard for test coverage visualization including:
- Coverage metrics visualization
- Test metrics tracking
- Trend analysis
- Historical data visualization
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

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

# Import local modules
automation_dir = Path(__file__).parent
sys.path.insert(0, str(automation_dir))

# Import using importlib to handle module names with hyphens
import importlib.util

# Import test_coverage_calculator
calc_spec = importlib.util.spec_from_file_location(
    "test_coverage_calculator",
    automation_dir / "test-coverage-calculator.py"
)
calc_module = importlib.util.module_from_spec(calc_spec)
sys.modules["test_coverage_calculator"] = calc_module
calc_spec.loader.exec_module(calc_module)
TestCoverageCalculator = calc_module.TestCoverageCalculator

# Import test_metrics_tracker
tracker_spec = importlib.util.spec_from_file_location(
    "test_metrics_tracker",
    automation_dir / "test-metrics-tracker.py"
)
tracker_module = importlib.util.module_from_spec(tracker_spec)
sys.modules["test_metrics_tracker"] = tracker_module
tracker_spec.loader.exec_module(tracker_module)
TestMetricsTracker = tracker_module.TestMetricsTracker


class TestDashboardGenerator:
    """Generates test coverage dashboard."""

    def __init__(self, output_dir: Optional[str] = None):
        self.logger = JarvisLogger(context_name="TestDashboardGenerator")
        self.error_handler = ErrorHandler(logger=self.logger)

        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = Path("Shared-Outputs/test-dashboard")

        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Try to use enhanced audit test cases if available, otherwise use default
        enhanced_test_cases = Path("Shared-Outputs/assessment/test-cases-enhanced-audit-v2.md")
        if enhanced_test_cases.exists():
            self.coverage_calculator = TestCoverageCalculator(
                test_cases_file=str(enhanced_test_cases)
            )
        else:
            self.coverage_calculator = TestCoverageCalculator()
        self.metrics_tracker = TestMetricsTracker()

    def generate_dashboard(self) -> Path:
        """Generate complete test coverage dashboard."""
        try:
            # Calculate coverage
            coverage = self.coverage_calculator.calculate_coverage()

            # Get trends
            trends = self.metrics_tracker.get_trends(days=30)

            # Get daily metrics
            daily_metrics = self.metrics_tracker.calculate_daily_metrics()

            # Get tool availability
            tool_availability = self.metrics_tracker.get_tool_availability_metrics(days=30)

            # Generate HTML
            html_content = self._generate_html(
                coverage,
                trends,
                daily_metrics,
                tool_availability
            )

            # Save dashboard
            dashboard_path = self.output_dir / "index.html"
            dashboard_path.write_text(html_content)

            # Save data as JSON for API access
            data_path = self.output_dir / "dashboard-data.json"
            data = {
                "coverage": coverage,
                "trends": trends,
                "daily_metrics": daily_metrics,
                "tool_availability": tool_availability,
                "timestamp": datetime.now().isoformat()
            }
            data_path.write_text(json.dumps(data, indent=2))

            self.logger.info(
                "generate_dashboard",
                f"Dashboard generated: {dashboard_path}",
                {"overall_coverage": coverage.get("overall_coverage", 0)}
            )

            return dashboard_path

        except Exception as e:
            self.error_handler.handle_error(e, "generate_dashboard", {})
            raise

    def _generate_html(
        self,
        coverage: Dict[str, Any],
        trends: Dict[str, Any],
        daily_metrics: Dict[str, Any],
        tool_availability: Dict[str, Any]
    ) -> str:
        """Generate HTML dashboard content."""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JARVIS Test Coverage Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            color: #333;
            padding: 20px;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        header p {{
            opacity: 0.9;
            font-size: 1.1em;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .stat-card h3 {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            margin-bottom: 10px;
        }}
        .stat-card .value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-card .label {{
            color: #999;
            font-size: 0.9em;
            margin-top: 5px;
        }}
        .chart-container {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        .chart-container h2 {{
            margin-bottom: 20px;
            color: #333;
        }}
        .coverage-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .coverage-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .coverage-card h3 {{
            margin-bottom: 15px;
            color: #333;
        }}
        .coverage-bar {{
            background: #e0e0e0;
            border-radius: 10px;
            height: 30px;
            margin-bottom: 10px;
            overflow: hidden;
        }}
        .coverage-fill {{
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            transition: width 0.3s ease;
        }}
        .tool-availability {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .tool-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px;
            border-bottom: 1px solid #e0e0e0;
        }}
        .tool-item:last-child {{
            border-bottom: none;
        }}
        .tool-name {{
            font-weight: bold;
        }}
        .tool-status {{
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
        }}
        .status-available {{
            background: #4caf50;
            color: white;
        }}
        .status-unavailable {{
            background: #f44336;
            color: white;
        }}
        footer {{
            text-align: center;
            padding: 20px;
            color: #999;
            margin-top: 30px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>JARVIS Test Coverage Dashboard</h1>
            <p>Comprehensive test coverage and metrics visualization</p>
            <p style="margin-top: 10px; font-size: 0.9em;">Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </header>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>Overall Coverage</h3>
                <div class="value">{coverage.get('overall_coverage', 0)}%</div>
                <div class="label">of {coverage.get('total_test_cases', 0)} test cases</div>
            </div>
            <div class="stat-card">
                <h3>Executed Tests</h3>
                <div class="value">{coverage.get('executed_tests', 0)}</div>
                <div class="label">out of {coverage.get('total_test_cases', 0)} total</div>
            </div>
            <div class="stat-card">
                <h3>Pass Rate</h3>
                <div class="value">{daily_metrics.get('pass_rate', 0)}%</div>
                <div class="label">{daily_metrics.get('passed', 0)} passed, {daily_metrics.get('failed', 0)} failed</div>
            </div>
            <div class="stat-card">
                <h3>Trend Direction</h3>
                <div class="value">{trends.get('summary', {}).get('trend_direction', 'stable').title()}</div>
                <div class="label">Last 30 days</div>
            </div>
        </div>

        <div class="chart-container">
            <h2>Coverage by Category</h2>
            <canvas id="categoryChart" width="400" height="200"></canvas>
        </div>

        <div class="chart-container">
            <h2>Coverage by Phase</h2>
            <canvas id="phaseChart" width="400" height="200"></canvas>
        </div>

        <div class="chart-container">
            <h2>Test Execution Trends</h2>
            <canvas id="trendsChart" width="400" height="200"></canvas>
        </div>

        <div class="coverage-grid">
            <div class="coverage-card">
                <h3>Coverage by Category</h3>
                {self._generate_coverage_bars(coverage.get('coverage_by_category', {}))}
            </div>
            <div class="coverage-card">
                <h3>Coverage by Phase</h3>
                {self._generate_coverage_bars(coverage.get('coverage_by_phase', {}))}
            </div>
        </div>

        <div class="tool-availability">
            <h2>Tool Availability</h2>
            {self._generate_tool_availability(tool_availability)}
        </div>

        <footer>
            <p>JARVIS Framework Test Coverage Dashboard | Generated {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </footer>
    </div>

    <script>
        // Coverage by Category Chart
        const categoryData = {json.dumps(self._prepare_chart_data(coverage.get('coverage_by_category', {})))};
        const categoryCtx = document.getElementById('categoryChart').getContext('2d');
        new Chart(categoryCtx, {{
            type: 'bar',
            data: {{
                labels: categoryData.labels,
                datasets: [{{
                    label: 'Coverage %',
                    data: categoryData.values,
                    backgroundColor: 'rgba(102, 126, 234, 0.8)',
                    borderColor: 'rgba(102, 126, 234, 1)',
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive: true,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 100
                    }}
                }}
            }}
        }});

        // Coverage by Phase Chart
        const phaseData = {json.dumps(self._prepare_chart_data(coverage.get('coverage_by_phase', {})))};
        const phaseCtx = document.getElementById('phaseChart').getContext('2d');
        new Chart(phaseCtx, {{
            type: 'bar',
            data: {{
                labels: phaseData.labels,
                datasets: [{{
                    label: 'Coverage %',
                    data: phaseData.values,
                    backgroundColor: 'rgba(118, 75, 162, 0.8)',
                    borderColor: 'rgba(118, 75, 162, 1)',
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive: true,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 100
                    }}
                }}
            }}
        }});

        // Trends Chart
        const trendsData = {json.dumps(self._prepare_trends_data(trends))};
        const trendsCtx = document.getElementById('trendsChart').getContext('2d');
        new Chart(trendsCtx, {{
            type: 'line',
            data: {{
                labels: trendsData.labels,
                datasets: [{{
                    label: 'Pass Rate %',
                    data: trendsData.passRates,
                    borderColor: 'rgba(102, 126, 234, 1)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4
                }}, {{
                    label: 'Avg Execution Time (s)',
                    data: trendsData.executionTimes,
                    borderColor: 'rgba(118, 75, 162, 1)',
                    backgroundColor: 'rgba(118, 75, 162, 0.1)',
                    tension: 0.4,
                    yAxisID: 'y1'
                }}]
            }},
            options: {{
                responsive: true,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 100
                    }},
                    y1: {{
                        type: 'linear',
                        display: true,
                        position: 'right',
                        beginAtZero: true
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>"""

        return html

    def _generate_coverage_bars(self, coverage_data: Dict[str, Any]) -> str:
        """Generate coverage bar HTML."""
        bars = []
        for category, data in coverage_data.items():
            if isinstance(data, dict):
                coverage_percent = data.get('coverage_percent', 0)
                executed = data.get('executed', 0)
                total = data.get('total', 0)
            else:
                coverage_percent = data
                executed = 0
                total = 0

            bars.append(f"""
                <div>
                    <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                        <span><strong>{category}</strong></span>
                        <span>{coverage_percent}% ({executed}/{total})</span>
                    </div>
                    <div class="coverage-bar">
                        <div class="coverage-fill" style="width: {coverage_percent}%;">
                            {coverage_percent}%
                        </div>
                    </div>
                </div>
            """)

        return '\n'.join(bars)

    def _generate_tool_availability(self, tool_availability: Dict[str, Any]) -> str:
        """Generate tool availability HTML."""
        items = []
        for tool_name, metrics in tool_availability.items():
            if isinstance(metrics, dict):
                availability = metrics.get('availability_percent', 0)
                available = metrics.get('available', 0)
                total = metrics.get('total', 0)
            else:
                availability = metrics
                available = 0
                total = 0

            status_class = "status-available" if availability >= 95 else "status-unavailable"
            items.append(f"""
                <div class="tool-item">
                    <span class="tool-name">{tool_name}</span>
                    <span class="tool-status {status_class}">
                        {availability}% ({available}/{total})
                    </span>
                </div>
            """)

        return '\n'.join(items) if items else "<p>No tool availability data available</p>"

    def _prepare_chart_data(self, coverage_data: Dict[str, Any]) -> Dict[str, List]:
        """Prepare data for chart.js."""
        labels = []
        values = []

        for category, data in coverage_data.items():
            labels.append(category)
            if isinstance(data, dict):
                values.append(data.get('coverage_percent', 0))
            else:
                values.append(data)

        return {"labels": labels, "values": values}

    def _prepare_trends_data(self, trends: Dict[str, Any]) -> Dict[str, List]:
        """Prepare trends data for chart.js."""
        data_points = trends.get('data_points', [])
        labels = [dp.get('date', '') for dp in data_points]
        pass_rates = [dp.get('pass_rate', 0) for dp in data_points]
        execution_times = [dp.get('avg_execution_time', 0) for dp in data_points]

        return {
            "labels": labels,
            "passRates": pass_rates,
            "executionTimes": execution_times
        }


if __name__ == "__main__":
    generator = TestDashboardGenerator()

    # Generate dashboard
    dashboard_path = generator.generate_dashboard()

    print(f"Test Coverage Dashboard Generated: {dashboard_path}")
    print(f"Open in browser: file://{dashboard_path.absolute()}")
