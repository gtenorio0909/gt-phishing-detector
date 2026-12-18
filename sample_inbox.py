"""Copy a random sample of recent, legit-looking emails out of a big Gmail mbox.

Usage: python sample_inbox.py "D:\\EMAIL DATA\\Inbox-002.mbox"
"""
import mailbox
import random
import sys
from email.parser import BytesHeaderParser
from email.utils import parsedate_to_datetime
from pathlib import Path

from load_data import sender_group

WANTED = 2000  # how many emails to keep
PER_SENDER = 20  # most emails kept from any one sender
FIRST_YEAR = 2023  # only recent mail
OUT_DIR = Path("data/modern/legit")

box = mailbox.mbox(sys.argv[1], create=False)
print("Indexing the mbox, this takes a few minutes...")
keys = list(box.keys())
random.seed(42)
random.shuffle(keys)

header_parser = BytesHeaderParser()
per_sender = {}
kept = 0
for key in keys:
    raw = box.get_bytes(key)
    headers = header_parser.parsebytes(raw)
    labels = set(str(headers.get("X-Gmail-Labels", "")).split(","))
    if labels & {"Sent", "Drafts"}:
        continue  # mail I wrote is not incoming mail
    if "dmarc=fail" in str(headers.get_all("Authentication-Results", [])):
        continue  # could be phishing, so never label it legit
    try:
        year = parsedate_to_datetime(headers["Date"]).year
    except (TypeError, ValueError):
        continue  # missing or broken date
    if year < FIRST_YEAR:
        continue
    sender = sender_group(headers)
    if per_sender.get(sender, 0) >= PER_SENDER:
        continue  # this sender already has its share
    per_sender[sender] = per_sender.get(sender, 0) + 1
    (OUT_DIR / f"inbox_{kept:05}.eml").write_bytes(raw)
    kept += 1
    if kept == WANTED:
        break

print(f"Saved {kept} emails from {len(per_sender)} senders to {OUT_DIR}")