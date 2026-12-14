"""Pull the fields the detector needs out of an email."""
import email
import mailbox
import re
from email import policy
from html.parser import HTMLParser

URL_PATTERN = re.compile(r"https?://[^\s\"'<>()]+", re.IGNORECASE)
AUTH_PATTERN = re.compile(r"\b(spf|dkim|dmarc)=(\w+)", re.IGNORECASE)


class HTMLReader(HTMLParser):
    """Reads HTML and keeps the visible text and every link's (text, real URL)."""

    def __init__(self):
        super().__init__()
        self.text = []
        self.links = []
        self.current_href = None  # set while we are inside an <a> tag
        self.current_link_text = []
        self.skipping = False  # True inside <script> or <style>

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skipping = True
        elif tag == "a":
            self.current_href = dict(attrs).get("href")
            self.current_link_text = []

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skipping = False
        elif tag == "a" and self.current_href:
            text = " ".join("".join(self.current_link_text).split())
            self.links.append({"text": text, "url": self.current_href})
            self.current_href = None

    def handle_data(self, data):
        if self.skipping:
            return
        self.text.append(data)
        if self.current_href:
            self.current_link_text.append(data)


def read_eml(path):
    """Open one .eml file as an email message."""
    with open(path, "rb") as f:
        return email.message_from_binary_file(f, policy=policy.default)


def read_mbox(path):
    """Open an mbox file (many emails in one file) and yield each message."""
    def parse(f):
        return email.message_from_binary_file(f, policy=policy.default)

    yield from mailbox.mbox(path, factory=parse)


def get_text_parts(msg):
    """Return the plain-text and HTML bodies, skipping attachments."""
    plain, html = [], []
    for part in msg.walk():
        content_type = part.get_content_type()
        if content_type not in ("text/plain", "text/html"):
            continue
        if part.get_content_disposition() == "attachment":
            continue
        try:
            content = part.get_content()
        except (LookupError, UnicodeDecodeError):
            # Unknown or wrong character set: decode the raw bytes as best we can.
            content = part.get_payload(decode=True).decode("utf-8", errors="replace")
        if content_type == "text/plain":
            plain.append(content)
        else:
            html.append(content)
    return "\n".join(plain), "\n".join(html)


def get_auth_results(msg):
    """Read SPF, DKIM and DMARC results from the top Authentication-Results header."""
    results = {"spf": None, "dkim": None, "dmarc": None}  # None = no result recorded
    header = msg.get("Authentication-Results")
    if header:
        for method, result in AUTH_PATTERN.findall(str(header)):
            method = method.lower()
            if results[method] is None:  # keep the first result for each check
                results[method] = result.lower()
    return results


def parse_email(msg):
    """Turn an email message into a dictionary of the fields we check."""
    plain, html = get_text_parts(msg)

    reader = HTMLReader()
    reader.feed(html)
    links = reader.links
    if not html:  # the plain version usually repeats the HTML links, so only use it as a fallback
        for url in URL_PATTERN.findall(plain):
            url = url.rstrip(".,;:!?")  # drop sentence punctuation stuck to the end
            links.append({"text": "", "url": url})  # plain-text links have no separate visible text

    body = plain if plain.strip() else " ".join(" ".join(reader.text).split())

    return {
        "from": str(msg.get("From", "")),
        "reply_to": str(msg.get("Reply-To", "")),
        "return_path": str(msg.get("Return-Path", "")),
        "subject": str(msg.get("Subject", "")),
        "is_mailing_list": any(msg.get(h) for h in ("List-Id", "Mailing-List", "List-Post")),
        "auth": get_auth_results(msg),
        "body": body,
        "links": links,
    }


if __name__ == "__main__":
    import sys
    from pprint import pprint

    fields = parse_email(read_eml(sys.argv[1]))
    fields["body"] = fields["body"][:300]  # keep the printout short
    pprint(fields, sort_dicts=False)
