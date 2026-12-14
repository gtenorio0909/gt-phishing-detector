"""Combine the header rules and the text model into one score."""
import joblib

import rules
from email_parser import parse_email

# Points added when a rule fires. The text model adds up to MODEL_POINTS.
RULE_POINTS = [
    (rules.check_authentication, 30),
    (rules.check_reply_to, 20),
    (rules.check_link_mismatch, 20),
    (rules.check_urgent_wording, 10),
]
MODEL_POINTS = 50
PHISHING_THRESHOLD = 35  # chosen with tune.py on the training emails only


def load_model(path="model.joblib"):
    return joblib.load(path)


def combine(fields, text_chance):
    """Turn the text model's chance and the rule results into (score, reasons)."""
    score = text_chance * MODEL_POINTS
    reasons = []
    if text_chance >= 0.5:
        reasons.append(f"Wording resembles known phishing ({text_chance:.0%} model confidence)")

    for rule, points in RULE_POINTS:
        reason = rule(fields)
        if reason:
            score += points
            reasons.append(reason)

    return round(min(score, 100)), reasons


def analyze(msg, model):
    """Return (score from 0 to 100, list of reasons) for one email message."""
    fields = parse_email(msg)
    text_chance = model.predict_proba([fields["body"]])[0][1]
    return combine(fields, text_chance)


def verdict(score):
    return "PHISHING" if score >= PHISHING_THRESHOLD else "LEGITIMATE"
