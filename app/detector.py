"""Rule-based phishing detector.

Three sets of checks (wording, sender/links, internal references) each return a
list of signals: {"layer", "type", "weight", "reason"}. analyze() adds up the
weights to get a 0-100 score and a verdict.
"""

import ipaddress
import re
from urllib.parse import urlsplit

PRESSURE_GROUPS = {
    "urgency": (10, [
        "urgent", "immediately", "right away", "asap", "as soon as possible",
        "within the hour", "before 3pm", "by end of day", "time-sensitive",
        "act now", "expires today", "last warning",
    ]),
    "authority": (10, [
        "the ceo", "the owner", "as your manager", "on behalf of the", "i need you to",
        "do this now", "as a director",
    ]),
    "secrecy": (15, [
        "confidential", "between us", "keep this quiet", "don't tell", "do not discuss",
        "discreet", "keep this to yourself",
    ]),
    "payment": (15, [
        "wire", "wire transfer", "bank details", "account number", "gift card",
        "remittance", "invoice payment", "send payment", "bitcoin", "crypto",
        "neft", "rtgs", "imps", "upi", "ifsc code",
    ]),
    "credential": (15, [
        "verify your account", "verify your password", "reset your password",
        "confirm your credentials", "sign in to confirm", "log in to verify",
        "mfa code", "one-time code", "verification code", "otp",
        "update your kyc", "complete your kyc",
    ]),
    "lure": (8, [
        "click here", "click the link", "download the attachment",
        "open the attachment", "review the document", "confirm now",
    ]),
}


def _phrase_re(phrase):
    # whole words only, so "wire" doesn't hit "wireless"; plurals are fine
    words = r"\s+".join(re.escape(w) for w in phrase.split())
    return re.compile(rf"(?<!\w){words}s?(?!\w)")


_PHRASES = {
    group: (weight, [(p, _phrase_re(p)) for p in phrases])
    for group, (weight, phrases) in PRESSURE_GROUPS.items()
}

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly"}
SUSPICIOUS_TLDS = (".zip", ".xyz", ".top", ".click", ".country", ".gq", ".work", ".mov")
HOMOGLYPHS = {"0": "o", "1": "l", "3": "e", "5": "s", "rn": "m", "vv": "w"}
SECOND_LEVEL = {"co", "com", "org", "net", "gov", "ac"}    # as in example.co.uk

# "none" means the sender's domain has no record. A result we simply don't have
# (e.g. a pasted email) is "unknown" and isn't held against the sender.
BAD_AUTH = {"fail", "softfail", "permerror", "none"}

_URL_RE = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)
_WORD_SPLIT = re.compile(r"[^a-z0-9]+")


