#!/usr/bin/env python3
"""
Analyze all emails in AppSec folder and other folders for AppSec-related content.
Comprehensive analysis to identify any missed AppSec signals.
"""

import mailbox
import os
import re
from email.header import decode_header
from datetime import datetime
from typing import List, Dict

# --- Configuration ---
THUNDERBIRD_PROFILE = os.path.expanduser("~/.thunderbird/adsauhs7.default-default")
IMAP_BASE = os.path.join(THUNDERBIRD_PROFILE, "ImapMail", "outlook.office365.com")

def decode_mime_header(header_value):
    """Decode MIME-encoded email headers."""
    if not header_value:
        return ""
    decoded_parts = decode_header(header_value)
    decoded = []
    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            try:
                decoded.append(part.decode(encoding or 'utf-8', errors='ignore'))
            except:
                decoded.append(part.decode('utf-8', errors='ignore'))
        else:
            decoded.append(part)
    return " ".join(decoded)

def get_email_body(msg):
    """Extract email body text."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        body += payload.decode(charset, errors='ignore')
                except:
                    pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or 'utf-8'
                body += payload.decode(charset, errors='ignore')
        except:
            pass
    return body

def extract_appsec_signals(email_body: str, subject: str, from_addr: str) -> Dict:
    """Extract AppSec-related signals from email."""
    signals = {
        "applications": set(),
        "people": set(),
        "manual_processes": [],
        "ncr_references": [],
        "security_reviews": [],
        "tools_mentioned": set(),
        "risks_mentioned": []
    }

    text = f"{subject} {email_body}".lower()

    # Extract applications (proper nouns, hyphenated systems)
    app_patterns = [
        r"(?:repo|repository)[\s:]+([A-Z][a-zA-Z0-9\-\._]+|[a-z]{2,4}-[a-z0-9\-]+)",
        r"(?:application|project|app)[\s:]+([A-Z][a-zA-Z0-9\-\._]+)",
        r"\b([a-z]{2,4}-[a-z0-9\-]{3,})\b"
    ]

    for pattern in app_patterns:
        matches = re.findall(pattern, email_body, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                match = match[0]
            clean = match.strip(".,;:()[]{}").strip()
            if len(clean) >= 3 and not clean.startswith("http"):
                signals["applications"].add(clean)

    # Extract people (email addresses, names)
    email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
    emails = re.findall(email_pattern, email_body)
    signals["people"].update(emails)

    if from_addr:
        signals["people"].add(from_addr.lower())

    # Manual processes
    manual_keywords = [
        "manual review", "manual approval", "manual process",
        "spreadsheet", "email approval", "human approval",
        "manual handoff", "manual step"
    ]
    for keyword in manual_keywords:
        if keyword in text:
            signals["manual_processes"].append(keyword)

    # NCR references
    ncr_patterns = [
        r"ncr[\s\-]?(?:digital|system|workflow|process)",
        r"legacy\s+ncr",
        r"ncr\s+(?:dependency|reliance|system)"
    ]
    for pattern in ncr_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            signals["ncr_references"].append(re.search(pattern, text, re.IGNORECASE).group(0))

    # Security reviews
    review_keywords = [
        "security review", "appsec review", "security approval",
        "security assessment", "security audit"
    ]
    for keyword in review_keywords:
        if keyword in text:
            signals["security_reviews"].append(keyword)

    # Tools
    tool_keywords = ["jira", "confluence", "github", "gitlab", "jenkins", "atlassian"]
    for tool in tool_keywords:
        if tool in text:
            signals["tools_mentioned"].add(tool)

    # Risks
    risk_keywords = [
        "vulnerability", "security risk", "compliance issue",
        "orphaned", "stalled", "missing", "delayed"
    ]
    for keyword in risk_keywords:
        if keyword in text:
            signals["risks_mentioned"].append(keyword)

    return signals

def analyze_mbox_folder(folder_path: str, folder_name: str) -> Dict:
    """Analyze all emails in an mbox folder."""
    if not os.path.exists(folder_path):
        return None

    print(f"\n{'='*70}")
    print(f"Analyzing folder: {folder_name}")
    print(f"Path: {folder_path}")
    print(f"{'='*70}")

    mbox = mailbox.mbox(folder_path)
    total_emails = len(mbox)
    print(f"Total emails: {total_emails}")

    all_signals = {
        "applications": set(),
        "people": set(),
        "manual_processes": [],
        "ncr_references": [],
        "security_reviews": [],
        "tools_mentioned": set(),
        "risks_mentioned": [],
        "emails_analyzed": 0,
        "emails_with_appsec_signals": 0,
        "email_details": []
    }

    for i, msg in enumerate(mbox):
        try:
            subject = decode_mime_header(msg.get("Subject", ""))
            from_addr = msg.get("From", "")
            date = msg.get("Date", "")
            body = get_email_body(msg)

            signals = extract_appsec_signals(body, subject, from_addr)

            # Check if email has AppSec signals
            has_signals = (
                len(signals["applications"]) > 0 or
                len(signals["manual_processes"]) > 0 or
                len(signals["ncr_references"]) > 0 or
                len(signals["security_reviews"]) > 0 or
                len(signals["risks_mentioned"]) > 0
            )

            if has_signals:
                all_signals["emails_with_appsec_signals"] += 1
                all_signals["email_details"].append({
                    "subject": subject[:100],
                    "from": from_addr[:100],
                    "date": date,
                    "signals": {
                        "applications": list(signals["applications"]),
                        "manual_processes": signals["manual_processes"],
                        "ncr_references": signals["ncr_references"],
                        "security_reviews": signals["security_reviews"],
                        "risks_mentioned": signals["risks_mentioned"]
                    }
                })

            # Aggregate signals
            all_signals["applications"].update(signals["applications"])
            all_signals["people"].update(signals["people"])
            all_signals["manual_processes"].extend(signals["manual_processes"])
            all_signals["ncr_references"].extend(signals["ncr_references"])
            all_signals["security_reviews"].extend(signals["security_reviews"])
            all_signals["tools_mentioned"].update(signals["tools_mentioned"])
            all_signals["risks_mentioned"].extend(signals["risks_mentioned"])
            all_signals["emails_analyzed"] += 1

            if (i + 1) % 50 == 0:
                print(f"  Processed {i + 1}/{total_emails} emails...")

        except Exception as e:
            print(f"  Error processing email {i}: {e}")
            continue

    # Convert sets to lists for JSON serialization
    all_signals["applications"] = sorted(list(all_signals["applications"]))
    all_signals["people"] = sorted(list(all_signals["people"]))
    all_signals["tools_mentioned"] = sorted(list(all_signals["tools_mentioned"]))

    print(f"\nSummary for {folder_name}:")
    print(f"  Emails analyzed: {all_signals['emails_analyzed']}")
    print(f"  Emails with AppSec signals: {all_signals['emails_with_appsec_signals']}")
    print(f"  Applications found: {len(all_signals['applications'])}")
    print(f"  People found: {len(all_signals['people'])}")
    print(f"  Manual processes: {len(set(all_signals['manual_processes']))}")
    print(f"  NCR references: {len(set(all_signals['ncr_references']))}")

    return all_signals

def find_all_folders() -> List[tuple]:
    """Find all mbox folders in Thunderbird."""
    folders = []

    if not os.path.exists(IMAP_BASE):
        return folders

    # Check for AppSec folder
    appsec_path = os.path.join(IMAP_BASE, "AppSec-1")
    if os.path.exists(appsec_path):
        folders.append(("AppSec", appsec_path))

    # Check for INBOX
    inbox_path = os.path.join(IMAP_BASE, "INBOX")
    if os.path.exists(inbox_path):
        folders.append(("INBOX", inbox_path))

    # Find other folders (look for .msf files to identify folders)
    for item in os.listdir(IMAP_BASE):
        item_path = os.path.join(IMAP_BASE, item)
        if os.path.isfile(item_path) and not item.endswith(".msf"):
            # This might be an mbox file
            folder_name = item.replace("-1", "").replace("-2", "")
            if folder_name not in ["AppSec", "INBOX"]:
                folders.append((folder_name, item_path))

    return folders

def main():
    """Main execution."""
    print("="*70)
    print("COMPREHENSIVE APPSEC EMAIL ANALYSIS")
    print("="*70)
    print(f"Thunderbird profile: {THUNDERBIRD_PROFILE}")
    print(f"IMAP base: {IMAP_BASE}")
    print("="*70)

    # Find all folders
    folders = find_all_folders()
    print(f"\nFound {len(folders)} folder(s) to analyze:")
    for name, path in folders:
        print(f"  - {name}: {os.path.basename(path)}")

    # Analyze AppSec folder first
    appsec_results = None
    other_results = []

    for folder_name, folder_path in folders:
        if folder_name == "AppSec":
            print("\n>>> ANALYZING APPSEC FOLDER FIRST <<<")
            appsec_results = analyze_mbox_folder(folder_path, folder_name)
        else:
            print(f"\n>>> ANALYZING OTHER FOLDER: {folder_name} <<<")
            result = analyze_mbox_folder(folder_path, folder_name)
            if result:
                other_results.append((folder_name, result))

    # Generate comprehensive report
    print("\n" + "="*70)
    print("COMPREHENSIVE ANALYSIS SUMMARY")
    print("="*70)

    if appsec_results:
        print("\nAPPSEC FOLDER RESULTS:")
        print(f"  Total emails: {appsec_results['emails_analyzed']}")
        print(f"  Emails with signals: {appsec_results['emails_with_appsec_signals']}")
        print(f"  Applications: {len(appsec_results['applications'])}")
        print(f"  People: {len(appsec_results['people'])}")
        print(f"  Manual processes: {len(set(appsec_results['manual_processes']))}")
        print(f"  NCR references: {len(set(appsec_results['ncr_references']))}")

    print("\nOTHER FOLDERS RESULTS:")
    for folder_name, result in other_results:
        print(f"\n  {folder_name}:")
        print(f"    Total emails: {result['emails_analyzed']}")
        print(f"    Emails with AppSec signals: {result['emails_with_appsec_signals']}")
        if result['emails_with_appsec_signals'] > 0:
            print(f"    ⚠️  FOUND APPSEC SIGNALS IN {folder_name}!")
            print(f"    Applications: {len(result['applications'])}")
            print(f"    Manual processes: {len(set(result['manual_processes']))}")
            print(f"    NCR references: {len(set(result['ncr_references']))}")

    # Identify missed signals
    print("\n" + "="*70)
    print("MISSED SIGNALS ANALYSIS")
    print("="*70)

    if appsec_results:
        appsec_apps = set(appsec_results['applications'])
        appsec_people = set(appsec_results['people'])
    else:
        appsec_apps = set()
        appsec_people = set()

    missed_apps = []
    missed_people = []
    missed_risks = []

    for folder_name, result in other_results:
        if result['emails_with_appsec_signals'] > 0:
            # Check for applications not in AppSec folder
            other_apps = set(result['applications'])
            new_apps = other_apps - appsec_apps
            if new_apps:
                missed_apps.extend([(folder_name, app) for app in new_apps])

            # Check for people not in AppSec folder
            other_people = set(result['people'])
            new_people = other_people - appsec_people
            if new_people:
                missed_people.extend([(folder_name, person) for person in new_people])

            # Check for risks
            if result['risks_mentioned']:
                missed_risks.extend([(folder_name, risk) for risk in result['risks_mentioned']])

    if missed_apps:
        print("\n⚠️  MISSED APPLICATIONS (found in other folders):")
        for folder, app in missed_apps[:20]:  # Limit to 20
            print(f"    {folder}: {app}")

    if missed_people:
        print("\n⚠️  MISSED PEOPLE (found in other folders):")
        for folder, person in missed_people[:20]:  # Limit to 20
            print(f"    {folder}: {person}")

    if missed_risks:
        print("\n⚠️  MISSED RISKS (found in other folders):")
        for folder, risk in set(missed_risks):
            print(f"    {folder}: {risk}")

    if not missed_apps and not missed_people and not missed_risks:
        print("\n✅ No missed signals detected in other folders.")

    # Save detailed results
    output_dir = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    import json
    report = {
        "analysis_timestamp": datetime.now().isoformat() + "Z",
        "appsec_folder": appsec_results,
        "other_folders": {name: result for name, result in other_results},
        "missed_signals": {
            "applications": [{"folder": f, "application": a} for f, a in missed_apps],
            "people": [{"folder": f, "person": p} for f, p in missed_people],
            "risks": [{"folder": f, "risk": r} for f, r in set(missed_risks)]
        }
    }

    report_file = os.path.join(output_dir, f"comprehensive_appsec_email_analysis_{timestamp}.json")
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)

    print(f"\n✅ Detailed report saved to: {report_file}")

    return report_file

if __name__ == "__main__":
    main()
