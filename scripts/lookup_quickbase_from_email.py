#!/usr/bin/env python3
"""
Lookup QuickBase entries from Agent A output and analyze risks.
Demonstrates the workflow: detect -> parse -> lookup -> summarize -> identify risks
"""

import json
import os
import re
from typing import Dict, List, Optional

# --- Configuration ---
AGENT_A_OUTPUT = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data/agent_a_output_20251222_201356.json"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"

def clean_quickbase_url(url: str) -> str:
    """Clean QuickBase URL by removing security tokens and encoding."""
    # Remove security tokens (everything after __; or similar patterns)
    # Pattern: URL followed by __;!!... or similar
    if '__;' in url:
        url = url.split('__;')[0]
    if '__;!!' in url:
        url = url.split('__;!!')[0]

    # Remove trailing $ if present
    url = url.rstrip('$')

    # Remove any trailing encoding
    # Keep only the base URL up to the query parameters
    if '?' in url:
        base, query = url.split('?', 1)
        # Keep only valid query parameters (rid=, rl=, r=)
        params = []
        for param in query.split('&'):
            if param.startswith(('rid=', 'rl=', 'r=')):
                # Remove any security tokens from param value
                param_clean = param.split('__')[0].split(';')[0]
                params.append(param_clean)
        if params:
            url = f"{base}?{'&'.join(params)}"
        else:
            url = base

    return url

def extract_record_id_from_url(url: str) -> Optional[str]:
    """Extract record ID from QuickBase URL."""
    # Look for rid= parameter
    match = re.search(r'rid=(\d+)', url)
    if match:
        return match.group(1)
    return None

def analyze_quickbase_risks(record_data: Dict, schema: Optional[Dict] = None) -> List[Dict]:
    """
    Analyze QuickBase record data to identify risks.
    Returns list of risk dictionaries with severity and description.
    """
    risks = []

    if not record_data:
        return risks

    # Convert record data to searchable string
    record_str = json.dumps(record_data, default=str).lower()

    # Risk 1: Manual approval/process
    if any(keyword in record_str for keyword in ['manual', 'approval', 'signoff', 'review', 'approve']):
        risks.append({
            "severity": "CRITICAL",
            "category": "Manual Process",
            "description": "Manual approval or review process detected",
            "evidence": "Record contains manual process indicators"
        })

    # Risk 2: Stalled/delayed items
    if any(keyword in record_str for keyword in ['stalled', 'delayed', 'pending', 'overdue', 'waiting']):
        risks.append({
            "severity": "HIGH",
            "category": "Stalled/Delayed",
            "description": "Item appears stalled or delayed",
            "evidence": "Record contains stalled/delayed indicators"
        })

    # Risk 3: Missing information
    if any(keyword in record_str for keyword in ['missing', 'incomplete', 'tbd', 'n/a', 'null', 'empty']):
        risks.append({
            "severity": "MEDIUM",
            "category": "Missing Information",
            "description": "Missing or incomplete information detected",
            "evidence": "Record contains missing/incomplete data indicators"
        })

    # Risk 4: NCR dependency
    if any(keyword in record_str for keyword in ['ncr', 'voyix', 'legacy']):
        risks.append({
            "severity": "HIGH",
            "category": "NCR Dependency",
            "description": "NCR/Voyix dependency detected",
            "evidence": "Record references NCR/Voyix systems"
        })

    # Risk 5: Security-related but not automated
    if any(keyword in record_str for keyword in ['security', 'appsec', 'vulnerability', 'scan']):
        if 'automated' not in record_str and 'automatic' not in record_str:
            risks.append({
                "severity": "HIGH",
                "category": "Security Automation Gap",
                "description": "Security-related item without automation",
                "evidence": "Security keyword found but no automation indicators"
            })

    # Risk 6: High priority but manual
    if any(keyword in record_str for keyword in ['critical', 'high', 'urgent', 'priority', 'p1', 'p0']):
        if 'manual' in record_str or 'approval' in record_str:
            risks.append({
                "severity": "CRITICAL",
                "category": "High Priority Manual",
                "description": "High priority item with manual process",
                "evidence": "High priority combined with manual process indicators"
            })

    return risks

