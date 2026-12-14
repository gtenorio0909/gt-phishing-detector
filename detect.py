"""Check an email file for phishing.

Usage: python detect.py email.eml
"""
import sys

from detector import analyze, load_model, verdict
from email_parser import read_eml


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python detect.py email.eml")
    path = sys.argv[1]

    try:
        msg = read_eml(path)
    except FileNotFoundError:
        sys.exit(f"File not found: {path}")
    try:
        model = load_model()
    except FileNotFoundError:
        sys.exit("model.joblib not found. Run python train.py first.")

    score, reasons = analyze(msg, model)
    print(f"Verdict: {verdict(score)}")
    print(f"Score:   {score}/100")
    if reasons:
        print("Red flags:")
        for reason in reasons:
            print(f"  - {reason}")
    else:
        print("Red flags: none found")


if __name__ == "__main__":
    main()
