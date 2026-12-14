"""Load the dataset. Label 1 = phishing, 0 = legitimate."""
from email.utils import parseaddr
from pathlib import Path

from sklearn.model_selection import train_test_split

from email_parser import parse_email, read_eml, read_mbox


def load_emails(data_dir="data"):
    """Return three matching lists: the emails, their body text and their labels."""
    data = Path(data_dir)
    found = [(m, 1) for f in sorted((data / "phishing").glob("*.mbox")) for m in read_mbox(f)]
    found += [
        (read_eml(f), 0)
        for f in sorted((data / "legit").rglob("*"))
        if f.is_file() and f.name != "cmds"
    ]

    seen = set()  # bodies we have already kept
    messages, bodies, labels = [], [], []
    for msg, label in found:
        body = parse_email(msg)["body"].strip()
        if not body or body in seen:
            continue  # skip empty emails and exact copies
        seen.add(body)
        messages.append(msg)
        bodies.append(body)
        labels.append(label)
    return messages, bodies, labels


def sender_group(msg):
    """A sender's group key: the last two parts of its domain (mail.stockcharts.com -> stockcharts.com)."""
    domain = parseaddr(str(msg.get("From", "")))[1].rpartition("@")[2].lower()
    return ".".join(domain.split(".")[-2:])


def load_modern(data_dir="data"):
    """Load our own modern emails, split by sender so near-identical newsletters never straddle the split.

    Returns (train, test). Each is a list of (email, label) pairs.
    """
    modern = Path(data_dir) / "modern"
    legit = [(read_eml(f), 0) for f in sorted((modern / "legit").glob("*.eml"))]
    phishing = [(read_eml(f), 1) for f in sorted((modern / "phishing").glob("*.eml"))]

    senders = sorted({sender_group(msg) for msg, _ in legit})
    test_senders = set(senders[::3])  # every third sender is held back for testing

    train, test = list(phishing), []  # too few modern phishing emails to hold any back
    for msg, label in legit:
        (test if sender_group(msg) in test_senders else train).append((msg, label))
    return train, test


def split_indices(labels):
    """The one 80/20 split every script shares: positions to train on, positions to test on."""
    return train_test_split(range(len(labels)), test_size=0.2, stratify=labels, random_state=42)


if __name__ == "__main__":
    labels = load_emails()[2]
    phishing = sum(labels)
    print(f"Loaded {len(labels)} emails: {phishing} phishing, {len(labels) - phishing} legitimate")
