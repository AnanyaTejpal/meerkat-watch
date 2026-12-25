import pytest

from app import data, detector

ORG = data.KESARWOOD


def _email(**kw):
    base = {"from_name": "", "from_addr": "x@external.example", "subject": "",
            "body": "", "auth": {"spf": "pass", "dkim": "pass", "dmarc": "pass"}}
    base.update(kw)
    return base


def test_levenshtein():
    assert detector._levenshtein("kesarwood-logistics.in", "kesarwood-logistics.in") == 0
    assert detector._levenshtein("kesarwood-logistics.in", "kesarw0od-logistics.in") <= 2
    assert detector._levenshtein("", "abc") == 3


def test_lookalike_catches_homoglyph_and_typo():
    trusted = {"kesarwood-logistics.in", "microsoft.com"}
    assert detector._lookalike_of("kesarw0od-logistics.in", trusted) == "kesarwood-logistics.in"
    assert detector._lookalike_of("rnicrosoft.com", trusted) == "microsoft.com"
    assert detector._lookalike_of("vindhya-packaging.in", trusted) is None
    assert detector._lookalike_of("kesarwood-logistics.in", trusted) is None


def test_legit_internal_email_is_safe():
    email = _email(from_name="Rajesh Malhotra", from_addr="rajesh.malhotra@kesarwood-logistics.in",
                   subject="Lunch Friday?", body="Are you free for lunch Friday?")
    result = detector.analyze(email, ORG)
    assert result["verdict"] == "safe"
    assert result["score"] == 0


def test_bec_wire_fraud_is_dangerous():
    email = _email(
        from_name="Rajesh Malhotra", from_addr="rajesh.malhotra@kesarw0od-logistics.in",
        subject="Urgent RTGS needed",
        body="Please send ₹4,80,000 by RTGS immediately and keep this confidential.",
        auth={"spf": "fail", "dkim": "none", "dmarc": "fail"},
    )
    result = detector.analyze(email, ORG)
    assert result["verdict"] == "dangerous"
    types = {s["type"] for s in result["signals"]}
    assert "sender_lookalike" in types
    assert "payment" in types
    assert "display_name_spoof" in types


def test_credential_phish_flags_shortener_and_auth():
    email = _email(
        from_name="Microsoft 365", from_addr="no-reply@rnicrosoft-support.com",
        subject="Verify your password now",
        body="Verify your account: https://bit.ly/ms-verify to confirm your credentials.",
        auth={"spf": "fail", "dkim": "fail", "dmarc": "fail"},
    )
    result = detector.analyze(email, ORG)
    types = {s["type"] for s in result["signals"]}
    assert "url_shortener" in types
    assert "credential" in types
    assert result["verdict"] == "dangerous"


def test_spearphish_internal_detail_from_external_sender():
    email = _email(
        from_name="Sneha Kulkarni", from_addr="sneha.kulkarni.work@gmail.com",
        subject="Project Himalaya access",
        body="Can you reset my Project Himalaya login? Rajesh asked me to sort this today.",
    )
    sigs = detector.layer3_spearphish(email, ORG)
    assert sigs and sigs[0]["type"] == "spearphish"


def test_spearphish_not_triggered_from_trusted_internal_sender():
    email = _email(
        from_name="Sneha Kulkarni", from_addr="sneha.kulkarni@kesarwood-logistics.in",
        subject="Project Himalaya", body="Project Himalaya standup moved to 2pm.",
    )
    assert detector.layer3_spearphish(email, ORG) == []


TRUSTED = {"kesarwood-logistics.in", "microsoft.com"}


@pytest.mark.parametrize("host", [
    "login.rnicrosoft-support.com", "microsoft.com.evil.net", "microsoft.xyz",
    "microsoft-support.co.uk", "mail.kesarw0od-logistics.in",
])
def test_lookalikes_behind_subdomains_and_other_tlds(host):
    assert detector._lookalike_of(host, TRUSTED)


def test_subdomain_of_trusted_domain_is_trusted():
    email = _email(from_name="Rajesh Malhotra", from_addr="rajesh@mail.kesarwood-logistics.in",
                   body="Project Himalaya notes: https://login.microsoft.com/x")
    assert detector.analyze(email, ORG)["signals"] == []


@pytest.mark.parametrize("url, host", [
    ("https://evil.com?x=@kesarwood-logistics.in", "evil.com"),
    ("https://evil.com\\@kesarwood-logistics.in", "evil.com"),
    ("https://kesarwood-logistics.in@evil.com/login", "evil.com"),
    ("https://kesarwood-logistics.in:443/a", "kesarwood-logistics.in"),
    ("https://kesarwood-logistics.in.", "kesarwood-logistics.in"),
    ("http://[broken", ""),
])
def test_url_host(url, host):
    assert detector._url_host(url) == host


def test_sender_host_with_display_name():
    assert detector._sender_host("Rajesh <rajesh@Kesarwood-Logistics.in>") == "kesarwood-logistics.in"


def test_ip_links():
    def kinds(body):
        return [s["type"] for s in detector.layer2_forensics(_email(body=body), ORG)]
    assert kinds("http://10.0.0.1/login") == ["url_ip"]
    assert kinds("http://1.2.3.4.example.net/") == []


def test_phrases_match_whole_words():
    assert detector.layer1_language(_email(body="New wireless cryptography course")) == []
    types = [s["type"] for s in detector.layer1_language(
        _email(body="Buy gift cards and don\u2019t tell anyone"))]
    assert types == ["secrecy", "payment"]


def test_unknown_auth_is_not_a_failure():
    unknown = {"spf": "unknown", "dkim": "unknown", "dmarc": "unknown"}
    assert detector.layer2_forensics(_email(auth=unknown), ORG) == []
    failed = detector.layer2_forensics(_email(auth={"spf": "SoftFail"}), ORG)
    assert [s["type"] for s in failed] == ["auth_fail"]


def test_same_link_twice_counts_once():
    once = detector.analyze(_email(body="https://bit.ly/a"), ORG)["score"]
    assert detector.analyze(_email(body="https://bit.ly/a https://bit.ly/a"), ORG)["score"] == once


def test_indian_payment_and_kyc_wording():
    types = [s["type"] for s in detector.layer1_language(
        _email(body="Complete your KYC and share the OTP, then pay by UPI"))]
    assert types == ["payment", "credential"]
    assert detector.layer1_language(_email(body="Lunch upstairs? Bring the laptop")) == []
