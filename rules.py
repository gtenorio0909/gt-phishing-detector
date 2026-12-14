"""Rule-based red-flag checks. Each check returns a reason string, or None."""
from email.utils import parseaddr


def get_domain(address_field):
    """'"PayPal" <help@paypal.com>' -> 'paypal.com'"""
    address = parseaddr(address_field)[1]
    return address.rpartition("@")[2].lower()


def check_reply_to(fields):
    """Flag emails where replies would go to a different domain than the sender."""
    sender = get_domain(fields["from"])
    reply_to = get_domain(fields["reply_to"])
    if reply_to and reply_to != sender:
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
