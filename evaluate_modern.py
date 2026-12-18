"""Score the held-back modern emails with a saved model.

Usage: python evaluate_modern.py model.joblib
"""
import sys
from collections import Counter
import joblib

from detector import analyze, verdict
from load_data import load_modern

_, test = load_modern()
model = joblib.load(sys.argv[1])
reason_counts = Counter()  # how often each kind of reason shows up in false alarms
flagged = 0
for msg, label in test:
    score, reasons = analyze(msg, model)
    if verdict(score) == "PHISHING":
        flagged += 1
        reason_counts.update(" ".join(r.split()[:2]) for r in reasons)
        print(f"  flagged ({score:>3}): {str(msg.get('Subject', ''))[:60]}")


print(f"\n{flagged} of {len(test)} held-back modern emails flagged as phishing")

print("\nWhy they were flagged:")
for reason, count in reason_counts.most_common():
    print(f"  {count:>4}  {reason}")
