#!/usr/bin/env python3
"""
JARVIS Time Awareness Utility
Provides current date/time in various formats for JARVIS operations
"""

from datetime import datetime
import json
import sys

def get_current_time():
    """Get current date and time in various formats"""
    now = datetime.now()

    return {
        "iso_date": now.strftime("%Y-%m-%d"),
        "iso_datetime": now.isoformat(),
        "readable_date": now.strftime("%B %d, %Y"),
        "readable_datetime": now.strftime("%B %d, %Y %H:%M:%S"),
        "year": now.year,
        "month": now.month,
        "day": now.day,
        "timestamp": now.timestamp(),
        "timezone": str(now.astimezone().tzinfo)
    }

def main():
    """CLI interface for getting current time"""
    if len(sys.argv) > 1:
        format_type = sys.argv[1]
        time_info = get_current_time()

        if format_type == "date":
            print(time_info["iso_date"])
        elif format_type == "datetime":
            print(time_info["iso_datetime"])
        elif format_type == "readable":
            print(time_info["readable_datetime"])
        elif format_type == "json":
            print(json.dumps(time_info, indent=2))
        else:
            print(f"Unknown format: {format_type}")
            print("Available formats: date, datetime, readable, json")
    else:
        # Default: return JSON
        print(json.dumps(get_current_time(), indent=2))

if __name__ == "__main__":
    main()
