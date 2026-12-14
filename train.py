"""Train the phishing text model on the training split and save it."""
import joblib

from email_parser import parse_email
from load_data import load_emails, load_modern, split_indices
from text_model import build_model

messages, bodies, labels = load_emails()

# The model only ever sees the training emails. The test emails stay hidden.
train_positions, test_positions = split_indices(labels)
train_text = [bodies[i] for i in train_positions]
train_labels = [labels[i] for i in train_positions]
test_text = [bodies[i] for i in test_positions]
test_labels = [labels[i] for i in test_positions]

# Add our modern emails. Each one counts for several old ones, because there are so few of them.
MODERN_WEIGHT = 10
modern_train, _ = load_modern()
weights = [1] * len(train_text) + [MODERN_WEIGHT] * len(modern_train)
train_text += [parse_email(msg)["body"].strip() for msg, _ in modern_train]
train_labels += [label for _, label in modern_train]

model = build_model()
model.fit(train_text, train_labels, logisticregression__sample_weight=weights)

joblib.dump(model, "model.joblib")
print(f"Trained on {len(train_text)} emails ({len(modern_train)} modern), held back {len(test_text)}.")
print(f"Quick preview, accuracy on held-back emails: {model.score(test_text, test_labels):.1%}")