def _levenshtein(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _sender_host(addr):
    """Domain of an address, given as a@b.com or Name <a@b.com>."""
    addr = addr.strip().lower()
    if "<" in addr:
        addr = addr.rsplit("<", 1)[1].split(">", 1)[0]
    return addr.rsplit("@", 1)[-1].strip(" .")


def _url_host(url):
    # browsers read "\" as "/", so evil.com\@good.com really goes to evil.com
    try:
        host = urlsplit(url.replace("\\", "/")).hostname
    except ValueError:
        return ""
    return (host or "").rstrip(".,;:!?")


def _is_ip(host):
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def _is_trusted(host, trusted_domains):
    return any(host == d or host.endswith("." + d) for d in trusted_domains)


def _dehomoglyph(host):
    for bad, good in HOMOGLYPHS.items():
        host = host.replace(bad, good)
    return host


def _brand(domain):
    """'login.rnicrosoft-support.com' -> 'microsoftsupport'"""
    labels = domain.split(".")
    i = max(len(labels) - 2, 0)
    if i > 0 and labels[i] in SECOND_LEVEL:
        i -= 1
    return _dehomoglyph(labels[i]).replace("-", "")


def _lookalike_of(host, trusted_domains):
    """Return the trusted domain that host imitates, or None.

    The brand check also flags unrelated domains that happen to contain a trusted
    name (microsoftonline.com, say). Add those to trusted_domains.
    """
    if not host or _is_trusted(host, trusted_domains):
        return None
    for trusted in sorted(trusted_domains):
        # microsoft.com.evil.net
        if host.startswith(trusted + ".") or f".{trusted}." in host:
            return trusted
        tail = ".".join(host.split(".")[-len(trusted.split(".")):])
        if _dehomoglyph(tail) == _dehomoglyph(trusted):
            return trusted
        if abs(len(tail) - len(trusted)) <= 2 and _levenshtein(tail, trusted) <= 2:
            return trusted
        brand = _brand(trusted)
        if len(brand) >= 5 and brand in _brand(host):
            return trusted
    return None


def _text(email):
    text = f"{email.get('subject', '')}\n{email.get('body', '')}"
    return text.replace("\u2019", "'").lower()


def _failed_auth(email):
    auth = email.get("auth", {})
    return [k.upper() for k in ("spf", "dkim", "dmarc")
            if str(auth.get(k, "")).strip().lower() in BAD_AUTH]


def layer1_language(email):
    text = _text(email)
    signals = []
    for group, (weight, phrases) in _PHRASES.items():
        hits = [p for p, rx in phrases if rx.search(text)]
        if hits:
            signals.append({
                "layer": 1, "type": group, "weight": weight,
                "reason": f"Language shows {group} ({', '.join(hits[:3])}).",
            })
    return signals


def _check_link(host, trusted):
    if _is_ip(host):
        return "url_ip", 25, f"Link points to a raw IP address ({host})."
    if host.removeprefix("www.") in SHORTENERS:
        return ("url_shortener", 15,
                f"Link uses a URL shortener ({host}) that hides its real destination.")
    if _lookalike_of(host, trusted):
        return "url_lookalike", 30, f"Link host '{host}' mimics a trusted domain."
    if host.endswith(SUSPICIOUS_TLDS):
        return "url_sus_tld", 12, f"Link uses an unusual top-level domain ({host})."
    return None


def layer2_forensics(email, org):
    signals = []
    trusted = set(org.get("trusted_domains", []))
    sender = _sender_host(email.get("from_addr", ""))

    look = _lookalike_of(sender, trusted)
    if look:
        signals.append({
            "layer": 2, "type": "sender_lookalike", "weight": 30,
            "reason": f"Sender domain '{sender}' mimics trusted '{look}'.",
        })

    known_names = {e["name"].lower() for e in org.get("employees", [])}
    from_name = email.get("from_name", "").strip()
    if from_name.lower() in known_names and not _is_trusted(sender, trusted):
        signals.append({
            "layer": 2, "type": "display_name_spoof", "weight": 30,
            "reason": f"Shows a known name ('{from_name}') but an outside "
                      f"address ({email.get('from_addr') or 'none given'}).",
        })

    failed = _failed_auth(email)
    if failed:
        signals.append({
            "layer": 2, "type": "auth_fail", "weight": min(10 * len(failed), 20),
            "reason": f"Sender authentication failed or missing: {', '.join(failed)}.",
        })

    # one signal per host, however many times it's linked
    hosts = dict.fromkeys(_url_host(u) for u in _URL_RE.findall(email.get("body", "")))
    for host in hosts:
        found = _check_link(host, trusted)
        if found:
            kind, weight, reason = found
            signals.append({"layer": 2, "type": kind, "weight": weight, "reason": reason})
    return signals


def layer3_spearphish(email, org):
    """Names or projects from inside the company, sent by someone outside it."""
    sender = _sender_host(email.get("from_addr", ""))
    if _is_trusted(sender, org.get("trusted_domains", [])) and not _failed_auth(email):
        return []

    text = _text(email)
    words = set(_WORD_SPLIT.split(text))
    found = [emp["name"] for emp in org.get("employees", [])
             if any(len(p) > 2 and p in words for p in emp["name"].lower().split())]
    found += [p for p in org.get("projects", []) if p.lower() in text]
    if not found:
        return []
    return [{
        "layer": 3, "type": "spearphish", "weight": 25,
        "reason": f"References internal details ({', '.join(found[:3])}) but comes "
                  f"from an outside or unauthenticated sender.",
    }]


def verdict_for(score):
    if score >= 60:
        return "dangerous"
    if score >= 25:
        return "suspicious"
    return "safe"


def advice_for(verdict, signals):
    if verdict == "safe":
        return "Looks legitimate. Stay alert as always."
    types = {s["type"] for s in signals}
    if "payment" in types:
        return ("Do not pay or share bank details. Verify the request with the sender "
                "in person or by a known phone number before acting.")
    if types & {"credential", "url_lookalike", "url_shortener"}:
        return ("Do not click links or enter your password. Open the service directly "
                "from your browser and report this email to IT.")
    if verdict == "dangerous":
        return "Do not act on this email. Report it to IT and delete it."
    return "Treat with caution. Verify the sender before taking any action."


def analyze(email, org):
    signals = (
        layer1_language(email)
        + layer2_forensics(email, org)
        + layer3_spearphish(email, org)
    )
    score = min(sum(s["weight"] for s in signals), 100)
    verdict = verdict_for(score)
    top = sorted(signals, key=lambda s: s["weight"], reverse=True)[:3]
    return {
        "id": email.get("id"),
        "score": score,
        "verdict": verdict,
        "explanation": " ".join(s["reason"] for s in top)
                       or "No phishing signals found in language, links, or sender.",
        "advice": advice_for(verdict, signals),
        "signals": signals,
    }
