#!/usr/bin/env python3
"""
HAR File Performance Analyzer
Analyzes HAR (HTTP Archive) files to identify essential vs non-essential network calls
for homepage account summary rendering performance analysis.

Usage:
    python3 analyze_har_performance.py <har_file> [--output <output_file>] [--compare <har_file2>]
    python3 analyze_har_performance.py epoxy.har --compare nxg.har --output comparison.json

Author: JARVIS Framework
Date: 2026-01-09
"""

import json
import sys
import argparse
from typing import Dict, List, Any
from datetime import datetime
from pathlib import Path
import re


class HARAnalyzer:
    """Analyzes HAR files for performance troubleshooting"""

    # Essential patterns - requests required for account summary
    ESSENTIAL_PATTERNS = [
        r'/api/account',
        r'/api/balance',
        r'/api/summary',
        r'/api/auth',
        r'/api/user',
        r'/api/mx',  # If MX is included in account summary
        r'account.*summary',
        r'critical\.css',
        r'account.*\.js',
    ]

    # Non-essential patterns - can be deferred/lazy-loaded
    NON_ESSENTIAL_PATTERNS = [
        r'promosuite',
        r'promo',
        r'seo',
        r'analytics',
        r'google-analytics',
        r'gtm',
        r'tag-manager',
        r'facebook',
        r'twitter',
        r'linkedin',
        r'social',
        r'advertising',
        r'ad\.',
        r'ads\.',
        r'tracking',
        r'pixel',
        r'beacon',
        r'lazy',
        r'deferred',
    ]

    def __init__(self, har_file: str):
        """Initialize analyzer with HAR file"""
        self.har_file = har_file
        self.har_data = self._load_har()
        self.entries = self.har_data.get('log', {}).get('entries', [])

    def _load_har(self) -> Dict:
        """Load HAR file"""
        try:
            with open(self.har_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: HAR file not found: {self.har_file}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid HAR file format: {e}")
            sys.exit(1)

    def classify_request(self, entry: Dict) -> str:
        """Classify request as essential, non-essential, or unknown"""
        url = entry.get('request', {}).get('url', '').lower()
        mime_type = entry.get('response', {}).get('content', {}).get('mimeType', '').lower()

        # Check essential patterns
        for pattern in self.ESSENTIAL_PATTERNS:
            if re.search(pattern, url, re.IGNORECASE):
                return 'essential'

        # Check non-essential patterns
        for pattern in self.NON_ESSENTIAL_PATTERNS:
            if re.search(pattern, url, re.IGNORECASE):
                return 'non-essential'

        # Classify by MIME type (images, fonts can often be deferred)
        if mime_type.startswith('image/'):
            return 'non-essential'  # Images can be lazy-loaded
        if mime_type.startswith('font/'):
            return 'non-essential'  # Fonts can be deferred

        # JavaScript and CSS - need more analysis
        if mime_type in ['application/javascript', 'text/javascript']:
            # Check if it's critical or can be deferred
            if 'critical' in url or 'main' in url or 'account' in url:
                return 'essential'
            return 'unknown'  # Needs manual review

        if mime_type in ['text/css']:
            if 'critical' in url:
                return 'essential'
            return 'unknown'  # Needs manual review

        return 'unknown'

    def get_timing(self, entry: Dict) -> Dict[str, float]:
        """Extract timing information from entry"""
        timings = entry.get('timings', {})

        # Calculate total time
        total_time = sum([
            timings.get('blocked', 0) or 0,
            timings.get('dns', 0) or 0,
            timings.get('connect', 0) or 0,
            timings.get('send', 0) or 0,
            timings.get('wait', 0) or 0,
            timings.get('receive', 0) or 0,
        ])

        return {
            'blocked': timings.get('blocked', 0) or 0,
            'dns': timings.get('dns', 0) or 0,
            'connect': timings.get('connect', 0) or 0,
            'send': timings.get('send', 0) or 0,
            'wait': timings.get('wait', 0) or 0,  # Time to first byte
            'receive': timings.get('receive', 0) or 0,  # Download time
            'total': total_time,
        }

    def analyze(self) -> Dict[str, Any]:
        """Analyze HAR file and return results"""
        results = {
            'har_file': self.har_file,
            'timestamp': datetime.now().isoformat(),
            'total_requests': len(self.entries),
            'essential_requests': [],
            'non_essential_requests': [],
            'unknown_requests': [],
            'timing_summary': {
                'essential': {'count': 0, 'total_time_ms': 0, 'avg_time_ms': 0},
                'non_essential': {'count': 0, 'total_time_ms': 0, 'avg_time_ms': 0},
                'unknown': {'count': 0, 'total_time_ms': 0, 'avg_time_ms': 0},
                'all': {'count': 0, 'total_time_ms': 0, 'avg_time_ms': 0},
            },
            'page_load_timing': self._get_page_timing(),
        }

        essential_times = []
        non_essential_times = []
        unknown_times = []
        all_times = []

        for entry in self.entries:
            classification = self.classify_request(entry)
            timing = self.get_timing(entry)
            url = entry.get('request', {}).get('url', '')
            method = entry.get('request', {}).get('method', '')
            status = entry.get('response', {}).get('status', 0)
            mime_type = entry.get('response', {}).get('content', {}).get('mimeType', '')
            size = entry.get('response', {}).get('content', {}).get('size', 0)

            request_info = {
                'url': url,
                'method': method,
                'status': status,
                'mime_type': mime_type,
                'size_bytes': size,
                'classification': classification,
                'timing_ms': timing,
            }

            if classification == 'essential':
                results['essential_requests'].append(request_info)
                essential_times.append(timing['total'])
            elif classification == 'non-essential':
                results['non_essential_requests'].append(request_info)
                non_essential_times.append(timing['total'])
            else:
                results['unknown_requests'].append(request_info)
                unknown_times.append(timing['total'])

            all_times.append(timing['total'])

        # Calculate statistics
        def calc_stats(times: List[float]) -> Dict:
            if not times:
                return {'count': 0, 'total_time_ms': 0, 'avg_time_ms': 0, 'min_ms': 0, 'max_ms': 0}
            return {
                'count': len(times),
                'total_time_ms': sum(times),
                'avg_time_ms': sum(times) / len(times),
                'min_ms': min(times),
                'max_ms': max(times),
            }

        results['timing_summary']['essential'] = calc_stats(essential_times)
        results['timing_summary']['non_essential'] = calc_stats(non_essential_times)
        results['timing_summary']['unknown'] = calc_stats(unknown_times)
        results['timing_summary']['all'] = calc_stats(all_times)

        return results

    def _get_page_timing(self) -> Dict[str, Any]:
        """Extract page-level timing from HAR"""
        # HAR format stores page timing in log.pages
        pages = self.har_data.get('log', {}).get('pages', [])
        if not pages:
            return {}

        page = pages[0]  # Usually first page
        page_timing = page.get('pageTimings', {})

        return {
            'onContentLoad': page_timing.get('onContentLoad', -1),
            'onLoad': page_timing.get('onLoad', -1),
            'startedDateTime': page.get('startedDateTime', ''),
        }

    def print_summary(self, results: Dict):
        """Print analysis summary"""
        print(f"\n{'='*80}")
        print(f"HAR Performance Analysis: {self.har_file}")
        print(f"{'='*80}\n")

        print(f"Total Requests: {results['total_requests']}")
        print("\nClassification:")
        print(f"  Essential:     {len(results['essential_requests']):4d} requests")
        print(f"  Non-Essential: {len(results['non_essential_requests']):4d} requests")
        print(f"  Unknown:       {len(results['unknown_requests']):4d} requests (needs review)")

        print("\nTiming Summary (milliseconds):")
        print("\n  Essential Requests:")
        ess = results['timing_summary']['essential']
        print(f"    Count:      {ess['count']}")
        print(f"    Total:      {ess['total_time_ms']:.2f} ms")
        print(f"    Average:    {ess['avg_time_ms']:.2f} ms")
        if ess['count'] > 0:
            print(f"    Min:        {ess['min_ms']:.2f} ms")
            print(f"    Max:        {ess['max_ms']:.2f} ms")

        print("\n  Non-Essential Requests:")
        non_ess = results['timing_summary']['non_essential']
        print(f"    Count:      {non_ess['count']}")
        print(f"    Total:      {non_ess['total_time_ms']:.2f} ms")
        print(f"    Average:    {non_ess['avg_time_ms']:.2f} ms")
        if non_ess['count'] > 0:
            print(f"    Min:        {non_ess['min_ms']:.2f} ms")
            print(f"    Max:        {non_ess['max_ms']:.2f} ms")

        print("\n  All Requests:")
        all_req = results['timing_summary']['all']
        print(f"    Count:      {all_req['count']}")
        print(f"    Total:      {all_req['total_time_ms']:.2f} ms")
        print(f"    Average:    {all_req['avg_time_ms']:.2f} ms")

        overhead = non_ess['total_time_ms']
        essential_time = ess['total_time_ms']
        if essential_time > 0:
            overhead_pct = (overhead / (essential_time + overhead)) * 100
            print("\n  Overhead Analysis:")
            print(f"    Essential Time:    {essential_time:.2f} ms")
            print(f"    Non-Essential:     {overhead:.2f} ms ({overhead_pct:.1f}% of total)")
            print(f"    Potential Savings: {overhead:.2f} ms (if deferred)")

        if results['page_load_timing']:
            print("\n  Page Load Timing:")
            pt = results['page_load_timing']
            if pt.get('onLoad', -1) > 0:
                print(f"    onLoad:            {pt['onLoad']:.2f} ms")
            if pt.get('onContentLoad', -1) > 0:
                print(f"    onContentLoad:    {pt['onContentLoad']:.2f} ms")

        print(f"\n{'='*80}\n")

    def print_top_requests(self, results: Dict, limit: int = 10):
        """Print top N slowest requests by classification"""
        print(f"\nTop {limit} Slowest Essential Requests:")
        print(f"{'-'*80}")
        essential = sorted(
            results['essential_requests'],
            key=lambda x: x['timing_ms']['total'],
            reverse=True
        )[:limit]

        for i, req in enumerate(essential, 1):
            print(f"{i:2d}. {req['timing_ms']['total']:7.2f} ms - {req['url'][:70]}")

        print(f"\nTop {limit} Slowest Non-Essential Requests:")
        print(f"{'-'*80}")
        non_essential = sorted(
            results['non_essential_requests'],
            key=lambda x: x['timing_ms']['total'],
            reverse=True
        )[:limit]

        for i, req in enumerate(non_essential, 1):
            print(f"{i:2d}. {req['timing_ms']['total']:7.2f} ms - {req['url'][:70]}")


def compare_har_files(har1_results: Dict, har2_results: Dict, name1: str = "File 1", name2: str = "File 2"):
    """Compare two HAR analysis results"""
    print(f"\n{'='*80}")
    print(f"Comparison: {name1} vs {name2}")
    print(f"{'='*80}\n")

    def compare_timing(label: str, timing1: Dict, timing2: Dict):
        print(f"\n{label}:")
        print(f"  {name1:20s} {name2:20s} Difference")
        print(f"  {'-'*20} {'-'*20} {'-'*20}")

        total1 = timing1.get('total_time_ms', 0)
        total2 = timing2.get('total_time_ms', 0)
        diff = total2 - total1
        diff_pct = (diff / total1 * 100) if total1 > 0 else 0

        print(f"  {total1:>18.2f} ms {total2:>18.2f} ms {diff:>+18.2f} ms ({diff_pct:>+6.1f}%)")

        count1 = timing1.get('count', 0)
        count2 = timing2.get('count', 0)
        print(f"  Count: {count1:>12d}      {count2:>12d}      {count2 - count1:>+12d}")

        avg1 = timing1.get('avg_time_ms', 0)
        avg2 = timing2.get('avg_time_ms', 0)
        avg_diff = avg2 - avg1
        avg_diff_pct = (avg_diff / avg1 * 100) if avg1 > 0 else 0
        print(f"  Avg:   {avg1:>12.2f} ms {avg2:>12.2f} ms {avg_diff:>+12.2f} ms ({avg_diff_pct:>+6.1f}%)")

    compare_timing("Essential Requests",
                   har1_results['timing_summary']['essential'],
                   har2_results['timing_summary']['essential'])

    compare_timing("Non-Essential Requests",
                   har1_results['timing_summary']['non_essential'],
                   har2_results['timing_summary']['non_essential'])

    compare_timing("All Requests",
                   har1_results['timing_summary']['all'],
                   har2_results['timing_summary']['all'])


def main():
    parser = argparse.ArgumentParser(
        description='Analyze HAR files for performance troubleshooting',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze single HAR file
  python3 analyze_har_performance.py homepage.har

  # Analyze and save to JSON
  python3 analyze_har_performance.py homepage.har --output results.json

  # Compare two HAR files (e.g., Epoxy vs NXG)
  python3 analyze_har_performance.py epoxy.har --compare nxg.har
        """
    )

    parser.add_argument('har_file', help='Path to HAR file to analyze')
    parser.add_argument('--compare', help='Path to second HAR file for comparison')
    parser.add_argument('--output', help='Output JSON file path')
    parser.add_argument('--top', type=int, default=10, help='Number of top requests to show (default: 10)')

    args = parser.parse_args()

    # Analyze first HAR file
    analyzer1 = HARAnalyzer(args.har_file)
    results1 = analyzer1.analyze()
    analyzer1.print_summary(results1)
    analyzer1.print_top_requests(results1, limit=args.top)

    # Save results if output specified
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results1, f, indent=2)
        print(f"\nResults saved to: {args.output}")

    # Compare if second file provided
    if args.compare:
        analyzer2 = HARAnalyzer(args.compare)
        results2 = analyzer2.analyze()
        compare_har_files(results1, results2,
                         name1=Path(args.har_file).stem,
                         name2=Path(args.compare).stem)

        # Save comparison if output specified
        if args.output:
            comparison = {
                'file1': results1,
                'file2': results2,
                'comparison': {
                    'essential_diff_ms': (
                        results2['timing_summary']['essential']['total_time_ms'] -
                        results1['timing_summary']['essential']['total_time_ms']
                    ),
                    'non_essential_diff_ms': (
                        results2['timing_summary']['non_essential']['total_time_ms'] -
                        results1['timing_summary']['non_essential']['total_time_ms']
                    ),
                }
            }
            with open(args.output, 'w') as f:
                json.dump(comparison, f, indent=2)
            print(f"\nComparison saved to: {args.output}")


if __name__ == '__main__':
    main()
