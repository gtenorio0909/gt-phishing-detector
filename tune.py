"""Pick the phishing threshold using only the training emails."""
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import cross_val_predict

from detector import combine
from email_parser import parse_email
from load_data import load_emails, split_indices
from text_model import build_model

messages, bodies, labels = load_emails()
train_positions, _ = split_indices(labels)
train_text = [bodies[i] for i in train_positions]
train_labels = [labels[i] for i in train_positions]

# Each training email gets a text-model chance from a model that did NOT train on it.
chances = cross_val_predict(build_model(), train_text, train_labels, cv=5, method="predict_proba")[:, 1]

scores = [
    combine(parse_email(messages[position]), chance)[0]
    for position, chance in zip(train_positions, chances)
]

print("Training emails only (the test emails are not touched here)")
for threshold in range(20, 71, 5):
    predicted = [int(score >= threshold) for score in scores]
    print(
        f"threshold {threshold}: "
        f"F1 {f1_score(train_labels, predicted):.3f}  "
        f"precision {precision_score(train_labels, predicted, zero_division=0):.3f}  "
        f"recall {recall_score(train_labels, predicted):.3f}"
    )
