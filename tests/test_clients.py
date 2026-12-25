from app import data, detector, scoring


def test_three_distinct_clients():
    clients = data.list_clients()
    ids = {c["id"] for c in clients}
    assert ids == {"kesarwood", "dantika", "hisaabdeep"}
    for c in clients:
        assert c["domain"] and c["employees"] and c["inbox"]
        assert c["loop_seed"]


def test_get_unknown_client_is_none():
    assert data.get_client("nope") is None


def test_each_client_inbox_has_a_dangerous_and_a_safe_email():
    for c in data.list_clients():
        verdicts = [detector.analyze(e, c)["verdict"] for e in c["inbox"]]
        assert "dangerous" in verdicts
        assert "safe" in verdicts


def test_detection_is_scoped_to_the_right_client():
    bs = data.get_client("dantika")
    d2 = next(e for e in bs["inbox"] if e["id"] == "d2")
    assert detector.analyze(d2, bs)["verdict"] == "dangerous"
    # to Kesarwood the same domain is just a stranger
    other = data.get_client("kesarwood")
    sigs = detector.layer2_forensics(d2, other)
    assert not any(s["type"] == "sender_lookalike" for s in sigs)


def test_employee_scores_use_each_clients_own_events():
    ll = data.get_client("hisaabdeep")
    scores = {e["name"]: e for e in scoring.employee_scores(ll["employees"], ll["events"])}
    assert scores["Vikram Joshi"]["band"] == "high"
    assert scores["Sunita Agarwal"]["band"] == "low"
