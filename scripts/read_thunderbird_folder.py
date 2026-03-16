import mailbox
import email.header
import os
import sys

def get_thunderbird_path(folder_name="INBOX"):
    base_path = os.path.expanduser("~/.thunderbird")
    profile_path = os.path.join(base_path, "adsauhs7.default-default")

    # Check for direct match first, then with -1 suffix
    candidates = [
        os.path.join(profile_path, "ImapMail", "outlook.office365.com", folder_name),
        os.path.join(profile_path, "ImapMail", "outlook.office365.com", f"{folder_name}-1")
    ]

    for path in candidates:
        if os.path.exists(path) and os.path.isfile(path):
            return path

    return None

def decode_header(header_value):
    if not header_value:
        return ""
    decoded_list = email.header.decode_header(header_value)
    result = ""
    for content, encoding in decoded_list:
        if isinstance(content, bytes):
            if encoding:
                try:
                    result += content.decode(encoding)
                except LookupError:
                    result += content.decode('utf-8', errors='replace')
            else:
                result += content.decode('utf-8', errors='replace')
        else:
            result += content
    return result

def list_recent_emails(folder_name="INBOX", limit=5):
    path = get_thunderbird_path(folder_name)
    if not path:
        print(f"Error: Folder '{folder_name}' not found in Thunderbird path.")
        return

    print(f"Reading Folder: {os.path.basename(path)}")
    print(f"Path: {path}")

    mbox = mailbox.mbox(path)

    try:
        count = len(mbox)
        print(f"Total messages: {count}")
        print("-" * 50)

        # Read last N messages
        for i in range(max(0, count - limit), count):
            try:
                msg = mbox[i]
                subject = decode_header(msg['subject'])
                sender = decode_header(msg['from'])
                date = msg['date']

                print(f"[{i+1}] Date: {date}")
                print(f"    From: {sender}")
                print(f"    Subject: {subject}")
                print("-" * 30)
            except Exception as e:
                print(f"Error reading message {i}: {e}")

    except Exception as e:
        print(f"Error accessing mailbox: {e}")
    finally:
        mbox.close()

if __name__ == "__main__":
    folder = "INBOX"
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    list_recent_emails(folder)
