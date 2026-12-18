# Phishing Email Detector

A Python command-line tool that reads a saved email (`.eml`) and prints a verdict (phishing or legitimate), a 0-100 score, and the reasons behind it.

> **AI-assisted project.** I designed the plan, ran every command, and debugged the results. Claude (Anthropic) wrote most of the code and explained it step by step as I typed and ran it.

**Result:** 98.6% precision and 88.1% recall on 702 held-out emails (159 phishing), and 9.3% false alarms on 656 of my own modern emails, with a reason listed for every verdict.

## Example

```
> python detect.py suspicious.eml
Verdict: PHISHING
Score:   100/100
Red flags:
  - Wording resembles known phishing (91% model confidence)
  - Sender verification failed: SPF, DMARC
  - Reply-To domain (paypa1-support.com) differs from From domain (paypal.com)
  - Link shows paypal.com but goes to paypa1-login.ru
  - Urgent wording: urgent, verify your account, account will be suspended, within 24 hours
```

(That email is a constructed test case, not a real message.)

## How it works

1. **Parser** (`email_parser.py`): pulls out From, Reply-To, Return-Path, SPF/DKIM/DMARC results, subject, body, and every link as a pair of *visible text* and *real URL*. Uses only Python's standard library.
2. **Four rules** (`rules.py`):
   - Reply-To domain differs from From domain (skipped for mailing lists).
   - SPF or DMARC failed.
   - A link's visible text names one website but goes to another (looks through Mimecast link rewriting).
   - Urgent pressure wording.
