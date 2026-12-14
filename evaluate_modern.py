"""Score the held-back modern emails with a saved model.

Usage: python evaluate_modern.py model.joblib
"""
import sys

import joblib

from detector import analyze, verdict
from load_data import load_modern

_, test = load_modern()
model = joblib.load(sys.argv[1])

flagged = 0
for msg, label in test:
    score, _ = analyze(msg, model)
    if verdict(score) == "PHISHING":
        flagged += 1
        print(f"  flagged ({score:>3}): {str(msg.get('Subject', ''))[:60]}")

print(f"\n{flagged} of {len(test)} held-back modern emails flagged as phishing")
