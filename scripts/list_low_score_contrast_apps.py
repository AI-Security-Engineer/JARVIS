#!/usr/bin/env python3
"""
List Contrast Security Applications with Low Scores (D or F)

This script queries the Contrast Security API to retrieve all applications
and filters for those with security scores of D or F.

Usage:
    python3 scripts/list_low_score_contrast_apps.py

Created: 2026-01-15
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC
"""

import argparse
import base64
import json
import requests
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.contrast_credentials import get_contrast_credentials

# Contrast API Configuration (single source: jarvis-credentials/credentials.env)
_creds = get_contrast_credentials()
if not _creds:
    print("Error: Contrast credentials not found. Set CONTRAST_HOST_NAME, CONTRAST_USERNAME, CONTRAST_API_KEY, CONTRAST_SERVICE_KEY, CONTRAST_ORG_ID in jarvis-credentials/credentials.env", file=sys.stderr)
    sys.exit(1)
CONTRAST_HOST = _creds["host_name"]
CONTRAST_ORG_ID = _creds["org_id"]
CONTRAST_API_KEY = _creds["api_key"]
CONTRAST_USERNAME = _creds["username"]
CONTRAST_SERVICE_KEY = _creds["service_key"]
BASE_URL = f"{_creds['api_url']}/api/ng/{CONTRAST_ORG_ID}"


def get_auth_header() -> str:
    """Generate Basic Auth header for Contrast API"""
    credentials = f"{CONTRAST_USERNAME}:{CONTRAST_SERVICE_KEY}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"


