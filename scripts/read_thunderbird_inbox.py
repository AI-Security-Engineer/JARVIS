import mailbox
import email.header
import os

def get_thunderbird_path():
    base_path = os.path.expanduser("~/.thunderbird")
    # In a real scenario, we'd parse profiles.ini, but we know the path here
    profile_path = os.path.join(base_path, "adsauhs7.default-default")
    inbox_path = os.path.join(profile_path, "ImapMail", "outlook.office365.com", "INBOX")
    return inbox_path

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

def list_recent_emails(limit=5):
    path = get_thunderbird_path()
    if not os.path.exists(path):
        print(f"Error: Inbox not found at {path}")
        return

    print(f"Reading Inbox from: {path}")

    # Thunderbird mbox uses 'From ' separator
    mbox = mailbox.mbox(path)

    try:
        # Get message count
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
    list_recent_emails()
