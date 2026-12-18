"""Rule-based red-flag checks. Each check returns a reason string, or None."""
from email.utils import parseaddr
from urllib.parse import parse_qs, urlparse
import re

def get_domain(address_field):
    """'"PayPal" <help@paypal.com>' -> 'paypal.com'"""
    address = parseaddr(address_field)[1]
    return address.rpartition("@")[2].lower()


def registered_domain(domain):
    """'news.subaru.com' -> 'subaru.com'. Simple version: wrong for endings like .co.uk."""
    return ".".join(domain.split(".")[-2:])


def check_reply_to(fields):
    """Flag emails where replies would go to a different domain than the sender."""
    if fields.get("is_mailing_list"):
        return None  # mailing lists set Reply-To to themselves on purpose
    sender = get_domain(fields["from"])
    reply_to = get_domain(fields["reply_to"])
    if reply_to and registered_domain(reply_to) != registered_domain(sender):
        return f"Reply-To domain ({reply_to}) differs from From domain ({sender})"
    return None

    
    
FAILED_RESULTS = {"fail", "softfail"}


def check_authentication(fields):
    """Flag emails whose sender checks failed (SPF or DMARC)."""
    auth = fields["auth"]
    failed = [name.upper() for name in ("spf", "dmarc") if auth[name] in FAILED_RESULTS]
    if failed:
        return "Sender verification failed: " + ", ".join(failed)
    return None


def get_real_domain(url):
    """Domain a link really goes to, looking through Mimecast rewrites."""
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if host.endswith("mimecastprotect.com"):
        real = parse_qs(parsed.query).get("domain")
        if real:
            return real[0].lower()
    return host.lower()


DOMAIN_IN_TEXT = re.compile(r"(?:https?://)?(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,})")


def check_link_mismatch(fields):
    """Flag links whose visible text names one website but go to another."""
    for link in fields["links"]:
        shown = DOMAIN_IN_TEXT.search(link["text"].lower())
        if not shown:
            continue
        shown_domain = shown.group(1)
        real_domain = get_real_domain(link["url"])
        if not real_domain:
            continue
        if real_domain != shown_domain and not real_domain.endswith("." + shown_domain):
            return f"Link shows {shown_domain} but goes to {real_domain}"
    return None


URGENT_PHRASES = [
    "urgent",
    "verify your account",
    "account will be suspended",
    "account has been suspended",
    "account has been locked",
    "within 24 hours",
    "act now",
    "confirm your identity",
    "unusual activity",
]


def check_urgent_wording(fields):
    """Flag pressure phrases that phishers use to rush the reader."""
    text = (fields["subject"] + " " + fields["body"]).lower()
    found = [phrase for phrase in URGENT_PHRASES if phrase in text]
    if found:
        return "Urgent wording: " + ", ".join(found)
    return None