#!/usr/bin/env python3
"""
Search emails by content, date, and attachment type.
Uses JARVIS Security Review Project email infrastructure.
"""

import mailbox
import email.header
import os
from email.utils import parsedate_to_datetime
from typing import List, Dict, Optional

# Configuration (matches Security Review Project)
THUNDERBIRD_PROFILE = os.path.expanduser("~/.thunderbird/adsauhs7.default-default")
IMAP_BASE = os.path.join(THUNDERBIRD_PROFILE, "ImapMail", "outlook.office365.com")

def decode_mime_header(header_value):
    """Decode MIME-encoded email headers."""
    if not header_value:
        return ""
    decoded_parts = email.header.decode_header(header_value)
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

def get_attachments_info(msg):
    """Get all attachments with their types."""
    attachments = []
    if not msg.is_multipart():
        return attachments

    for part in msg.walk():
        filename = part.get_filename()
        if filename:
            filename = decode_mime_header(filename)
            content_type = part.get_content_type()
            attachments.append({
                'filename': filename,
                'content_type': content_type,
                'is_powerpoint': filename.lower().endswith(('.ppt', '.pptx', '.pps', '.ppsx'))
            })

    return attachments

def search_emails(
    search_text: Optional[str] = None,
    year: Optional[int] = None,
    month: Optional[int] = None,
    has_powerpoint: bool = False,
    folder_name: Optional[str] = None,
    limit: Optional[int] = None
) -> List[Dict]:
    """Search emails with flexible criteria."""
    results = []

    folders_to_search = []
    if folder_name:
        folder_path = os.path.join(IMAP_BASE, folder_name)
        if os.path.exists(folder_path):
            folders_to_search = [(folder_name, folder_path)]
    else:
        # Search all folders
        if os.path.exists(IMAP_BASE):
            for item in os.listdir(IMAP_BASE):
                item_path = os.path.join(IMAP_BASE, item)
                if os.path.isfile(item_path) and not item.endswith(".msf"):
                    folders_to_search.append((item.replace("-1", "").replace("-2", ""), item_path))

    for folder_name, folder_path in folders_to_search:
        try:
            mbox = mailbox.mbox(folder_path)
            emails_to_check = list(mbox)[-limit:] if limit else list(mbox)

            for i, msg in enumerate(emails_to_check):
                try:
                    subject = decode_mime_header(msg.get("Subject", ""))
                    from_addr = msg.get("From", "")
                    date_str = msg.get("Date", "")
                    date_obj = None

                    try:
                        date_obj = parsedate_to_datetime(date_str) if date_str else None
                    except:
                        pass

                    # Filter by date
                    if year and date_obj and date_obj.year != year:
                        continue
                    if month and date_obj and date_obj.month != month:
                        continue

                    # Get body and attachments
                    body = get_email_body(msg)
                    attachments = get_attachments_info(msg)

                    # Check for PowerPoint requirement
                    if has_powerpoint:
                        if not any(att['is_powerpoint'] for att in attachments):
                            continue

                    # Check search text
                    if search_text:
                        search_lower = search_text.lower()
                        full_text = f"{subject} {body}".lower()
                        if search_lower not in full_text:
                            continue

                    # Match found
                    results.append({
                        'subject': subject,
                        'from': from_addr,
                        'date': date_str,
                        'date_parsed': date_obj.isoformat() if date_obj else None,
                        'folder': folder_name,
                        'attachments': attachments,
                        'has_powerpoint': any(att['is_powerpoint'] for att in attachments),
                        'body_preview': body[:500],
                        'full_body': body
                    })

                except Exception:
                    continue

        except Exception:
            continue

    # Sort by date (most recent first)
    results.sort(key=lambda x: x['date_parsed'] if x['date_parsed'] else '', reverse=True)
    return results

def main():
    """Search for November 2025 defects email with PowerPoint."""
    print("="*70)
    print("SEARCHING FOR NOVEMBER 2025 DEFECTS EMAIL WITH POWERPOINT")
    print("="*70)

    # Search for November 2025 emails with PowerPoint mentioning defects
    results = search_emails(
        search_text="defect",
        year=2025,
        month=11,
        has_powerpoint=True,
        limit=None  # Search all emails
    )

    print(f"\nFound {len(results)} matching emails:\n")

    for i, email_info in enumerate(results, 1):
        print(f"{i}. {email_info['subject'][:100]}")
        print(f"   From: {email_info['from'][:60]}")
        print(f"   Date: {email_info['date']}")
        print(f"   Folder: {email_info['folder']}")
        print("   PowerPoint attachments:")
        for att in email_info['attachments']:
            if att['is_powerpoint']:
                print(f"     - {att['filename']}")
        print(f"   Body preview: {email_info['body_preview'][:200]}...")
        print()

    # If no results, try broader search
    if not results:
        print("No exact matches. Trying broader search (November 2025 + PowerPoint)...")
        results = search_emails(
            year=2025,
            month=11,
            has_powerpoint=True,
            limit=None
        )

        print(f"\nFound {len(results)} November 2025 emails with PowerPoint:\n")
        for i, email_info in enumerate(results[:10], 1):
            print(f"{i}. {email_info['subject'][:100]}")
            print(f"   From: {email_info['from'][:60]}")
            print(f"   Date: {email_info['date']}")
            print(f"   Attachments: {[att['filename'] for att in email_info['attachments'] if att['is_powerpoint']]}")
            # Check if body mentions defects
            if 'defect' in email_info['full_body'].lower():
                print("   ⚠️  MENTIONS 'DEFECT' IN BODY!")
            print()

if __name__ == "__main__":
    main()
