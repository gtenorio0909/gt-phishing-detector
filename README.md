# gt-phishing-detector

**Result:** 97.3% precision and 91.2% recall on 702 held-out emails (159 phishing), with a reason listed for every verdict.

## Project layout

```
detect.py           command-line tool: python detect.py email.eml
detector.py         combines the rules and the text model into one score
rules.py            the four header and link rules
email_parser.py     reads an email and pulls out the fields we check
text_cleaning.py    text cleanup and stop words shared by training and detection
text_model.py       the text model's design (TF-IDF + logistic regression)
load_data.py        loads the datasets and makes the train/test split
train.py            trains the text model and saves model.joblib
tune.py             chooses the score threshold using training emails only
evaluate.py         grades the detector on the held-back test emails
evaluate_modern.py  scores held-back modern emails with a saved model
requirements.txt    Python packages needed
```

## Ethics and data

- Only public, legally shareable data and my own email were used. No real phishing was sent and no system I do not own was touched.
- The phishing files contain live malicious links. I only read them as text with a parser, never opened them in a mail program, and never clicked a link.
- My own emails stay on my computer and are not in this repository. The `data/` folder is excluded by `.gitignore`.
- The SpamAssassin corpus has no formal license, so it is linked, not redistributed.

## License

Released under the MIT License. See the `LICENSE` file.