3. **Text model** (`train.py`, `text_model.py`): TF-IDF + logistic regression on the email body, built with scikit-learn.
4. **Combined score** (`detector.py`): each rule that fires adds points, the text model adds up to 50 points in proportion to its confidence, and a score of 35 or more is called phishing. The tool lists every reason, so each verdict is explainable.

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
sample_inbox.py     copies a random sample of recent emails out of a Gmail mbox export
requirements.txt    Python packages needed
```

## Data

- **Phishing:** [Jose Nazario's phishing corpus](https://monkey.org/~jose/phishing/) (2024 and 2025 files), licensed CC BY 4.0. Hand-labeled by its author.
- **Legitimate:** the `easy_ham` and `hard_ham` sets of the [SpamAssassin public corpus](https://spamassassin.apache.org/old/publiccorpus/readme.html) (2002-2003). It has no formal license and is meant for spam-filter development, so it is not included here.
- **Modern emails:** 55 emails from my own mailboxes, sorted by hand, plus a random sample of 2,000 emails from my Gmail inbox (2023-2026, at most 20 per sender, 277 senders). `sample_inbox.py` skips mail I sent and anything that failed DMARC, so possible phishing is never labeled legitimate. They are private and not included.

After removing empty and exact-duplicate bodies: 3,506 emails (795 phishing, 2,711 legitimate). I used an 80/20 split: 2,804 to train and 702 held back (159 phishing). The data folder is not in this repository; download steps are below.

## Ethics and data

- Only public, legally shareable data and my own email were used. No real phishing was sent and no system I do not own was touched.
- The phishing files contain live malicious links. I only read them as text with a parser, never opened them in a mail program, and never clicked a link.
- My own emails stay on my computer and are not in this repository. The `data/` folder is excluded by `.gitignore`.
- The SpamAssassin corpus has no formal license, so it is linked, not redistributed.

## Results

Graded once on the 702 held-back emails, with the threshold chosen beforehand using cross-validation on the training emails only.

| Approach | Precision | Recall | Missed | False alarms |
|---|---|---|---|---|
| Header rules only | 68.1% | 39.0% | 97 | 29 |
| Text model only | 99.3% | 95.6% | 7 | 1 |
| **Combined score** | **97.3%** | **91.2%** | 14 | 4 |

Precision is how many flagged emails were really phishing. Recall is how many of the phishing emails were caught.

**The combined score did not beat the text model alone on this test set.** The test emails come from the same two collections the model trained on, which favors the text model. The combined score is meant for real mail, where the text model alone leans wrong (see below).

### What the misses have in common
- Scams in other languages (Hungarian, Chinese, Spanish). The word list is English-only.
- Tiny messages with almost no text ("opt in", "please confirm receipt").
- Gift-card and membership lures with clean headers.
- The false alarms were promotional newsletters.

## What I found along the way

- **The first 99% accuracy was misleading.** The model had learned the era and topic of the data (2002 tech mailing lists against 2024 phishing), not phishing itself. Its top words included `2002`, `linux`, `perl`, and even the corpus owner's own address. I removed numbers, web addresses and email addresses, and dropped the corpus-identity words.
- **Real modern mail looked like phishing.** The text model scored a Newegg promotion at 68% phishing. The legitimate training data was all old tech mailing lists, so it had never seen modern marketing.
- **Rule bug, found by reading examples:** the Reply-To rule flagged 19.7% of legitimate mail, mostly mailing lists that set Reply-To on purpose. Skipping messages with a `Mailing-List` header cut that to 1.9%.
- **Scoring bug in my own design:** the first score weights made the text model unable to reach the threshold by itself, so recall was only 39%. I chose a new threshold with cross-validation on the training emails only, so the test set stayed untouched.
- **Email security gateways change the evidence.** My school's Mimecast rewrites links and breaks DKIM on legitimate mail. The link rule reads the real destination from the rewritten link, and DKIM failing alone is not counted.
- **Triage matters.** Gmail's spam folder is mostly marketing from real companies with passing SPF/DKIM/DMARC. Only one of 55 modern emails was a real scam.
- **A tiny test set hid a big problem.** My first modern test had 18 emails and showed 4 false alarms. With 656 held-back inbox emails, the same model flagged 278 (42%).
- **Header rules caused most of the remaining false alarms, not the model.** I counted which reason fired on each false alarm. The Reply-To rule compared full domains, so `news.example.com` vs `example.com` looked like a mismatch. In 283 of 435 inbox emails where Reply-To differed, it was the same company. Comparing only the last two parts of the domain fixed it without missing a single extra phishing email.

### Retraining with modern emails
I added about 1,400 emails from my own inbox to the training data, split **by sender** so near-identical newsletters could not land on both sides of the split. Every email counts equally (with only 54 modern emails I had weighted them 10 times; with 1,400 that would have drowned out the phishing examples).

| Held-back modern emails (656, all legitimate) | Flagged as phishing |
|---|---|
| Model trained on 54 modern emails | 278 (42%) |
| Retrained with inbox sample | 130 (20%) |
| + Reply-To rule compares registered domains | 61 (9.3%) |

On the original test set (702 emails, 159 phishing), the combined detector went from precision 97.3% / recall 91.2% to **precision 98.6% / recall 88.1%**. The Reply-To fix did not change recall at all: the same 19 phishing emails were missed before and after.

## Limitations

- Only one modern phishing example, so recall on modern phishing is not measured.
- Legitimate training data is still mostly 2002 mailing lists plus one person's inbox, so it reflects one person's mail habits.
- The inbox sample is assumed legitimate. Phishing that passed DMARC (for example from a lookalike domain the attacker owns) could be mislabeled.
- The link rule still fires on marketing click-trackers (Mailchimp, Adobe Campaign, Amazon SES). I did not allowlist them, because phishers use the same services to hide links.
- The registered-domain check uses the last two parts of a domain, so it is wrong for endings like `.co.uk`.
- English only. Attackers can add a fake `Mailing-List` header or fill their message with ordinary wording.
- Account and payment notifications from real companies can still be flagged.
- The threshold of 35 was chosen before retraining and has not been re-tuned.

## Setup (Windows, PowerShell)

```
git clone https://github.com/gtenorio0909/gt-phishing-detector.git
cd gt-phishing-detector
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Download the data (about 35 MB):

```
mkdir data\phishing, data\legit
curl.exe -L -o data\phishing\phishing-2024.mbox https://monkey.org/~jose/phishing/phishing-2024
curl.exe -L -o data\phishing\phishing-2025.mbox https://monkey.org/~jose/phishing/phishing-2025
curl.exe -L -o data\easy_ham.tar.bz2 https://spamassassin.apache.org/old/publiccorpus/20030228_easy_ham.tar.bz2
curl.exe -L -o data\hard_ham.tar.bz2 https://spamassassin.apache.org/old/publiccorpus/20030228_hard_ham.tar.bz2
tar -xjf data\easy_ham.tar.bz2 -C data\legit
tar -xjf data\hard_ham.tar.bz2 -C data\legit
```

These files contain real phishing emails with live links. Do not open them in a mail program or click anything. Your own `.eml` files for the optional modern-email step go in `data\modern\legit` and `data\modern\phishing`.

## Usage

```
python train.py                 # trains the text model and saves model.joblib
python evaluate.py              # grades the detector on the held-back emails
python detect.py email.eml      # checks one email
```

`tune.py` shows how the threshold was chosen from the training emails. `evaluate_modern.py model.joblib` scores the held-back modern emails.

## Credits

Phishing emails: Jose Nazario's phishing corpus, CC BY 4.0. I removed duplicates and empty messages and used the body text only. Legitimate emails: SpamAssassin public corpus.

## License

Released under the MIT License. See the `LICENSE` file.
