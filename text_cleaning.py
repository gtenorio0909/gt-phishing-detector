"""Text cleanup shared by training and the detector."""
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

URL = re.compile(r"https?://\S+|www\.\S+")
EMAIL_ADDRESS = re.compile(r"\S+@\S+")
DIGITS = re.compile(r"\d+")


def clean_text(text):
    """Remove details that give away the era or the dataset, not phishing."""
    text = text.lower()
    text = URL.sub(" ", text)
    text = EMAIL_ADDRESS.sub(" ", text)
    return DIGITS.sub(" ", text)


# Words that say where an email came from, not whether it is phishing.
# "jose" and "monkey" are the corpus owner's own address.
STOP_WORDS = list(ENGLISH_STOP_WORDS | {"jose", "monkey", "org"})