def get_headers() -> Dict[str, str]:
    """Get headers for Contrast API requests"""
    return {
        "API-Key": CONTRAST_API_KEY,
        "Authorization": get_auth_header(),
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


def list_all_applications(expand: bool = True) -> Optional[List[Dict[str, Any]]]:
    """List all applications from Contrast Security

    Args:
        expand: If True, use expand parameter to get additional fields

    Returns:
        List of application dictionaries, or None if error
    """
    url = f"{BASE_URL}/applications"
    if expand:
        url += "?expand=summary"

    try:
        response = requests.get(url, headers=get_headers(), timeout=30)

        if response.status_code == 200:
            data = response.json()
            # The API may return applications in different formats
            if isinstance(data, dict) and "applications" in data:
                return data["applications"]
            elif isinstance(data, list):
                return data
            else:
                print(f"⚠️  Unexpected response format: {type(data)}")
                print(f"   Top-level keys: {list(data.keys()) if isinstance(data, dict) else 'N/A'}")
                return []
        elif response.status_code == 401:
            print("❌ Authentication failed. Check API credentials.")
            return None
        elif response.status_code == 403:
            print("❌ Access forbidden. Check permissions.")
            return None
        else:
            print(f"❌ API returned status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"❌ Error querying Contrast API: {e}")
        return None


def get_application_security_score(app_id: str) -> Optional[Dict[str, Any]]:
    """Get security score for a specific application

    Args:
        app_id: Application ID

    Returns:
        Dictionary with score information, or None if error
    """
    url = f"{BASE_URL}/applications/{app_id}/scores/security"

    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except requests.exceptions.RequestException:
        return None


def get_application_score(app: Dict[str, Any], score_data: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """Extract security score/grade from application data or score_data

    Args:
        app: Application dictionary
        score_data: Optional pre-fetched score data from /scores/security endpoint

    Returns:
        Letter grade (A-F) or None if not found
    """
    # First, check if we have score_data from the security scores endpoint
    if score_data:
        # Check score.letter_grade (primary field)
        if "score" in score_data and isinstance(score_data["score"], dict):
            score_obj = score_data["score"]
            if "letter_grade" in score_obj:
                grade = score_obj["letter_grade"]
                if isinstance(grade, str) and grade.upper() in ["A", "B", "C", "D", "F"]:
                    return grade.upper()
            # Also check numeric grade and convert
            if "grade" in score_obj:
                numeric_grade = score_obj["grade"]
                if isinstance(numeric_grade, (int, float)):
                    return _numeric_to_grade(numeric_grade)

        # Check for grade field at top level
        if "grade" in score_data:
            grade = score_data["grade"]
            if isinstance(grade, str) and grade.upper() in ["A", "B", "C", "D", "F"]:
                return grade.upper()

        # Check for score field (numeric) at top level
        if "score" in score_data and isinstance(score_data["score"], (int, float)):
            score = score_data["score"]
            return _numeric_to_grade(score)

        # Check for securityGrade
        if "securityGrade" in score_data:
            grade = score_data["securityGrade"]
            if isinstance(grade, str) and grade.upper() in ["A", "B", "C", "D", "F"]:
                return grade.upper()

    # Check summary object if expanded
    if "summary" in app and isinstance(app["summary"], dict):
        summary = app["summary"]
        if "score" in summary:
            score = summary["score"]
            if isinstance(score, (int, float)):
                return _numeric_to_grade(score)
        if "grade" in summary:
            grade = summary["grade"]
            if isinstance(grade, str) and grade.upper() in ["A", "B", "C", "D", "F"]:
                return grade.upper()

    # Check vulnerabilitySummary
    if "vulnerabilitySummary" in app:
        vuln_summary = app["vulnerabilitySummary"]
        if isinstance(vuln_summary, dict) and "score" in vuln_summary:
            score = vuln_summary["score"]
            if isinstance(score, (int, float)):
                return _numeric_to_grade(score)

    # Try different possible field names at top level
    score_fields = [
        "grade",
        "security_grade",
        "application_grade",
        "score_grade",
        "securityGrade",
        "gradeScore"
    ]

    for field in score_fields:
        if field in app:
            value = app[field]
            if isinstance(value, str) and value.upper() in ["A", "B", "C", "D", "F"]:
                return value.upper()

    # If we have a numeric score, convert to letter grade
    numeric_fields = ["score", "security_score", "application_score", "overall_score"]
    for field in numeric_fields:
        if field in app:
            score = app[field]
            if isinstance(score, (int, float)):
                return _numeric_to_grade(score)

    return None


def _numeric_to_grade(score: float) -> str:
    """Convert numeric score to letter grade
    Typical ranges: A (90-100), B (80-89), C (70-79), D (60-69), F (<60)
    """
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


def filter_low_score_apps(apps: List[Dict[str, Any]], min_grade: str = "D", fetch_scores: bool = True) -> List[Dict[str, Any]]:
    """Filter applications with low scores (D or F)

    Args:
        apps: List of application dictionaries
        min_grade: Minimum grade to include (default: "D" means D and F)
        fetch_scores: If True, fetch scores from API for each app

    Returns:
        Filtered list of applications with low scores
    """
    low_score_apps = []

    total = len(apps)
    for i, app in enumerate(apps, 1):
        app_id = app.get("app_id") or app.get("id")
        if not app_id:
            continue

        # Try to get score from API if requested
        score_data = None
        if fetch_scores:
            if i % 10 == 0:
                print(f"   Fetching scores: {i}/{total}...", end="\r")
            score_data = get_application_security_score(app_id)

        grade = get_application_score(app, score_data)
        if grade:
            # Include D and F grades
            if grade in ["D", "F"]:
                app["_grade"] = grade  # Store grade for display
                app["_score_data"] = score_data  # Store score data
                low_score_apps.append(app)
        else:
            # If no grade found, check if we should include it anyway
            # Some apps might not have scores yet
            pass

    if fetch_scores:
        print()  # New line after progress

    return low_score_apps


def format_application_info(app: Dict[str, Any]) -> str:
    """Format application information for display"""
    name = app.get("name", "Unknown")
    app_id = app.get("id", app.get("app_id", "Unknown"))
    grade = app.get("_grade", "N/A")

    # Get additional info if available
    tags = app.get("tags", [])
    technologies = app.get("technologies", [])

    info = f"  • {name} (ID: {app_id[:8]}...)\n"
    info += f"    Grade: {grade}\n"

    if tags:
        info += f"    Tags: {', '.join(tags[:3])}\n"
    if technologies:
        tech_str = ', '.join([t.get("name", str(t)) for t in technologies[:3]])
        info += f"    Technologies: {tech_str}\n"

    return info


def main():
    parser = argparse.ArgumentParser(
        description="List Contrast Security applications with low scores (D or F)"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file path (JSON format). If not specified, prints to stdout."
    )
    parser.add_argument(
        "--include-all",
        action="store_true",
        help="Include all applications with their scores (not just D/F)"
    )
    args = parser.parse_args()

    print("=" * 70)
    print("CONTRAST SECURITY - LOW SCORE APPLICATIONS")
    print("=" * 70)
    print(f"Host: {CONTRAST_HOST}")
    print(f"Organization: {CONTRAST_ORG_ID[:8]}...")
    print()

    # Query all applications
    print("🔄 Querying Contrast API for applications...")
    all_apps = list_all_applications()

    if all_apps is None:
        print("❌ Failed to retrieve applications")
        sys.exit(1)

    print(f"✅ Retrieved {len(all_apps)} applications")
    print()

    # Filter for low scores (fetch scores from API)
    print("🔄 Fetching security scores for all applications...")
    print()

    if args.include_all:
        # Show all apps with their scores
        print("=" * 70)
        print("ALL APPLICATIONS WITH SCORES")
        print("=" * 70)

        apps_with_scores = []
        apps_without_scores = []

        for i, app in enumerate(all_apps, 1):
            app_id = app.get("app_id") or app.get("id")
            if app_id:
                if i % 10 == 0:
                    print(f"   Fetching scores: {i}/{len(all_apps)}...", end="\r")
                score_data = get_application_security_score(app_id)
                grade = get_application_score(app, score_data)
            else:
                grade = get_application_score(app)

            if grade:
                app["_grade"] = grade
                apps_with_scores.append(app)
            else:
                apps_without_scores.append(app)

        print()  # New line after progress

        # Sort by grade (F first, then D, then others)
        grade_order = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}
        apps_with_scores.sort(key=lambda x: grade_order.get(x.get("_grade", "Z"), 99))

        print(f"\nApplications with scores: {len(apps_with_scores)}")
        for app in apps_with_scores:
            print(format_application_info(app))

        if apps_without_scores:
            print(f"\nApplications without scores: {len(apps_without_scores)}")
            for app in apps_without_scores[:10]:  # Show first 10
                print(f"  • {app.get('name', 'Unknown')} (ID: {app.get('id', 'Unknown')[:8]}...)")
            if len(apps_without_scores) > 10:
                print(f"  ... and {len(apps_without_scores) - 10} more")

        results = {
            "timestamp": datetime.now().isoformat(),
            "total_applications": len(all_apps),
            "applications_with_scores": len(apps_with_scores),
            "applications_without_scores": len(apps_without_scores),
            "all_applications": apps_with_scores + apps_without_scores
        }
    else:
        # Filter for D and F only (with score fetching)
        low_score_apps = filter_low_score_apps(all_apps, fetch_scores=True)

        print("=" * 70)
        print(f"APPLICATIONS WITH LOW SCORES (D or F): {len(low_score_apps)}")
        print("=" * 70)
        print()

        if low_score_apps:
            # Sort by grade (F first, then D)
            low_score_apps.sort(key=lambda x: {"F": 0, "D": 1}.get(x.get("_grade", "Z"), 99))

            # Group by grade
            f_apps = [app for app in low_score_apps if app.get("_grade") == "F"]
            d_apps = [app for app in low_score_apps if app.get("_grade") == "D"]

            if f_apps:
                print(f"F Grade Applications ({len(f_apps)}):")
                print("-" * 70)
                for app in f_apps:
                    print(format_application_info(app))
                print()

            if d_apps:
                print(f"D Grade Applications ({len(d_apps)}):")
                print("-" * 70)
                for app in d_apps:
                    print(format_application_info(app))
                print()
        else:
            print("✅ No applications found with D or F scores!")
            print("   All applications have scores of C or better.")
            print()

        results = {
            "timestamp": datetime.now().isoformat(),
            "total_applications": len(all_apps),
            "low_score_count": len(low_score_apps),
            "f_grade_count": len([a for a in low_score_apps if a.get("_grade") == "F"]),
            "d_grade_count": len([a for a in low_score_apps if a.get("_grade") == "D"]),
            "low_score_applications": low_score_apps
        }

    # Save to file if requested
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"✅ Results saved to: {output_path}")
    else:
        # Print summary
        print("=" * 70)
        print("SUMMARY")
        print("=" * 70)
        if args.include_all:
            print(f"Total Applications: {len(all_apps)}")
            print(f"With Scores: {len([a for a in all_apps if get_application_score(a)])}")
            print(f"Without Scores: {len([a for a in all_apps if not get_application_score(a)])}")
        else:
            print(f"Total Applications: {len(all_apps)}")
            print(f"Low Score (D/F): {len(low_score_apps)}")
            print(f"  - F Grade: {len([a for a in low_score_apps if a.get('_grade') == 'F'])}")
            print(f"  - D Grade: {len([a for a in low_score_apps if a.get('_grade') == 'D'])}")
        print()

    print("=" * 70)


if __name__ == "__main__":
    main()
