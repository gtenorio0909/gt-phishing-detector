"""Grade the detector on the held-back test emails it never trained on."""
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score

from detector import RULE_POINTS, analyze, load_model, verdict
from email_parser import parse_email
from load_data import load_emails, split_indices

messages, bodies, labels = load_emails()
_, test_positions = split_indices(labels)
model = load_model()

actual = [labels[i] for i in test_positions]
test_messages = [messages[i] for i in test_positions]
test_bodies = [bodies[i] for i in test_positions]

# Three ways to decide, graded on the same emails.
rules_only = []
for msg in test_messages:
    fields = parse_email(msg)
    rules_only.append(int(any(rule(fields) for rule, _ in RULE_POINTS)))
text_only = list(model.predict(test_bodies))
combined = [int(verdict(analyze(msg, model)[0]) == "PHISHING") for msg in test_messages]


def report(name, predicted):
    tn, fp, fn, tp = confusion_matrix(actual, predicted).ravel()
    print(f"\n{name}")
    print(f"  accuracy  {accuracy_score(actual, predicted):.1%}")
    print(f"  precision {precision_score(actual, predicted):.1%}   (of emails flagged, how many were phishing)")
    print(f"  recall    {recall_score(actual, predicted):.1%}   (of all phishing, how many we caught)")
    print(f"  caught {tp}, missed {fn}, false alarms {fp}, correctly cleared {tn}")


print(f"Test set: {len(actual)} emails, {sum(actual)} phishing")
report("Header rules only (any rule fires)", rules_only)
report("Text model only", text_only)
report("Combined score", combined)

print("\nCombined: phishing emails we MISSED (subjects)")
for msg, a, p in zip(test_messages, actual, combined):
    if a == 1 and p == 0:
        print("  -", str(msg.get("Subject", ""))[:70])
print("\nCombined: legitimate emails we FLAGGED (subjects)")
for msg, a, p in zip(test_messages, actual, combined):
    if a == 0 and p == 1:
        print("  -", str(msg.get("Subject", ""))[:70])
