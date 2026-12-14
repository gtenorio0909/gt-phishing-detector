"""Train the phishing text model on the training split and save it."""
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from load_data import load_emails, split_indices
from text_cleaning import STOP_WORDS, clean_text

messages, bodies, labels = load_emails()

# The model only ever sees the training emails. The test emails stay hidden.
train_positions, test_positions = split_indices(labels)
train_text = [bodies[i] for i in train_positions]
train_labels = [labels[i] for i in train_positions]
test_text = [bodies[i] for i in test_positions]
test_labels = [labels[i] for i in test_positions]

model = make_pipeline(
    TfidfVectorizer(preprocessor=clean_text, stop_words=STOP_WORDS, max_features=20000),
    LogisticRegression(class_weight="balanced", max_iter=1000),
)
model.fit(train_text, train_labels)

joblib.dump(model, "model.joblib")
print(f"Trained on {len(train_text)} emails, held back {len(test_text)}.")
print(f"Quick preview, accuracy on held-back emails: {model.score(test_text, test_labels):.1%}")
