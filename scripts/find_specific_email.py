#!/usr/bin/env python3
"""
Find and analyze a specific email for manual process detection validation.
"""

import mailbox
import os

THUNDERBIRD_PATH = os.path.expanduser("~/.thunderbird/adsauhs7.default-default/ImapMail/outlook.office365.com")

def decode_mime_header(header_value):
    """Decode MIME-encoded email headers."""
    if not header_value:
        return ""
    from email.header import decode_header as dh
    decoded_parts = dh(header_value)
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

def search_email_in_folder(folder_path, search_subject, search_date):
    """Search for specific email in folder."""
    if not os.path.exists(folder_path):
        return None

    mbox = mailbox.mbox(folder_path)

    for i, msg in enumerate(mbox):
        try:
            subject = decode_mime_header(msg.get("Subject", ""))
            date = msg.get("Date", "")

            # Check if subject matches
            if search_subject.lower() in subject.lower():
                # Check if date matches (approximate)
                if search_date in date or "Nov" in date or "11/26" in date or "26 Nov" in date:
                    return {
                        "index": i,
                        "subject": subject,
                        "from": decode_mime_header(msg.get("From", "")),
                        "date": date,
                        "body": get_email_body(msg),
                        "full_msg": msg
                    }
        except Exception:
            continue

    return None

def analyze_manual_process_detection(email_body, subject):
    """Analyze why manual process wasn't detected."""
    text = f"{subject} {email_body}".lower()

    print("\n" + "="*70)
    print("MANUAL PROCESS DETECTION ANALYSIS")
    print("="*70)

    # Current detection patterns
    manual_keywords = [
        "manual review", "manual approval", "manual process",
        "spreadsheet", "email approval", "human approval",
        "manual handoff", "manual step"
    ]

    print("\nCurrent Detection Patterns:")
    for keyword in manual_keywords:
        found = keyword in text
        print(f"  '{keyword}': {'✓ FOUND' if found else '✗ NOT FOUND'}")

    # What we should detect
    print("\nWhat Should Be Detected:")
    print("  1. NCR-based evaluation")
    print("  2. NCR Atlassian system usage")
    print("  3. Security signoff request (manual process)")
    print("  4. Lack of automated tooling")

    # Check for NCR references
    print("\nNCR Detection:")
    ncr_patterns = [
        r"ncr[\s\-]?(?:digital|system|workflow|process|based|atlassian)",
        r"legacy\s+ncr",
        r"ncr\s+(?:dependency|reliance|system|evaluation|atlassian)"
    ]

    import re
    for pattern in ncr_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"  Pattern '{pattern}': ✓ FOUND - {matches}")
        else:
            print(f"  Pattern '{pattern}': ✗ NOT FOUND")

    # Check for manual signoff
    signoff_patterns = [
        r"signoff|sign-off|sign\s+off",
        r"security\s+signoff",
        r"manual\s+signoff"
    ]

    print("\nSignoff Detection:")
    for pattern in signoff_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"  Pattern '{pattern}': ✓ FOUND - {matches}")
        else:
            print(f"  Pattern '{pattern}': ✗ NOT FOUND")

    # Check for evaluation/assessment
    eval_patterns = [
        r"evaluation",
        r"assessment",
        r"review"
    ]

    print("\nEvaluation/Assessment Detection:")
    for pattern in eval_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"  Pattern '{pattern}': ✓ FOUND - {matches[:3]}")
        else:
            print(f"  Pattern '{pattern}': ✗ NOT FOUND")

def main():
    """Main execution."""
    search_subject = "Security signoff request - Nextgen 2.1.0 release"
    search_date = "11/26/25"

    print("="*70)
    print("SEARCHING FOR SPECIFIC EMAIL")
    print("="*70)
    print(f"Subject: {search_subject}")
    print(f"Date: {search_date}")
    print("="*70)

    # Search in AppSec folder first
    folders_to_search = [
        ("AppSec", os.path.join(THUNDERBIRD_PATH, "AppSec-1")),
        ("INBOX", os.path.join(THUNDERBIRD_PATH, "INBOX")),
        ("Sent Items", os.path.join(THUNDERBIRD_PATH, "Sent Items-1")),
    ]

    email_found = None
    found_in = None

    for folder_name, folder_path in folders_to_search:
        print(f"\nSearching in {folder_name}...")
        result = search_email_in_folder(folder_path, search_subject, search_date)
        if result:
            email_found = result
            found_in = folder_name
            print(f"✓ Found in {folder_name}!")
            break

    if not email_found:
        print("\n✗ Email not found. Trying broader search...")
        # Try all folders
        for item in os.listdir(THUNDERBIRD_PATH):
            item_path = os.path.join(THUNDERBIRD_PATH, item)
            if os.path.isfile(item_path) and not item.endswith(".msf"):
                folder_name = item.replace("-1", "").replace("-2", "")
                result = search_email_in_folder(item_path, search_subject, search_date)
                if result:
                    email_found = result
                    found_in = folder_name
                    print(f"✓ Found in {folder_name}!")
                    break

    if email_found:
        print("\n" + "="*70)
        print("EMAIL FOUND")
        print("="*70)
        print(f"Subject: {email_found['subject']}")
        print(f"From: {email_found['from']}")
        print(f"Date: {email_found['date']}")
        print(f"Found in: {found_in}")
        print("\n" + "="*70)
        print("EMAIL BODY (first 2000 chars):")
        print("="*70)
        print(email_found['body'][:2000])
        print("="*70)

        # Analyze why manual process wasn't detected
        analyze_manual_process_detection(email_found['body'], email_found['subject'])

        # Show full body if needed
        print("\n" + "="*70)
        print("FULL EMAIL BODY:")
        print("="*70)
        print(email_found['body'])
        print("="*70)

        return email_found
    else:
        print("\n✗ Email not found in any folder.")
        print("\nTrying case-insensitive search...")
        # Try case-insensitive
        for item in os.listdir(THUNDERBIRD_PATH):
            item_path = os.path.join(THUNDERBIRD_PATH, item)
            if os.path.isfile(item_path) and not item.endswith(".msf"):
                mbox = mailbox.mbox(item_path)
                for msg in mbox:
                    try:
                        subject = decode_mime_header(msg.get("Subject", ""))
                        if "signoff" in subject.lower() and "nextgen" in subject.lower():
                            print("\n✓ Found similar email:")
                            print(f"  Subject: {subject}")
                            print(f"  Date: {msg.get('Date', '')}")
                            print(f"  From: {decode_mime_header(msg.get('From', ''))}")
                            body = get_email_body(msg)
                            print("\nBody preview:")
                            print(body[:1000])
                            analyze_manual_process_detection(body, subject)
                            return {
                                "subject": subject,
                                "from": decode_mime_header(msg.get("From", "")),
                                "date": msg.get("Date", ""),
                                "body": body
                            }
                    except:
                        continue

        return None

if __name__ == "__main__":
    main()