def create_summary(record_data: Dict, schema: Optional[Dict] = None) -> str:
    """Create human-readable summary of QuickBase record."""
    if not record_data:
        return "No record data available"

    # Try to extract common fields
    summary_parts = []

    # Look for title/name fields
    for key in ['title', 'name', 'application', 'app', 'project', 'summary']:
        if key in record_data and record_data[key]:
            summary_parts.append(f"{key.title()}: {record_data[key]}")
            break

    # Look for status
    for key in ['status', 'state', 'stage']:
        if key in record_data and record_data[key]:
            summary_parts.append(f"Status: {record_data[key]}")
            break

    # Look for priority
    for key in ['priority', 'severity', 'level']:
        if key in record_data and record_data[key]:
            summary_parts.append(f"Priority: {record_data[key]}")
            break

    if summary_parts:
        return " - ".join(summary_parts)
    else:
        # Fallback: show first few fields
        fields = list(record_data.keys())[:3]
        return f"Record with fields: {', '.join(fields)}"

def main():
    """Main execution - demonstrates QuickBase lookup workflow."""
    print("="*70)
    print("QUICKBASE LOOKUP WORKFLOW DEMONSTRATION")
    print("="*70)

    # Load Agent A output
    if not os.path.exists(AGENT_A_OUTPUT):
        print(f"ERROR: Agent A output not found: {AGENT_A_OUTPUT}")
        return

    with open(AGENT_A_OUTPUT, 'r') as f:
        agent_a_data = json.load(f)

    # Get QuickBase URLs
    quickbase_urls = agent_a_data.get("findings", {}).get("tool_references", {}).get("quickbase", [])

    if not quickbase_urls:
        print("No QuickBase URLs found in Agent A output.")
        return

    print(f"\nFound {len(quickbase_urls)} QuickBase URL(s) in Agent A output")
    print("\nFirst 5 URLs:")
    for i, url in enumerate(quickbase_urls[:5], 1):
        print(f"  {i}. {url[:80]}...")

    # Clean and parse URLs
    print("\n" + "="*70)
    print("CLEANING AND PARSING URLS")
    print("="*70)

    cleaned_urls = []
    for url in quickbase_urls[:10]:  # Process first 10
        cleaned = clean_quickbase_url(url)
        record_id = extract_record_id_from_url(cleaned)

        cleaned_urls.append({
            "original": url[:80] + "...",
            "cleaned": cleaned,
            "record_id": record_id
        })

        print(f"\nOriginal: {url[:60]}...")
        print(f"Cleaned:  {cleaned}")
        print(f"Record ID: {record_id}")

    # Note: Actual lookup requires MCP tools (which need authentication)
    print("\n" + "="*70)
    print("NEXT STEPS (Requires QuickBase Authentication)")
    print("="*70)
    print("\nFor each cleaned URL, I would:")
    print("1. Use jarvis_quickbase_parse_url to extract app_id, table_id, record_id")
    print("2. Use jarvis_quickbase_get_record to get full record data")
    print("3. Use jarvis_quickbase_get_table_schema to understand fields (optional)")
    print("4. Analyze record data for risks")
    print("5. Create summary and report")

    # Save cleaned URLs for reference
    output_file = os.path.join(OUTPUT_DIR, "quickbase_urls_cleaned.json")
    with open(output_file, 'w') as f:
        json.dump({
            "total_urls": len(quickbase_urls),
            "cleaned_urls": cleaned_urls,
            "note": "These URLs are ready for QuickBase MCP tool lookup once authentication is configured"
        }, f, indent=2)

    print(f"\n✅ Cleaned URLs saved to: {output_file}")
    print("\nOnce QuickBase authentication is configured, I can:")
    print("  - Look up each of these {len(quickbase_urls)} QuickBase entries")
    print("  - Summarize each entry")
    print("  - Identify risks in each entry")
    print("  - Report findings to you")

if __name__ == "__main__":
    main()
