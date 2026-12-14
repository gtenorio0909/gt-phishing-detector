"""The text model's design, in one place so training and tuning use the same one."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from text_cleaning import STOP_WORDS, clean_text


def build_model():
    """An untrained TF-IDF + logistic regression pipeline."""
    return make_pipeline(
        TfidfVectorizer(preprocessor=clean_text, stop_words=STOP_WORDS, max_features=20000),
        LogisticRegression(class_weight="balanced", max_iter=1000),
    )
