"""Load the dataset. Label 1 = phishing, 0 = legitimate."""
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


def split_indices(labels):
    """The one 80/20 split every script shares: positions to train on, positions to test on."""
    return train_test_split(range(len(labels)), test_size=0.2, stratify=labels, random_state=42)


if __name__ == "__main__":
    labels = load_emails()[2]
    phishing = sum(labels)
    print(f"Loaded {len(labels)} emails: {phishing} phishing, {len(labels) - phishing} legitimate")
